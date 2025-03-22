import logging
import concurrent.futures
import threading
from Utils.logging_utils import LoggingUtils
from Utils.other_tool import TransformUtils
from Controller.action import Action
from Automation.browser_automation import BrowserAutomation
from Browser.context_manager import ContextManager
from Test.TestArrange.excel_parser import ExcelTestCaseParser
from Test.TestArrange.test_execution import TestCaseExecutor


logger = logging.getLogger(__name__)

class TestAutomation:
    """负责自动化测试逻辑"""

    def __init__(self, browser_automation: BrowserAutomation):
        
        self.config = browser_automation.config
        self.system_name = browser_automation.system_name
        self.action = browser_automation.action
        self.dom_analyzer = browser_automation.dom_analyzer
        self.context :ContextManager = browser_automation.context
        

    def run_automation(self) -> None:
        """运行自动化测试，支持并行菜单执行"""
        if not self.action or not self.config:
            logger.error("Action 或 Config 未初始化，请先调用 setup")
            raise ValueError("Action 或 Config 未初始化")

        menu_config = self.config.get_menu_list()
        max_concurrent = self.config.get_concurrency()
        menu_tasks = TransformUtils.dict_to_pairs(menu_config)

        if not menu_tasks:
            logger.warning("menu_tasks 为空，无测试任务执行")
            return
        
        max_workers = min(max_concurrent, len(menu_tasks))
        if max_workers == 1:
            # max_workers = 1，直接在主线程使用 self.action
            # thread_logger = LoggingUtils.setup_thread_logging(threading.current_thread().ident, self.system_name)
            for menu, submenu in menu_tasks:
                logger.debug(f"主线程执行: {menu} -> {submenu}")
                self.run_menu_tests(self.action, menu, submenu, logger)

        else:
            # max_workers > 1，第一个任务用主线程 self.action，其余用新线程
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = []
                thread_logger = LoggingUtils.setup_thread_logging(threading.current_thread().ident, self.system_name)

                # 第一个任务在主线程执行
                menu, submenu = menu_tasks[0]
                logger.debug(f"主线程执行第一个任务: {menu} -> {submenu}")
                self.run_menu_tests(self.action, menu, submenu, thread_logger)

                # 后续任务提交到线程池
                for menu, submenu in menu_tasks[1:]:
                    new_browser_automation = BrowserAutomation().setup()
                    futures.append(
                        executor.submit(self.run_menu_tests, new_browser_automation.action, menu, submenu, thread_logger)
                    )
                    logger.debug(f"提交任务到新线程: {menu} -> {submenu}")

                if futures:
                    logger.debug(f"等待 {len(futures)} 个线程任务完成")
                    done, not_done = concurrent.futures.wait(futures, timeout=60)
                    for future in done:
                        try:
                            future.result()
                        except Exception as e:
                            logger.error(f"线程任务执行失败: {e}")
                    if not_done:
                        logger.warning(f"{len(not_done)} 个任务未完成")

        logger.info("自动化测试运行完成")
    
    def run_menu_tests(self, action: Action, menu: str, submenu: str, logger: logging.Logger) -> None:
        """为单个菜单顺序运行测试用例"""
        try:
           
            logger.info(f"开始处理菜单 {menu} -> {submenu}")
            menu_info = {menu: submenu}
            self.dom_analyzer.validate_menu_relationship(menu_info)
            action.perform_action(menu, submenu, page_name=self.system_name,menu_levels= menu_info)
            logger.info(f"开始执行测试用例 for {menu} -> {submenu}")
            excel_paser = ExcelTestCaseParser(self.system_name)
            test_cases = excel_paser.load_test_cases(menu, submenu)
            executor = TestCaseExecutor(self.context,excel_paser, action, test_cases, self.system_name, menu, submenu)  # 创建 TestCaseExecutor 实例
            executor.execute()  # 执行测试用例
        except Exception as e:
            logger.error(f"{e}")  
            raise  