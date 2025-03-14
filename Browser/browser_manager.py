import logging
from dataclasses import dataclass, field
from playwright.sync_api import sync_playwright, Browser as PlaywrightBrowser
from Browser.context_manager import ContextManager, BrowserContextConfig  # 导入 ContextManager，用于管理页面上下文

# 配置日志记录器   默认情况下，日志会输出到控制台（标准输出）
logger = logging.getLogger(__name__) 

@dataclass
class BrowserConfig:
    """
    浏览器配置类，用于定义浏览器启动时的配置选项。
    """
    browser_type: str = "chromium"  # 支持的浏览器类型："chromium", "firefox", "webkit"
    headless: bool = False  # 是否启用无头模式（无UI界面）
    extra_args: list[str] = field(default_factory=lambda: ['--start-maximized'])  # 启动浏览器时的额外参数，默认最大化窗口


class BrowserManager:
    """
    浏览器管理器类，负责启动、管理、关闭浏览器和浏览器上下文。
    该类提供了浏览器启动、上下文创建以及浏览器关闭的功能。
    """
    def __init__(self, config: BrowserConfig = BrowserConfig()):
        """
        初始化浏览器管理器，并配置浏览器相关设置。
        
        Args:
            config (BrowserConfig): 浏览器配置，默认为默认配置。
        """
        logger.debug('Initializing new browser')  # 调试信息：初始化浏览器
        self.config = config  # 保存配置
        self.playwright = sync_playwright().start()  # 启动 Playwright
        self.playwright_browser: PlaywrightBrowser | None = None  # 浏览器实例，初始化为 None

    def launch(self):
        """
        启动浏览器并返回浏览器管理器自身，以便链式调用。

        Returns:
            BrowserManager: 返回自身，支持链式调用
        """
        try:
            logger.info(f"启动 {self.config.browser_type} 浏览器")  # 信息日志：启动浏览器
            # 获取浏览器引擎（根据配置的浏览器类型）
            browser_engine = getattr(self.playwright, self.config.browser_type, None)
            if not browser_engine:
                # 如果浏览器类型无效，则停止 Playwright 并抛出异常
                self.playwright.stop()
                raise ValueError(f"Unsupported browser type: {self.config.browser_type}")
            # 启动浏览器
            self.playwright_browser = browser_engine.launch(headless=self.config.headless, args=self.config.extra_args)
            return self  # 返回自身，支持链式调用
        except Exception as e:
            logger.error(f"Error launching browser: {e}")  # 错误日志：启动浏览器时发生错误
            raise

    def new_context(self, config: BrowserContextConfig = BrowserContextConfig()):
        """
        创建并返回一个新的浏览器上下文管理器实例。

        Args:
            config (BrowserContextConfig): 浏览器上下文配置，默认为默认配置。
        
        Returns:
            ContextManager: 浏览器上下文管理器实例
        """
        if not self.playwright_browser:
            # 如果浏览器尚未启动，则抛出异常
            raise RuntimeError("Browser not launched. Please launch the browser first.")
        
        try:
            return ContextManager(self.playwright_browser, config)  # 返回新的上下文管理器实例
        except Exception as e:
            logger.error(f"Error creating new context: {e}")  # 错误日志：创建上下文时发生错误
            raise

    def close(self):
        """
        关闭浏览器并停止 Playwright。
        """
        try:
            if self.playwright_browser:
                self.playwright_browser.close()  # 关闭浏览器
                logger.info("Browser closed successfully")  # 信息日志：浏览器关闭成功
            if self.playwright:
                self.playwright.stop()  # 停止 Playwright
                logger.info("Playwright stopped successfully")  # 信息日志：Playwright 停止成功
        except Exception as e:
            logger.error(f"Error closing the browser: {e}")  # 错误日志：关闭浏览器时发生错误
            raise
