import json
import logging
import os
from typing import Optional, Dict, List, Any, Literal
import importlib.resources as resources
from playwright.sync_api import Locator
from Browser.page_manager import PageManager 

# 设置日志记录器
logger = logging.getLogger(__name__)

# 希望在类 PageManager 前的注释中列出该类的所有方法，并描述每个方法的作用
class Action:
    """Action 类 - 基于 PageManager 的页面操作类，提供元素提取、查找和交互功能。"""

    def __init__(self, playwright_page: PageManager):
        """初始化 Action 实例，获取当前页面对象 page_manager"""
        self.page_manager: PageManager = playwright_page
        self.elements = []  # 存储提取的元素

    def extract_elements(self, system_name: str, menu_levels: List[str] = None, highlight_elements: bool = True, take_screenshots: bool = False) -> None:
        """根据实际代码重新生成注释。

        Args:
            system_name (str): 系统名称，用于创建存储目录。
            menu_levels (List[str]): 菜单层级列表，例如 ["一级菜单", "二级菜单", "三级菜单"]。
            highlight_elements (bool): 是否高亮显示元素，默认 True。
            take_screenshots (bool): 是否截图，默认 False。
        """
        try:
            self.page_manager.wait_for_load('networkidle')
            with resources.open_text('DomManage', 'buildDomTree.js') as f:
                js_code = f.read()
            self.elements = self.page_manager.execute_js(js_code, {"highlightElements": highlight_elements})
            if self.elements is None:
                logger.error(f"执行 JavaScript 失败: {e}")
            directory = os.path.join("DomManage", system_name)
            os.makedirs(directory, exist_ok=True)  # 避免目录已存在时抛出异常。
            # 生成文件路径：DomManage/系统名称/一级菜单-二级菜单-三级菜单_object_model.json
            if menu_levels:
                menu_path = "-".join(menu_levels) + "_object_model.json"
            else:
                menu_path = system_name + "_object_model.json"

            file_path = os.path.join(directory, menu_path)    
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.elements, f, ensure_ascii=False, indent=2)
            logger.info(f"页面元素提取并保存到 {file_path}")
            if take_screenshots:
                self.page_manager.take_screenshot(prefix=f"{system_name}_{menu_path.replace('.json', '')}") # 这个暂时不改了
        except Exception as e:
            logger.error(f"提取页面元素失败: {e}")
            self.elements = []

    def find_element_by_text(self, text: str, elem_type: Optional[str] = None) -> Optional[Dict]:
        """根据文本查找唯一匹配的元素，支持类型过滤。

        - 从 elem 中获取 'text' 或 'textContent'，若为空则使用空字符串，之后去除首尾空白并删除所有空格进行匹配。
        - 优先返回可见且可点击的元素。
        - 若找到多个匹配项，优先选择可见的，若仍有多于一个，则选择第一个并记录警告。

        Args:
            text (str): 要查找的文本。
            elem_type (Optional[str]): 元素类型过滤条件，默认 None 表示不过滤。

        Returns:
            Optional[Dict]: 匹配的元素字典，若未找到则返回 None。
        """
        try:
            elem_texts = ((elem, (elem.get('text', '') or elem.get('textContent', '')).strip().replace(" ", ""))
                          for elem in self.elements)  # 获取元素文本
            matches = [elem for elem, elem_text in elem_texts
                       if elem_text == text and (elem.get('type', '') == elem_type if elem_type else True)] 

            if not matches:
                logger.warning(f"未找到文本 '{text}' 的元素" + (f" (类型: {elem_type})" if elem_type else ""))
                return None

            # 优先选择可见元素
            visible_matches = [m for m in matches if m.get('state', {}).get('isVisible', False)]
            matches = visible_matches if visible_matches else matches

            # 优先选择可点击元素
            clickable_matches = [m for m in matches if m.get('state', {}).get('isClickable', False)]
            matches = clickable_matches if clickable_matches else matches

            if len(matches) > 1:
                logger.error(f"找到多个文本 '{text}' 的元素")
                return None
            logger.debug(f"找到文本 '{text}' 的元素")
            return matches[0]
        except Exception as e:
            logger.error(f"查找文本 '{text}' 的元素失败: {e}")
            return None

    def find_element_by_type(self, elem_type: str) -> Optional[Dict]:
        """根据类型查找第一个可见元素。

        - 直接从 elements 中筛选类型匹配且可见的元素。
        - 使用 next 和生成器表达式提高效率。

        Args:
            elem_type (str): 要查找的元素类型。

        Returns:
            Optional[Dict]: 匹配的元素字典，若未找到则返回 None。
        """
        try:
            match = next((elem for elem in self.elements
                          if elem.get('type', '') == elem_type and elem.get('state', {}).get('isVisible', False)), None)
            if not match:
                logger.warning(f"未找到类型 '{elem_type}' 的可见元素")
                return None
            logger.debug(f"找到类型 '{elem_type}' 的元素")
            return match
        except Exception as e:
            logger.error(f"查找类型 '{elem_type}' 的元素失败: {e}")
            return None

    def find_element_by_index(self, index: int) -> Optional[Dict]:
        """根据索引查找唯一匹配的可点击元素。

        - 从 elements 中筛选索引匹配的元素。
        - 若找到多个，记录警告并返回第一个。

        Args:
            index (int): 要查找的元素索引。

        Returns:
            Optional[Dict]: 匹配的元素字典，若未找到则返回 None。
        """
        try:
            matches = [elem for elem in self.elements if elem.get('meta', {}).get('index', '') == index]
            if not matches:
                logger.warning(f"未找到索引 '{index}' 的元素")
                return None
            if len(matches) > 1:
                logger.warning(f"找到多个索引 '{index}' 的元素，使用第一个")
            logger.debug(f"找到索引 '{index}' 的元素")
            return matches[0]
        except Exception as e:
            logger.error(f"查找索引 '{index}' 的元素失败: {e}")
            return None

    def get_element_locator(self, element: Dict) -> Optional[Locator]:
        """根据元素生成定位器，支持 iframe。

        - 从 element 中提取 'dataTestId' 和 'iframeId'，处理空值情况。
        - 若 'dataTestId' 为空，则返回 None 并记录警告。

        Args:
            element (Dict): 包含元素信息的字典。

        Returns:
            Optional[Locator]: Playwright Locator 对象，若生成失败则返回 None。
        """
        try:
            element_id = element.get('dataTestId', '')
            if not element_id:
                logger.warning(f"元素缺少 dataTestId: {element}")
                return None
            selector = f"[data-test-id={element_id}]"
            iframe_id = element.get('context', {}).get('iframeId', '') if element.get('iframe', False) else ''
            iframe_selector = f"#{iframe_id}" if iframe_id else None
            return self.page_manager.get_element_locator(selector, iframe_selector)
        except Exception as e:
            logger.error(f"生成定位器失败 (selector: {selector}, iframe: {iframe_selector}): {e}")
            return None

    def click(self, text: str, elem_type: Optional[str] = None, system_name = None, menu_levels = None) -> None:

        try:
            element = self.find_element_by_text(text, elem_type)
            locator = self.page_manager.get_element_locator(element) # 返回定位器对象
            if not element.get('state', {}).get('isVisible', False):
                self.page_manager.scroll_into_view_if_needed(locator, timeout=1000)
                self.page_manager.wait_for_timeout(1000) # 这个加上的目的，是使我看到它确实滑动了
            self.page_manager.click_element(locator)
            logger.info(f"成功点击元素: {text}")
            self.extract_elements(system_name)
            self.page_manager.remove_highlight()
        except Exception as e:
            logger.error(f"点击元素 '{text}' 失败: {e}")

    def handle_popup(self, text: str, timeout: int = 30000, page_name = None) -> 'Action':

        try:
            element = self.find_element_by_text(text)
            locator = self.get_element_locator(element)
            with self.page_manager.page.expect_popup(timeout=timeout) as page_info:
                self.page_manager.click_element(locator)
                if not page_info.value:
                    logger.warning(f"未检测到弹窗 '{text}'")
                    return self
            self.page_manager.page = page_info.value
            self.extract_elements(page_name)
            self.page_manager.remove_highlight()
            logger.info(f"切换到弹窗页面: {self.page_manager.page.url}")
        except Exception as e:
            logger.error(f"处理弹窗 '{text}' 失败: {e}")
        return self

    def click_menu(self, menu_info: dict) -> None:
        try:
            menu, submenu = list(menu_info.items())[0]
            menu_elem = self.find_element_by_text(menu, elem_type='一级菜单')
            submenu_elem = self.find_element_by_text(submenu, elem_type='二级菜单')

            if not menu_elem or not submenu_elem:
                logger.warning(f"菜单 '{menu}' 或子菜单 '{submenu}' 未找到")
                return

            menu_locator = self.get_element_locator(menu_elem)
            submenu_locator = self.get_element_locator(submenu_elem)
            if not submenu_elem.get('state', {}).get('isVisible', False):
                self.page_manager.click(menu_locator)
            self.page_manager.click(submenu_locator)
            logger.info(f"成功点击菜单: {menu_info}")
        except Exception as e:
            logger.error(f"点击菜单 '{menu_info}' 失败: {e}")

    def input_text(self, text: str, value: str) -> None:
        try:
            element = self.find_element_by_text(text)
            locator = self.get_element_locator(element)
            if not element.get('state', {}).get('isVisible', False):
                self.page_manager.scroll_into_view_if_needed(timeout=1000)
            if not element.get('state', {}).get('isEditable', False) and element.get('readonly', False):
                self.page_manager.execute_js("el => el.removeAttribute('readonly')")
            self.page_manager.click_element(locator) # 这里还是应该去重新读取也页面元素
            if not element.get('state', {}).get('isEditable', False):
                dropdown_locator = self.find_element_by_text(value, elem_type='下拉框选项')
                self.page_manager.click_element(dropdown_locator)
            else:
                self.page_manager.clear_text(locator)
                self.page_manager.type_text(locator, value)
            logger.info(f"成功输入 '{value}' 到 '{text}'")
        except Exception as e:
            logger.error(f"输入文本 '{text}' 失败: {e}")

    def get_value(self, text: str) -> Optional[str]:

        try:
            self.page_manager.wait_for_timeout(1500)
            element = self.find_element_by_text(text)
            locator = self.get_element_locator(element)
            if not element.get('state', {}).get('isVisible', False):
                self.page_manager.scroll_into_view_if_needed(timeout=1000)
            value = locator.text_content()
            logger.debug(f"成功获取 '{text}' 的值: {value}")
            return value
        except Exception as e:
            logger.error(f"获取 '{text}' 的值失败: {e}")
            return None

    # def click_select(self, text: str, option_text: str) -> None:

    #     try:
    #         self.click(text)
    #         option_elem = self.find_element_by_text(option_text, elem_type="下拉框选项")
    #         if not option_elem:
    #             dropdown_elem = self.find_element_by_type("下拉框滑框")
    #             if dropdown_elem:
    #                 dropdown_locator = self.get_element_locator(dropdown_elem)
    #                 if dropdown_locator:
    #                     dropdown_locator.evaluate("el => el.scrollBy(0, 500)")
    #                     self.page_manager.wait_for_timeout(500)
    #                     option_elem = self.find_element_by_text(option_text, elem_type="下拉框选项")
    #         if option_elem:
    #             option_locator = self.get_element_locator(option_elem)
    #             if option_locator:
    #                 option_locator.click()
    #                 self.page_manager.wait_for_timeout(500)
    #                 logger.info(f"成功选择选项 '{option_text}' 在 '{text}'")
    #             else:
    #                 logger.warning(f"选项 '{option_text}' 无法生成定位器")
    #         else:
    #             logger.warning(f"选项 '{option_text}' 未找到")
    #     except Exception as e:
    #         logger.error(f"选择选项 '{option_text}' 在 '{text}' 失败: {e}")

    def open_url(self, url: str, wait_until: Literal['domcontentloaded', 'load', 'networkidle'] = "networkidle", page_name=None) -> None:
        """访问指定 URL 并等待页面加载完成。

        Args:
            url (str): 需要访问的 URL 地址。
            wait_until (Literal['domcontentloaded', 'load', 'networkidle']): 页面加载状态，默认 'networkidle'。
        """
        try:
            logger.info(f"正在打开 URL: {url}")
            self.page_manager.open_url(url)
            self.page_manager.wait_for_load(wait_until)
            self.url = self.page_manager.url
            logger.info(f"成功打开 URL: {url}")
            self.extract_elements(page_name)
            self.remove_highlight()
        except Exception as e:
            logger.error(f"打开 URL '{url}' 失败: {e}")
    
    def remove_highlight(self) -> None:
        """移除页面中所有使用 `data-test-id` 属性标识的元素的高亮样式。"""
        try:
            self.wait_for_timeout(500)
            js_script = """
                document.querySelectorAll('[data-test-id]').forEach(elem => {
                    elem.style.border = '';
                });
            """
            self.page_manager.execute_js(js_script)
            logger.debug("移除所有高亮样式成功")
            self.page_manager.wait_for_timeout(1000)
        except Exception as e:
            logger.error(f"移除高亮样式失败: {e}")

    def validate_menu_relationship(self, menu_mapping: dict) -> bool:
        """
            判断一级，二级菜单是否存在于 json 中，且菜单关系是否正确
        """
        try:
            element_dict = {elem.get("text", ""): elem for elem in self.elements
                            if elem.get("type", "") in ["一级菜单", "二级菜单"]}
            for parent_menu, child_menu in menu_mapping.items():
                parent_elem = element_dict.get(parent_menu)
                child_elem = element_dict.get(child_menu)
                if not parent_elem or not child_elem:
                    logger.warning(f"菜单 '{parent_menu}' 或 '{child_menu}' 不存在")
                    return False
                parent_index = parent_elem.get("meta", {}).get('index', '')
                child_parent_id = child_elem.get("context", {}).get('parentId', '')
                if parent_index != child_parent_id:
                    logger.warning(f"菜单 '{parent_menu}' 和 '{child_menu}' 层级关系不匹配")
                    return False
            logger.info("菜单关系验证通过")
            return True
        except Exception as e:
            logger.error(f"验证菜单关系失败: {e}")
            return False

    def _generate_unique_filepath(self, directory: str, filename: str) -> Optional[str]:

        try:
            os.makedirs(directory, exist_ok=True)
            base, ext = os.path.splitext(filename)
            counter = 1
            new_filename = filename
            while os.path.exists(os.path.join(directory, new_filename)):
                new_filename = f"{base} ({counter}){ext}"
                counter += 1
            full_path = os.path.join(directory, new_filename)
            logger.debug(f"生成唯一文件路径: {full_path}")
            return full_path
        except Exception as e:
            logger.error(f"生成唯一文件路径失败: {e}")
            return None