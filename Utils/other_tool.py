
from typing import Dict, List, Tuple, TypeVar, Optional
import os, re
from dataclasses import dataclass

K = TypeVar('K')  # 键的类型 支持任意键值类型（例如 str、int 等）
V = TypeVar('V')  # 值的类型



@dataclass
class TestStep:
    key: str
    value: any = ""  # Default value for empty steps


class TransformUtils:

    @staticmethod
    def dict_to_pairs(data: Dict[K, List[V]], name: str = "data") -> List[Tuple[K, V]]:
        """
        将字典转换为键值对元组列表。

        Args:
            data (Dict[K, List[V]]): 输入字典，键映射到值列表。
            name (str, optional): 数据名称，用于日志记录，默认 "data"。

        Returns:
            List[Tuple[K, V]]: 键值对元组列表。

        Example:
            >>> dict_to_pairs({"A": ["1", "2"], "B": ["3"]})
            [("A", "1"), ("A", "2"), ("B", "3")]
        """
        pairs: List[Tuple[K, V]] = []
        try:
            if not data:
                raise ValueError(f"{name} 配置为空，返回空列表")

            for key, values in data.items():
                if not key:
                    continue
                values = values or []  # 处理 None 或空值
                for value in values:
                    pairs.append((key, value))
            return pairs
        except Exception as e:
            raise 

    @staticmethod
    def process_step_key_value(step):
        """
        处理测试步骤的 key 和 value，根据 step_type 返回解析后的键值对。
        """
        key = step.key
        # 去掉step.value去空格处理
        value = step.value if isinstance(step.value, str) else step.value  # Ensuring string value processing

        column_pattern = r"^([\u4e00-\u9fa5a-zA-Z]+)\[(\d+)\]$"

        if key.startswith('['):
            try:
                data = key[1:-1].split(',')
                header = "表头-" + data[0].strip().replace(' ', '')
                row_num = int(data[1].strip())
                return TestStep(key=f"{header},{row_num}", value=value)  # Return TestStep object
            except (IndexError, ValueError) as e:
                raise ValueError(f"错误_{key}", f"解析失败: {e}")
        elif re.match(column_pattern, key):
            key = "表头-" + key
            return TestStep(key=key.strip().replace(' ', ''), value=str(value) if value is not None else "") 
        elif key == "菜单":
            try:
                menu_key, menu_value = str(value).split("-", 1)  # Correcting split logic to split once at the first "-" only
                menu_key = menu_key.strip().replace(' ', '')
                menu_value = menu_value.strip().replace(' ', '')
                return TestStep(key=menu_key, value=menu_value)  # Return TestStep object
            except ValueError as e:
                raise ValueError("错误_菜单", f"解析失败: {e}")
        
        else:
            # 其他情况，保持 key 不变，value 转为字符串
            return TestStep(key=key.strip().replace(' ', ''), value=str(value) if value is not None else "")  # Return TestStep object

        
class FilePathGenerator:
    @staticmethod
    def generate_unique_filepath(directory: str, filename: str) -> Optional[str]:
        """Generate a unique file path"""
        try:
            os.makedirs(directory, exist_ok=True)
            base, ext = os.path.splitext(filename)
            counter = 1
            path = os.path.join(directory, filename)
            while os.path.exists(path):
                path = os.path.join(directory, f"{base} ({counter}){ext}")
                counter += 1
            return path
        except Exception as e:
            raise 
        
    
