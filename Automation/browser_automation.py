import logging
from typing import Optional
from Utils.config_loader import Config
from Browser.browser_manager import BrowserManager
from Browser.context_manager import ContextManager
from Browser.page_manager import PageManager
from DomManage.dom_analyse import DOMElementAnalyzer
from Controller.action import Action


# 模块特定日志记录器
logger = logging.getLogger(__name__)

class BrowserAutomation:
    """负责浏览器资源管理和初始化"""

    def __init__(self):
        """初始化 BrowserAutomation 实例"""
        self.config = Config()
        self.system_name: str = self.config.get_system_name()
        self.action: Optional[Action] = None
        self.cleanup_func = None
        self.context :ContextManager = None

    def setup(self) -> 'BrowserAutomation':
        """登录测试系统"""
        url = self.config.get_url()
        account = self.config.get_account()
        password = self.config.get_password()

        if not all([url, account, password]):
            logger.error("配置文件中缺少 URL、账号或密码")
            raise ValueError("配置文件不完整，缺少 URL、账号或密码")

        browser: BrowserManager =  BrowserManager().launch()
        self.context =  browser.new_context()
        self.context.start_recording()
        page: PageManager =  self.context.new_page() 
        self.dom_analyzer = DOMElementAnalyzer(page)
        self.action = Action(page, self.dom_analyzer)

        try:
            logger.info(f'跳转到: {url}')
            page.open_url(url)
            self.dom_analyzer.extract_elements(page_name='登录界面')

            logger.info('正在登陆')
            self.action.perform_action("邮箱账号", value=account,  page_name="登录界面")
            self.action.perform_action("请输入密码", value=password, page_name="登录界面")
            self.action.perform_action("登录", page_name="权限管理系统")

            logger.info(f"登录系统: {self.system_name}")
            self.action.perform_action(self.system_name, page_name=self.system_name)

        except Exception as e:
            logger.error(f"登录过程失败: {e}")
            raise

        self.cleanup_func = lambda: (self.context.close(), browser.close())
        return self

    def cleanup(self) -> None:
        """关闭浏览器并清理资源"""
        if self.cleanup_func:
            try:
                self.cleanup_func()
                logger.info("浏览器已关闭")
            except Exception as e:
                logger.error(f"清理失败: {e}")
            finally:
                self.cleanup_func = None
                self.action = None