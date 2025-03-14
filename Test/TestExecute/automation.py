import logging
import concurrent.futures
from typing import Dict, List, Tuple
import pytest
from threading import local
from Utils.config_loader import ConfigLoader
from Browser.browser_manager import BrowserManager
from Controller.action import Action

logger = logging.getLogger(__name__)
THREAD_LOCAL = local()

class Automation:
    def __init__(self):
        self.current_menu_info = {}  # 仅用于初始化，后续不依赖此共享变量
        self.action = None
        self.config = ConfigLoader.load_config()
        self.cleanup_func = None  # Store the cleanup function returned by setup

    def setup(self):
        """手动初始化浏览器并登录，返回 Action 对象、配置和清理函数"""

        url = self.config.get("URL", "")
        account = self.config.get("账号", "")
        password = self.config.get("密码", "")
        self.system_name = self.config.get("测试系统", {}).get("系统名称", "")

        if not url or not account or not password:
            logger.error("配置文件中缺少 URL、账号或密码")
            raise ValueError("配置文件不完整，缺少 URL、账号或密码")

        browser = BrowserManager().launch()
        context = browser.new_context()
        page = context.new_page()  # 这个不要改
        action = Action(page)  # 这个不要改

        try:
            action.open_url(url, page_name="易点云权限管理系统")
            action.input_text("邮箱账号", account)  # 这个需要加个参数吗， 储存页面元素
            action.input_text("请输入密码", password)
            action.click("登录")  # 这个需要加个参数吗， 储存页面元素
            logger.info(f"登录系统: {self.system_name}")
            action.handle_popup(self.system_name)
            self.action = action  # Store the action for later use
        except Exception as e:
            logger.error(f"登录过程失败: {e}")
            raise

        # Store the cleanup function
        self.cleanup_func = lambda: (context.close(), browser.close())
        return self

    def cleanup(self) -> None:
        """关闭浏览器并清理资源"""
        if self.cleanup_func:
            try:
                self.cleanup_func()  # Call the stored cleanup function
                logger.info("浏览器已关闭")
            except Exception as e:
                logger.error(f"清理失败: {e}")
            finally:
                self.cleanup_func = None
                self.action = None

    def get_menu_info(self, menu_config: Dict[str, List[str]]) -> List[Tuple[str, str]]:
        logger.info(f"处理菜单配置: {menu_config}")
        menu_tasks: List[Tuple[str, str]] = []
        
        if not menu_config:
            logger.warning("menu_config 为空，返回空任务列表")
            return menu_tasks
        
        for menu, submenus in menu_config.items():
            if not menu:
                logger.error("menu 为空，跳过此项")
                continue
            submenus = submenus or []
            for submenu in submenus:
                menu_tasks.append((menu, submenu))
        return menu_tasks

    def run_automation(self) -> None:
        """运行自动化测试，每个菜单并行执行测试用例"""
        if not self.action or not self.config:
            logger.error("Action 或 Config 未初始化，请先调用 setup")
            raise ValueError("Action 或 Config 未初始化")

        menu_config = self.config.get("测试系统", {}).get("菜单", {})
        max_concurrent = self.config.get("并发数", 1)
        menu_tasks = self.get_menu_info(menu_config)

        if not menu_tasks:
            logger.warning("menu_tasks 为空，无测试任务执行")
            return

        with concurrent.futures.ThreadPoolExecutor(max_workers=min(max_concurrent, len(menu_tasks))) as executor:
            futures = []
            used_self_action = False
            
            for menu, submenu in menu_tasks:
                if max_concurrent > 1 and not used_self_action:
                    futures.append(
                        executor.submit(
                            self.run_menu_tests,
                            self.action,
                            menu,
                            submenu
                        )
                    )
                    used_self_action = True
                elif max_concurrent > 1:
                    new_automation = Automation().setup()
                    action = new_automation.action
                    futures.append(
                        executor.submit(
                            self.run_menu_tests,
                            action,
                            menu,
                            submenu
                        )
                    )
                else:
                    futures.append(
                        executor.submit(
                            self.run_menu_tests,
                            self.action,
                            menu,
                            submenu
                        )
                    )
            concurrent.futures.wait(futures)

        logger.info("自动化测试运行完成")

    def run_menu_tests(self, action: Action, menu: str, submenu: str):
        """为单个菜单运行测试用例，顺序执行"""
        menu_info = {menu: submenu}
        self.handle_single_menu_system(action, menu_info)
        logger.info(f"开始执行测试用例 for {menu} -> {submenu}")
        THREAD_LOCAL.current_menu = {"menu": menu, "submenu": submenu, "action": action}
        pytest.main(["test_menu_operations.py", "-v"])
        del THREAD_LOCAL.current_menu


    def handle_single_menu_system(self, action: Action, menu_info: dict) -> None:
        """处理单菜单系统，包含弹窗处理和菜单导航"""
        assert action.validate_menu_relationship(menu_info), "菜单关系验证失败"
        action.click_menu(menu_info)
        menu, submenu = list(menu_info.items())[0]
        action.extract_elements(self.system_name, [menu, submenu])



