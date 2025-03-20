import os
import sys
import logging
from Automation.browser_automation import BrowserAutomation
from Automation.test_automation import TestAutomation
from Utils.logging_utils import LoggingUtils
import asyncio

# 添加脚本目录到 sys.path
script_dir = os.path.abspath(os.path.dirname(__file__))
sys.path.append(script_dir)

# 模块特定日志记录器
logger = logging.getLogger(__name__)

def main():
    # 在 main 中初始化全局日志配置
    LoggingUtils.setup_global_logging()  
    logger.info("程序启动")

    browser_automation = BrowserAutomation()
    browser_automation.setup()
    try:
        test_automation = TestAutomation(browser_automation)
        test_automation.run_automation()
    finally:
        browser_automation.cleanup()
        logger.info("程序结束")

if __name__ == "__main__":
    main()