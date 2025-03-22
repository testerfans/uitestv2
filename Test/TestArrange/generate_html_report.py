import logging
import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader

logger = logging.getLogger(__name__)

class GenerateReport:


    def __init__(self, system_name:str, results: str):
        self.system_name = system_name
        self.results = results


    def generate_html_report(self, start_time: datetime, end_time: datetime) -> None:
            """使用 Jinja2 生成 HTML 测试报告"""
            env = Environment(loader=FileSystemLoader("Templates"))  
            template = env.get_template("report_template.html")
            
            total = len(self.results)
            passed = sum(1 for r in self.results if r["status"] == "Pass")
            failed = sum(1 for r in self.results if r["status"] == "Fail")
            
            report_data = {
                "system_name": self.system_name,
                "start_time": start_time.strftime('%Y-%m-%d %H:%M:%S'),
                "end_time": end_time.strftime('%Y-%m-%d %H:%M:%S'),
                "total": total,
                "passed": passed,
                "failed": failed,
                "results": self.results
            }
            
            html_content = template.render(**report_data)
            report_dir = f"Reports/{self.system_name}"
            os.makedirs(report_dir, exist_ok=True)
            report_file = f"{report_dir}/TestReport_{start_time.strftime('%Y%m%d_%H%M%S')}.html"
            with open(report_file, "w", encoding="utf-8") as f:
                f.write(html_content)
            logger.info(f"HTML 报告生成: {report_file}")