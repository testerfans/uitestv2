from bs4 import BeautifulSoup, Comment
from datetime import datetime


class DOMCleaner:
    def __init__(self, html_content):
        self.soup = BeautifulSoup(html_content, 'html.parser')

    def clean(self):
        """提取HTML中的原始设计文本内容，以独立列表形式返回，去除ant-table-body内容"""
        # 移除干扰标签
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


# 示例使用
if __name__ == "__main__":
    html_content = """
    <html>
        <body>
            <div class="menu">
                <ul>
                    <li>X-PIMS</li>
                    <li>X-PIMS备件清单管理</li>
                    <li>备件换件</li>
                    <li>收料通知单</li>
                </ul>
            </div>
            <div class="ant-table-body">
                <table>
                    <tr><td>表格数据1</td></tr>
                    <tr><td>表格数据2</td></tr>
                </table>
            </div>
            <script>console.log("ignore me")</script>
            <div style="display: none;">隐藏内容</div>
            <input placeholder="搜索内容">
        </body>
    </html>
    """

    cleaner = DOMCleaner(html_content)
    result = cleaner.clean()

    # 打印结果
    for text in result:
        print(text)