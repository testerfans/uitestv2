import logging, os
from playwright.sync_api import BrowserContext as PlaywrightBrowserContext, Page, Locator
from typing import Optional, Dict, List, Any, Literal
from datetime import datetime

# 设置日志记录器
logger = logging.getLogger(__name__)

# /**
# PageManager 类 - 页面管理类，封装了 Playwright 的页面操作，提供了一些常用功能，如页面加载、截图、元素操作等。
#
# 方法列表：
# 1. __init__(self, playwright_context: PlaywrightBrowserContext): 初始化 PageManager 实例，创建新的 Page 对象。
# 2. wait_for_timeout(self, timeout: int) -> None: 等待指定时间（毫秒），用于操作之间的延时。
# 3. wait_for_load(self, state: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle") -> None: 等待页面加载完成，确保网络加载和 body 元素可见。
# 4. take_screenshot(self, prefix: str = "screenshot") -> Optional[str]: 捕获页面截图并保存为唯一文件名，返回文件路径。
# 6. scroll_into_view_if_needed(self, locator: Locator, timeout: int = 3000) -> None: 滚动到元素使其可见。
# 7. open_url(self, url: str, wait_until: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle") -> None: 访问指定 URL 并等待页面加载完成。
# 8. execute_js(self, script: str, args: Optional[Any] = None) -> Any: 执行 JavaScript 代码，可带参数，返回执行结果。
# 9. save_download(self, download_dir: str, download) -> Optional[str]: 保存下载的文件并返回保存路径。
# 10. get_element_locator(self, selector: str, iframe_selector: str = None) -> Optional[Locator]: 根据选择器生成定位器，支持 iframe。
# 11. wait_for_element(self, selector: str, iframe_selector: str = None, state: Literal['attached', 'detached', 'visible', 'hidden'] = "visible", timeout: int = 10000) -> None: 等待指定元素达到某种状态，支持 iframe。
# 12. press_key(self, key: str) -> None: 模拟按下指定的键盘按键。
# 13. click_element(self, locator: Locator) -> None: 点击页面上的指定元素。
# 14. type_text(self, selector: str, text: str, iframe_selector: str = None, delay: int = 100, timeout: int = 10000) -> None: 在指定元素中输入文本并按 Enter，支持 iframe。
# 15. get_network_requests(self, capture_duration: int = 5000) -> List[Dict[str, Any]]: 捕获页面加载期间的网络请求和响应。
# 16. _generate_unique_filepath(self, directory: str, filename: str) -> Optional[str]: 生成唯一的文件路径（内部辅助方法）。
# ***/

