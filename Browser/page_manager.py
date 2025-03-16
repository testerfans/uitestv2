import logging
from typing import Optional, Dict, List, Any, Literal
from datetime import datetime
from playwright.sync_api import BrowserContext as PlaywrightBrowserContext, Page, Locator
from Utils.other_tool import FilePathGenerator
import time

logger = logging.getLogger(__name__)

class PageManager:
    """页面管理类，封装 Playwright 的页面操作，提供便捷的浏览器交互方法。"""

    def __init__(self, playwright_context: PlaywrightBrowserContext):
        """初始化 PageManager，创建新页面并记录初始 URL。"""
        try:
            self.page: Page = playwright_context.new_page()
            self.url = self.page.url
            logger.info(f"成功初始化页面，初始 URL: {self.url}")
        except Exception as e:
            raise ValueError(f"初始化页面失败: {e}")

    def wait_for_timeout(self, timeout: int) -> None:
        """等待指定的毫秒数，用于页面操作后的短暂暂停。"""
        try:
            self.page.wait_for_timeout(timeout)
        except Exception as e:
            logger.error(f"等待 {timeout}ms 失败: {e}")
            raise ValueError(f"等待 {timeout}ms 失败: {e}")
        
    def wait_for_load(self, state: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle", 
                      max_timeout: int = 6000, stable_timeout: int = 1000) -> None:
        """
        快速等待页面加载完成，仅监控网络稳定性。
        :param state: 初始加载状态 ('domcontentloaded', 'load', 'networkidle')
        :param max_timeout: 最大等待时间 (ms)，默认 4000ms (4秒)
        :param stable_timeout: 网络稳定判定时间 (ms)，默认 1000ms (1秒)
        """
        start_time = time.time()
        try:
            # 1. 仅当需要时检查基础加载状态
            if state in ["domcontentloaded", "load"]:
                self.page.wait_for_load_state(state, timeout=max_timeout)
                logger.debug(f"页面加载状态 '{state}' 已达成")
                return  # 如果不是 networkidle，直接返回

            # 2. 手动监控网络稳定性（针对 networkidle）
            if state == "networkidle":
                logger.debug(f"开始监控网络稳定性，超时 {max_timeout}ms，稳定阈值 {stable_timeout}ms")
                active_requests = 0
                last_request_time = self.page.evaluate("performance.now()")

                def on_request(request):
                    nonlocal active_requests, last_request_time
                    active_requests += 1
                    last_request_time = self.page.evaluate("performance.now()")
                    logger.debug(f"检测到新请求: {request.url}")

                def on_response(response):
                    nonlocal active_requests
                    active_requests = max(0, active_requests - 1)
                    logger.debug(f"请求完成: {response.url}")

                self.page.on("request", on_request)
                self.page.on("response", on_response)

                try:
                    elapsed_time = 0
                    check_interval = 500
                    while elapsed_time < max_timeout:
                        self.wait_for_timeout(check_interval)
                        elapsed_time += check_interval
                        current_time = self.page.evaluate("performance.now()")
                        time_since_last_request = current_time - last_request_time # 最后请求时间没有，是什么情况

                        if active_requests == 0 and time_since_last_request >= stable_timeout:
                            logger.debug(f"网络稳定，空闲 {time_since_last_request}ms >= {stable_timeout}ms")
                            break
                    else:
                        logger.warning(f"网络未在 {max_timeout}ms 内稳定，继续执行")
                finally:
                    self.page.remove_listener("request", on_request)
                    self.page.remove_listener("response", on_response)

            total_time = int((time.time() - start_time) * 1000)
            logger.debug(f"总等待时间: {total_time}ms")

        except Exception as e:
            logger.error(f"等待页面加载失败: {e}")
            raise ValueError(f"等待页面加载失败: {e}")
        

    def open_url(self, url: str, wait_until: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle") -> None:
        """打开 URL 并等待加载完成。"""
        try:
            self.page.goto(url)
            self.wait_for_load(wait_until)
            self.url = self.page.url
        except Exception as e:
            logger.error(f"打开 URL '{url}' 失败: {e}")
            raise ValueError(f"打开 URL '{url}' 失败: {e}")

    def wait_for_element(self, locator: Locator, state: Literal['attached', 'detached', 'visible', 'hidden'] = "visible", 
                         timeout: int = 10000) -> None:
        """等待元素达到指定状态。"""
        if not locator:
            raise ValueError("定位器为空，无法等待元素")
        try:
            locator.wait_for(state=state, timeout=timeout)
        except Exception as e:
            logger.error(f"等待元素状态 '{state}' 失败: {e}")
            raise ValueError(f"等待元素状态 '{state}' 失败: {e}")

    def take_screenshot(self, prefix: str = "screenshot") -> Optional[str]:
        """生成并保存页面截图，返回文件路径。"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{prefix}_{timestamp}.png"
            generator = FilePathGenerator(base_directory="screenshots")
            full_path = generator.generate_unique_filepath("", filename)
            self.page.screenshot(path=full_path, full_page=True)
            return full_path
        except Exception as e:
            logger.error(f"截图失败: {e}")
            raise ValueError(f"截图失败: {e}")

    def scroll_into_view_if_needed(self, locator: Locator, timeout: int = 3000) -> None:
        """将元素滚动到可见区域。"""
        if not locator:
            raise ValueError("定位器为空，无法滚动")
        try:
            locator.scroll_into_view_if_needed(timeout=timeout)
        except Exception as e:
            logger.error(f"滚动元素失败: {e}")
            

    def execute_js(self, script: str, locator:Locator=None, args: Optional[Any] = None) -> Any:
        """执行 JavaScript 脚本并返回结果。"""
        try:
            if locator:
                result = locator.evaluate(script, args) if args is not None else locator.evaluate(script)
            else:
                result = self.page.evaluate(script, args) if args is not None else self.page.evaluate(script)
            self.wait_for_load()
            return result
        except Exception as e:
            # logger.error(f"执行 JavaScript 失败: {e}")
            raise ValueError(f"执行 JavaScript 失败: {e}")

    def save_download(self, download_dir: str) -> Optional[str]:
        """保存下载文件，使用 Playwright 的 download 事件。"""
        try:
            with self.page.expect_download() as download_info:
                download = download_info.value
                suggested_filename = download.suggested_filename
                generator = FilePathGenerator(base_directory=download_dir)
                save_path = generator.generate_unique_filepath("", suggested_filename)
                download.save_as(save_path)
                return save_path
        except Exception as e:
            logger.error(f"保存下载文件失败: {e}")
            raise ValueError(f"保存下载文件失败: {e}")

    def get_element_locator(self, selector: str, iframe_selector: Optional[str] = None) -> Optional[Locator]:
        """生成元素的 Playwright 定位器，支持 iframe。"""
        try:
            locator = self.page.frame_locator(iframe_selector).locator(selector) if iframe_selector else self.page.locator(selector)
            return locator
        except Exception as e:
            logger.error(f"生成定位器失败 (selector: {selector}, iframe: {iframe_selector}): {e}")
            raise ValueError(f"生成定位器失败 (selector: {selector}, iframe: {iframe_selector}): {e}")

    def press_key(self, locator: Locator, key: str) -> None:
        """在元素上按下指定按键，并等待网络稳定。"""
        if not locator:
            raise ValueError("定位器为空，无法按键")
        try:
            locator.press(key)
            self.wait_for_load()
        except Exception as e:
            logger.error(f"按下按键 '{key}' 失败: {e}")
            raise ValueError(f"按下按键 '{key}' 失败: {e}")

    def click_element(self, locator: Locator) -> None:
        """点击指定元素，并等待网络稳定。"""
        if not locator:
            raise ValueError("定位器为空，无法点击")
        try:
            locator.click()
            self.wait_for_load()
        except Exception as e:
            logger.error(f"点击元素失败: {e}")
            raise ValueError(f"点击元素失败: {e}")

    def clear_text(self, locator: Locator) -> None:
        """清除元素文本内容，并等待网络稳定。"""
        if not locator:
            logger.error("定位器为空，无法清除文本")
            raise ValueError("定位器为空，无法清除文本")
        try:
            locator.clear()
            self.wait_for_load()
        except Exception as e:
            raise ValueError(f"清除元素文本失败: {e}")

    def type_text(self, locator: Locator, text: str, is_confirm: bool = False) -> None:
        """在元素中输入文本，可选按 Enter 确认，并等待网络稳定。"""
        if not locator:
            logger.error("定位器为空，无法输入文本")
            raise ValueError("定位器为空，无法输入文本")
        try:
            locator.fill(text)
            self.wait_for_load()
            if is_confirm:
                self.press_key(locator, "Enter")
        except Exception as e:
            # logger.error(f"输入文本 '{text}' 失败: {e}")
            raise ValueError(f"输入文本 '{text}' 失败: {e}")

    def get_network_requests(self, capture_duration: int = 5000) -> List[Dict[str, Any]]:
        """捕获网络请求和响应。"""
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
            logger.error(f"捕获网络请求失败: {e}")
            raise ValueError(f"捕获网络请求失败: {e}")
        finally:
            self.page.remove_all_listeners("request")
            self.page.remove_all_listeners("response")
    
    def get_value(self, locator:Locator):
        return locator.text_content()
