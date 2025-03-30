import logging
import os
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
import pandas as pd
from openpyxl import load_workbook
from Utils.build_in_fuc import TestDataGenerator
from Utils.config_loader import Config
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)

@dataclass
class TestStep:
    """测试步骤数据类，包含键和值"""
    key: str  # 测试步骤的键
    value: Any = ""  # 测试步骤的值，默认为空字符串

class ExcelTestCaseParser:
    """从Excel文件中解析测试用例的类，根据配置文件设置进行操作"""

    def __init__(self):
        """初始化解析器，加载配置和解析规则"""
        self.config = Config()  # 加载配置文件
        self.system_name = self.config.get_system_name()  # 从配置中获取系统名称
        self.excel_files = self.config.get_test_excel()   # 从配置中获取要处理的Excel文件列表
        self.priority = self.config.get_priority()        # 从配置中获取优先级过滤条件
        self.max_concurrent = self.config.get_concurrency()

        self.test_data_dir = os.path.join("Test", "TestData", self.system_name)  # 测试数据存储目录

        self.separators = ["：", ":"]  # 键值对分隔符
        self.bracket_pairs = {'【': '】', '[': ']', '{': '}', '(': ')', '（': '）'}  # 用于值提取的括号对
        self.date_separators = ["~"]  # 日期范围分隔符

        # 特定键的解析函数字典
        self.parsers = {
            "创建日期": self._parse_date_range,
            "申请日期": self._parse_date_range,
            "统计时间": self._parse_date_range,
            "菜单": self._parse_menu,
        }
        # 特殊值前缀的处理函数字典
        self.value_handlers = {
            "@": self._handle_at_reference,
            "$": self._handle_dollar_reference,
        }

        self.required_headers = ["用例名称", "优先级", "检查点", "页面", "测试变量", "前置条件", "测试步骤", "断言","后置处理"]  # Excel必需表头
        self.total_test_cases: int = 0  # 已加载的测试用例总数

    def _check_and_replace_brackets(self, text: str, replace: bool = False, check_non_empty: bool = False) -> Tuple[bool, str]:
        """
        检查括号完整性，并可选地将括号替换为'[]'

        参数:
            text: 要检查的输入字符串
            replace: 如果为True，将所有括号类型替换为'[]'
            check_non_empty: 如果为True，确保括号内有内容

        返回:
            bool: 是否有效

        # 后续还要修改，对于特殊字符的修改
        """
        stack = []
        closing_to_opening = {end: start for start, end in self.bracket_pairs.items()}
        replace_map = {'【': '[', '】': ']', '[': '[', ']': ']'}

        def has_non_empty_content(start_idx: int, end_idx: int) -> bool:
            """检查括号之间是否有内容"""
            return start_idx + 1 < end_idx

        for i, char in enumerate(text):
            if char in self.bracket_pairs:
                stack.append((char, i))  # 记录开括号及其位置
            elif char in closing_to_opening:
                if not stack:
                    return False, text  # 多余的闭括号
                opening_char, opening_idx = stack.pop()
                if self.bracket_pairs[opening_char] != char:
                    return False, text  # 括号不匹配
                if check_non_empty and not has_non_empty_content(opening_idx, i):
                    return False, text  # 括号内为空

        if stack:
            return False, text  # 有未闭合的开括号

        if replace:
            result = ''.join(replace_map.get(c, c) for c in text)
            return True, result
        return True, text

    def _handle_at_reference(self, value: str) -> str:
        """处理以'@'开头的引用值，通过TestDataGenerator生成"""
        try:
            result = TestDataGenerator().parse(value)
            return result
        except Exception as e:
            raise ValueError(f"@调用失败: {e}")

    def _handle_dollar_reference(self, value: str, use_context: List[TestStep] = None) -> str:
        """处理以'$'开头的引用值，从上下文中查找"""
        try:
            ref_key = value[1:]
            if use_context:
                for step in use_context:
                    if step.key == ref_key:
                        return step.value
            raise ValueError(f"未找到上下文变量: {ref_key}")
        except Exception as e:
            raise ValueError(f"$解析失败: {e}")

    def _process_value(self, value: str, use_context: List[TestStep] = None) -> Any:
        """
        处理值，如果包含日期分隔符则分割并分别处理

        参数:
            value: 输入值字符串
            use_context: 用于$引用的TestStep对象列表

        返回:
            Any: 处理后的值或日期范围的元组
        """
        try:
            if not value:
                return ""
            is_valid, _ = self._check_and_replace_brackets(value)
            if not is_valid:
                raise ValueError(f"括号不匹配: {value}")

            for sep in self.date_separators:
                if sep in value:
                    parts = value.split(sep, 1)
                    value_1 = parts[0].strip()
                    value_2 = parts[1].strip() if len(parts) > 1 else ""
                    processed_1 = self._process_single_value(value_1, use_context)
                    processed_2 = self._process_single_value(value_2, use_context)
                    return processed_1, processed_2
            return self._process_single_value(value, use_context)
        except Exception as e:
            raise ValueError(f"处理value失败: {e}")

    def _process_single_value(self, value: str, use_context: List[TestStep] = None) -> str:
        """
        处理单个值（不含日期分隔符）  
        参数:
            value: 单个值字符串
            use_context: 用于$引用的上下文

        返回:
            str: 处理后的值
        """
        try:
            value = value.strip()
            if not value:
                return ""

            if value.startswith("@"):
                return self.value_handlers["@"](value)

            if value.startswith("$"):
                return self.value_handlers["$"](value, use_context)
            

            is_valid, processed_value = self._check_and_replace_brackets(value)
            if not is_valid:
                raise ValueError(f"括号不匹配或无效: {value}")
            # 提取括号内的内容，支持所有类型的括号
            found_brackets = False
            for start, end in self.bracket_pairs.items():
                if processed_value.startswith(start) and processed_value.endswith(end):
                    # Return content inside brackets
                    found_brackets = True
                    return processed_value[len(start):-len(end)].strip()

            # If no brackets are found, raise an error
            if not found_brackets:
                raise ValueError(f"值中未找到括号: {processed_value}")

            # This line is unreachable due to the raise above, but kept for clarity
            return processed_value
        
        except Exception as e:
            raise ValueError(f"处理单个值失败: {e}")

    def _parse_menu(self, key: str, value: str, use_context: List[TestStep] = None) -> List[TestStep]:
        """解析菜单值，不进行额外处理，直接返回"""
        return [TestStep(key, value)]

    def _parse_date_range(self, key: str, value: str, use_context: List[TestStep] = None) -> List[TestStep]:
        """将日期范围值解析为开始和结束日期"""
        try:
            result = self._process_value(value, use_context)
            if isinstance(result, tuple):
                value_1, value_2 = result
                return [
                    TestStep(f"{key}-开始日期", self._convert_value(value_1)),
                    TestStep(f"{key}-结束日期", self._convert_value(value_2))
                ]
        except Exception as e:
            raise ValueError(f"日期范围解析失败: {e}")

    def _parse_default(self, key: str, value: str, use_context: List[TestStep] = None) -> List[TestStep]:
        """默认解析器，用于未定义特定解析器的键"""
        try:
            processed_value = self._process_value(value, use_context)
            _, processed_key = self._check_and_replace_brackets(key, replace=True, check_non_empty=True)
            return [TestStep(processed_key, processed_value)]
        except Exception as e:
            raise ValueError(f"{key}值解析失败: {e}")

    def _split_headers_and_data(self, df: pd.DataFrame) -> Tuple[List[str], pd.DataFrame]:
        """将DataFrame拆分为表头和数据"""
        return df.columns.tolist(), df

    def _check_required_headers(self, headers: List[str], required_headers: List[str]) -> List[str]:
        """检查缺少的必需表头"""
        return [h for h in required_headers if h not in headers]

    def parse_test_steps(self, step_type: str, test_steps: str, use_context: List[TestStep] = None) -> List[TestStep]:
        """
        将测试步骤字符串解析为TestStep对象列表

        参数:
            step_type: 步骤类型（例如“测试步骤”）
            test_steps: 包含测试步骤的字符串
            use_context: 用于$引用的上下文

        返回:
            List[TestStep]: 解析后的步骤列表
        """
        try:
            if not isinstance(step_type, str) or not step_type:
                raise ValueError("step_type 必须是非空字符串")
            if not isinstance(test_steps, str):
                raise ValueError(f"{step_type} 输入不是字符串: {test_steps}")

            parsed_data = []
            if not test_steps.strip() or test_steps == 'nan':
                return parsed_data

            lines = [line.strip() for line in test_steps.split("\n") if line.strip()]
            for line in lines:
                try:
                    has_separator = False
                    for sep in self.separators:
                        if sep in line:
                            parts = line.split(sep, 1)
                            key, value = parts[0].strip(), parts[1].strip() if len(parts) > 1 else ""
                            has_separator = True
                            break
                    if not has_separator:
                        key, value = line.strip(), ""

                    parser = self.parsers.get(key, self._parse_default)
                    parsed_steps = parser(key, value, use_context)
                    if parsed_steps is None:
                        parsed_steps = []  # Replace None with an empty list to avoid iteration error

                    parsed_data.extend(parsed_steps)
                except ValueError as e:
                    raise ValueError(f"解析行 '{line}' 失败: {e}")
                
            return parsed_data
        except Exception as e:
            raise ValueError(f"解析 {step_type} 失败: {e}")

    def _convert_value(self, value: str) -> Any:
        """将字符串值转换为适当的类型"""
        if not isinstance(value, str):
            return value
        value = value.strip()
        if not value:
            return value
        if value.isdigit():
            return int(value)
        if value.lower() in ("true", "false"):
            return value.lower() == "true"
        return value

    def load_test_cases(self, excel_file: str) -> Dict[str, List[Dict]]:
        """
        从Excel文件中加载测试用例

        参数:
            excel_file: Excel文件路径

        返回:
            Dict[str, List[Dict]]: 按工作表名称组织的测试用例
        """
        if not os.path.exists(excel_file):
            raise ValueError(f"测试用例文件不存在: {excel_file}")

        test_cases_by_sheet = {}
        try:
            wb = load_workbook(excel_file, read_only=True)
            for sheet_name in wb.sheetnames:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                headers, data = self._split_headers_and_data(df)
                missing_headers = self._check_required_headers(headers, self.required_headers)
                if missing_headers:
                    raise ValueError(f"Sheet '{sheet_name}' 缺少必要的表头: {missing_headers}")

                test_cases = []
                # 处理单个 sheet 中的测试用例
                for idx, row in data.iterrows():
                    test_name = str(row["用例名称"]) if str(row["用例名称"]) != 'nan' else f"test-{idx:02d}"
                    test_variables = self.parse_test_steps("测试变量", str(row.get("测试变量", "")))
                    test_variables = self.remove_duplicates(test_variables)
                    pre_test_steps = self.parse_test_steps("前置条件", str(row.get("前置条件", "")), test_variables)
                    test_steps = self.parse_test_steps("测试步骤", str(row.get("测试步骤", "")), test_variables)
                    assert_infos = self.parse_test_steps("断言", str(row.get("断言", "")), test_variables)
                    post_actions = self.parse_test_steps("后置处理", str(row.get("后置处理", "")), test_variables)

                    test_case = {
                        "用例名称": test_name,
                        "优先级": str(row.get("优先级", "")),
                        "检查点": str(row.get("检查点", "")),
                        "前置条件": pre_test_steps,
                        "测试步骤": test_steps,
                        "断言": assert_infos,
                        "后置处理": post_actions
                    }
                    case_priority = test_case["优先级"].lower()
                    if not self.priority or case_priority in self.priority:
                        test_cases.append(test_case)

                test_cases_by_sheet[sheet_name] = test_cases
                self.total_test_cases += len(test_cases)
            logger.info(f"成功从文件 {excel_file} 中加载测试用例")
            return test_cases_by_sheet
        except Exception as e:
            raise ValueError(f"加载 {excel_file} 失败: {e}")

    def load_all_test_cases(self) -> Dict[str, List[Dict]]:
        """从指定或所有Excel文件中加载测试用例"""
        try:
            test_cases_dict = {}
            if self.excel_files:
                for file in self.excel_files:
                    full_path = os.path.join(self.test_data_dir, file)
                    test_cases_dict[full_path] = self.load_test_cases(full_path)
            else:
                for root, _, files in os.walk(self.test_data_dir):
                    for file in files:
                        if file.endswith(".xlsx"):
                            full_path = os.path.join(root, file)
                            test_cases_dict[full_path] = self.load_test_cases(full_path)
            return test_cases_dict
        except Exception as e:
            raise ValueError(f"读取文件失败: {e}")


    def update_excel_result(self, file_path: str, sheet_name: str, test_name: str, result: List[str]) -> None:
        """
        将测试结果写回指定 Excel 文件的特定工作表，结果列表中的元素将以换行符分隔写入单元格。

        Args:
            file_path (str): Excel 文件路径
            sheet_name (str): 工作表名称
            test_name (str): 测试用例名称
            result (List[str]): 测试结果列表，每个元素为字符串
        """
        if not os.path.exists(file_path):
            # logger.warning(f"Excel 文件不存在，无法更新: {file_path}")
            raise ValueError(f"Excel 文件不存在，无法更新: {file_path}")

        try:
            # 读取指定工作表的 Excel 文件
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # 确保必要的列存在
            if "测试结果" not in df.columns:
                df["测试结果"] = ""
            
            # 将列转换为字符串类型，避免类型冲突
            df["测试结果"] = df["测试结果"].astype(str)

            # 处理结果列表
            if result is not None and isinstance(result, list):
                # 将结果列表中的字符串元素用换行符连接
                result_text = '\n'.join(str(item) for item in result if item)
            else:
                # 如果 result 为空或不是列表，使用空字符串
                result_text = ''

            # 查找并更新对应测试用例的行
            mask = df["用例名称"] == test_name
            if not mask.any():
                logger.warning(f"在工作表 {sheet_name} 中未找到测试用例: {test_name}")
                return
            
            df.loc[mask, "测试结果"] = result_text
            
            # 将更新后的 DataFrame 写回 Excel 文件的指定工作表
            with pd.ExcelWriter(file_path, mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            logger.info(f"成功更新测试结果到 {file_path} 的 {sheet_name} 工作表: {test_name}")

        except Exception as e:
            logger.error(f"更新测试结果到 {file_path} 的 {sheet_name} 工作表失败: {e}")
            raise ValueError(f"更新测试结果到 {file_path} 的 {sheet_name} 工作表失败: {e}")


    def beautify_multiple_excel_files(self, output_directory: str = None) -> None:
        """
        读取多个 Excel 文件并美化格式，根据文本内容自动调整行高和列宽。

        Args:
            output_directory (str, optional): 输出目录路径，如果为空则覆盖原文件

        Raises:
            ValueError: 如果文件路径无效或文件不存在
        """
        try:
            # 如果指定了excel_files列表，处理这些文件
            if self.excel_files:
                for file in self.excel_files:
                    full_path = os.path.join(self.test_data_dir, file)
                    if not os.path.exists(full_path):
                        raise ValueError(f"Excel 文件不存在: {full_path}")
                    self._beautify_excel_file(full_path, output_directory)
            # 如果没有指定文件，则读取指定目录下的所有excel文件
            else:
                for root, _, files in os.walk(self.test_data_dir):
                    for file in files:
                        if file.endswith(".xlsx"):
                            full_path = os.path.join(root, file)
                            self._beautify_excel_file(full_path, output_directory)

        except Exception as e:
            logger.error(f"美化 Excel 文件失败，错误: {e}", exc_info=True)
            raise ValueError(f"美化 Excel 文件失败，错误: {e}")

    def _beautify_excel_file(self, excel_file: str, output_directory: str = None) -> None:
        """
        读取单个 Excel 文件并美化格式，根据文本内容自动调整行高和列宽。

        Args:
            excel_file (str): 输入的 Excel 文件路径
            output_directory (str, optional): 输出目录路径，如果为空则覆盖原文件

        Raises:
            ValueError: 如果文件路径无效或文件不存在
        """
        try:
            # 设定输出文件路径，如果未提供输出目录，则默认覆盖原文件
            output_file = os.path.join(output_directory, os.path.basename(excel_file)) if output_directory else excel_file

            # 加载 Excel 文件并选择默认工作表
            wb = load_workbook(excel_file)
            ws = wb.active  # 默认处理第一个工作表

            # 存储列宽的字典
            column_widths = {}

            # 遍历所有单元格，调整行高和列宽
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

                        # 设置自动换行和垂直对齐
                        if num_lines > 1:
                            cell.alignment = Alignment(wrap_text=True, vertical='top')

            # 设置列宽：加上余量，限制最大宽度
            for col_letter, max_length in column_widths.items():
                adjusted_width = max_length + 2  # 增加 2 个字符的余量
                ws.column_dimensions[col_letter].width = min(adjusted_width, 100)  # 最大宽度 100

            # 保存调整后的文件
            wb.save(output_file)
            logger.info(f"成功美化 Excel 文件: {output_file}")

        except Exception as e:
            logger.error(f"美化 Excel 文件失败: {excel_file}, 错误: {e}", exc_info=True)
            raise ValueError(f"美化 Excel 文件失败: {excel_file}, 错误: {e}")

    
    def remove_duplicates(self,test_steps: List[TestStep]) -> List[TestStep]:
        seen_keys = {}
        for step in test_steps:
            if step.key not in seen_keys:
                seen_keys[step.key] = step
        return list(seen_keys.values())
    
if __name__ == "__main__":
    parser = ExcelTestCaseParser()
    test_steps = parser.parse_test_steps("测试步骤", """
    控件名称：[测试数据]
    控件名称：测试数据
    创建日期：【2025-04-03】~[2025-09-10]
    创建日期：【2025-04-03】-[2025-09-10]
    菜单：主菜单-子菜单
    待退物料序列号[1]:[SN6238719]
    待退物料序列号[1]：[SN6238719]
    待退物料序列号{2}:【SN6238720】
    待退物料序列号[2][查询]
    待退物料序列号[2][]
    仓库名称-仓库名称：【123】
    仓库名称-仓库名称：123
    仓库名称-仓库名称:【123】
    第1页
    """)
    for step in test_steps:
        print(f"{step.key}: {step.value}")
