import os
import sys
import logging
from Automation.test_automation import TestAutomation

# 添加脚本目录到 sys.path
script_dir = os.path.abspath(os.path.dirname(__file__))
sys.path.append(script_dir)

# 模块特定日志记录器
logger = logging.getLogger(__name__)

def main():
 
    test_automation = TestAutomation()  
    test_automation.run_automation()
    

if __name__ == "__main__":
    main()