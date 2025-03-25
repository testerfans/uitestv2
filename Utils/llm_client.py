import json
from abc import ABC, abstractmethod
from openai import OpenAI  # 引入 OpenAI SDK
from Utils.config_loader import ConfigLoader as Config

# LLM 客户端基类
class LLMClient(ABC):
    def __init__(self, base_url, api_key, model, timeout, max_tokens):
        self.base_url = base_url
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_tokens = max_tokens

    @abstractmethod
    def send_request(self, messages):
        """发送请求到 LLM 并返回结果"""
        pass

    def set_message(self, system_prompt, user_prompt):
        """构建与 AI 交互的提示词"""

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]


# DeepSeek 客户端实现（使用 OpenAI SDK） 目前已经实现
class Client(LLMClient):
    def send_request(self, messages):
        # 初始化 DeepSeek 客户端
        client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                stream=False,
                timeout=self.timeout
            )
            content = response.choices[0].message.content.strip()  # 去除首尾空格

            # 去除 Markdown 代码块标记（更健壮的处理）
            if content.startswith("```json"):
                content = content.lstrip("```json").rstrip("```").strip()

            # print(f"Raw Content:\n{content}")  # 打印原始返回内容，方便调试

            # 解析 JSON
            try:
                json_data = json.loads(content)
                return json_data
            except json.JSONDecodeError:
                print("JSON 解析失败，尝试修正格式...")
                fixed_content = content.replace("\n", "").strip()  # 尝试去掉换行
                try:
                    json_data = json.loads(fixed_content)
                    return json_data
                except json.JSONDecodeError:
                    print("最终解析失败，返回 None")
                    return None  # 返回 None 而不是抛出异常

        except Exception as e:
            raise Exception(f"DeepSeek API request failed: {str(e)}")

# class QwenClient(LLMClient):
#     def send_request(self, messages):
#         client = OpenAI(api_key=self.api_key, base_url=self.base_url)






# 示例使用
if __name__ == "__main__":
    pass