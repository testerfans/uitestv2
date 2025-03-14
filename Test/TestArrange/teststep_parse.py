import logging
import re, os
from typing import Dict, List
from dataclasses import dataclass
import pandas as pd

logger = logging.getLogger(__name__)

@dataclass
class TestStep:
    key: str
    value: any = ""  # Default value added

class TestStepParse:

    @staticmethod
    def parse_test_steps(step_type: str, test_steps: str) -> list[TestStep]:
        """
        Parse test steps from an Excel cell content.
        
        Args:
            step_type (str): Type of the test step
            test_steps (str): Raw string content from Excel cell
            
        Returns:
            list[TestStep]: List of parsed test steps
        """
        logger.info(f"开始解析 {step_type}")
        parsed_data = []
        
        # Handle empty or null input
        if not test_steps or pd.isna(test_steps):
            logger.debug("Test steps are empty or NaN")
            return parsed_data
            
        # Split into lines and clean up
        lines = [line.strip() for line in str(test_steps).split("\n") if line.strip()]
        
        for line in lines:
            try:
                # Split on first colon (Chinese or English)
                parts = re.split(r"[：:]", line, maxsplit=1)
                key = parts[0].strip() if parts else line.strip()
                value = parts[1].strip() if len(parts) > 1 else ""
                
                if key == "列表" and value.startswith("{") and value.endswith("}"):
                    # Handle list parsing
                    try:
                        list_content = value[1:-1].strip()  # Remove curly braces
                        item_pattern = r"(\[\s*[^,]+\s*,\s*\d+\s*\])\s*[：:]\s*\[(.*?)\]"
                        matches = re.findall(item_pattern, list_content, re.DOTALL)
                        
                        for sub_key, sub_value in matches:
                            parsed_data.append(
                                TestStep(sub_key.strip(), 
                                       TestStepParse._convert_value(sub_value.strip()))
                            )
                    except Exception as e:
                        logger.error(f"List parsing failed: {str(e)}")
                        parsed_data.append(
                            TestStep(f"错误_{key}", f"列表解析失败: {str(e)}")
                        )
                else:
                    # Handle regular key-value pairs
                    bracket_match = re.search(r"\[(.*?)\]", value, re.DOTALL)
                    if bracket_match:
                        value = bracket_match.group(1).strip()
                    
                    parsed_data.append(
                        TestStep(key, 
                               TestStepParse._convert_value(value) if value else value)
                    )
            except Exception as e:
                logger.error(f"Error parsing line '{line}': {str(e)}")
                parsed_data.append(TestStep(f"错误_{key}", f"解析失败: {str(e)}"))
                
        return parsed_data

    @staticmethod
    def _convert_value(value: str) -> any:
        """
        Convert string value to appropriate type.
        
        Args:
            value (str): Raw string value
            
        Returns:
            any: Converted value (int, bool, or str)
        """
        value = value.strip()
        if not value:
            return value
            
        if value.isdigit():
            return int(value)
        elif value.lower() in ("true", "false"):
            return value.lower() == "true"
        return value


class ExcelUtils:

    @staticmethod
    def load_test_cases(system_name: str, menu: str, submenu: str) -> List[Dict]:
        """Load and validate test cases from an Excel file."""
        test_data_dir = os.path.join("Test", "TestData", system_name)
        excel_file = os.path.join(test_data_dir, f"{menu}_{submenu}_测试用例.xlsx")

        if not os.path.exists(excel_file):
            logger.warning(f"测试用例文件不存在: {excel_file}")
            return []

        try:
            df = pd.read_excel(excel_file)
            required_headers = ["用例名称", "检查点", "页面", "前置条件", "测试步骤", "断言", "测试结果"]
            headers = df.columns.tolist()
            missing_headers = [h for h in required_headers if h not in headers]
            if missing_headers:
                raise ValueError(f"缺少必要的表头: {missing_headers}")

            test_cases = []
            for idx, row in df.iterrows():
                test_name = row["用例名称"] if pd.notna(row["用例名称"]) else f"test-{idx:02d}"
                full_test_name = f"{menu}-{submenu}-{test_name}"

                # Parse test steps
                pre_test_steps = [TestStep(k, v) for k, v in TestStepParse.parse_test_steps("前置条件", row["前置条件"])]
                test_steps = [TestStep(k, v) for k, v in TestStepParse.parse_test_steps("测试步骤", row["测试步骤"])]
                assert_infos = [TestStep(k, v) for k, v in TestStepParse.parse_test_steps("断言", row["断言"])]

                test_case = {
                    "用例名称": full_test_name,
                    "前置条件": pre_test_steps,
                    "测试步骤": test_steps,
                    "断言": assert_infos,
                    "原始前置条件": row["前置条件"],  # Keep raw data for TestExecutor
                    "原始测试步骤": row["测试步骤"],
                    "原始断言": row["断言"]
                }
                test_cases.append(test_case)

            logger.info(f"成功加载 {len(test_cases)} 个测试用例 from {excel_file}")
            return test_cases

        except Exception as e:
            logger.error(f"处理测试用例文件 {excel_file} 失败: {e}")
            raise


# def update_excel_result(test_case: dict, status: str, error_message: str = ""):
#     """将测试结果写回 Excel 文件（这里假设路径动态提供）"""
#     excel_path = os.path.join("Test", "TestData", system_name, f"{menu}-{submenu}.xlsx")
#     df = pd.read_excel(excel_path)
#     test_name = test_case.get("用例名称", "")
#     df.loc[df["用例名称"] == test_name, "测试结果"] = status
#     df.loc[df["用例名称"] == test_name, "错误信息"] = error_message
#     df.to_excel(excel_path, index=False)
#     logger.info(f"测试结果已更新到 Excel: {test_name} -> {status}")

# def assert_table_data(page: Action, header_text: str, row_num: int, expected_text: str) -> bool:
#     """断言表格数据"""
#     th_elem = page.find_element_by_text(header_text)
#     if not th_elem:
#         logger.error(f"未找到表头 '{header_text}'")
#         return False
#     column_index = th_elem.get('context', {}).get('columnIndex')
#     if column_index is None:
#         logger.error(f"表头 '{header_text}' 缺少 columnIndex")
#         return False
#     matching_elements = [
#         elem for elem in page.elements
#         if elem.get('type') == '数据项' and
#            elem.get('context', {}).get('columnIndex') == column_index and
#            elem.get('context', {}).get('rowIndex') == row_num and
#            elem.get('state', {}).get('isVisible', False)
#     ]
#     if not matching_elements:
#         logger.error(f"断言失败: 未找到行 {row_num} 列 '{header_text}' 的可见数据项")
#         return False
#     if len(matching_elements) > 1:
#         logger.warning(f"找到多个匹配的数据项在行 {row_num} 列 '{header_text}'，使用第一个")
#     actual_text = matching_elements[0].get("text", "")
#     if actual_text != expected_text:
#         logger.error(f"断言失败: 行 {row_num}, 列 '{header_text}' 期望 '{expected_text}'，实际 '{actual_text}'")
#         return False
#     logger.info(f"断言通过: 行 {row_num}, 列 '{header_text}' 实际值 '{actual_text}' 匹配期望值 '{expected_text}'")
#     return True