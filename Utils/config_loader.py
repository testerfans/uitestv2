import json
import logging
import os
from dotenv import load_dotenv

# 配置日志
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 加载环境变量
load_dotenv()


class ConfigLoader:
    """
    配置文件加载工具类
    该类负责加载 JSON 格式的配置文件并将配置转换为 Python 字典。
    """
    # 设置默认值
    DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    DEFAULT_MODEL = "qwen-max"
    DEFAULT_OPEN_API_KEY = "sk-3aee3180e9b242119ca7e0fbbe1055f5"
    DEFAULT_TIMEOUT = 30
    DEFAULT_MAX_TOKENS = 4096

    # 读取环境变量
    ASSERT_DETAIL = os.getenv("ASSERT_DETAIL", "false").lower() == "true"
    SYSTEM_WANT_TO_TEST = os.getenv("SYSTEM_WANT_TO_TEST", "")
    PROJECT_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    AGENTS_LLM_CONFIG_FILE  = os.getenv("AGENTS_LLM_CONFIG_FILE", "agents_llm_config.json")
    AGENTS_LLM_CONFIG_FILE_REF_KEY = os.getenv("AGENTS_LLM_CONFIG_FILE_REF_KEY", "qwen")
    TRACE = os.getenv("TRACE", "false").lower() == "true"

    @staticmethod
    def load_config(config_name: str) -> dict:
        """加载 JSON 配置文件"""
        if not isinstance(config_name, str):
            logger.error(f"配置文件名必须是字符串类型: {config_name}")
            raise TypeError("配置文件名必须是字符串类型")

        config_path = os.path.join(ConfigLoader.PROJECT_ROOT_DIR, "Config", config_name)

        if not os.path.exists(config_path):
            logger.error(f"配置文件 '{config_path}' 不存在")
            raise FileNotFoundError(f"配置文件 '{config_path}' 不存在")

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)
                logger.info(f"成功加载配置文件: {config_path}")
                return config_data
        except json.JSONDecodeError as e:
            logger.error(f"配置文件 '{config_path}' 的 JSON 格式错误: {e}")
            raise ValueError(f"配置文件 '{config_path}' 的 JSON 格式错误: {e}")
        except Exception as e:
            logger.error(f"加载配置文件 '{config_path}' 失败: {e}")
            raise ValueError(f"加载配置文件 '{config_path}' 失败: {e}")


class Config:

    def __init__(self):
        self.config = ConfigLoader.load_config(ConfigLoader.SYSTEM_WANT_TO_TEST)
    def get_system_name(self):
        system_name = self.config.get("测试系统", {}).get("系统名称", "default")
        return system_name

    def get_menu_list(self):
        menu_list = self.config.get("测试系统", {}).get("菜单", {})
        return menu_list

    def get_url(self):
        url = self.config.get("URL", "")
        return  url

    def get_account(self):
        user_name = self.config.get("账号", "")
        return  user_name

    def get_password(self):
        password = self.config.get("密码", "")
        return  password
    

    # 获取并发数
    def get_concurrency(self):
        concurrency = self.config.get("并发数", 1)
        return concurrency

    # 获取优先级
    def get_priority(self):
        priority =  [p.lower() for p in self.config.get("测试用例执行", {}).get("优先级", "").split(",")] \
            if self.config.get("测试用例执行", {}).get("优先级", "") else []
        return priority

    def get_test_type(self):
        test_type = self.config.get("测试用例执行", {}).get("测试类型", "")
        return test_type

    def get_test_excel(self):
        test_excels = self.config.get("测试用例执行", {}).get("测试文件", "")
        return  test_excels

    def get_retry_count(self):
        retry_count = self.config.get("测试用例执行", {}).get("重试次数", "")
        return retry_count

class LLMConfig:

    def __init__(self):
        self.config = ConfigLoader.load_config(ConfigLoader.AGENTS_LLM_CONFIG_FILE)
        self.ref_key = ConfigLoader.AGENTS_LLM_CONFIG_FILE_REF_KEY

        if self.ref_key not in self.config:
            logger.error("AGENTS_LLM_CONFIG_FILE_REF_KEY 未配置或配置不正确")
            raise ValueError("AGENTS_LLM_CONFIG_FILE_REF_KEY 未配置或配置不正确")

    def get_base_url(self):
        base_url = self.config.get(self.ref_key, {}).get("model_base_url", ConfigLoader.DEFAULT_BASE_URL)
        return base_url

    def get_model(self):
        model = self.config.get(self.ref_key, {}).get("model_name", ConfigLoader.DEFAULT_MODEL)
        return model

    def get_model_type(self):
        model_type = self.config.get(self.ref_key, {}).get("model_api_type", "")
        return model_type

    def get_api_key(self):
        api_key = self.config.get(self.ref_key, {}).get("model_api_key", ConfigLoader.DEFAULT_OPEN_API_KEY)
        return api_key

    def get_timeout(self):
        timeout = self.config.get(self.ref_key, {}).get("model_timeout", ConfigLoader.DEFAULT_TIMEOUT)
        return timeout

    def get_max_tokens(self):
        max_tokens = self.config.get(self.ref_key, {}).get("model_max_tokens", ConfigLoader.DEFAULT_MAX_TOKENS)
        return max_tokens



if __name__ == "__main__":
    # 运行配置验证
    llm_config = LLMConfig()

    print(llm_config.get_base_url())
    print(llm_config.get_model())
    print(llm_config.get_api_key())
    print(llm_config.get_timeout())
    print(llm_config.get_max_tokens())
    print(llm_config.get_model_type())

