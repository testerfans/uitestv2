from  llm_client import Client
from config_loader import LLMConfig
from DomManage.dom_cleaner import DOMCleaner
import json
# AIChecker 类使用抽象的 LLMClient
class AIChecker:
    def __init__(self):
        self.llm_config = LLMConfig()
        self.base_url = self.llm_config.get_base_url()
        self.model = self.llm_config.get_model()
        self.api_key = self.llm_config.get_api_key()
        self.timeout = self.llm_config.get_timeout()
        self.max_tokens = self.llm_config.get_max_tokens()
        self.model_type = self.llm_config.get_model_type()
        self.llm_client = Client(self.base_url, self.api_key, self.model, self.timeout, self.max_tokens)
        self.cleaner = DOMCleaner()

    def build_prompt(self, page_name, cleaned_dom):
        """构建与 AI 交互的提示词"""
        system_prompt = """
        你是一个高级网页内容检查工具，旨在帮助开发者识别HTML内容中的问题。你的任务是分析提供的已清洗HTML DOM内容和页面名称，然后检查以下问题：
        - 拼写错误（中文、英文或其他语言）。
        - 标点符号误用（例如，全角/半角标点符号错误，句号后缺少空格）。
        - 一致性问题（例如，术语或格式不一致）。
        - 语义推理错误（例如，上下文语义不合理的错别字或用词不当）。
        - 敏感词错误（例如，侮辱性或不适当的词语）。

        指令：
        1. 输入：你将收到一个包含"page_name"（字符串）和"cleaned_dom"（包含HTML内容的字符串）的JSON对象。
        2. 输出：返回一个列出所有识别问题的JSON对象。对于每个问题，包括：
           - "page_name"：页面名称。
           - "content"：分析的文本内容。
           - "issue_type"：问题类型（例如，"拼写", "标点符号", "一致性问题", "语义推理错误", "敏感词错误"）。
           - "severity"：问题严重程度（"建议", "警告", "错误"）。
           - "description"：问题的详细中文解释。
           - "suggestion"（可选）：如果适用，提供中文的修复建议。
        3. 如果未发现问题，请在"issues"字段中返回空数组。
        4. 高效处理内容，仅关注静态文本，忽略任何占位符或动态标记。
        5. 特殊规则：
           - 所有描述和建议必须用中文提供。
           - 检查时，忽略术语"新 建"（新建/创建）、"重 置"（重置）和"查 询"（查询）中的空格。将它们视为与"新建"、"重置"和"查询"相同。
           - 不要报告未识别的英文缩写（例如，专有名词或技术术语如"X-PIMS"）的问题。
           - 不要报告姓名（包括中文姓名和拼音姓名）的问题。例如，"wuyue"、"张家辉"、"王佳辉"、"张金秋"、"李雷"等应被视为合法内容。
           - 对于非常用内容或可能是行业术语的内容，仅进行可能的错别字检查，不进行其他检查。
           - 全角、半角和空格检查要求更加严谨，避免错误。例如：
             - 中文文本中必须使用全角标点符号（如“。”、“，”），不能使用半角标点符号（如“.”、“,”）。
             - 英文文本中必须使用半角标点符号（如“.”、“,”），不能使用全角标点符号（如“。”、“，”）。
             - 标点符号后必须有一个空格（英文）或不加空格（中文）。
           - 对于语义推理错误，结合上下文进行判断。例如：
             - 如果文本中出现“刃舞编号”，但上下文明显与“任务编号”相关，则判断为语义推理错误。
             - 如果文本中出现“项止”，但上下文明显与“项目”相关，则判断为语义推理错误。
             - 如果文本中出现“同志”，但上下文明显与“通知”或“公告”相关，则判断为语义推理错误。
           - 对于敏感词错误，检查文本中是否包含侮辱性或不适当的词语（例如，“大傻逼”、“操你妈”、“二逼”等）。
           - 在任何情况下都不要修改cleaned_dom输入中的任何内容。
           - 不要虚构或生成不存在于提供的cleaned_dom中的内容问题。
        6. 严重程度分类：
           - "错误"：严重影响功能或理解的问题，包括：
             - 中文错别字（例如，"项母"应为"项目"）。
             - 英文拼写错误（例如，"proejct"应为"project"）。
             - 语义推理错误（例如，“刃舞编号”应为“任务编号”，明显不符合常规用法的）。
             - 敏感词错误（例如：大傻逼、操你妈、二逼等侮辱性词语）。
           - "警告"：可能导致混淆或不一致的问题，包括：
             - 术语不一致（例如，"登录"和"登陆"混用）。
             - 语义模糊（例如，"创建时间"在上下文中可能意味着创建时间或截止时间）。
             - 用词不当（例如，在非正式场合使用“同志”，句子中的组词不正确，不符合常规用法）。
           - "建议"：可选的改进建议，包括：
             - 轻微的一致性调整（例如，建议统一使用"用户"而不是"使用者"）。
             - 标点符号错误（例如，在中文文本中使用半角"."而不是全角"。"，关键位置缺少标点符号）。
        """
        system_prompt += """
        - 额外要求：
          1. 只需要根据提示内容返回JSON结构数据
          2. 不需要返回额外的解释信息。
          3. 如果一定需要解释信息，可在返回结果中增加"more_info":"更多信息"
        """

        user_prompt = json.dumps({"page_name": page_name, "cleaned_dom": cleaned_dom})
        return system_prompt,user_prompt
    def check_content(self, page_name, html_content):
        """调用 AI 检查内容"""
        # 清洗 DOM
        cleaned_dom = self.cleaner.clean(html_content)
        # 组装提示词
        system_prompt,user_prompt = self.build_prompt(page_name, cleaned_dom)
        # 组装AI交互消息
        messages = self.llm_client.set_message(system_prompt, user_prompt)
        return self.llm_client.send_request(messages)


if __name__ == "__main__":
    # 示例 HTML 内容
    checker = AIChecker()
    result = checker.check_content("test_page", "<html><body>Hello, World!你是一个大傻逼。我是一位工程室，我要建造一栋大楼</body></html>")
    print(result)