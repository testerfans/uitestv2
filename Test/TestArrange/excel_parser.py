import logging
import re
import os
import math
from typing import Dict, List
from dataclasses import dataclass
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment
from Utils.build_in_fuc import TestDataGenerator
from Utils.config_loader import ConfigLoader

logger = logging.getLogger(__name__)
"""
    新增1： excel 中测试变量需要增加 name: @name 参数， 每次遇到，分析后， 开始执行 TestDataGenerator 中的 parse 方法， 生成变量
            保存变量，遇到重复的 name 会进行覆盖。 在遇到 前置条件 或者 测试步骤 或者 断言 中的 ${@name} 自动将变量值传进去
    新增2： 前置条件 或者 测试步骤 或者 断言 也可以增加变量 ， @name， 这个自动调用方法，
    新增3： AI 断言
    新增4： 对于自定义方法的实现

"""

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
        self.bracket_pairs = {
            '【': '】',
            '[': ']',
            '(': ')',
            '（': '）'
        }
        self.context = {}  # 存储 @ 调用结果
            # 解析器映射表
        self.PARSERS = {
            "列表": self._parse_list,
            "表格": self._parse_list,
            "创建日期": self._parse_date_range,
        }
        self.config = ConfigLoader.load_config()
        # 读取priority并转成小写列表
        self.priority = [p.lower() for p in self.config.get("测试用例执行", {}).get("优先级", "").split(",")] \
            if self.config.get("测试用例执行", {}).get("优先级", "") else []

    def _extract_brackets(self, value: str) -> str:
        """提取括号中的内容"""
        for start, end in self.bracket_pairs.items():
            if value.startswith(start) and value.endswith(end):
                return value[len(start):-len(end)].strip()
        return value
    
    def _parse_list(self, key: str, value: str) -> List[TestStep]:
        """解析列表类型：'列表'： { ['单据号',1]: [13232412] }"""
        try:
            column_pattern = r"^[\u4e00-\u9fa5a-zA-Z]+\[\d+\]$"
            if value.startswith('{') and value.endswith('}') : # 可以换为其他的，所以要兼容
                list_content = value[1:-1].strip()  # 移除大括号
                item_pattern = r"(\[\s*[^,]+\s*,\s*\d+\s*\])\s*[：:]\s*\[(.*?)\]"
                matches = re.findall(item_pattern, list_content, re.DOTALL)
                return [TestStep(sub_key.strip(), self._convert_value(sub_value.strip())) 
                        for sub_key, sub_value in matches]
            elif re.match(column_pattern, value):
                return [TestStep(value.strip(), "")]

        except Exception as e:
            return [TestStep(f"错误_{key}", f"列表解析失败: {e}")]
        
    def _parse_date_range(self, key: str, value: str) -> List[TestStep]:
        """解析日期范围：'创建日期'：[2023-01-01]-[2023-12-31]"""
        pattern = r"([【\[(（{].*?[\]】）}])-([【\[(（{].*?[\]】）}])"
        match = re.match(pattern, value)
        if match:
            start_part, end_part = match.groups()
            start_date = self._extract_brackets(start_part)
            end_date = self._extract_brackets(end_part)
            return [
                TestStep(f"{key}-开始日期", self._convert_value(start_date)),
                TestStep(f"{key}-结束日期", self._convert_value(end_date))
            ]
        return [TestStep(f"错误_{key}", f"日期范围解析失败: {value}")]
    
    def _parse_default(self, key: str, value: str) -> List[TestStep]:
        """默认解析：提取括号内容或直接使用值"""
        value = self._extract_brackets(value)
        return [TestStep(key, self._convert_value(value) if value else value)]
    
    def _handle_at_reference(self, key: str, value: str, use_context: bool = False):
        """处理 @ 开头的引用，例如 @get_current_date，返回字典"""
        try:
            # func_name = value[1:].strip()  # 移除 @ 前缀
            result = TestDataGenerator().parse(value)
            if use_context:
                self.context[key] = result  # 存储结果到上下文，覆盖旧值
                return []  # 仅更新上下文，不返回步骤
            else:
                # 返回 TestStep 格式的数据
                return [TestStep(key, result)]  # 这里假设 TestStep 是一个类或数据结构
        except Exception as e:
            raise ValueError(f"错误_{key},@调用失败: {e}")
        
    def _handle_dollar_reference(self, key: str, value: str, use_context: bool = False) -> List[TestStep]:
        """处理 $ 开头的引用，从上下文读取，例如 $previous_key"""
        try:
            ref_key = value[1:].strip()  # 移除 $ 前缀
            if ref_key in self.context:
                return [TestStep(key, self.context[ref_key])]
            raise ValueError(f"错误_{key},$引用失败: 未找到 {ref_key} 的上下文数据")
        except Exception as e:
            raise ValueError(f"错误_{key},$解析失败: {e}")
        
    


    # 值处理器映射表
    VALUE_HANDLERS = {
        "@": _handle_at_reference,
        "$": _handle_dollar_reference,
    }

    def parse_test_steps(self, step_type: str, test_steps: str, use_context: bool = False) -> List[TestStep]:
        """
        从 Excel 单元格内容解析测试步骤。

        支持以下几类
        菜单： 用户管理-供应商用户管理
        新建
        联系人_请输入联系人真实姓名： [1324134]
        创建日期：【2025-01-01】-【2025-03-01】

        email： @email
        邮箱账号: ${@email}
        制单人: @get_user

        也要支持这种的 表格：列[1]

        """
        # logger.info(f"开始解析 {step_type}")
        parsed_data = []

        # 处理空值或无效输入
        if not test_steps or pd.isna(test_steps) or not isinstance(test_steps, str) or test_steps == 'nan':
            logger.debug(f"{step_type} 内容为空或无效: {test_steps}")
            return parsed_data

        # 分割行并过滤空行
        lines = [line.strip() for line in test_steps.split("\n") if line.strip()]
        if not lines:
            logger.debug(f"{step_type} 无有效行")
            return parsed_data

        for line in lines:
            try:

                # 按第一个冒号分割
                parts = line.split("：", 1) if "：" in line else line.split(":", 1)
                key = parts[0].strip() if parts else line.strip()
                value = parts[1].strip() if len(parts) > 1 else "" # [海兰电子]

                # 根据 value 的开头选择处理器
                handler_key = next((k for k in self.VALUE_HANDLERS if value.startswith(k)), None)
                if handler_key:
                    handler = self.VALUE_HANDLERS[handler_key]
                    result = handler(self, key, value, use_context)
                    if result:
                        parsed_data.extend(result)
                else:
                    # 选择解析器
                    parser = self.PARSERS.get(key, self._parse_default) # 
                    if '-' in key and key not in self.PARSERS: # '制单人-请输入制单人'
                        parsed_data.extend(self._parse_default(key, value))
                    else:
                        parsed_data.extend(parser(key, value))
                    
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
                test_variables = self.parse_test_steps("测试变量", str(row.get("测试变量", "")), use_context = True)
                pre_test_steps = self.parse_test_steps("前置条件", str(row.get("前置条件", "")), use_context = False)
                test_steps = self.parse_test_steps("测试步骤", str(row.get("测试步骤", "")), use_context = False)
                assert_infos = self.parse_test_steps("断言", str(row.get("断言", "")), use_context = False)

                test_case = {
                    "用例名称": full_test_name,
                    "优先级": row.get("优先级", ""),
                    # "测试变量": row.get("测试变量", ""),
                    "前置条件": pre_test_steps,
                    "测试步骤": test_steps,
                    "断言": assert_infos,
                }
                case_priority = test_case.get("优先级")
                # 判断是否为 NaN 或者空字符串
                if case_priority is None or (
                        isinstance(case_priority, float) and math.isnan(case_priority)) or case_priority == "":
                    case_priority = ""
                # 如果没有设置 优先级，则添加到测试用例列表中
                case_priority = case_priority.lower()
                if not self.priority and case_priority.lower() != "":
                    test_cases.append(test_case)
                elif case_priority in self.priority: # 如果设置了优先级，则根据优先级添加到测试用例列表中
                    test_cases.append(test_case)

            self.context.clear()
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