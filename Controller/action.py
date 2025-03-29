import logging
from typing import  Dict, Any, Callable, Tuple
from Browser.page_manager import PageManager
from DomManage.dom_analyse import DOMElementAnalyzer
import re,os

logger = logging.getLogger(__name__)

class Action:
    """页面操作类，封装点击、输入、菜单操作和弹窗处理"""

    def __init__(self, page_manager: PageManager, analyzer: DOMElementAnalyzer):
        """初始化 Action 类"""
        if not isinstance(page_manager, PageManager):
            raise ValueError("page_manager 必须是 PageManager 实例")
        if not isinstance(analyzer, DOMElementAnalyzer):
            raise ValueError("analyzer 必须是 DOMElementAnalyzer 实例")
        self.page_manager = page_manager
        self.analyzer = analyzer
        self._action_handlers: Dict[str, Callable] = {
            '按钮': self.click,
            'radio': self.click,
            '链接': self.click,
            '日期清空': self.click,
            '分页按钮': self.click,
            '输入框': self.input_text,
            '下拉框': self.input_text,
            '菜单': self.click_menu,
            'popup': self.handle_popup,
            # '导入': self.upload,
            '日期控件': self.input_text,
            '上传': self.upload,
            '下载': self.download,
            '每页数据量': self.click,
            '下拉框选项': self.click,
            '上一页': self.click,
            '下一页': self.click,
            'toggle': self.click,
            'checkbox': self.click,
            '关闭按钮': self.click,
            '数据项-链接': self.click_table_element,
            'textarea': self.input_text,
            '点击下拉框': self.click_select
        }


    def _ensure_element_actionable(self, text: str,  page_name: str = None, menu_levels:list = None,
                                   strict: bool = True, obscure_select = False) -> Tuple[str, str, str, Dict]:
        """确保元素可操作：检查可见性，若不可见则滑动查找。
        strict=True 时，滑动后仍不可见报错；strict=False 时，返回当前状态。
        返回操作类型、定位器和状态。
        """
        try:
            action_type, subtype, locator, states = self.analyzer.get_action_info(text,obscure_select=obscure_select) # 像这种不是每次返回的数据都会用到
            if not action_type or not locator:
                logger.error(f"无法获取 '{text}' 的操作信息")
                raise ValueError(f"未找到元素 '{text}' 或定位器无效")

            if not states.get('isVisible', False):
                logger.debug(f"元素 '{text}' 不可见，尝试滑动查找")
                self.page_manager.scroll_into_view_if_needed(locator)
                self.analyzer.elements = self.analyzer.extract_dom_elements(page_name, menu_levels=menu_levels)
                action_type,subtype, locator, states = self.analyzer.get_action_info(text)
                if strict and not states.get('isVisible', False):
                    logger.error(f"滑动后仍未找到可见元素 '{text}'")
                    raise ValueError(f"元素 '{text}' 不可见且无法滑动到可见区域")
            
            return action_type, subtype, locator, states
        except Exception as e:
            # logger.error(f"确保元素 '{text}' 可操作失败: {e}")
            raise ValueError(f"确保元素 '{text}' 可操作失败: {e}")
        
    def assert_text_exist(self, text: str, value: Any = None, page_name: str = None, file_path: str = None, sheet_name: str = None, test_name: str = None, obscure_select = False):
        try:
            action_type,subtype, locator, status = self.analyzer.get_action_info(text, obscure_select = obscure_select)
            assert locator , f"{text}存在"
            result = {
                "status": "success",
                "message": f"{text}存在"
            }
            return result
        except AssertionError as e:
            self.take_screenshot(page_name, file_path, sheet_name, test_name, full_page = True)
            result = {
                "status": "failure",
                "message": f"Assertion failed for element with text '{text}': {str(e)}"
            }
            return result
        except Exception as e:
            # Handle any other exceptions that might occur
            result = {
                "status": "error",
                "message": f"An error occurred while checking value for element with text '{text}': {str(e)}"
            }
            return result

    def assert_have_value(self, text: str, value: Any = None, page_name: str = None, file_path: str = None, sheet_name: str = None, test_name: str = None, obscure_select = False):
        try:
            pattern = r"([\w\u4e00-\u9fa5-]+)\[([^\]]*)\](?:\[([^\]]*)\])?"
            if match := re.match(pattern, text):
                column_name = match.group(1).strip()  # 表头名称
                row_num_str = match.group(2).strip()  # 行号或通配符
                name = match.group(3).strip() if match.group(3) else None  # 子项名称

                if row_num_str.isdigit():
                    row_num = int(row_num_str)
                    action_type, subtype, locator, element_text = self.analyzer.find_table_element(column_name, row_num, name=name)
                elif row_num_str == "*":
                    action_type, subtype, locator, element_text = self.analyzer.find_table_elements_all(column_name)
                    for idx, elem_val in enumerate(element_text):
                        assert elem_val == value, f"第 {idx+1} 个元素期望值 '{value}' 但实际为 '{elem_val}'"
                    result = {
                        "status": "success",
                        "message": f"列 '{column_name}' 下所有元素值均匹配预期: '{value}'"
                    }
                    return result
            else:
                action_type,subtype, locator, status = self.analyzer.get_action_info(text, obscure_select = obscure_select)

            
            # Assert that the value matches the expected value
            assert element_text == value, f"Expected value '{value}' but got '{element_text}'"

            # Return result for successful match
            result = {
                "status": "success",
                "message": f"'{text}' 下有预期值: '{element_text}'"
            }
            return result
            
        except AssertionError as e:
            self.take_screenshot(page_name, file_path, sheet_name, test_name, full_page = True)
            result = {
                "status": "failure",
                "message": f"断言失败 for '{text}': {str(e)}"
            }
            return result
        except Exception as e:
            # Handle any other exceptions that might occur
            result = {
                "status": "error",
                "message": f"检查 '{text}' 的值时出错: {str(e)}"
            }
            return result


    def perform_action(self, text: str, value: Any = None, page_name: str = None, menu_levels:list = None, obscure_select = False) -> Any:
        """根据文本执行相应操作，支持可选值和页面名称
        新增： 支持 表格内 链接，输入框 文本直接查询或者输入
        """
        action_type = None
        column_pattern = r"([\w\u4e00-\u9fa5-]+)\[([^\]]*)\](?:\[([^\]]*)\])?"
        # column_pattern = r"^([\u4e00-\u9fa5a-zA-Z0-9\-]+)\[(\d+)\]$"
        try:
            if match := re.match(column_pattern, text):
                column_name = match.group(1).strip()  # 中文/英文部分
                row_num = match.group(2).strip()  # 数
                name = match.group(3).strip() if len(match.groups()) >= 3 and match.group(3) else None 
                action_type,subtype,locator,text = self.analyzer.find_table_element(column_name,int(row_num),name=name)
            else:
                action_type,subtype, locator, status = self.analyzer.get_action_info(text, obscure_select=obscure_select)
            if action_type == '数据项' and subtype[0] =='链接' :
                action_type = "数据项-链接"
            elif action_type == '数据项' and subtype[0] =='输入框' :
                action_type = "输入框"
            elif action_type == '数据项' and subtype[0] =='checkbox' :
                action_type = "checkbox"
            handler = self._action_handlers.get(action_type)
            if not handler:
                logger.error(f"未知的操作类型: '{action_type}'")
                raise ValueError(f"未知的操作类型: '{action_type}'")
            if handler == self.input_text:
                if value is None:
                    logger.error(f"输入框操作需要提供 value 参数 (text: '{text}')")
                    raise ValueError(f"输入框操作需要提供 value 参数 (text: '{text}')")
                handler(text, value, locator, page_name=page_name, menu_levels=menu_levels, obscure_select=obscure_select)
            elif handler == self.click_menu:
                # if not isinstance(value, dict):
                #     logger.error(f"菜单操作需要提供字典形式的 value (text: '{text}')")
                #     raise ValueError(f"菜单操作需要提供字典形式的 value (text: '{text}')")
                handler({text: value}, locator, page_name=page_name, menu_levels=menu_levels)
            elif handler == self.handle_popup:
                return handler(text, locator, page_name=page_name, menu_levels=menu_levels)
            elif handler == self.upload:
                handler(text, value, page_name=page_name, menu_levels=menu_levels)
            elif handler == self.click_table_element:
                handler(locator,text, page_name=page_name, menu_levels=menu_levels)
            elif handler == self.click_select:
                handler(text, value, locator, page_name=page_name, menu_levels=menu_levels, obscure_select=obscure_select)
            else:
                handler(text, locator, page_name=page_name, menu_levels=menu_levels)
            return self
        except Exception as e:
            # logger.error(f"执行操作 '{action_type}' 失败 (text: '{text}', value: {value}): {e}")
            raise ValueError(f"执行操作 '{action_type}' 失败 (text: '{text}', value: {value}): {e}")

    @DOMElementAnalyzer.extract_elements_decorator()
    def click_table_element(self, locator,text, page_name: str = None, menu_levels: list = None):
        try:
            # action_type,subtype,locator,text = self.analyzer.find_table_element(column_name,int(row_num))
            self.page_manager.click_element(locator=locator)
            logger.info(f"成功点击元素 (text: '{text}')")
        except Exception as e:
            # logger.error(f"点击元素 '{text}' 失败: {e}")
            raise

    @DOMElementAnalyzer.extract_elements_decorator()
    def click(self, text: str, locator: str = None, page_name: str = None, menu_levels: list = None) -> None:
        """点击指定元素
            这个现在是通过文本判断的，后续看看怎么统一下
        """
        try:
            action_type, subtype, locator, states = self._ensure_element_actionable(text, page_name=page_name, menu_levels= menu_levels,strict=True)
            self.page_manager.click_element(locator=locator)
            logger.info(f"成功点击元素 (text: '{text}')")
        except Exception as e:
            # logger.error(f"点击元素 '{text}' 失败: {e}")
            raise

    @DOMElementAnalyzer.extract_elements_decorator()
    def click_select(self, text: str, value: str, locator: str = None, page_name: str = None, menu_levels: list = None, obscure_select=False) -> None:
        try:
            action_type, subtype, locator, states = self._ensure_element_actionable(text, page_name=page_name,menu_levels=menu_levels, strict=True, obscure_select = obscure_select)

            self.page_manager.click_element(locator=locator)
            self.analyzer.elements = self.analyzer.extract_dom_elements(page_name, menu_levels=menu_levels)
            action_type, subtype, locator, states = self.analyzer.get_action_info(text, obscure_select=obscure_select)
            value_action_type, subtype, value_locator, value_states = self._ensure_element_actionable(value, page_name=page_name,menu_levels=menu_levels, strict=True)
            self.page_manager.click_element(locator=value_locator)
            self.page_manager.click_element(xpath='/html/body')

        except Exception as e:
            logger.error(f"点击文本 '{text}' 失败: {e}")
            raise

    @DOMElementAnalyzer.extract_elements_decorator()
    def input_text(self, text: str, value: str, locator: str = None, page_name: str = None, menu_levels: list = None, obscure_select=False) -> None:
        """在指定元素中输入值，支持文本框和下拉框"""
        try:
            action_type, subtype, locator, states = self._ensure_element_actionable(text, page_name=page_name,menu_levels=menu_levels, strict=True, obscure_select = obscure_select)
            if states.get('readonly', False):
                logger.debug(f"元素 '{text}' 为只读，移除 readonly 属性")
                self.page_manager.execute_js("el => el.removeAttribute('readonly')",locator=locator)
                self.analyzer.elements = self.analyzer.extract_dom_elements(page_name, menu_levels=menu_levels)
                action_type,subtype,locator, states = self.analyzer.get_action_info(text, obscure_select=obscure_select)
            if not states.get('isEditable', False):
                logger.debug(f"元素 '{text}' 不可编辑，尝试点击激活")
                self.page_manager.click_element(locator=locator)
                self.analyzer.elements = self.analyzer.extract_dom_elements(page_name, menu_levels=menu_levels)
                action_type, subtype, locator, states = self.analyzer.get_action_info(text, obscure_select=obscure_select)
                if not states.get('isEditable', False):
                    # logger.warning(f"元素 '{text}' 仍不可编辑，尝试直接操作 value 元素")
                    value_action_type, subtype, value_locator, value_states = self._ensure_element_actionable(value, page_name=page_name,menu_levels=menu_levels, strict=True)
                    self.page_manager.click_element(locator=value_locator)
                    # self.analyzer.elements = self.analyzer.extract_dom_elements(page_name,menu_levels=menu_levels)
                    # action_type, locator, states = self.analyzer.get_action_info(text)
                    return 
            self.page_manager.clear_text(locator)
            if text == '请输入密码' or action_type == 'textarea':
                is_confirm = False
            else:
                is_confirm = True
            self.page_manager.type_text(locator, value, is_confirm=is_confirm)
            logger.info(f"成功将值 '{value}' 输入到文本为 '{text}' 的元素中")
        except Exception as e:
            logger.error(f"输入文本 '{text}' 失败: {e}")
            raise

    @DOMElementAnalyzer.extract_elements_decorator()
    def click_menu(self, menu_info: Dict[str, str], locator: str = None, page_name: str = None,menu_levels=None) -> None:
        """点击一级菜单和二级菜单"""
        try:
            menu, submenu = list(menu_info.items())[0]

            # 二级菜单不可见时，先滑动查找，找不到则点击一级菜单再滑动
            submenu_action_type, subtype, submenu_locator, submenu_states = self.analyzer.get_action_info(submenu)
            if not submenu_states.get('isVisible', False):
                logger.debug(f"二级菜单 '{submenu}' 不可见，第一次尝试滑动查找")
                self.page_manager.scroll_into_view_if_needed(submenu_locator)
                self.analyzer.elements = self.analyzer.extract_dom_elements(page_name ,  menu_levels= menu_levels)
                submenu_action_type, subtype,submenu_locator, submenu_states = self.analyzer.get_action_info(submenu)
                menu_action_type, subtype,menu_locator, menu_states = self.analyzer.get_action_info(menu)
                if not submenu_states.get('isVisible', False):
                    if not menu_states.get('isVisible', False):
                        self.page_manager.scroll_into_view_if_needed(menu_locator)
                        raise ValueError(f"一级菜单 '{menu}' 不可见，无法点击")
                    self.page_manager.click_element(locator=menu_locator)
                self.analyzer.elements = self.analyzer.extract_dom_elements(page_name ,  menu_levels= menu_levels)
                submenu_action_type, subtype, submenu_locator, submenu_states = self.analyzer.get_action_info(submenu)
                if not submenu_states.get('isVisible', False):
                    raise ValueError(f"二级菜单 '{submenu}' 仍然不可见，无法点击")
            self.page_manager.click_element(locator=submenu_locator)
            logger.info(f"成功点击一级菜单 '{menu}' 和二级菜单 '{submenu}'")
        except Exception as e:
            logger.error(f"点击菜单 '{menu_info}' 失败: {e}")
            raise
    
    @DOMElementAnalyzer.extract_elements_decorator()
    def handle_popup(self, text: str, locator: str, page_name: str = None, menu_levels: list = None, timeout: int = 30000) -> 'Action':
        """处理弹窗并切换页面"""
        try:
            action_type,subtype, locator, states = self._ensure_element_actionable(text, page_name=page_name, menu_levels= menu_levels,strict=True)
            with self.page_manager.page.expect_popup(timeout=timeout) as page_info:
                self.page_manager.click_element(locator=locator)
            if page_info.value:
                self.page_manager.page = page_info.value
                self.analyzer.update_page(self.page_manager)
                self.page_manager.wait_for_load()
                logger.info(f"成功处理弹窗并切换到新页面 '{self.page_manager.page.url}'")
            else:
                logger.error(f"未检测到弹窗 '{text}'")
        except Exception as e:
            logger.error(f"处理弹窗 '{text}' 失败: {e}")
            raise ValueError(f"处理弹窗 '{text}' 失败: {e}")
        return self


    @DOMElementAnalyzer.extract_elements_decorator()
    def upload(self, text: str, value: str, page_name: str = None, menu_levels: list = None):
        try:
            action_type, subtype,locator, states = self._ensure_element_actionable(text, page_name=page_name,menu_levels=menu_levels, strict=True)
            self.page_manager.upload_file(locator, files=value)
        except Exception as e:
            logger.error(f"上传文件失败 '{value}' 失败: {e}")
            raise
    
    @DOMElementAnalyzer.extract_elements_decorator()
    def download():
        pass

    
    # @DOMElementAnalyzer.extract_elements_decorator()
    def clean_up(self, sysname):
        locator = self.analyzer.find_cacel_elements()
        if locator:
            self.page_manager.click_element(locator=locator)
        self.analyzer.extract_elements(page_name=sysname)

    def take_screenshot(self, system_name, file_path, sheet_name, test_name, full_page = True):
        screenshot_dir = os.path.join('Screenshot', system_name)
        os.makedirs(screenshot_dir, exist_ok=True)
        prefix = f"{os.path.basename(file_path)}_{sheet_name}_{test_name}"
        self.page_manager.take_screenshot(prefix=prefix,full_page=full_page, screenshot_dir=screenshot_dir)
    
    

