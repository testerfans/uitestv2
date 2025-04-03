from bs4 import BeautifulSoup, Comment
import json

class DOMCleaner:
    def __init__(self):
        self.soup = None

    def clean(self,html_content):
        """提取HTML中的原始设计文本内容，以独立列表形式返回，去除ant-table-body内容"""
        # 移除干扰标签
        self.soup = BeautifulSoup(html_content, 'html.parser')
        for tag in self.soup(['script', 'style', 'meta', 'link', 'noscript']):
            tag.decompose()

        # 移除注释
        for comment in self.soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()

        # 移除隐藏元素
        for hidden in self.soup.select('[style*="display: none"], [style*="visibility: hidden"]'):
            hidden.decompose()

        # 移除 ant-table-body 类的内容
        for table_body in self.soup.select('.ant-table-body'):
            table_body.decompose()

        for table_body in self.soup.select('.el-table__body-wrapper'):
            table_body.decompose()

        # 提取原始设计文本
        text_list = []
        processed_texts = set()  # 用于去重

        # 只提取有意义的文本节点
        for element in self.soup.find_all(string=True):
            text = element.strip()
            if (text and len(text) > 1 and
                    not element.parent.name in ['script', 'style', 'meta', 'link', 'noscript'] and
                    text not in processed_texts):
                text_list.append(text)
                processed_texts.add(text)

        # 提取 placeholder 属性
        for tag in self.soup.find_all(placeholder=True):
            placeholder = tag['placeholder'].strip()
            if placeholder and len(placeholder) > 1 and placeholder not in processed_texts:
                text_list.append(placeholder)
                processed_texts.add(placeholder)

        # 按原始顺序返回
        return text_list

    def table_cleaner(self,html_content):
        """
        清洗 HTML 表格，去除多余信息，只保留表头和行列数据。

        Returns:
            str: 清洗后的表格内容（JSON 格式字符串），包含表头和数据行
        """
        self.soup = BeautifulSoup(html_content, 'html.parser')
        # 查找所有表格
        tables = self.soup.select('.el-table,.ant-table',)

        if not tables:
            return json.dumps({"error": "未找到表格"}, ensure_ascii=False)
        else:
            table = tables[len(tables)-1]

        # 初始化结果
        cleaned_tables = []

        # 处理每个表格
        if table:
            # 提取表头
            headers = []
            header_row = table.find('thead')
            if header_row:
                for th in header_row.find_all('th'):
                    cell_content = th.find(class_='cell')
                    header_text = cell_content.get_text(strip=True) if cell_content else th.get_text(strip=True)
                    if header_text:  # 确保表头不为空
                        headers.append(header_text)

            # 提取数据行
            rows = []
            tbody = table.find('tbody')
            if tbody:
                for tr in tbody.find_all('tr'):
                    # 检查是否为隐藏行
                    if tr.get('aria-hidden') == 'true':  # 剔除 aria-hidden="true"
                        continue
                    if 'display: none' in tr.get('style', ''):  # 剔除 style="display: none"
                        continue
                    if 'hidden' in tr.get('class', []):  # 剔除 class 中包含 "hidden" 的行
                        continue
                    row = []
                    for td in tr.find_all('td'):
                        cell_content = td.find(class_='cell')
                        if cell_content:
                            # 优先提取最内层的文本内容，忽略加密图标等
                            inner_span = cell_content.find('span', recursive=True)
                            cell_text = inner_span.get_text(strip=True) if inner_span else cell_content.get_text(strip=True)
                        else:
                            cell_text = td.get_text(strip=True)
                        row.append(cell_text)
                    if row:  # 确保行不为空
                        rows.append(row)

            # 仅当表头和数据行都存在时才添加
            if headers and rows:
                cleaned_table = {
                    "headers": headers,
                    "rows": rows
                }
                cleaned_tables.append(cleaned_table)

        # 如果没有有效表格，返回错误
        if not cleaned_tables:
            return json.dumps({"error": "未找到有效的表头或数据行"}, ensure_ascii=False)

        # 如果只有一个表格，返回单个对象；否则返回列表
        return json.dumps(cleaned_tables[0] if len(cleaned_tables) == 1 else cleaned_tables, ensure_ascii=False)

    def page_object_cleaner(self,json_file_path):
        """
            清洗 JSON 数据，保留对 UI 自动化断言有用的关键内容，并重组表格。

            Args:
                input_json (list): 输入的原始 JSON 数据（元素列表）

            Returns:
                dict: 清洗后的 JSON 数据，包含 "elements" 键
            """
        with open(json_file_path, "r", encoding="utf-8") as f:
            input_json = json.load(f)
        # 初始化结果
        cleaned_data = {"elements": []}

        # 用于存储表格数据的临时字典
        tables = {}

        # 遍历输入 JSON，清洗并提取关键字段
        for item in input_json:
            # 保留的关键字段
            cleaned_item = {
                "tagName": item.get("tagName"),
                "type": item.get("type"),
                "text": item.get("text"),
                "state": {
                    "isVisible": item["state"].get("isVisible"),
                    "isClickable": item["state"].get("isClickable"),
                    "isEditable": item["state"].get("isEditable")
                }
            }

            # 如果有 context，保留相关字段
            if "context" in item and item["context"]:
                cleaned_item["context"] = {}
                if "tableId" in item["context"]:
                    cleaned_item["context"]["tableId"] = item["context"]["tableId"]
                if "parentId" in item["context"]:
                    cleaned_item["context"]["parentId"] = item["context"]["parentId"]
                if "columnIndex" in item["context"]:
                    cleaned_item["context"]["columnIndex"] = item["context"]["columnIndex"]
                if "rowIndex" in item["context"]:
                    cleaned_item["context"]["rowIndex"] = item["context"]["rowIndex"]

            # 处理表格相关元素
            if item["type"] == "表格" and "tableId" in item["context"]:
                table_id = item["context"]["tableId"]
                if table_id not in tables:
                    tables[table_id] = {"headers": [], "rows": []}
                cleaned_data["elements"].append(cleaned_item)

            elif item["type"] == "表头" and "tableId" in item["context"]:
                table_id = item["context"]["tableId"]
                if table_id in tables:
                    header_text = item["text"].replace("表头-", "")  # 去掉 "表头-" 前缀
                    tables[table_id]["headers"].append(header_text)

            elif item["type"] == "数据项" and "tableId" in item["context"]:
                table_id = item["context"]["tableId"]
                if table_id in tables:
                    row_idx = item["context"]["rowIndex"]
                    col_idx = item["context"]["columnIndex"]
                    # 确保 rows 中有足够的行
                    while len(tables[table_id]["rows"]) <= row_idx - 1:
                        tables[table_id]["rows"].append([])
                    # 确保每行有足够的列
                    while len(tables[table_id]["rows"][row_idx - 1]) <= col_idx - 1:
                        tables[table_id]["rows"][row_idx - 1].append("")
                    tables[table_id]["rows"][row_idx - 1][col_idx - 1] = item["text"]

            else:
                # 非表格元素直接添加
                cleaned_data["elements"].append(cleaned_item)

        # 将表格数据附加到对应的表格元素
        for element in cleaned_data["elements"]:
            if element["type"] == "表格" and "context" in element:
                table_id = element["context"]["tableId"]
                if table_id in tables and tables[table_id]["rows"]:  # 仅附加有数据的表格
                    element["table"] = tables[table_id]

        return cleaned_data

