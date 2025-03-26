import random
import string
from typing import Optional

def generate_test_data(text: str, type: Optional[str] = None, length: Optional[int] = None) -> str:
    """
    根据输入文本、类型和长度生成测试数据，用于 UI 测试，覆盖普通值、边界值和特殊值。

    Args:
        text (str): 输入的参考文本，用于推导生成规则
        type (Optional[str]): 数据类型（如 'text', 'email', 'phone'），为空则默认 'text'
        length (Optional[int]): 指定生成数据的长度，为空则随机选择

    Returns:
        str: 生成的测试数据
    """
    if not isinstance(text, str):
        raise ValueError("输入 text 必须是字符串")

    # 默认类型为 'text'，如果未提供
    type = type.lower() if type else 'text'
    
    # 默认长度范围（UI 测试常见范围）
    min_length = 0
    max_length = length if length is not None else 255  # 默认最大 255 字符

    # 根据类型定义测试数据生成规则
    if type == 'email':
        test_cases = [
            lambda: f"{''.join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(1, 10)))}@example.com",
            lambda: "",  # 空邮箱
            lambda: "a" * (max_length - 13) + "@toolong.com" if length is None else "a" * length,  # 边界长度
            lambda: "invalid@@email",  # 无效格式
            lambda: "<script>alert('xss')</script>",  # XSS
            lambda: "中文@测试.com",  # 中文
            lambda: f"{text[:5]}@example.com" if text else "test@example.com",  # 基于输入
        ]
    elif type == 'phone':
        test_cases = [
            lambda: f"13{random.randint(0, 9)}{random.randint(10000000, 99999999)}",  # 正常手机号
            lambda: "",  # 空
            lambda: "abc",  # 无效
            lambda: "1" * (max_length if length is None else length),  # 边界长度
            lambda: "139\n12345678",  # 含控制字符
            lambda: text if len(text) == 11 and text.isdigit() else "13912345678",  # 基于输入
        ]
    else:  # 默认 'text'
        test_cases = [
            # 普通值
            lambda: ''.join(random.choice(text) for _ in range(random.randint(1, max(1, len(text))) if length is None else random.randint(1, length))),
            lambda: text + ''.join(random.choices(string.ascii_letters + string.digits, k=5))[:max_length if length is None else length],
            # 边界值
            lambda: "",  # 空
            lambda: "a",  # 单字符
            lambda: " " * (random.randint(1, max_length) if length is None else length),  # 全空格
            lambda: ''.join(random.choices(string.printable, k=max_length if length is None else length)),  # 指定或最大长度

            # 特殊值
            lambda: "<script>alert('xss')</script>"[:max_length if length is None else length],  # XSS
            lambda: "SELECT * FROM users"[:max_length if length is None else length],  # SQL 注入
            lambda: ''.join(random.choices("!@#$%^&*()_+-=[]{}|;:,.<>?", k=random.randint(5, max_length) if length is None else length)),  # 特殊字符
            lambda: "中文测试" + ''.join(random.choices(string.ascii_lowercase, k=3))[:max_length if length is None else length],  # 中文
            lambda: "😊😂" + text[:5][:max_length if length is None else length],  # 表情符号
            lambda: "\n\r\t" + text[:max_length if length is None else length], # 控制字符
        ]

    # 随机选择一种测试数据生成方式
    generator = random.choice(test_cases)
    result = generator()

    # 确保长度符合要求（如果指定了 length）
    if length is not None:
        if len(result) > length:
            result = result[:length]
        elif len(result) < length:
            result += " " * (length - len(result))  # 用空格填充

    return result

# # 测试函数
# def test_generate_test_data():
#     sample_text = "example"
#     print(f"输入文本: {sample_text}")
#     test_configs = [
#         (None, None),        # 默认类型和长度
#         ("text", 10),        # 文本类型，固定长度 10
#         ("email", None),     # 邮箱类型，默认长度
#         ("phone", 11),       # 手机号，固定长度 11
#     ]
    
#     for type, length in test_configs:
#         print(f"\n测试配置: type={type}, length={length}")
#         for _ in range(5):  # 每次生成 5 个样本
#             test_data = generate_test_data(sample_text, type, length)
#             print(f"生成测试数据: {repr(test_data)} (长度: {len(test_data)})")
#             assert length is None or len(test_data) == length, f"长度不匹配: 预期 {length}, 实际 {len(test_data)}"

# if __name__ == "__main__":
#     test_generate_test_data()