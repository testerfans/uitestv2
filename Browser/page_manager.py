import logging, os
from playwright.sync_api import BrowserContext as PlaywrightBrowserContext, Page, Locator
from typing import Optional, Dict, List, Any, Literal
from datetime import datetime

# 设置日志记录器，用于记录代码运行时的信息、警告和错误
logger = logging.getLogger(__name__)

class PageManager:
    """页面管理类，用于封装 Playwright 的页面操作，提供便捷的浏览器交互方法。"""

    def __init__(self, playwright_context: PlaywrightBrowserContext):
        """初始化 PageManager，创建新的页面并记录初始 URL。

        Args:
            playwright_context (PlaywrightBrowserContext): Playwright 的浏览器上下文对象，用于创建新页面。

        Raises:
            Exception: 如果页面创建失败，抛出异常并记录错误日志。
        """
        try:
            self.page: Page = playwright_context.new_page()  # 创建新页面
            self.url = self.page.url  # 记录当前页面的 URL
        except Exception as e:
            logger.error(f"初始化页面失败: {e}")
            raise

    def wait_for_timeout(self, timeout: int) -> None:
        """等待指定的毫秒数，通常用于页面操作后的短暂暂停。

        Args:
            timeout (int): 等待时间（毫秒）。

        Raises:
            Exception: 如果等待过程中出错，记录错误日志。
        """
        try:
            self.page.wait_for_timeout(timeout)  # 暂停执行指定时间
        except Exception as e:
            logger.error(f"等待 {timeout}ms 失败: {e}")

    def wait_for_load(self, state: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle") -> None:
        """等待页面加载到指定状态，并确保页面主体可见。

        Args:
            state (Literal['domcontentloaded', 'load', 'networkidle']): 页面加载状态，可选值：
                - 'domcontentloaded': DOM 加载完成。
                - 'load': 页面完全加载（包括资源）。
                - 'networkidle': 网络空闲（无活动连接）。
                默认值为 'networkidle'。

        Raises:
            Exception: 如果等待超时或加载失败，抛出异常并记录错误日志。
        """
        try:
            self.page.wait_for_load_state(state, timeout=10000)  # 等待页面加载状态，超时 10 秒
            self.page.wait_for_selector("body", state="visible", timeout=10000)  # 确保页面主体可见
            self.wait_for_timeout(1000)  # 额外等待 1 秒，确保稳定性
            logger.debug(f"页面加载状态 '{state}' 已完成")
        except Exception as e:
            logger.error(f"等待页面加载状态 '{state}' 失败: {e}")
            raise

    def wait_for_element(self, locator: Locator, state: Literal['attached', 'detached', 'visible', 'hidden'] = "visible", timeout: int = 10000) -> None:
        """等待页面上的某个元素达到指定状态。

        Args:
            locator (Locator): Playwright 的元素定位器。
            state (Literal['attached', 'detached', 'visible', 'hidden']): 目标状态：
                - 'attached': 元素附加到 DOM。
                - 'detached': 元素从 DOM 移除。
                - 'visible': 元素可见。
                - 'hidden': 元素隐藏。
                默认值为 'visible'。
            timeout (int): 等待超时时间（毫秒），默认 10 秒。

        Raises:
            Exception: 如果等待失败，记录错误日志。
        """
        try:
            if locator:
                locator.wait_for(state=state, timeout=timeout)  # 等待元素达到指定状态
                logger.debug(f"元素 '{locator}' 已达到状态 '{state}'")
            else:
                logger.warning(f"无法生成定位器，跳过等待")
        except Exception as e:
            logger.error(f"等待元素失败: {e}")

    def take_screenshot(self, prefix: str = "screenshot") -> Optional[str]:
        """为当前页面生成截图并保存，返回文件路径。

        Args:
            prefix (str): 截图文件名前缀，默认值为 "screenshot"。

        Returns:
            Optional[str]: 截图保存的完整路径，如果失败则返回 None。

        Raises:
            OSError: 如果无法生成文件路径，抛出异常。
            Exception: 如果截图失败，记录错误日志。
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  # 生成时间戳
            filename = f"{prefix}_{timestamp}.png"  # 拼接文件名
            directory = "screenshots"  # 截图保存目录
            full_path = self._generate_unique_filepath(directory, filename)  # 生成唯一文件路径
            if not full_path:
                raise OSError("无法生成截图文件路径")
            self.page.screenshot(path=full_path, full_page=True)  # 截取整个页面
            logger.info(f"截图保存至: {full_path}")
            return full_path
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return None

    def scroll_into_view_if_needed(self, locator: Locator, timeout: int = 3000) -> None:
        """如果元素不在视口中，将其滚动到可见区域。

        Args:
            locator (Locator): Playwright 的元素定位器。
            timeout (int): 操作超时时间（毫秒），默认 3 秒。

        Raises:
            Exception: 如果滚动失败，记录错误日志。
        """
        try:
            locator.scroll_into_view_if_needed(timeout=timeout)  # 滚动到元素
        except Exception as e:
            logger.error(f"滚动到元素失败: {e}")

    def open_url(self, url: str) -> None:
        """访问指定的 URL 并等待页面加载完成。

        Args:
            url (str): 要访问的 URL 地址。

        Raises:
            Exception: 如果打开 URL 失败，记录错误日志。
        """
        try:
            self.page.goto(url)  # 跳转到指定 URL
            logger.info(f"成功打开 URL: {url}")
        except Exception as e:
            logger.error(f"打开 URL '{url}' 失败: {e}")

    def execute_js(self, script: str, args: Optional[Any] = None) -> Any:
        """在页面上执行 JavaScript 脚本并返回结果。

        Args:
            script (str): 要执行的 JavaScript 代码。
            args (Optional[Any]): 传递给脚本的参数，可选。

        Returns:
            Any: 脚本执行的结果，如果失败则返回 None。

        Raises:
            Exception: 如果脚本执行失败，记录错误日志。
        """
        try:
            result = self.page.evaluate(script, args) if args is not None else self.page.evaluate(script)  # 执行 JS
            return result
        except Exception as e:
            logger.error(f"执行 JavaScript 失败: {e}")
            return None

    def save_download(self, download_dir: str, download) -> Optional[str]:
        """保存下载的文件并返回文件路径。

        Args:
            download_dir (str): 下载文件保存的目录。
            download: Playwright 的下载对象。

        Returns:
            Optional[str]: 文件保存路径，如果失败则返回 None。

        Raises:
            OSError: 如果无法生成文件路径，抛出异常。
            Exception: 如果保存失败，记录错误日志。
        """
        try:
            suggested_filename = download.suggested_filename  # 获取建议文件名
            save_path = self._generate_unique_filepath(download_dir, suggested_filename)  # 生成唯一路径
            if not save_path:
                raise OSError("无法生成下载文件路径")
            download.save_as(save_path)  # 保存文件
            logger.info(f"文件保存成功: {save_path}")
            return save_path
        except Exception as e:
            logger.error(f"保存下载文件失败: {e}")
            return None

    def get_element_locator(self, selector: str, iframe_selector: str = None) -> Optional[Locator]:
        """根据选择器生成元素的定位器，支持 iframe。

        Args:
            selector (str): CSS 或 XPath 选择器。
            iframe_selector (str, optional): iframe 的选择器，如果元素在 iframe 内。

        Returns:
            Optional[Locator]: Playwright 的定位器对象，如果失败则返回 None。

        Raises:
            Exception: 如果生成定位器失败，记录错误日志。
        """
        try:
            if iframe_selector:
                return self.page.frame_locator(iframe_selector).locator(selector)  # iframe 内定位
            return self.page.locator(selector)  # 普通定位
        except Exception as e:
            logger.error(f"生成定位器失败 (selector: {selector}, iframe: {iframe_selector}): {e}")
            return None

    def press_key(self, locator: Locator, key: str) -> None:
        """在指定元素上按下某个按键。

        Args:
            locator (Locator): Playwright 的元素定位器。
            key (str): 要按下的按键（例如 'Enter', 'Tab'）。

        Raises:
            Exception: 如果按键操作失败，记录错误日志。
        """
        try:
            locator.press(key)  # 按下指定按键
        except Exception as e:
            logger.error(f"按下按键 '{key}' 失败: {e}")

    def click_element(self, locator: Locator) -> None:
        """点击指定的元素。

        Args:
            locator (Locator): Playwright 的元素定位器。

        Raises:
            Exception: 如果点击失败，记录错误日志。
        """
        try:
            locator.click()  # 点击元素
        except Exception as e:
            logger.error(f"点击元素失败: {e}")

    def clear_text(self, locator: Locator) -> None:
        """清除指定元素的文本内容。

        Args:
            locator (Locator): Playwright 的元素定位器。

        Raises:
            Exception: 如果清除失败，记录错误日志。
        """
        try:
            locator.clear()  # 清除文本
        except Exception as e:
            logger.error(f"清除元素文本失败: {e}")

    def type_text(self, locator: Locator, text: str, delay: int = 100, timeout: int = 10000) -> None:
        """在指定元素中输入文本并按 Enter 键。

        Args:
            locator (Locator): Playwright 的元素定位器。
            text (str): 要输入的文本。
            delay (int): 每个字符输入的延迟（毫秒），默认 100ms。
            timeout (int): 操作超时时间（毫秒），默认 10 秒。

        Raises:
            Exception: 如果输入失败，记录错误日志。
        """
        try:
            if locator:
                locator.fill(text)  # 输入文本
                locator.press('Enter')  # 按 Enter 键
                # logger.debug(f"成功在元素 '{locator}' 中输入文本: {text}")
            else:
                logger.warning(f"无法生成定位器，跳过输入")
        except Exception as e:
            logger.error(f"在元素中输入文本失败: {e}")

    def get_network_requests(self, capture_duration: int = 5000) -> List[Dict[str, Any]]:
        """捕获页面上的网络请求和响应。

        Args:
            capture_duration (int): 捕获持续时间（毫秒），默认 5 秒。

        Returns:
            List[Dict[str, Any]]: 捕获的请求列表，每个请求包含 URL、方法、状态等信息。

        Raises:
            Exception: 如果捕获失败，记录错误日志。
        """
        requests = []
        self.page.remove_all_listeners("request")  # 移除现有请求监听器
        self.page.remove_all_listeners("response")  # 移除现有响应监听器

        def handle_request(request):
            request_data = {
                "url": request.url,  # 请求 URL
                "method": request.method,  # 请求方法
                "resource_type": request.resource_type,  # 资源类型
                "status": None,  # 响应状态，初始为空
                "response_body": None,  # 响应内容，初始为空
                "timestamp": datetime.now().isoformat()  # 请求时间
            }
            requests.append(request_data)

        def handle_response(response):
            for req in requests:
                if req["url"] == response.url and req["status"] is None:
                    req["status"] = response.status  # 更新状态
                    try:
                        req["response_body"] = response.text()  # 获取响应内容
                    except Exception:
                        req["response_body"] = None
                    break

        try:
            self.page.on("request", handle_request)  # 添加请求监听器
            self.page.on("response", handle_response)  # 添加响应监听器
            logger.debug(f"开始捕获网络请求，持续时间: {capture_duration}ms")
            self.page.wait_for_timeout(capture_duration)  # 等待指定时间
            logger.debug(f"捕获到 {len(requests)} 个网络请求")
            return requests
        except Exception as e:
            logger.error(f"捕获网络请求失败: {e}")
            return []
        finally:
            self.page.remove_all_listeners("request")  # 清理请求监听器
            self.page.remove_all_listeners("response")  # 清理响应监听器

    def _generate_unique_filepath(self, directory: str, filename: str) -> Optional[str]:
        """生成唯一的文件路径，避免覆盖现有文件。

        Args:
            directory (str): 文件保存目录。
            filename (str): 原始文件名。

        Returns:
            Optional[str]: 唯一的文件路径，如果失败则返回 None。

        Raises:
            Exception: 如果生成路径失败，记录错误日志。
        """
        try:
            os.makedirs(directory, exist_ok=True)  # 创建目录（如果不存在）
            base, ext = os.path.splitext(filename)  # 分离文件名和扩展名
            counter = 1
            unique_path = os.path.join(directory, filename)  # 初始路径
            while os.path.exists(unique_path):  # 如果路径已存在，添加计数器
                unique_path = os.path.join(directory, f"{base}_{counter}{ext}")
                counter += 1
            return unique_path
        except Exception as e:
            logger.error(f"生成唯一文件路径失败: {e}")
            return None