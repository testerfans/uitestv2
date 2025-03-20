import os
import logging
from typing import List, Dict, Optional, Union,Tuple
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.utils import get_column_letter
import random

logger = logging.getLogger(__name__)

class ExcelHandler:
    """Excel 文件操作类，支持创建、读取、修改等功能"""
    
    def __init__(self, file_path: str):
        """初始化 ExcelHandler，指定文件路径"""
        self.file_path = file_path
        self.wb: Optional[Workbook] = None
        self.ws: Optional[Worksheet] = None

    def create_excel(self, sheet_name: str = "Sheet1", headers: List[str] = None) -> None:
        """创建新的 Excel 文件并可选设置表头"""
        try:
            self.wb = Workbook()
            self.ws = self.wb.active
            self.ws.title = sheet_name
            
            if headers:
                self.ws.append(headers)
                logger.info(f"创建 Excel 文件 {self.file_path}，表头: {headers}")
            else:
                logger.info(f"创建空 Excel 文件 {self.file_path}")
            
            self.wb.save(self.file_path)
        except Exception as e:
            logger.error(f"创建 Excel 文件失败: {e}")
            raise

    def load_excel(self, sheet_name: str = None) -> None:
        """加载现有 Excel 文件"""
        if not os.path.exists(self.file_path):
            logger.warning(f"Excel 文件不存在: {self.file_path}")
            return
        
        try:
            self.wb = load_workbook(self.file_path)
            self.ws = self.wb[sheet_name] if sheet_name else self.wb.active
            logger.info(f"成功加载 Excel 文件 {self.file_path}，当前 Sheet: {self.ws.title}")
        except Exception as e:
            logger.error(f"加载 Excel 文件失败: {e}")
            raise

    def read_excel(self, sheet_name: str = None) -> List[Dict]:
        """读取 Excel 文件内容，返回字典列表"""
        if not self.wb:
            self.load_excel(sheet_name)
        
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        headers = [cell.value for cell in ws[1]]  # 第一行为表头
        if not headers:
            logger.warning(f"Sheet '{ws.title}' 无表头")
            return []

        data = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            row_dict = {headers[i]: value for i, value in enumerate(row) if i < len(headers)}
            data.append(row_dict)
        
        # logger.info(f"从 Sheet '{ws.title}' 读取 {len(data)} 行数据")
        return data

    def replace_cell(self, row: int, col: Union[int, str], value: any, sheet_name: str = None) -> None:
        """替换特定单元格的值（行列从 1 开始）"""
        if not self.wb:
            self.load_excel(sheet_name)
        
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        if isinstance(col, str):
            col = ord(col.upper()) - ord('A') + 1  # 转换为列号（如 'A' -> 1）
        
        try:
            ws.cell(row=row, column=col, value=value)
            logger.info(f"替换单元格 ({row}, {get_column_letter(col)}) 为: {value}")
            self.wb.save(self.file_path)
        except Exception as e:
            logger.error(f"替换单元格失败: {e}")
            raise

    def set_headers(self, headers: List[str], sheet_name: str = None) -> None:
        """设置表头（覆盖第一行）"""
        if not self.wb:
            self.load_excel(sheet_name)
        
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        for col_idx, header in enumerate(headers, 1):
            ws.cell(row=1, column=col_idx, value=header)
        
        logger.info(f"设置表头: {headers}")
        self.wb.save(self.file_path)

    def fill_data(self, data: List[Dict], fixed_cols: List[str] = None, sheet_name: str = None) -> None:
        """填充数据，fixed_cols 指定不动列，其他列填充"""
        if not self.wb:
            self.load_excel(sheet_name)
        
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        headers = [cell.value for cell in ws[1] if cell.value]
        if not headers:
            logger.error("无表头，无法填充数据")
            return

        # 当前数据（保留 fixed_cols）
        current_data = self.read_excel(sheet_name=ws.title)
        fixed_values = {col: {} for col in (fixed_cols or [])}
        for idx, row in enumerate(current_data, 2):
            for col in fixed_cols or []:
                if col in row:
                    fixed_values[col][idx] = row[col]

        # 清空数据（保留表头）
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.value = None

        # 填充新数据
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, header in enumerate(headers, 1):
                if header in fixed_cols and row_idx in fixed_values[header]:
                    ws.cell(row=row_idx, column=col_idx, value=fixed_values[header][row_idx])
                else:
                    ws.cell(row=row_idx, column=col_idx, value=row_data.get(header))

        logger.info(f"填充 {len(data)} 行数据，固定列: {fixed_cols}")
        self.wb.save(self.file_path)

    def has_headers(self, expected_headers: List[str], sheet_name: str = None) -> bool:
        """检查表头是否包含所有预期字段"""
        if not self.wb:
            self.load_excel(sheet_name)
        
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        current_headers = [cell.value for cell in ws[1] if cell.value]
        missing = [h for h in expected_headers if h not in current_headers]
        
        if missing:
            logger.warning(f"表头缺少字段: {missing}")
            return False
        logger.info(f"表头验证通过: {current_headers}")
        return True

    def clear_and_fill(self, data: List[Dict], sheet_name: str = None) -> None:
        """清空数据并重新填充（保留表头）"""
        if not self.wb:
            self.load_excel(sheet_name)
        
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        headers = [cell.value for cell in ws[1] if cell.value]
        if not headers:
            logger.error("无表头，无法填充数据")
            return

        # 清空数据
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.value = None

        # 填充新数据
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, header in enumerate(headers, 1):
                ws.cell(row=row_idx, column=col_idx, value=row_data.get(header))

        logger.info(f"清空并填充 {len(data)} 行数据")
        self.wb.save(self.file_path)

    
    def generate_random_sn(self, length: int = 8) -> str:
        """生成一个以 'sn' 开头的随机编号"""
        random_number = random.randint(10000000, 99999999)  # 生成一个 8 位的随机数字
        return f"sn{random_number}"  # 返回 'sn' + 随机数
    

    def replace_cells_with_values(self, fixed_cols: List[str], target_cells: List[Tuple[int, Union[int, str]]], 
                                 data_values: List[any], sheet_name: str = None) -> None:
        """
        加载 Excel 文件，保持 fixed_cols 不动，将 target_cells 的单元格替换为 data_values。
        
        参数：
            fixed_cols: 不动的列名列表（如 ["物料编码"]）
            target_cells: 目标单元格列表，每个元素为 (row, col) 元组，row 从 2 开始，col 可为数字或字母
            data_values: 填充的数据值列表，长度需与 target_cells 匹配
            sheet_name: 工作表名称，可选
        """
        if not self.wb:
            self.load_excel(sheet_name)
        ws = self.ws if sheet_name is None else self.wb[sheet_name]
        headers = [cell.value for cell in ws[1] if cell.value]
        if not headers:
            logger.error("无表头，无法替换数据")
            return

        # 验证参数
        if len(target_cells) != len(data_values):
            logger.error(f"目标单元格数量 ({len(target_cells)}) 与数据值数量 ({len(data_values)}) 不匹配")
            raise ValueError("target_cells 和 data_values 长度必须一致")

        # 确定固定列的索引
        fixed_col_indices = {}
        for idx, header in enumerate(headers, 1):
            if header in fixed_cols:
                fixed_col_indices[header] = idx

        # 读取当前数据以保留固定列
        current_data = self.read_excel(sheet_name=ws.title)
        fixed_values = {col: {} for col in fixed_cols}
        for idx, row in enumerate(current_data, 2):
            for col in fixed_cols:
                if col in row:
                    fixed_values[col][idx] = row[col]

        # 替换目标单元格
        for (row_idx, col), value in zip(target_cells, data_values):
            # 转换为列索引
            if isinstance(col, str):
                col_idx = ord(col.upper()) - ord('A') + 1
            else:
                col_idx = col
            
            # 检查是否为固定列
            header = headers[col_idx - 1] if col_idx <= len(headers) else None
            if header in fixed_cols and row_idx in fixed_values[header]:
                logger.debug(f"跳过固定列 {header} 的单元格 ({row_idx}, {get_column_letter(col_idx)})")
                continue

            # 替换单元格
            ws.cell(row=row_idx, column=col_idx, value=value)
            logger.debug(f"替换单元格 ({row_idx}, {get_column_letter(col_idx)}) 为: {value}")

        # 恢复固定列的值
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_col=len(headers)), 2):
            for col_name, col_idx in fixed_col_indices.items():
                if row_idx in fixed_values[col_name]:
                    ws.cell(row=row_idx, column=col_idx, value=fixed_values[col_name][row_idx])

        # logger.info(f"替换 {len(target_cells)} 个单元格，保留固定列: {fixed_cols}")
        self.wb.save(self.file_path)




if __name__ == "__main__":
    excel_handler =  ExcelHandler('Test/TestFiles/导入收料sn模版.xlsx')
    excel_handler.load_excel()
    random_sn = excel_handler.generate_random_sn()
    excel_handler.replace_cells_with_values(fixed_cols=["物料编码"], target_cells=[(2, 1)], data_values=[random_sn])