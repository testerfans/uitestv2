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

    # 读取环境变量
    BASE_URL = os.getenv("BASE_URL")
    MODEL = os.getenv("MODEL")
    OPEN_API_KEY = os.getenv("OPEN_API_KEY")
    TIMEOUT = int(os.getenv("TIMEOUT", 30))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", 4096))
    ASSERT_DETAIL = os.getenv("ASSERT_DETAIL", "false").lower() == "true"
    SYSTEM_WANT_TO_TEST = os.getenv("SYSTEM_WANT_TO_TEST", "")
    PROJECT_ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    @classmethod
    def validate(cls):
        """验证配置是否完整"""
        required = ["BASE_URL", "MODEL", "OPEN_API_KEY"]
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            raise ValueError(f"Missing required config: {missing}")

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


if __name__ == "__main__":
    # 运行配置验证
    config = Config()

    print(config.get_system_name())
    print(config.get_url())
    print(config.get_account())
    print(config.get_password())
    print(config.get_priority())
    print(config.get_test_type())
    print(config.get_concurrency())
    print(config.get_menu_list())

