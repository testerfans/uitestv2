import logging
import time
from datetime import datetime
from typing import List, Dict
from Controller.action import Action
from Utils.other_tool import TransformUtils
from Browser.context_manager import ContextManager
from Test.TestArrange.excel_parser import ExcelTestCaseParser
from Test.TestArrange.generate_html_report import GenerateReport
from DomManage.dom_cleaner import DOMCleaner
from Utils.ai_assert import AIAssert


logger = logging.getLogger(__name__)

class TestCaseExecutor:
    """负责执行测试用例的类"""

    def __init__(self, context:ContextManager,  excel_paser:ExcelTestCaseParser , action:Action, test_cases: List[Dict,], system_name: str, menu:str, submenu:str):
        """初始化测试用例执行器"""
        self.action = action
        self.test_cases = test_cases
        self.system_name = system_name
        self.menu = menu
        self.submenu = submenu
        self.excel_paser = excel_paser
        self.context = context
        self.results = []
        logger.debug(f"初始化 TestCaseExecutor，测试用例数量: {len(test_cases)}")

    # 这个有序能变成 pytest 参数化的形式吗，或者用pytest去收集测试用例
    def execute(self) -> None:
        """执行所有测试用例"""
        if not self.test_cases:
            logger.warning("测试用例列表为空，无需执行")
            return
        
        start_time = datetime.now()
        for idx, test_case in enumerate(self.test_cases, 1):
            case_name = test_case.get('用例名称', f"case-{idx}")
            start_case_time = time.time()
            status = "Pass"
            error_msg = ""
            trace_file = f"Records/{self.system_name}/{case_name}.zip"
            try:
                self.context.start_chunk_recording()
                self._execute_single_case(test_case, idx)
            except Exception as e:
                logger.error(f"测试用例 {idx}: {test_case['用例名称']} 执行失败: {e}")
                status = "Fail"
                error_msg = str(e)
            finally:
                self.context.stop_chunk_recording(f'Records/{self.system_name}', f'{case_name}')
                duration = time.time() - start_case_time
                self.results.append({
                    "index": idx,
                    "name": case_name,
                    "status": status,
                    "duration": f"{duration:.2f}",
                    "error": error_msg,
                    "trace": trace_file
                })

        end_time = datetime.now()
        logger.info(f"所有 {len(self.test_cases)} 个测试用例执行完成")
        GenerateReport(self.system_name, self.results).generate_html_report(start_time, end_time)


    def _execute_single_case(self, test_case: Dict, case_index: int) -> None:
        """
        执行单个测试用例
        新增：引入 AI 断言, 异步执行，以避免其耗时操作阻塞其他断言步骤，同时确保所有断言结果（包括普通断言和 AI 断言）收集完成后统一调用
        
        """
        logger.info(f"开始执行测试用例 {case_index}: {test_case['用例名称']}")
        
        try:
            
            pre_test_steps = test_case['前置条件']   
            logger.debug(f"执行前置条件，共 {len(pre_test_steps)} 步")
            for step in pre_test_steps:
                step = TransformUtils.process_step_key_value(step)
                self.action.perform_action(step.key, step.value, page_name=self.system_name, menu_levels = {self.menu: self.submenu}, obscure_select = True)
                
            test_steps = test_case['测试步骤'] # test_steps 为空，不执行
            logger.debug(f"执行测试步骤，共 {len(test_steps)} 步")
            for step in test_steps:
                step = TransformUtils.process_step_key_value(step)
                self.action.perform_action(step.key, step.value, page_name=self.system_name, menu_levels = {self.menu: self.submenu}, obscure_select = True)
            
            assertion_steps = test_case['断言']  # assertion_steps 为空，不执行 
            logger.debug(f"执行断言步骤，共 {len(assertion_steps)} 步")
            assertion_results = []
            # ai_tasks = []

            for step in assertion_steps:
                step = TransformUtils.process_step_key_value(step)
                if step.key == 'AI': 
                    sample_content = self.action.analyzer.page.get_content()
                    table_cleaner = DOMCleaner()
                    table_json =  table_cleaner.table_cleaner(sample_content) 
                    checker = AIAssert()
                    result = checker.ai_assert(step.value, table_json)
                    assertion_results.append(result)
                else: # step.value 是预期值
                    result = self.action.assert_have_value(step.key, step.value, page_name=self.system_name, menu_levels = {self.menu: self.submenu}, obscure_select = True)
                    assertion_results.append(result)
                        
            self.excel_paser.update_excel_result(test_case['用例名称'], assertion_results)

        except Exception as e:
            logger.error(f"执行测试用例{case_index}: {test_case['用例名称']}失败: {e}")
            self.excel_paser.update_excel_result(test_case['用例名称'], [f"执行测试用例{case_index}: {test_case['用例名称']}失败: {e}"])
            return False

        finally:
            self.excel_paser.beautify_excel_file()
            # pass