import os
import sys
import logging
from Test.TestExecute.automation import Automation

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

# 配置根日志记录器，确保所有模块都能输出
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.FileHandler('automation.log', encoding='utf-8')  # File output
    ]
)

logger = logging.getLogger(__name__)  # 获取当前模块的 logger


def main():

    logger.info("程序启动")
    automation = Automation()
    automation.setup() # 登录权限系统
    try:
        automation.run_automation()  # 根据配置的菜单和并发数进行自动化测试
    finally:
        automation.cleanup()
        logger.info("程序结束")

if __name__ == "__main__":
    main()