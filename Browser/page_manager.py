import logging
from typing import Optional, Dict, List, Any, Literal, Callable, Union
from datetime import datetime
from playwright.sync_api import BrowserContext as PlaywrightBrowserContext, Page, Locator, FileChooser
from Utils.other_tool import FilePathGenerator
import time
from functools import wraps
import base64
import os

logger = logging.getLogger(__name__)

class PageManager:
    """页面管理类，封装 Playwright 的页面操作，提供便捷的浏览器交互方法。"""

    def __init__(self, playwright_context: PlaywrightBrowserContext):
        """
        初始化 PageManager，创建新页面并记录初始 URL。
        """
        try:
            self.page: Page = playwright_context.new_page()
            self.url: str = self.page.url
            logger.debug(f"成功初始化页面，初始 URL: {self.url}")
        except Exception as e:
            raise ValueError(f"初始化页面失败: {e}")

    def _wait_after_action(func: Callable) -> Callable:
        """装饰器：在操作后等待页面加载"""
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            result = func(self, *args, **kwargs)
            self.wait_for_load()
            return result
        return wrapper
    
    def _wait_time_after_action(func: Callable) -> Callable:
        """装饰器：在操作后等待页面加载"""
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            result = func(self, *args, **kwargs)
            self.wait_for_timeout(1500)
            return result
        return wrapper

    def wait_for_timeout(self, timeout: int = 500) -> None:
        """等待指定的毫秒数。"""
        if timeout < 0:
            raise ValueError("timeout 不能为负数")
        try:
            self.page.wait_for_timeout(timeout)
        except Exception as e:
            raise ValueError(f"等待 {timeout}ms 失败: {e}")

    def wait_for_load(self, state: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle", 
                      max_timeout: int = 10000) -> None:
        """等待页面加载完成，支持多种状态。对于 'networkidle'，每 1.5 秒检查一次网络请求。"""
        if max_timeout < 0:
            raise ValueError("max_timeout 不能为负数")
        start_time = time.time()
        try:
            if state in ["domcontentloaded", "load"]:
                self.page.wait_for_load_state(state, timeout=max_timeout)
                logger.debug(f"页面加载状态 '{state}' 已达成")
                return

            if state == "networkidle":
                logger.debug(f"开始监控网络稳定性，超时 {max_timeout}ms，检查间隔 1.5s")
                self.page.wait_for_load_state("domcontentloaded", timeout=max_timeout)
                active_requests = 0
                active_request_urls = set()  # 存储活跃请求的 URL
                excluded_urls = ["https://adminnew.edianzu.cn/assets/rd.png"]

                def on_request(request):
                     # 判断当前请求是否在排除的 URL 列表中
                    if any(excluded_url in request.url for excluded_url in excluded_urls):
                        logger.debug(f"请求被排除: {request.url}")
                        return  # 跳过这个请求
                    
                    nonlocal active_requests
                    active_requests += 1
                    active_request_urls.add(request.url)  # 添加到活跃请求列表
                    logger.debug(f"检测到新请求: {request.url}")

                def on_response(response):
                    # 判断当前请求是否在排除的 URL 列表中
                    if any(excluded_url in response.url for excluded_url in excluded_urls):
                        logger.debug(f"响应被排除: {response.url}")
                        return  # 跳过这个响应
                    nonlocal active_requests
                    active_requests = max(0, active_requests - 1)
                    active_request_urls.discard(response.url)  # 从活跃请求列表中移除已完成的请求
                    logger.debug(f"请求完成: {response.url}")

                self.page.on("request", on_request)
                self.page.on("response", on_response)

                try:
                    elapsed_time = 0
                    check_interval = 1200
                    while elapsed_time < max_timeout:
                        self.wait_for_timeout(check_interval)
                        elapsed_time += check_interval
                        if active_requests == 0:
                            logger.debug(f"网络稳定，无活跃请求，耗时 {elapsed_time}ms")
                            break
                    else:
                        logger.warning(f"网络未在 {max_timeout}ms 内稳定，继续执行")
                    # 如果网络未稳定，输出所有未完成的请求
                    if active_requests > 0:
                        logger.warning(f"仍有活跃请求，未稳定的请求 URLs: {', '.join(active_request_urls)}")

                finally:
                    self.page.remove_listener("request", on_request)
                    self.page.remove_listener("response", on_response)

            total_time = int((time.time() - start_time) * 1000)
            logger.debug(f"总等待时间: {total_time}ms")
        except Exception as e:
            raise ValueError(f"等待页面加载失败: {e}")

    def wait_for_element(self, locator: Locator, state: Literal['attached', 'detached', 'visible', 'hidden'] = "visible", 
                         timeout: int = 10000) -> None:
        """等待元素达到指定状态。"""
        if not locator:
            raise ValueError("定位器为空，无法等待元素")
        if timeout < 0:
            raise ValueError("timeout 不能为负数")
        try:
            locator.wait_for(state=state, timeout=timeout)
        except Exception as e:
            raise ValueError(f"等待元素状态 '{state}' 失败: {e}")

    # @_wait_after_action
    def execute_js(self, script: str, locator: Optional[Union[Locator, List[Locator]]] = None, 
                   args: Optional[Any] = None) -> Any:
        """执行 JavaScript 脚本，支持全页面或特定元素（单个或多个）。"""
        if not script or not isinstance(script, str):
            raise ValueError("script 必须为非空字符串")
        try:
            if locator is not None:
                locator_list = [locator] if isinstance(locator, Locator) else locator
                if not locator_list:
                    raise ValueError("提供的 locator 列表为空")

                results = []
                for idx, loc in enumerate(locator_list):
                    if not loc:
                        logger.warning(f"跳过无效的 locator（索引 {idx}）")
                        results.append(None)
                        continue
                    result = loc.evaluate(script, args) if args is not None else loc.evaluate(script)
                    results.append(result)
                    logger.debug(f"对元素（索引 {idx}）执行 JS 脚本成功，返回: {result}")
                return results[0] if isinstance(locator, Locator) else results
            else:
                result = self.page.evaluate(script, args) if args is not None else self.page.evaluate(script)
                logger.debug(f"在全页面执行 JS 脚本成功，返回: {result}")
                return result
        except Exception as e:
            raise ValueError(f"执行 JavaScript 失败: {e}")

    # @_wait_after_action
    def open_url(self, url: str) -> None:
        """打开 URL 并等待加载完成。"""
        if not url or not isinstance(url, str):
            raise ValueError("url 必须为非空字符串")
        try:
            self.page.goto(url)
            self.url = self.page.url
        except Exception as e:
            raise ValueError(f"打开 URL '{url}' 失败: {e}")

    def take_screenshot(self, prefix: str = "screenshot", full_page: bool = True, 
                        locators: Optional[Union[Locator, List[Locator]]] = None, 
                        clip: Optional[Dict[str, float]] = None, 
                        screenshot_dir: Optional[str] = None) -> Optional[List[str]]:
        """生成并保存页面截图，支持全页、单个元素或多个元素，并可自定义裁剪区域。"""
        if not prefix or not isinstance(prefix, str):
            raise ValueError("prefix 必须为非空字符串")
        base_dir = screenshot_dir if screenshot_dir else os.getcwd()
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_paths = []

            js_script = """
            (element, clip) => {
                const rect = element.getBoundingClientRect();
                const canvas = document.createElement('canvas');
                const ctx = canvas.getContext('2d');
                let x = rect.left;
                let y = rect.top;
                let width = rect.width;
                let height = rect.height;
                if (clip) {
                    x = rect.left + (clip.x || 0);
                    y = rect.top + (clip.y || 0);
                    width = clip.width || rect.width;
                    height = clip.height || rect.height;
                }
                canvas.width = width;
                canvas.height = height;
                ctx.drawImage(
                    document.body,
                    x, y, width, height,
                    0, 0, width, height
                );
                return canvas.toDataURL('image/png');
            }
            """

            if locators is not None:
                locator_list = [locators] if isinstance(locators, Locator) else locators
                if not locator_list:
                    raise ValueError("提供的 locators 列表为空")

                for idx, locator in enumerate(locator_list):
                    if not locator:
                        logger.warning(f"跳过无效的 locator（索引 {idx}）")
                        continue
                    filename = f"{prefix}_element_{idx}_{timestamp}.png"
                    full_path = os.path.join(base_dir, filename)

                    if clip:
                        data_url = self.execute_js(js_script, locator, args=clip, wait_after=False)
                        if data_url:
                            with open(full_path, "wb") as f:
                                f.write(base64.b64decode(data_url.split(',')[1]))
                            file_paths.append(full_path)
                            logger.info(f"元素截图（带裁剪）保存至: {full_path}")
                        else:
                            logger.warning(f"元素 {idx} 截图失败，未返回有效数据")
                    else:
                        locator.screenshot(path=full_path)
                        file_paths.append(full_path)
                        logger.info(f"元素截图保存至: {full_path}")
            else:
                filename = f"{prefix}.png"
                full_path = os.path.join(base_dir, filename)
                screenshot_options = {"path": full_path, "full_page": full_page}
                if clip:
                    screenshot_options["clip"] = clip
                self.page.screenshot(**screenshot_options)
                file_paths.append(full_path)
                logger.info(f"页面截图保存至: {full_path}，全页: {full_page}，裁剪: {clip}")

            return file_paths if file_paths else None
        except Exception as e:
            raise ValueError(f"截图失败: {e}")

    # @_wait_after_action
    @_wait_time_after_action
    def scroll_into_view_if_needed(self, locator: Locator, timeout: int = 3000) -> None:
        """将元素滚动到可见区域。"""
        if not locator:
            raise ValueError("定位器为空，无法滚动")
        if timeout < 0:
            raise ValueError("timeout 不能为负数")
        try:
            locator.scroll_into_view_if_needed(timeout=timeout)
        except Exception as e:
            logger.debug(f"滚动元素失败: {e}")

    def save_download(self, download_dir: Optional[str] = None, locator: Optional[Locator] = None) -> Optional[str]:
        """保存下载文件，可通过定位器触发下载。"""
        base_dir = download_dir if download_dir else os.getcwd()
        try:
            with self.page.expect_download() as download_info:
                if locator:
                    if not locator:
                        raise ValueError("提供的 locator 无效")
                    locator.click()
                download = download_info.value
                suggested_filename = download.suggested_filename
                generator = FilePathGenerator(base_directory=base_dir)
                save_path = generator.generate_unique_filepath("", suggested_filename)
                download.save_as(save_path)
                logger.info(f"下载文件保存至: {save_path}")
                return save_path
        except Exception as e:
            raise ValueError(f"保存下载文件失败: {e}")

    # @_wait_after_action
    @_wait_time_after_action
    def upload_file(self, locator: Locator, files: Union[str, List[str]]) -> None:
        """
        上传文件到页面，支持单个或多个文件。

        Args:
            locator (Locator): Playwright 定位器，用于触发文件选择器
            files (Union[str, List[str]]): 文件路径字符串或列表

        Raises:
            ValueError: 如果 locator 或 files 无效，或文件上传失败
        """
        # 验证 locator
        if not isinstance(locator, Locator):
            raise ValueError("locator 必须是 Playwright Locator 对象")
        # if not locator.element_handle():  # 检查 locator 是否绑定到有效元素
        #     raise ValueError("locator 未绑定到页面上的有效元素")

        # 转换和验证 files
        file_list = [files] if isinstance(files, str) else files
        if not file_list or not all(isinstance(f, str) for f in file_list):
            raise ValueError("files 参数必须是非空的文件路径字符串或列表")
        # 检查文件是否存在
        for file_path in file_list:
            if not os.path.isfile(file_path):
                raise ValueError(f"文件路径无效或不存在: {file_path}")

        try:
            # 监听文件选择器并点击
            with self.page.expect_file_chooser(timeout=10000) as fc_info:
                locator.click()
            file_chooser: FileChooser = fc_info.value
            file_chooser.set_files(file_list)
            logger.info(f"成功上传文件: {file_list}")
        except TimeoutError:
            logger.error(f"文件选择器未在预期时间内出现: locator={locator}")
            raise ValueError("文件上传失败：未触发文件选择器")
        except Exception as e:
            logger.error(f"上传文件失败: {str(e)}", exc_info=True)
            raise ValueError(f"上传文件失败: {str(e)}")

    def get_element_locator(self, selector: str, iframe_selector: Optional[str] = None) -> Optional[Locator]:
        """生成元素的 Playwright 定位器，支持 iframe。"""
        if not selector or not isinstance(selector, str):
            raise ValueError("selector 必须为非空字符串")
        try:
            locator = self.page.frame_locator(iframe_selector).locator(selector) if iframe_selector else self.page.locator(selector)
            return locator
        except Exception as e:
            raise ValueError(f"生成定位器失败 (selector: {selector}, iframe: {iframe_selector}): {e}")

    # @_wait_after_action
    @_wait_time_after_action
    def press_key(self, locator: Locator, key: str) -> None:
        """在元素上按下指定按键。"""
        if not locator:
            raise ValueError("定位器为空，无法按键")
        if not key or not isinstance(key, str):
            raise ValueError("key 必须为非空字符串")
        try:
            locator.press(key)
        except Exception as e:
            raise ValueError(f"按下按键 '{key}' 失败: {e}")

    @_wait_after_action
    def click_element(self, locator: Locator=None, xpath=None) -> None:
        """点击指定元素。"""
        if not locator and not xpath :
            raise ValueError("定位器为空，无法点击")
        try:
            if xpath is not None:
                self.page.locator(f'xpath={xpath}').click()
            else:
                locator.click()
        except Exception as e:
            raise ValueError(f"点击元素失败: {e}")

    # @_wait_after_action
    @_wait_time_after_action
    def clear_text(self, locator: Locator) -> None:
        """清除元素文本内容。"""
        if not locator:
            raise ValueError("定位器为空，无法清除文本")
        try:
            locator.clear()
        except Exception as e:
            raise ValueError(f"清除元素文本失败: {e}")

    # @_wait_after_action
    @_wait_time_after_action
    def type_text(self, locator: Locator, text: str, is_confirm: bool = False) -> None:
        """在元素中输入文本，可选按 Enter 确认。"""
        if not locator:
            raise ValueError("定位器为空，无法输入文本")
        if not isinstance(text, str):
            raise ValueError("text 必须为字符串")
        try:
            locator.fill(text)
            if is_confirm:
                self.press_key(locator, "Enter")
        except Exception as e:
            raise ValueError(f"输入文本 '{text}' 失败: {e}")

    def get_network_requests(self, capture_duration: int = 5000) -> List[Dict[str, Any]]:
        """捕获网络请求和响应。"""
        if capture_duration < 0:
            raise ValueError("capture_duration 不能为负数")
        requests = []
        try:
            self.page.on("request", lambda req: requests.append({
                "url": req.url, "method": req.method, "resource_type": req.resource_type,
                "status": None, "response_body": None, "timestamp": datetime.now().isoformat()
            }))
            self.page.on("response", lambda res: [
                r.update({"status": res.status, "response_body": res.text() or None})
                for r in requests if r["url"] == res.url and r["status"] is None
            ])
            self.wait_for_timeout(capture_duration)
            return requests
        except Exception as e:
            raise ValueError(f"捕获网络请求失败: {e}")
        finally:
            self.page.remove_all_listeners("request")
            self.page.remove_all_listeners("response")

    def get_content(self):
        return self.page.content()

    def get_value(self, locator: Locator) -> str:
        """获取元素文本内容。"""
        if not locator:
            raise ValueError("定位器为空，无法获取值")
        try:
            return locator.text_content() or ""
        except Exception as e:
            raise ValueError(f"获取元素值失败: {e}")