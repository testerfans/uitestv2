import json
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional
import importlib.resources as resources
from functools import wraps
from playwright.sync_api import Locator
from Browser.page_manager import PageManager

logger = logging.getLogger(__name__)

class DOMElementAnalyzer:
    """DOM 元素分析器。"""

    def __init__(self, page: PageManager):
        """初始化 DOM 元素分析器。"""
        try:
            self.page = page
            self.elements: List[Dict] = []
            self.log_file = "element_search_log.txt"  # 日志文件路径
        except Exception as e:
            logger.error(f"DOMElementAnalyzer 初始化失败: {e}")
            raise 
    
    def update_page(self, new_page):
        self.page = new_page
        logger.debug(f"更新 DOMElementAnalyzer 的页面到: {new_page.url}")

    def extract_dom_elements(self, page_name: str, menu_levels: Optional[List[str]] = None, 
                            highlight_elements: bool = True, take_screenshots: bool = False, 
                            remove_highlight_after: bool = True) -> List[Dict]:
        """提取页面 DOM 元素并保存为 JSON 文件，返回元素列表，可选择移除高亮。"""
        try:
            with resources.open_text('DomManage', 'buildDomTree.js') as f:
                js_code = f.read()
            elements = self.page.execute_js(js_code, args= {"highlightElements": highlight_elements})

            if not elements or not isinstance(elements, list):
                raise ValueError(f"元素提取结果无效: {elements}")

            elements = [elem for elem in elements if isinstance(elem, dict) and elem is not None]
            if not elements:
                raise ValueError("过滤后元素列表为空")

            directory = os.path.join("DomManage", page_name)
            os.makedirs(directory, exist_ok=True)
            menu_path = f"{'-'.join(f'{k}-{v}' for k, v in menu_levels.items())}_object_model.json" if menu_levels else f"{page_name}_object_model.json"
            file_path = os.path.join(directory, menu_path)

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(elements, f, ensure_ascii=False, indent=2)
            logger.debug(f"元素保存至: {file_path}")

            if take_screenshots:
                screenshot_path = self.page.take_screenshot(prefix=f"{page_name}_{menu_path.replace('.json', '')}")
                if not screenshot_path:
                    raise ValueError("截图保存失败")
            self.page.wait_for_timeout(1500)
            if remove_highlight_after and highlight_elements:
                self.page.execute_js("document.querySelectorAll('[data-test-id]').forEach(elem => elem.style.outline = '');")


            return elements
        except Exception as e:
            # logger.error(f"提取页面 '{page_name}' 元素失败: {e}")
            raise ValueError(f"提取页面 '{page_name}' 元素失败: {e}")

    def extract_elements(self, page_name: str, menu_levels: Optional[List[str]] = None, 
                        highlight_elements: bool = True, take_screenshots: bool = False, 
                        remove_highlight_after: bool = True) -> bool:
        """提取页面元素并保存为 JSON 文件，可选择是否移除高亮。"""
        try:
            self.elements = self.extract_dom_elements(page_name, menu_levels, 
                                                     highlight_elements, take_screenshots, 
                                                     remove_highlight_after)
            return self
        except ValueError as e:
            return False

    @staticmethod
    def extract_elements_decorator():
        """静态装饰器：在方法执行后提取元素并保存，使用 func 的参数。"""
        def decorator(func):
            @wraps(func)
            def wrapper(self, *args, **kwargs):
                xresult = func(self, *args, **kwargs)
                page_name = kwargs.get('page_name')
                menu_levels = kwargs.get('menu_levels', None)
                highlight_elements = kwargs.get('highlight_elements', True)
                take_screenshots = kwargs.get('take_screenshots', False)
                remove_highlight_after = kwargs.get('remove_highlight_after', True)

                try:
                    if hasattr(self, 'analyzer'): #self 是action 对象
                        logger.debug(f"装饰器触发元素提取: page_name='{page_name}', menu_levels={menu_levels}, remove_highlight_after={remove_highlight_after}")
                        # self.page_manager.wait_for_timeout(1000) # 等待页面弹框出现后再开始加载，没有完全等待的话，有些会显示可见，可是应该是不可见的
                        self.analyzer.elements = self.analyzer.extract_dom_elements(
                            page_name, menu_levels, highlight_elements, take_screenshots, remove_highlight_after
                        )
                    else:
                        logger.debug(f"对象 {self.__class__.__name__} 缺少 page 属性，跳过元素提取")
                except Exception as e:
                    # logger.error(f"装饰器提取元素失败: {e}")
                    raise ValueError(f"装饰器提取元素失败: {e}")
                return result
            return wrapper
        return decorator
    
    def find_table_element(self,header_text: str, row_num: int, name=None):
        element = self._find_element_by_text(header_text)
        if not element:
            # logger.error(f"未找到表头 '{header_text}'")
            raise ValueError(f"未找到表头 '{header_text}'")
        column_index = element.get('context', {}).get('columnIndex')
        if column_index is None:
            # logger.error(f"表头 '{header_text}' 缺少 columnIndex")
            raise ValueError(f"表头 '{header_text}' 缺少 columnIndex")
        if name:
             matching_elements = [
            elem for elem in self.elements
            if elem.get('type') == '数据项' and
            # elem.get('context', {}).get('tableId') == element.get('context', {}).get('tableId') and 表头和数据项不是属于一个表格的
            elem.get('context', {}).get('columnIndex') == column_index and
            elem.get('context', {}).get('rowIndex') == row_num and
            elem.get('text', {}) == name and
            elem.get('state', {}).get('isVisible', False)
            ]
        else:
            matching_elements = [
                elem for elem in self.elements
                if elem.get('type') == '数据项' and
                # elem.get('context', {}).get('tableId') == element.get('context', {}).get('tableId') and 表头和数据项不是属于一个表格的
                elem.get('context', {}).get('columnIndex') == column_index and
                elem.get('context', {}).get('rowIndex') == row_num and
                elem.get('state', {}).get('isVisible', False)
            ]
        if not matching_elements:
            # logger.error(f"断言失败: 未找到行 {row_num} 列 '{header_text}' 的可见数据项")
            raise ValueError(f"未找到属于 列： '{header_text}' ，行： {row_num}  的可见数据项")
        if len(matching_elements) > 1:
            raise ValueError(f"找到多个匹配的数据项在 列： '{header_text}' ，行： {row_num}")
        
        action_type = "菜单" if "菜单" in matching_elements[0].get('type', '') else matching_elements[0].get('type', '')
        subtype = "菜单" if "菜单" in matching_elements[0].get('subtype', '') else matching_elements[0].get('subtype', '')
        locator = self._get_element_locator(matching_elements[0])
        text = matching_elements[0].get('text')
        
        return action_type,subtype,locator, text
    

    def find_table_elements_all(self, header_text: str) -> tuple:
        element = self._find_element_by_text(header_text)
        if not element:
            logger.error(f"未找到表头 '{header_text}'")
            raise ValueError(f"未找到表头 '{header_text}'")
        column_index = element.get('context', {}).get('columnIndex')
        if column_index is None:
            logger.error(f"表头 '{header_text}' 缺少 columnIndex")
            raise ValueError(f"表头 '{header_text}' 缺少 columnIndex")
        # 查找所有匹配的可见数据项，不限制 row_num
        matching_elements = [
            elem for elem in self.elements
            if elem.get('type') == '数据项' and
            elem.get('context', {}).get('columnIndex') == column_index and
            elem.get('state', {}).get('isVisible', False)
        ]
        if not matching_elements:
            logger.error(f"未找到列 '{header_text}' 下的任何可见数据项")
            raise ValueError(f"未找到列 '{header_text}' 下的任何可见数据项")
        # 如果有多个元素，返回所有 locator 和 text
        logger.debug(f"找到 {len(matching_elements)} 个匹配元素在列 '{header_text}'")
        action_type = ''
        subtype = ''
        # 返回所有元素的 locator 和 text 列表
        locators = [self._get_element_locator(elem) for elem in matching_elements]
        texts = [elem.get('text') for elem in matching_elements]
        return action_type, subtype, locators, texts

    def _find_element_by_similar_text(self, text: str, elem_type: Optional[str] = None) -> Optional[Dict]:
        try:
            if not self.elements:
                # logger.error("元素列表为空，无法查找")
                raise ValueError("元素列表为空，无法查找")
            logger.debug(f"查找文本 '{text}' 的元素" + (f" (类型: {elem_type})" if elem_type else ""))
            text_normalized = lambda e: (e.get('text', '') or e.get('textContent', '') or '').strip().replace(" ", "")
            matches = [
                elem for elem in self.elements
                if text_normalized(elem).startswith(text + "-") 
                and text_normalized(elem).count("-") == 1  # 限制最多只有一个 "-"
                and (elem.get('type', '') == elem_type if elem_type else True)
            ]

            if not matches:
                element = self._find_element_by_text(text)
                return element
            if len(matches) == 1:
                logger.debug(f"找到唯一元素: {matches[0]}")
                return matches[0]
            visible_matches = [m for m in matches if m.get('state', {}).get('isVisible', False)]
            if not visible_matches:
                # logger.error(f"找到多个文本 '{text}' 的元素，但均不可见")
                self._append_to_file(f"找到多个文本 '{text}' 的元素，但均不可见", matches)
                raise ValueError(f"找到多个文本 '{text}' 的元素，但均不可见")

            if len(visible_matches) == 1:
                logger.debug(f"找到唯一可见元素: {visible_matches[0]}")
                return visible_matches[0]

            # 检查可点击性
            clickable_matches = [m for m in visible_matches if m.get('state', {}).get('isClickable', False)]
            if not clickable_matches:
                # logger.debug(f"找到多个可见元素，但无一可点击，返回第一个可见元素: {visible_matches[0]}")
                self._append_to_file("找到多个可见元素，但无一可点击", visible_matches)
                return visible_matches[0]  # 如果没有可点击的，返回第一个可见的
            if len(clickable_matches) > 1:
                # logger.error(f"找到多个文本 '{text}' 的可见且可点击元素")
                self._append_to_file(f"找到多个文本'{text}'的可见且可点击元素", clickable_matches)
                raise ValueError(f"找到多个文本 '{text}' 的可见且可点击元素")
            
            logger.debug(f"找到唯一可点击元素: {clickable_matches[0]}")
            return clickable_matches[0]
                
                # logger.debug(f"找到唯一可点击元素: {clickable_matches[0]}")
                # return clickable_matches[0]
        except Exception as e:
            # logger.error(f"查找文本 '{text}' 的元素失败: e{e}")
            raise e
            

    def _find_element_by_text(self, text: str, elem_type: Optional[str] = None) -> Optional[Dict]:
        """根据文本查找唯一的元素。
        如果找到一个直接返回，找到多个，看哪个是可见的，返回哪个。
        都不可见，报错。如果有多个可见的，查看哪个是可点击的，有多个报错。
        """
        try:
            if not self.elements:
                # logger.error("元素列表为空，无法查找")
                raise ValueError("元素列表为空，无法查找")
            text = text.strip().replace(" ", "")
            logger.debug(f"查找文本 '{text}' 的元素" + (f" (类型: {elem_type})" if elem_type else ""))
            text_normalized = lambda e: (e.get('text', '') or e.get('textContent', '') or '').strip().replace(" ", "")
            matches = [elem for elem in self.elements 
                       if text_normalized(elem) == text and (elem.get('type', '') == elem_type if elem_type else True)]

            if not matches:
                # logger.error(f"未找到文本 '{text}' 的元素" + (f" (类型: {elem_type})" if elem_type else ""))
                self._append_to_file(f"未找到文本 '{text}' 的元素")
                raise ValueError(f"未找到文本为 '{text}' 的元素")

            if len(matches) == 1:
                logger.debug(f"找到唯一元素: {matches[0]}")
                return matches[0]

            # 检查可见性
            visible_matches = [m for m in matches if m.get('state', {}).get('isVisible', False)]
            if not visible_matches:
                # logger.error(f"找到多个文本 '{text}' 的元素，但均不可见")
                self._append_to_file(f"找到多个文本 '{text}' 的元素，但均不可见", matches)
                raise ValueError(f"找到多个文本 '{text}' 的元素，但均不可见")

            if len(visible_matches) == 1:
                logger.debug(f"找到唯一可见元素: {visible_matches[0]}")
                return visible_matches[0]

            # 检查可点击性
            clickable_matches = [m for m in visible_matches if m.get('state', {}).get('isClickable', False)]
            if not clickable_matches:
                # logger.debug(f"找到多个可见元素，但无一可点击，返回第一个可见元素: {visible_matches[0]}")
                self._append_to_file("找到多个可见元素，但无一可点击", visible_matches)
                return visible_matches[0]  # 如果没有可点击的，返回第一个可见的
            if len(clickable_matches) > 1:
                # logger.error(f"找到多个文本 '{text}' 的可见且可点击元素")
                self._append_to_file("找到多个文本的可见且可点击元素", clickable_matches)
                raise ValueError(f"找到多个文本 '{text}' 的可见且可点击元素")
            
            logger.debug(f"找到唯一可点击元素: {clickable_matches[0]}")
            return clickable_matches[0]

        except Exception as e:
            # logger.error(f"查找文本 '{text}' 的元素失败: {e}")
            raise e
        
    def find_cacel_elements(self):
        texts = ['关闭','取消']
        text_normalized = lambda e: (e.get('text', '') or e.get('textContent', '') or '').strip().replace(" ", "")
        matches = [elem for elem in self.elements if text_normalized(elem) in texts]
        visible_matches = [m for m in matches if m.get('state', {}).get('isVisible', False)]
        if len(visible_matches) == 1 or len(visible_matches) > 1:
            return self._get_element_locator(visible_matches[0])
        else:
            return None


    def _get_element_locator(self, element: Dict) -> Optional[Locator]:
        """根据元素生成 Playwright 定位器，支持 iframe。"""
        try:
            if not element or not isinstance(element, dict):
                # logger.error("无效的元素输入")
                raise ValueError("无效的元素输入")

            element_id = element.get('dataTestId', '')
            if not element_id:
                logger.error(f"元素缺少 dataTestId: {element}")
                raise ValueError(f"元素缺少 dataTestId: {element}")

            selector = f"[data-test-id={element_id}]"
            iframe_id = element.get('context', {}).get('iframeId', '') if element.get('iframe', False) else ''
            iframe_selector = f"#{iframe_id}" if iframe_id else None
            locator = self.page.get_element_locator(selector, iframe_selector)
            logger.debug(f"生成定位器: {selector}" + (f" (iframe: {iframe_selector})" if iframe_selector else ""))
            return locator
        except Exception as e:
            # logger.error(f"生成定位器失败: {e}")
            raise ValueError(f"生成定位器失败: {e}")

    def get_action_info(self, text: str, obscure_select:bool=False):
        """封装获取操作类型和定位器的逻辑。"""
        try:
            if obscure_select:
                element = self._find_element_by_similar_text(text)
            else:
                element = self._find_element_by_text(text)
            action_type = "菜单" if "菜单" in element.get('type', '') else element.get('type', '')
            subtype = "菜单" if "菜单" in element.get('subtype', '') else element.get('subtype', '')
            locator = self._get_element_locator(element)
            states = {
                'readonly': element.get('readonly', False),
                'isVisible': element.get('state', {}).get('isVisible', False),
                'isEditable': element.get('state', {}).get('isEditable', False),
                'isClickable': element.get('state', {}).get('isClickable', False)
            }
            return action_type, subtype, locator, states
        except Exception as e:
            # logger.error(f"获取文本 '{text}' 的操作信息失败: {e}")
            raise e

    def validate_menu_relationship(self, menu_mapping: Dict[str, str]) -> bool:
        """验证一二级菜单是否存在及其层级关系。"""
        try:
            if not self.elements:
                logger.debug("元素列表为空，无法验证菜单关系")
                return False

            logger.debug(f"验证菜单映射: {menu_mapping}")
            element_dict = {elem.get("text", ""): elem for elem in self.elements 
                            if elem.get("type", "") in ["一级菜单", "二级菜单"]}
            for parent_menu, child_menu in menu_mapping.items():
                parent_elem = element_dict.get(parent_menu)
                child_elem = element_dict.get(child_menu)
                if not parent_elem or not child_elem:
                    logger.error(f"菜单 '{parent_menu}' 或子菜单 '{child_menu}' 不存在")
                    raise ValueError(f"菜单 '{parent_menu}' 或子菜单 '{child_menu}' 不存在")
                if parent_elem.get("meta", {}).get('index', '') != child_elem.get("context", {}).get('parentId', ''):
                    logger.error(f"菜单 '{parent_menu}' 和 '{child_menu}' 层级关系不匹配")
                    raise ValueError(f"菜单 '{parent_menu}' 和 '{child_menu}' 层级关系不匹配")
            logger.debug(f"菜单映射 '{menu_mapping}' 验证通过")
            return True
        except Exception as e:
            # logger.error(f"验证菜单关系失败: {e}")
            raise ValueError(f"验证菜单关系失败: {e}")
        
    
    def _append_to_file(self, message: str, elements: list = None) -> None:
        """将消息和元素信息追加写入到文件中"""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                log_entry = {
                    "timestamp": datetime.now().isoformat(),
                    "message": message
                }
                if elements is not None:
                    log_entry["elements"] = elements  # 记录所有匹配元素的信息
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        except Exception as e:
            logger.error(f"写入文件 {self.log_file} 失败: {str(e)}")

    

