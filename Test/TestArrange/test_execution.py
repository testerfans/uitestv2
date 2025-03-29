import logging
import time, os
from typing import List, Dict
from Controller.action import Action
from Utils.other_tool import TransformUtils
from Browser.context_manager import ContextManager
from Test.TestArrange.excel_parser import ExcelTestCaseParser
from DomManage.dom_cleaner import DOMCleaner
from Utils.ai_assert import AIAssert
from Utils.config_loader import Config

logger = logging.getLogger(__name__)
class TestCaseExecutor:
    """负责执行测试用例的类"""

    def __init__(self, context: ContextManager, action: Action, excel_parser: ExcelTestCaseParser, test_cases: Dict[str, List[Dict]]):
        """
        初始化测试用例执行器

        参数:
            context: 上下文管理器
            action: 操作执行器
            excel_parser: Excel 文件解析器
            test_cases: 测试用例字典，格式为 {sheet_name: [test_case_dict]}
            system_name: 系统名称
            menu: 主菜单名称（默认 UnknownMenu）
            submenu: 子菜单名称（默认 UnknownSubmenu）
        """
        self.context = context
        self.action = action
        self.excel_parser = excel_parser
        self.test_cases = test_cases

        self.config = Config()  # 加载配置文件
        self.system_name = self.config.get_system_name() 
        self.retry_count = self.config.get_retry_count() or 2

        self.results: List[Dict] = []  # 存储每个测试用例的结果
        self.thread_start_time = 0.0   # 线程开始时间


    def execute(self) -> None:   
        """
        执行线程内测试用例，统计线程总时间和每个用例结果

        功能:
            1. 记录线程开始时间
            2. 执行测试用例并记录结果
            3. 生成 HTML 报告
        """
        if not self.test_cases:
            logger.warning("测试用例字典为空，无需执行")
            return
        
        self.thread_start_time = time.time()  # 记录线程开始时间
        max_attempts = self.retry_count  # 最大尝试次数
        total_cases = len(self.test_cases)

        for idx, (file_path, sheet_name, test_case) in enumerate(self.test_cases, start=1):
            
            case_name = test_case.get('用例名称', f"case-{idx}")
            case_description = test_case.get('检查点','')
            start_case_time = time.time()
            status = "Pass"
            error_msg = ""
            path = f"{os.path.basename(file_path)}_{sheet_name}_{case_name}"
            trace_file = f"Records/{self.system_name}/{path}.zip"
            screenshot_file = os.path.abspath(f"Screenshot/{self.system_name}/{path}.png")
            assertion_results = []  # 初始化为空列表

            attempt = 1
            while attempt <= max_attempts:
                try:
                    self.context.start_chunk_recording()
                    assertion_results = self._execute_single_case(file_path, sheet_name, test_case, idx)
                    # 确保 assertion_results 是列表
                    if not isinstance(assertion_results, (list, tuple)):
                        raise ValueError(f"Expected list or tuple, got {type(assertion_results)}: {assertion_results}")

                    # 定义失败状态（兼容字符串和布尔值）
                    failure_states = {"failure", "error", "False", False}

                    # 提取失败消息
                    failed_messages = []
                    for result in assertion_results:
                        if not isinstance(result, dict):
                            logger.warning(f"Invalid result format: {result}, skipping")
                            continue
                        # 获取 status 或 result，优先 status，默认 "success"
                        status = result.get("status")
                        result_value = result.get("result")
                        state = status if status is not None else (result_value if result_value is not None else "success")
                        
                        if state in failure_states:
                            message = result.get("message", "未知错误")
                            failed_messages.append(message)

                    if failed_messages:
                        status = "Fail"
                        error_msg = "; ".join(failed_messages)  # 用分号分隔多个错误信息
                        if attempt == max_attempts:
                            break  # 最后一次尝试仍失败，退出循环
                        else:
                            logger.warning(f"测试用例 {case_name} 第 {attempt} 次尝试失败: {error_msg}")
                            self.action.clean_up(self.system_name)  # 清理状态准备重试
                            attempt += 1
                            time.sleep(1)  # 等待1秒后重试
                            continue
                    else:
                        status = "Pass"
                        error_msg = ""
                        break  # 成功则退出重试循环
                except Exception as e:
                    if attempt == max_attempts:
                        status = "Fail"
                        error_msg = f"执行失败: {str(e)}"
                        logger.error(f"测试用例 {case_name} 最后一次尝试失败: {e}")
                        break
                    else:
                        logger.warning(f"测试用例 {case_name} 第 {attempt} 次尝试失败: {e}")
                        self.action.clean_up(self.system_name)  # 清理状态
                        attempt += 1
                        time.sleep(1)  # 等待1秒后重试
                finally:
                    try:
                        self.action.clean_up(self.system_name)
                        self.context.stop_chunk_recording(f'Records/{self.system_name}', f"{path}")
                    except Exception as cleanup_error:
                        logger.error(f"清理或记录过程中发生错误: {cleanup_error}")
                        error_msg += f"; 清理错误: {str(cleanup_error)}" if error_msg else f"清理错误: {str(cleanup_error)}"
            # 在所有尝试完成后记录最终结果
            duration = time.time() - start_case_time
            try:
                self.action.take_screenshot(self.system_name, file_path, sheet_name, test_case['用例名称'], full_page=True)
                screenshot_exists = os.path.exists(screenshot_file)
                screenshot_path = screenshot_file.replace("\\", "/") if screenshot_exists else None
            except Exception as screenshot_error:
                logger.error(f"截图过程中发生错误: {screenshot_error}")
                error_msg += f"; 截图错误: {str(screenshot_error)}" if error_msg else f"截图错误: {str(screenshot_error)}"

            self.results.append({
                "index": idx,
                "sheet": sheet_name,
                "name": case_name,
                "description": case_description,
                "status": status,
                "duration": f"{duration:.2f}s",
                "error": error_msg,
                "assertion": assertion_results,
                "trace": trace_file,
                "screenshot": screenshot_path
            })

        thread_duration = time.time() - self.thread_start_time
        logger.info(f"线程执行完成，共 {total_cases} 个测试用例，耗时: {thread_duration:.2f}s")


    def _execute_single_case(self,file_path, sheet_name, test_case: Dict, case_index: int) -> list:
        """
        执行单个测试用例
        """
        logger.info(f"开始执行测试用例 {case_index}: {test_case['用例名称']}")
        assertion_results = []
        
        try:
            
            pre_test_steps = test_case.get('前置条件', [])
            logger.debug(f"执行前置条件，共 {len(pre_test_steps)} 步")
            for step in pre_test_steps:
                step = TransformUtils.process_step_key_value(step)
                self.action.perform_action(
                    step.key, step.value,
                    page_name=self.system_name,
                    menu_levels={},
                    obscure_select=True
                )

            # 测试步骤
            test_steps = test_case.get('测试步骤', [])
            logger.debug(f"执行测试步骤，共 {len(test_steps)} 步")
            for step in test_steps:
                step = TransformUtils.process_step_key_value(step)
                self.action.perform_action(
                    step.key, step.value,
                    page_name=self.system_name,
                    menu_levels={},
                    obscure_select=True
                )

            assertion_steps = test_case['断言']  
            logger.debug(f"执行断言步骤，共 {len(assertion_steps)} 步")
            
            assertion_results = []  # 重置为新列表，清除之前的失败记录
            for step in assertion_steps:
                step = TransformUtils.process_step_key_value(step)
                if step.key == 'AI': 
                    sample_content = self.action.analyzer.page.get_content()
                    table_cleaner = DOMCleaner()
                    table_json =  table_cleaner.table_cleaner(sample_content) 
                    checker = AIAssert()
                    result = checker.ai_assert(step.value, table_json)
                    assertion_results.append(result)
                else: 
                    if step.value == '':
                        result = self.action.assert_text_exist(step.key, step.value, page_name=self.system_name, file_path=file_path, sheet_name=sheet_name, test_name=test_case['用例名称'],  obscure_select = True)
                        assertion_results.append(result)
                    else:
                        result = self.action.assert_have_value(step.key, step.value, page_name=self.system_name, file_path=file_path, sheet_name=sheet_name, test_name=test_case['用例名称'], obscure_select = True)
                        assertion_results.append(result)
                
            # 测试步骤
            post_actions = test_case.get('后置处理', [])
            logger.debug(f"执行测试步骤，共 {len(post_actions)} 步")
            for step in post_actions:
                step = TransformUtils.process_step_key_value(step)
                self.action.perform_action(
                    step.key, step.value,
                    page_name=self.system_name,
                    menu_levels={},
                    obscure_select=True
                )

        except Exception as e:
                logger.error(f"执行测试用例{case_index}: {test_case['用例名称']}失败: {e}")
                assertion_results.append({
                "status": "error",
                "message": f"执行失败: {str(e)}"
                })
        return assertion_results  # 确保始终返回结果


    def get_thread_duration(self) -> float:
        """返回线程总执行时间（秒）"""
        return time.time() - self.thread_start_time if self.thread_start_time else 0.0

    def get_results(self) -> List[Dict]:
        """返回测试用例执行结果"""
        return self.results