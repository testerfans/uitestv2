import json
import logging
import os

logger = logging.getLogger(__name__)

class ConfigLoader:
    """
    配置文件加载工具类
    该类负责加载 JSON 格式的配置文件并将配置转换为 Python 字典。
    """

    def load_config(config_path: str = "Config/config.json") -> dict:
        """加载配置文件"""
        
        # 确保传入的 config_path 是字符串类型
        if not isinstance(config_path, str):
            logger.error(f"配置路径不是有效的字符串: {config_path}")
            raise

        # 检查配置文件路径是否存在
        if not os.path.exists(config_path):
            logger.error(f"配置文件 '{config_path}' 不存在")
            raise ValueError(f"配置文件 '{config_path}' 不存在")

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                logger.info(f"加载配置文件成功")
                return json.load(f)  # 返回解析后的配置字典
        except json.JSONDecodeError as e:
            logger.error(f"配置文件 '{config_path}' 的 JSON 格式错误: {e}")
            raise ValueError(f"配置文件 '{config_path}' 的 JSON 格式错误: {e}")
        except Exception as e:
            logger.error(f"加载配置文件 '{config_path}' 失败: {e}")
            raise ValueError(f"加载配置文件 '{config_path}' 失败: {e}")