# 示例使用
if __name__ == "__main__":
    sample_content_1 = """
    <div class="ant-table ant-table-fixed-column ant-table-scroll-horizontal ant-table-has-fix-left ant-table-has-fix-right ant-table-small"><!----><div class="ant-table-container"><div class="ant-table-content" style="overflow: auto hidden;"><table style="width: 1300px; min-width: 100%; table-layout: fixed;"><colgroup><col style="width: 150px;"><col style="width: 220px;"><col style="width: 150px;"><col style="width: 220px;"><col style="width: 140px;"><col style="width: 140px;"><col style="width: 280px;"></colgroup><thead class="ant-table-thead"><tr><th class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" colstart="0" colend="0" style="position: sticky; left: 0px;"><!---->实例名称<!----></th><th class="ant-table-cell" colstart="1" colend="1"><!---->责任部门<!----></th><th class="ant-table-cell" colstart="2" colend="2"><!---->责任人<!----></th><th class="ant-table-cell" colstart="3" colend="3"><!---->更新时间<!----></th><th class="ant-table-cell" colstart="4" colend="4"><!---->更新人<!----></th><th class="ant-table-cell" colstart="5" colend="5"><!---->启用<!----></th><th class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" colstart="6" colend="6" style="position: sticky; right: 0px;"><!---->操作<!----></th></tr></thead><tbody class="ant-table-tbody"><tr aria-hidden="true" class="ant-table-measure-row" style="height: 0px; font-size: 0px;"><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td><td style="padding: 0px; border: 0px; height: 0px;"><div style="height: 0px; overflow: hidden;">&nbsp;</div></td></tr><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->CDOA-二手1<!----></td><td class="ant-table-cell"><!---->述职产品组<!----></td><td class="ant-table-cell"><!---->王晓晴<!----></td><td class="ant-table-cell"><!---->2025-01-06 11:37:25<!----></td><td class="ant-table-cell"><!---->wangxiaoqing<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->客服工作台质检<!----></td><td class="ant-table-cell"><!---->前台项目部经理<!----></td><td class="ant-table-cell"><!---->周展博<!----></td><td class="ant-table-cell"><!---->2024-07-09 13:25:42<!----></td><td class="ant-table-cell"><!---->wanglei1<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->外呼调研<!----></td><td class="ant-table-cell"><!---->总裁室<!----></td><td class="ant-table-cell"><!---->周展博<!----></td><td class="ant-table-cell"><!---->2024-05-24 10:49:52<!----></td><td class="ant-table-cell"><!---->张敬辉<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->mvs邀评<!----></td><td class="ant-table-cell"><!---->总裁室<!----></td><td class="ant-table-cell"><!---->周展博<!----></td><td class="ant-table-cell"><!---->2024-05-24 14:51:26<!----></td><td class="ant-table-cell"><!---->孙志松<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->mvs质检<!----></td><td class="ant-table-cell"><!---->前台项目部经理<!----></td><td class="ant-table-cell"><!---->周展博<!----></td><td class="ant-table-cell"><!---->2024-05-24 10:44:15<!----></td><td class="ant-table-cell"><!---->张敬辉<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->badcase<!----></td><td class="ant-table-cell"><!---->总裁室<!----></td><td class="ant-table-cell"><!---->周展博<!----></td><td class="ant-table-cell"><!---->2024-03-05 16:28:25<!----></td><td class="ant-table-cell"><!---->zhouzhanbo<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->工艺分析室<!----></td><td class="ant-table-cell"><!---->总裁室<!----></td><td class="ant-table-cell"><!---->钟宝良<!----></td><td class="ant-table-cell"><!---->2024-05-24 10:41:50<!----></td><td class="ant-table-cell"><!---->张敬辉<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->刘滨浩的测试实例2<!----></td><td class="ant-table-cell"><!---->研发中心<!----></td><td class="ant-table-cell"><!---->张晓林<!----></td><td class="ant-table-cell"><!---->2023-12-01 16:34:47<!----></td><td class="ant-table-cell"><!---->liubinhao<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->what<!----></td><td class="ant-table-cell"><!---->研发部<!----></td><td class="ant-table-cell"><!---->李庭轩<!----></td><td class="ant-table-cell"><!---->2023-08-07 18:07:23<!----></td><td class="ant-table-cell"><!---->gairunfeng<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----><tr class="ant-table-row ant-table-row-level-0"><td class="ant-table-cell ant-table-cell-fix-left ant-table-cell-fix-left-last" style="position: sticky; left: 0px;"><!---->8934俄UI<!----></td><td class="ant-table-cell"><!---->总裁室<!----></td><td class="ant-table-cell"><!---->张奥<!----></td><td class="ant-table-cell"><!---->2023-05-19 18:59:51<!----></td><td class="ant-table-cell"><!---->范雪成<!----></td><td class="ant-table-cell"><!----><button storeid="$store_501" config="[object Object]" type="button" role="switch" aria-checked="true" class="ant-switch-checked ant-switch" style="margin-right: 8px;"><div class="ant-switch-handle"><!----></div><span class="ant-switch-inner"><!----></span></button><!----></td><td class="ant-table-cell ant-table-cell-fix-right ant-table-cell-fix-right-first" style="position: sticky; right: 0px;"><!----><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置属性</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">配置用户</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">编辑</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">操作记录</a><a type="link" storeid="$store_501" config="[object Object]" style="margin-right: 8px;">详情</a><!----></td></tr><!----></tbody><tfoot class="ant-table-summary"><!----></tfoot></table></div></div><!----></div>
    """
    sample_content = """
        <div data-v-a165ec42="" class="el-table mt16 no-resize el-table--fit el-table--border el-table--enable-row-hover el-table--enable-row-transition el-table--mini"><div class="hidden-columns"><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div><div data-v-a165ec42=""></div></div><div class="el-table__header-wrapper"><table cellspacing="0" cellpadding="0" border="0" class="el-table__header" style="width: 1639px;"><colgroup><col name="el-table_4_column_36" width="149"><col name="el-table_4_column_37" width="149"><col name="el-table_4_column_38" width="149"><col name="el-table_4_column_39" width="149"><col name="el-table_4_column_40" width="149"><col name="el-table_4_column_41" width="149"><col name="el-table_4_column_42" width="149"><col name="el-table_4_column_43" width="149"><col name="el-table_4_column_44" width="149"><col name="el-table_4_column_45" width="149"><col name="el-table_4_column_46" width="149"></colgroup><thead class=""><tr class=""><th colspan="1" rowspan="1" class="el-table_4_column_36  is-center   is-leaf el-table__cell"><div class="cell">风控人员</div></th><th colspan="1" rowspan="1" class="el-table_4_column_37  is-center   is-leaf el-table__cell"><div class="cell">对方号码</div></th><th colspan="1" rowspan="1" class="el-table_4_column_38  is-center   is-leaf el-table__cell"><div class="cell">客户名称</div></th><th colspan="1" rowspan="1" class="el-table_4_column_39  is-center   is-leaf el-table__cell"><div class="cell">通话方式</div></th><th colspan="1" rowspan="1" class="el-table_4_column_40  is-center   is-leaf el-table__cell"><div class="cell">拨打方式</div></th><th colspan="1" rowspan="1" class="el-table_4_column_41  is-center   is-leaf el-table__cell"><div class="cell">是否接通</div></th><th colspan="1" rowspan="1" class="el-table_4_column_42  is-center   is-leaf el-table__cell"><div class="cell">通话起始时间</div></th><th colspan="1" rowspan="1" class="el-table_4_column_43  is-center   is-leaf el-table__cell"><div class="cell">通话结束时间</div></th><th colspan="1" rowspan="1" class="el-table_4_column_44  is-center   is-leaf el-table__cell"><div class="cell">通话时长</div></th><th colspan="1" rowspan="1" class="el-table_4_column_45  is-center   is-leaf el-table__cell"><div class="cell">录音文件大小</div></th><th colspan="1" rowspan="1" class="el-table_4_column_46  is-center   is-leaf el-table__cell"><div class="cell">通话录音</div></th></tr></thead></table></div><div class="el-table__body-wrapper is-scrolling-none"><table cellspacing="0" cellpadding="0" border="0" class="el-table__body" style="width: 1639px;"><colgroup><col name="el-table_4_column_36" width="149"><col name="el-table_4_column_37" width="149"><col name="el-table_4_column_38" width="149"><col name="el-table_4_column_39" width="149"><col name="el-table_4_column_40" width="149"><col name="el-table_4_column_41" width="149"><col name="el-table_4_column_42" width="149"><col name="el-table_4_column_43" width="149"><col name="el-table_4_column_44" width="149"><col name="el-table_4_column_45" width="149"><col name="el-table_4_column_46" width="149"></colgroup><tbody><tr class="el-table__row"><td rowspan="1" colspan="1" class="el-table_4_column_36 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">赵亮</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_37 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="" data-encry-flag="true" style="display: none;">_--_1fwijU0Co_--_189******31_--_</span><span data-v-a165ec42="" data-encry-show-flag="true"><span data-encryptor-id="1fwijU0Co" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                            <span class="encryptor-1fwijU0Co" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">189******31</span>
                            <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                                <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                            </i>
                        </span></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_38 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42=""><span data-v-a165ec42="" class="link-span"></span></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_39 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">去电</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_40 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">固话</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_41 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">未接通</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_42 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">2024-05-13 20:02:43</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_43 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">2024-05-13 20:02:53</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_44 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42=""><span data-v-a165ec42="">0秒</span></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_45 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42=""></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_46 is-center  el-table__cell"><div class="cell"><div data-v-a165ec42=""><!----> <!----></div></div></td></tr><tr class="el-table__row"><td rowspan="1" colspan="1" class="el-table_4_column_36 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">赵亮</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_37 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="" data-encry-flag="true" style="display: none;">_--_1Y851OmDh_--_155******15_--_</span><span data-v-a165ec42="" data-encry-show-flag="true"><span data-encryptor-id="1Y851OmDh" data-encryptor-flag="false" style="position:relative;display: inline-flex;align-items: center;white-space:nowrap;line-height: initial;width: 100%;">
                            <span class="encryptor-1Y851OmDh" style="white-space:wrap;overflow-wrap: break-word; max-width:calc(100% - 16px);">155******15</span>
                            <i style="width: 16px;height: 16px;display: inline-block; cursor: pointer;" onclick="encryptorPhoneClick(event)">
                                <!--?xml version="1.0" standalone="no"?--><svg class="icon-encryptor" width="16px" height="16.00px" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg"><path fill="#e0620d" d="M221.041778 915.057778a79.104 79.104 0 0 1-78.848-78.848V520.817778a79.018667 79.018667 0 0 1 78.848-78.762667h50.830222v-96.711111a231.537778 231.537778 0 0 1 463.047111 0h-57.400889a174.165333 174.165333 0 1 0-348.302222 0v96.711111h475.904a78.563556 78.563556 0 0 1 78.819556 78.762667V836.266667a80.270222 80.270222 0 0 1-79.644445 78.848z m-21.560889-394.24V836.266667a21.589333 21.589333 0 0 0 21.560889 21.475555h584.106666a21.532444 21.532444 0 0 0 21.475556-21.475555V520.817778a21.532444 21.532444 0 0 0-21.475556-21.475556H221.041778a21.589333 21.589333 0 0 0-21.560889 21.475556z m272.355555 186.396444v-78.108444a37.774222 37.774222 0 0 1 38.058667-37.973334 37.290667 37.290667 0 0 1 37.973333 37.973334v78.848a38.599111 38.599111 0 0 1-37.973333 37.233778 37.831111 37.831111 0 0 1-38.030222-37.973334z"></path></svg>
                            </i>
                        </span></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_38 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42=""><span data-v-a165ec42="" class="link-span"></span></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_39 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">去电</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_40 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">固话</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_41 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">接通</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_42 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">2024-05-13 16:49:52</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_43 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">2024-05-13 16:51:17</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_44 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42=""><span data-v-a165ec42="">56秒</span></span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_45 is-center  el-table__cell"><div class="cell"><span data-v-a165ec42="">55.07KB</span></div></td><td rowspan="1" colspan="1" class="el-table_4_column_46 is-center  el-table__cell"><div class="cell"><div data-v-a165ec42=""><button data-v-a165ec42="" type="button" class="el-button el-button--text"><!----><!----><span>播放</span></button> <button data-v-a165ec42="" type="button" class="el-button el-button--text"><!----><!----><span>下载</span></button></div></div></td></tr></tbody></table></div></div>
    """

    cleaner = DOMCleaner()
    # 调用 table_cleaner
    cleaned_result = cleaner.table_cleaner(sample_content)
    json_file_path = "C:\\Users\EDY\Desktop\\ui_test_2.0\DomManage\X-PIMS\X-PIMS_object_model.json"
    cleaned_json_result = cleaner.page_object_cleaner(json_file_path)
    print(json.dumps(cleaned_json_result,ensure_ascii=False))