class PageManager:
    """页面管理类，封装了 Playwright 的页面操作，提供了一些常用功能，如页面加载、截图、元素操作等。"""

    def __init__(self, playwright_context: PlaywrightBrowserContext):
        """初始化 PageManager 实例，创建新的 Page 对象。

        Args:
            playwright_context (PlaywrightBrowserContext): Playwright 浏览器上下文对象。
        """
        try:
            self.page: Page = playwright_context.new_page()
            self.url = self.page.url
            logger.debug(f"新页面已创建，当前 URL: {self.url}")
        except Exception as e:
            logger.error(f"初始化页面失败: {e}")
            raise

    def wait_for_timeout(self, timeout: int) -> None:
        """等待指定时间（毫秒），用于操作之间的延时。

        Args:
            timeout (int): 等待的时间（毫秒）。
        """
        try:
            self.page.wait_for_timeout(timeout)
        except Exception as e:
            logger.error(f"等待 {timeout}ms 失败: {e}")

    def wait_for_load(self, state: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle") -> None:
        """等待页面加载完成，确保网络加载和 body 元素可见。

        Args:
            state (Literal['domcontentloaded', 'load', 'networkidle']): 页面加载状态，默认 'networkidle'。
        """
        try:
            self.page.wait_for_load_state(state, timeout=10000)
            self.page.wait_for_selector("body", state="visible", timeout=10000)
            self.wait_for_timeout(1000)
            logger.debug(f"页面加载状态 '{state}' 已完成")
        except Exception as e:
            logger.error(f"等待页面加载状态 '{state}' 失败: {e}")
            raise

    def take_screenshot(self, prefix: str = "screenshot") -> Optional[str]:
        """捕获页面截图并保存为唯一文件名。

        Args:
            prefix (str): 文件名前缀，默认 'screenshot'。

        Returns:
            Optional[str]: 截图文件路径，失败时返回 None。
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{prefix}_{timestamp}.png"
            directory = "screenshots"
            full_path = self._generate_unique_filepath(directory, filename)
            if not full_path:
                raise OSError("无法生成截图文件路径")
            self.page.screenshot(path=full_path, full_page=True)
            logger.info(f"截图保存至: {full_path}")
            return full_path
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return None

    def scroll_into_view_if_needed(self, locator: Locator, timeout: int = 3000) -> None:
        """滚动到元素使其可见。

        Args:
            locator (Locator): 元素的定位器。
            timeout (int): 超时时间，默认 3000ms。
        """
        try:
            locator.scroll_into_view_if_needed(timeout=timeout)
        except Exception as e:
            logger.error(f"滚动到元素失败: {e}")

    def open_url(self, url: str) -> None:
        """访问指定 URL 并等待页面加载完成。

        """
        try:
            self.page.goto(url)
            logger.info(f"成功打开 URL: {url}")
        except Exception as e:
            logger.error(f"打开 URL '{url}' 失败: {e}")

    def execute_js(self, script: str, args: Optional[Any] = None) -> Any:
        """执行 JavaScript 代码，可带参数。

        Args:
            script (str): JavaScript 代码。
            args (Optional[Any]): 可选参数，传递给脚本。

        Returns:
            Any: 执行结果，若失败则返回 None。
        """
        try:
            result = self.page.evaluate(script, args) if args is not None else self.page.evaluate(script)
            logger.debug("JavaScript 执行成功")
            return result
        except Exception as e:
            logger.error(f"执行 JavaScript 失败: {e}")
            return None

    def save_download(self, download_dir: str, download) -> Optional[str]:
        """保存下载的文件并返回保存路径。

        Args:
            download_dir (str): 下载目录。
            download: 下载对象（Playwright 提供的下载对象）。

        Returns:
            Optional[str]: 下载文件的保存路径，失败时返回 None。
        """
        try:
            suggested_filename = download.suggested_filename
            save_path = self._generate_unique_filepath(download_dir, suggested_filename)
            if not save_path:
                raise OSError("无法生成下载文件路径")
            download.save_as(save_path)
            logger.info(f"文件保存成功: {save_path}")
            return save_path
        except Exception as e:
            logger.error(f"保存下载文件失败: {e}")
            return None

    def get_element_locator(self, selector: str, iframe_selector: str = None) -> Optional[Locator]:
        """根据选择器生成定位器，支持 iframe。

        Args:
            selector (str): CSS 选择器，用于定位元素。
            iframe_selector (str, optional): iframe 的选择器（如 "#frameId"）。

        Returns:
            Optional[Locator]: Playwright Locator 对象，若失败则返回 None。
        """
        try:
            if iframe_selector:
                return self.page.frame_locator(iframe_selector).locator(selector)
            return self.page.locator(selector)
        except Exception as e:
            logger.error(f"生成定位器失败 (selector: {selector}, iframe: {iframe_selector}): {e}")
            return None

    def wait_for_element(self, locator: Locator, state: Literal['attached', 'detached', 'visible', 'hidden'] = "visible", timeout: int = 10000) -> None:
        """等待指定元素达到某种状态，支持 iframe。

        Args:
            state (Literal['attached', 'detached', 'visible', 'hidden']): 元素状态，默认 'visible'。
            timeout (int): 超时时间（毫秒），默认 10000ms。
        """
        try:
            if locator:
                locator.wait_for(state=state, timeout=timeout)
                logger.debug(f"元素 '{locator}' 已达到状态 '{state}'")
            else:
                logger.warning(f"无法生成定位器，跳过等待")
        except Exception as e:
            logger.error(f"等待元素失败: {e}")

    def press_key(self, key: str) -> None:
        """模拟按下指定的键盘按键。

        Args:
            key (str): 要按下的按键，例如 'Enter', 'Tab', 'ArrowDown' 等。
        """
        try:
            self.page.press("body", key)
        except Exception as e:
            logger.error(f"按下按键 '{key}' 失败: {e}")

    def click_element(self, locator: Locator) -> None:
        """点击页面上的指定元素。

        Args:
            locator (Locator): Playwright Locator 对象。
        """
        try:
            locator.click()
        except Exception as e:
            logger.error(f"点击元素失败: {e}")

    def clear_text(self, locator: Locator) -> None:
        """

        Args:
            locator (Locator): Playwright Locator 对象。
        """
        try:
            locator.clear()
        except Exception as e:
            logger.error(f"点击元素失败: {e}")

    def type_text(self, locator: str, text: str, delay: int = 100, timeout: int = 10000) -> None:
        """在指定元素中输入文本并按 Enter，支持 iframe。

        Args:
            text (str): 要输入的文本。
            delay (int): 每个字符之间的延迟（毫秒），默认 100ms。
            timeout (int): 超时时间（毫秒），默认 10000ms。
        """
        try:
            if locator:
                locator.fill(text)
                self.press_key('Enter')
                # logger.debug(f"成功在元素 '{locator}' 中输入文本: {text}")
            else:
                logger.warning(f"无法生成定位器，跳过输入")
        except Exception as e:
            logger.error(f"在元素中输入文本失败: {e}")

    def get_network_requests(self, capture_duration: int = 5000) -> List[Dict[str, Any]]:
        """捕获页面加载期间的网络请求和响应。

        Args:
            capture_duration (int): 捕获持续时间（毫秒），默认 5000ms。

        Returns:
            List[Dict[str, Any]]: 网络请求和响应的列表。
        """
        requests = []
        self.page.remove_all_listeners("request")
        self.page.remove_all_listeners("response")

        def handle_request(request):
            request_data = {
                "url": request.url,
                "method": request.method,
                "resource_type": request.resource_type,
                "status": None,
                "response_body": None,
                "timestamp": datetime.now().isoformat()
            }
            requests.append(request_data)

        def handle_response(response):
            for req in requests:
                if req["url"] == response.url and req["status"] is None:
                    req["status"] = response.status
                    try:
                        req["response_body"] = response.text()
                    except Exception:
                        req["response_body"] = None
                    break

        try:
            self.page.on("request", handle_request)
            self.page.on("response", handle_response)
            logger.debug(f"开始捕获网络请求，持续时间: {capture_duration}ms")
            self.page.wait_for_timeout(capture_duration)
            logger.debug(f"捕获到 {len(requests)} 个网络请求")
            return requests
        except Exception as e:
            logger.error(f"捕获网络请求失败: {e}")
            return []
        finally:
            self.page.remove_all_listeners("request")
            self.page.remove_all_listeners("response")

    def _generate_unique_filepath(self, directory: str, filename: str) -> Optional[str]:
        """生成唯一的文件路径。

        Args:
            directory (str): 保存文件的目录。
            filename (str): 原始文件名。

        Returns:
            Optional[str]: 唯一的文件路径，若失败则返回 None。
        """
        try:
            os.makedirs(directory, exist_ok=True)
            base, ext = os.path.splitext(filename)
            counter = 1
            unique_path = os.path.join(directory, filename)
            while os.path.exists(unique_path):
                unique_path = os.path.join(directory, f"{base}_{counter}{ext}")
                counter += 1
            return unique_path
        except Exception as e:
            logger.error(f"生成唯一文件路径失败: {e}")
            return None