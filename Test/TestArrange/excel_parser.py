import logging
import re
import os
from typing import Dict, List
from dataclasses import dataclass
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)

@dataclass
class TestStep:
    key: str
    value: any = ""  # Default value for empty steps

class ExcelTestCaseParser:
    """Excel 测试用例解析器，负责加载、解析和更新 Excel 测试用例。"""

    def __init__(self, system_name: str = "default_system"):
        """
        初始化解析器。

        Args:
            system_name (str): 系统名称，用于构建测试用例路径，默认为 "default_system"。
        """
        self.system_name = system_name
        self.test_data_dir = os.path.join("Test", "TestData", self.system_name)
        self.excel_file = None

    def parse_test_steps(self, step_type: str, test_steps: str) -> List[TestStep]:
        """
        从 Excel 单元格内容解析测试步骤。

        Args:
            step_type (str): 测试步骤类型（例如 "前置条件", "测试步骤", "断言"）。
            test_steps (str): Excel 单元格中的原始字符串内容。

        Returns:
            List[TestStep]: 解析后的测试步骤列表，空输入返回空列表。
        """
        logger.info(f"开始解析 {step_type}")
        parsed_data = []

        # 处理空值或无效输入
        if not test_steps or pd.isna(test_steps) or not isinstance(test_steps, str):
            logger.debug(f"{step_type} 内容为空或无效: {test_steps}")
            return parsed_data

        # 分割行并过滤空行
        lines = [line.strip() for line in test_steps.split("\n") if line.strip()]
        if not lines:
            logger.debug(f"{step_type} 无有效行")
            return parsed_data

        for line in lines:
            try:
                # 按第一个冒号（中文或英文）分割
                parts = re.split(r"[：:]", line, maxsplit=1)
                key = parts[0].strip() if parts else line.strip()
                value = parts[1].strip() if len(parts) > 1 else ""

                bracket_pairs = {
                        '【': '】',
                        '[': ']',
                        '(': ')',
                        '（': '）'
                    }

                if key == "列表" and value.startswith("{") and value.endswith("}"): # '列表'： { ['单据号',1]: [13232412] }
                    # 解析嵌套列表
                    try:
                        list_content = value[1:-1].strip()  # 移除大括号
                        item_pattern = r"(\[\s*[^,]+\s*,\s*\d+\s*\])\s*[：:]\s*\[(.*?)\]"
                        matches = re.findall(item_pattern, list_content, re.DOTALL)

                        for sub_key, sub_value in matches:
                            parsed_data.append(
                                TestStep(sub_key.strip(), 
                                        self._convert_value(sub_value.strip()))
                            )
                    except Exception as e:
                        logger.error(f"{step_type} 列表解析失败: {e}")
                        parsed_data.append(TestStep(f"错误_{key}", f"列表解析失败: {e}"))
                elif '_' in key: # '制单人_请输入制单人' ： 【ddasdasdsa】
                    # 处理普通键值对，使用 startswith 和 endswith 提取括号内容
                    for start_bracket, end_bracket in bracket_pairs.items():
                        if value.startswith(start_bracket) and value.endswith(end_bracket):
                            value = value[len(start_bracket):-len(end_bracket)].strip()
                            break  # 找到匹配的括号后跳出循环

                    parsed_data.append(
                        TestStep(key, self._convert_value(value) if value else value)
                    )
                elif '创建日期' == key:  # 这个后面再调整吧
                    pattern = r"([【\[(（{].*?[\]】）}])-([【\[(（{].*?[\]】）}])"
                    match = re.match(pattern, value)
                    if match:
                        start_part, end_part = match.groups()
                        # 移除括号
                        for start, end in bracket_pairs.items():
                            if start_part.startswith(start) and start_part.endswith(end):
                                start_date = start_part[len(start):-len(end)].strip()
                            if end_part.startswith(start) and end_part.endswith(end):
                                end_date = end_part[len(start):-len(end)].strip()
                        parsed_data.append(TestStep(f"{key}_开始日期", self._convert_value(start_date)))
                        parsed_data.append(TestStep(f"{key}_结束日期", self._convert_value(end_date)))
                else:
                    for start_bracket, end_bracket in bracket_pairs.items():
                        if value.startswith(start_bracket) and value.endswith(end_bracket):
                            value = value[len(start_bracket):-len(end_bracket)].strip()
                            break  # 找到匹配的括号后跳出循环
                    parsed_data.append(
                        TestStep(key, self._convert_value(value) if value else value)
                    )
                    
            except Exception as e:
                logger.error(f"{step_type} 解析行 '{line}' 失败: {e}")
                parsed_data.append(TestStep(f"错误_{key}", f"解析失败: {e}"))

        logger.debug(f"{step_type} 解析完成，得到 {len(parsed_data)} 条数据")
        return parsed_data

    def _convert_value(self, value: str) -> any:
        """
        将字符串值转换为适当的类型。

        Args:
            value (str): 原始字符串值。

        Returns:
            any: 转换后的值（int, bool 或 str），空值返回空字符串。
        """
        value = value.strip()
        if not value:
            return value

        if value.isdigit():
            return int(value)
        elif value.lower() in ("true", "false"):
            return value.lower() == "true"
        return value

    def load_test_cases(self, menu: str, submenu: str) -> List[Dict]:
        self.excel_file = os.path.join(self.test_data_dir, f"{menu}_{submenu}_测试用例.xlsx")

        if not os.path.exists(self.excel_file):
            logger.warning(f"测试用例文件不存在: {self.excel_file}")
            return []

        try:
            df = pd.read_excel(self.excel_file)
            required_headers = ["用例名称", "优先级", "检查点", "页面", "测试变量", "前置条件", "测试步骤", "断言", "测试结果"]
            headers = df.columns.tolist()
            missing_headers = [h for h in required_headers if h not in headers]
            if missing_headers:
                logger.error(f"Excel 文件缺少必要的表头: {missing_headers}")
                return []

            test_cases = []
            for idx, row in df.iterrows():
                test_name = row["用例名称"] if pd.notna(row["用例名称"]) else f"test-{idx:02d}"
                full_test_name = f"{test_name}"

                # 转换为字符串，确保 parse_test_steps 接收正确类型
                pre_test_steps = self.parse_test_steps("前置条件", str(row.get("前置条件", "")))
                test_steps = self.parse_test_steps("测试步骤", str(row.get("测试步骤", "")))
                assert_infos = self.parse_test_steps("断言", str(row.get("断言", "")))

                test_case = {
                    "用例名称": full_test_name,
                    "优先级": row.get("优先级", ""),
                    "测试变量": row.get("测试变量", ""),
                    "前置条件": pre_test_steps,
                    "测试步骤": test_steps,
                    "断言": assert_infos,
                }
                test_cases.append(test_case)

            logger.info(f"成功加载 {len(test_cases)} 个测试用例从文件 {self.excel_file}")
            return test_cases
        except Exception as e:
            logger.error(f"加载测试用例文件 {self.excel_file} 失败: {e}")
            return []

    def load_multiple_test_cases(self, menu_configs: Dict[str, List[str]]) -> Dict[str, List[Dict]]:
        """
        批量加载多个菜单和子菜单的测试用例。

        Args:
            menu_configs (Dict[str, List[str]]): 菜单到子菜单列表的映射。

        Returns:
            Dict[str, List[Dict]]: "menu_submenu" 到测试用例的映射。
        """
        test_cases_dict = {}
        for menu, submenus in menu_configs.items():
            for submenu in submenus:
                key = f"{menu}_{submenu}"
                test_cases = self.load_test_cases(menu, submenu)
                test_cases_dict[key] = test_cases
        logger.info(f"成功加载 {len(test_cases_dict)} 个菜单的测试用例")
        return test_cases_dict

    def parse_single_column(self, file_path: str, column_name: str, step_type: str) -> List[TestStep]:
        """
        从 Excel 文件解析特定列。

        Args:
            file_path (str): Excel 文件路径。
            column_name (str): 要解析的列名。
            step_type (str): 测试步骤类型。

        Returns:
            List[TestStep]: 解析后的步骤列表，无效时返回空列表。
        """
        if not os.path.exists(file_path):
            logger.warning(f"文件不存在: {file_path}")
            return []

        try:
            df = pd.read_excel(file_path)
            if column_name not in df.columns:
                logger.error(f"列 '{column_name}' 不存在于文件 {file_path}")
                return []

            steps = []
            for value in df[column_name]:
                steps.extend(self.parse_test_steps(step_type, value))
            logger.info(f"成功解析列 '{column_name}'，得到 {len(steps)} 条数据")
            return steps
        except Exception as e:
            logger.error(f"解析列 '{column_name}' 失败: {e}")
            return []

    def update_excel_result(self, test_name: str, result: List[Dict[str, str]] = None) -> None:
        """
        将测试结果写回 Excel 文件，结果列表中的元素将以换行符分隔写入单元格。

        Args:
            test_name (str): 测试用例名称
            result (List[Dict[str, str]], optional): 测试结果列表，每个元素包含 status 和 message
        """
        if not os.path.exists(self.excel_file):
            logger.warning(f"Excel 文件不存在，无法更新: {self.excel_file}")
            raise ValueError(f"Excel 文件不存在，无法更新: {self.excel_file}")

        try:
            
            df = pd.read_excel(self.excel_file)
            
            # 确保必要的列存在
            if "测试结果" not in df.columns:
                df["测试结果"] = ""
            
            # 将列转换为字符串类型，避免类型冲突
            df["测试结果"] = df["测试结果"].astype(str)

            # 如果 result 是列表，处理并合并结果
            if result is not None and isinstance(result, list):
                # 检查列表中的元素类型
                result_lines = []
                for item in result:
                    if isinstance(item, dict):
                        # 正常情况：字典
                        result_lines.append(f"{item.get('status', '')}: {item.get('message', '')}")
                    elif isinstance(item, str):
                        # 兼容字符串：直接使用，或尝试解析
                        result_lines.append(item)
                    else:
                        logger.warning(f"result 中元素类型无效: {type(item)}，值: {item}")
                        result_lines.append(f"无效项: {item}")
                result_text = '\n'.join(result_lines)
            else:
                # 如果 result 不是列表，保持空值或默认处理
                result_text = ''

            # 更新对应行的测试结果和测试信息
            df.loc[df["用例名称"] == test_name, "测试结果"] = result_text
            
            # 写入 Excel 文件
            df.to_excel(self.excel_file, index=False)
            logger.info(f"成功更新测试结果到 {self.excel_file}: {test_name}")

        except Exception as e:
            # logger.error(f"更新测试结果到 {self.excel_file} 失败: {e}")
            raise ValueError(f"更新测试结果到 {self.excel_file} 失败: {e}")

    def beautify_excel_file(self, output_file: str = None) -> None:
        """
        读取 Excel 文件并美化格式，根据文本内容自动调整行高和列宽。

        Args:
            excel_file (str): 输入的 Excel 文件路径
            output_file (str, optional): 输出文件路径，如果为空则覆盖原文件

        Raises:
            ValueError: 如果文件路径无效或文件不存在
        """
        # 输入验证
        if not isinstance(self.excel_file, str) or not self.excel_file:
            logger.error(f"excel_file 无效: {self.excel_file}")
            raise ValueError(f"excel_file 必须是非空的字符串，当前值为: {self.excel_file}")
        
        if not os.path.exists(self.excel_file):
            logger.warning(f"Excel 文件不存在: {self.excel_file}")
            raise ValueError(f"Excel 文件不存在: {self.excel_file}")

        # 如果未指定输出文件，默认覆盖原文件
        output_file = output_file if output_file else self.excel_file

        try:
            # 加载 Excel 文件
            wb = load_workbook(self.excel_file)
            ws = wb.active  # 默认处理第一个工作表

            # 遍历所有单元格，调整行高和列宽
            column_widths = {}
            for row in ws.rows:
                for cell in row:
                    if cell.value:
                        # 分割文本为多行
                        cell_lines = str(cell.value).split('\n')
                        num_lines = len(cell_lines)
                        
                        # 计算列宽：取最长行的字符数
                        col_letter = get_column_letter(cell.column)
                        max_line_length = max(len(line) for line in cell_lines)
                        column_widths[col_letter] = max(column_widths.get(col_letter, 0), max_line_length)

                        # 设置行高：根据行数调整（每行约 15 单位）
                        current_height = ws.row_dimensions[cell.row].height or 15
                        required_height = num_lines * 15
                        ws.row_dimensions[cell.row].height = max(current_height, required_height)

            # 设置列宽：加上余量，限制最大宽度
            for col_letter, max_length in column_widths.items():
                adjusted_width = max_length + 2  # 增加 2 个字符的余量
                ws.column_dimensions[col_letter].width = min(adjusted_width, 100)  # 最大宽度 100

            # 保存调整后的文件
            wb.save(output_file)
            logger.info(f"成功美化 Excel 文件: {output_file}")

        except Exception as e:
            logger.error(f"美化 Excel 文件失败: {self.excel_file}, 错误: {e}", exc_info=True)
            raise ValueError(f"美化 Excel 文件失败: {self.excel_file}, 错误: {e}")
    

# if __name__ == "__main__":
#     # 示例 Excel 文件
#     import pandas as pd
#     excel_file = "Test/TestData/X-PIMS/备件清单管理_备件换件_测试用例.xlsx"
    
#     # 创建测试文件
#     if not os.path.exists(excel_file):
#         df = pd.DataFrame({
#             "用例名称": ["test1", "test2"],
#             "测试结果": ["PASS: 登录成功\nFAIL: 密码错误\nSKIP: 跳过测试", "PASS: 操作完成"]
#         })
#         df.to_excel(excel_file, index=False)

#     # 美化 Excel 文件
#     beautify_excel_file(excel_file)