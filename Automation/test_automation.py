import logging
import concurrent.futures
import threading
import time
import os
from datetime import datetime
from typing import List, Tuple, Dict
from Utils.logging_utils import LoggingUtils
from Controller.action import Action
from Automation.browser_automation import BrowserAutomation
from Browser.context_manager import ContextManager
from Test.TestArrange.excel_parser import ExcelTestCaseParser
from Test.TestArrange.test_execution import TestCaseExecutor
from Test.TestArrange.generate_html_report import GenerateReport

# 初始化日志记录器
logger = logging.getLogger(__name__)

class TestAutomation:
    """自动化测试的核心类，负责并行执行测试用例"""

    def __init__(self):
        """初始化测试自动化实例"""
        # 实例化 Excel 测试用例解析器
        self.excel_parser: ExcelTestCaseParser = ExcelTestCaseParser()
        self.total_start_time = time.time()  # 总执行开始时间
        self.total_results: List[Dict] = []  # 所有测试用例结果

    def run_automation(self) -> None:
        """
        运行自动化测试，支持并行执行所有测试用例

        流程:
            1. 加载所有测试用例
            2. 根据并发数和测试用例总数分配线程
            3. 为每个线程创建 BrowserAutomation 实例并执行测试
            4. 等待所有任务完成并清理资源
        """
        try:
            logger.info("程序启动，开始加载测试用例")
            # 从 Excel 文件加载所有测试用例
            test_cases_dict = self.excel_parser.load_all_test_cases()
            if not test_cases_dict:
                logger.info("未加载到任何测试用例，程序退出")
                return

            if self.excel_parser.total_test_cases == 0:
                logger.warning("测试用例总数为 0，程序退出")
                return

            # 确定线程池的最大工作线程数
            max_workers = min(self.excel_parser.max_concurrent, self.excel_parser.total_test_cases)
            logger.debug(f"设置最大工作线程数: {max_workers}")

            # 将测试用例展平为列表，便于分配
            test_cases_flat: List[Tuple[str, str, Dict]] = [
                (file_path, sheet_name, test_case)
                for file_path, sheets in test_cases_dict.items()
                for sheet_name, test_cases in sheets.items()
                for test_case in test_cases
            ]

            # 计算每个线程处理的测试用例数并分配任务
            cases_per_worker = max(1, len(test_cases_flat) // max_workers)
            worker_tasks = [
                test_cases_flat[i:i + cases_per_worker]
                for i in range(0, len(test_cases_flat), cases_per_worker)
            ]

            # 使用线程池并行执行测试
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = []
                # 设置线程日志
                thread_logger = LoggingUtils.setup_thread_logging(
                    threading.current_thread().ident, self.excel_parser.system_name
                )

                # 为每个线程分配任务
                for worker_task in worker_tasks:
                    
                    futures.append(
                        executor.submit(
                            self.run_tests,
                            worker_task,             # 该线程的测试用例列表
                            thread_logger            # 日志记录器
                        )
                    )
                    logger.debug(f"提交线程任务，分配 {len(worker_task)} 个测试用例")

                # 等待所有线程任务完成
                if futures:
                    logger.debug(f"等待 {len(futures)} 个线程任务完成")
                    for future in concurrent.futures.as_completed(futures):
                        try:
                            thread_executor : TestCaseExecutor = future.result()  # 获取结果并检查异常
                            self.total_results.extend(thread_executor.get_results())
                        except Exception as e:
                            logger.error(f"线程任务执行失败: {e}")
                
            total_duration = time.time() - self.total_start_time
            logger.info(f"所有测试用例执行完成，总计 {len(self.total_results)} 个用例，总耗时: {total_duration:.2f}s")
            
            self.excel_parser.beautify_multiple_excel_files(output_directory=os.path.join("Test", "TestData", self.excel_parser.system_name))
            # 生成总报告
            GenerateReport(self.excel_parser.system_name, self.total_results).generate_html_report(
                datetime.fromtimestamp(self.total_start_time),
                datetime.fromtimestamp(self.total_start_time + total_duration)
            )

        except Exception as e:
            logger.error(f"自动化测试运行失败: {e}")
            raise

    def run_tests(self, test_cases: List[Tuple[str, str, Dict]], logger: logging.Logger) -> TestCaseExecutor:
        """
        在单个线程中执行分配的测试用例，返回执行器实例

        参数:
            browser_automation: 浏览器自动化实例
            test_cases: 该线程的测试用例列表
            logger: 日志记录器

        返回:
            TestCaseExecutor: 执行器实例，包含结果和时间信息
        """
        try:
            # 从 BrowserAutomation 实例中获取所需组件
            # 为该线程创建独立的 BrowserAutomation 实例
            browser_automation = BrowserAutomation().setup()
            action: Action = browser_automation.action
            context: ContextManager = browser_automation.context

            # 创建测试用例执行器并运行
            executor = TestCaseExecutor(
                context=context,
                excel_parser=self.excel_parser,
                action=action,
                test_cases=test_cases
            )
            executor.execute()
            return executor
                
        except Exception as e:
            logger.error(f"线程内测试用例执行失败: {e}")
            raise
        finally:
            # 确保线程结束后清理浏览器实例
            try:
                browser_automation.cleanup()
                logger.debug("关闭线程的浏览器实例")
            except Exception as e:
                logger.error(f"关闭浏览器实例失败: {e}")
