# conftest.py
import logging
import pytest
from Utils.config_loader import ConfigLoader
from Test.TestArrange.test_template import test_preconditions,  test_steps , test_assertions
from Test.TestArrange.teststep_parse import  ExcelUtils
from Test.TestExecute.automation import THREAD_LOCAL

logger = logging.getLogger(__name__)

@pytest.fixture(scope="function")
def login(request):
    """Provide the Action object for the specific menu-submenu pair."""
    menu_key = request.node.name.split('[')[1].split(']')[0]  # Extract menu-submenu-test_case_id
    menu, submenu = menu_key.split('-')[:2]
    
    if not hasattr(THREAD_LOCAL, "current_menu"):
        pytest.skip("No current menu info available")
    
    action = THREAD_LOCAL.current_menu.get("action")
    if action and THREAD_LOCAL.current_menu["menu"] == menu and THREAD_LOCAL.current_menu["submenu"] == submenu:
        return action
    pytest.skip(f"No matching action for {menu}-{submenu}")

def pytest_collection_modifyitems(session, config, items):
    """Dynamically modify the test collection to include Excel-based test cases."""
    config_loader = ConfigLoader.load_config()
    system_name = config_loader.get("测试系统", {}).get("系统名称", "")
    
    if not hasattr(THREAD_LOCAL, "current_menu"):
        logger.warning("THREAD_LOCAL.current_menu is not set, no test cases will be collected")
        return
    
    menu_info = THREAD_LOCAL.current_menu
    menu = menu_info["menu"]
    submenu = menu_info["submenu"]
    
    # Load test cases using ExcelUtils
    test_cases = ExcelUtils.load_test_cases(system_name, menu, submenu)
    
    if not test_cases:
        logger.warning(f"No test cases found for {menu} -> {submenu}")
        return

    # Process each test case
    for test_case in test_cases:
        test_case_id = test_case.get("用例名称", f"test-{len(items)+1:02d}")
        
        # Use pre-parsed steps from ExcelUtils
        pre_steps = test_case.get("前置条件", [])
        offical_steps = test_case.get("测试步骤", [])
        assert_steps = test_case.get("断言", [])

        # Add three test functions
        items.append(
            pytest.Function.from_parent(
                parent=session,
                name=f"test_preconditions[{menu}-{submenu}-{test_case_id}]",
                callobj=lambda page: test_preconditions(page, pre_steps),
                fixturenames=["login"],
            )
        )
        items.append(
            pytest.Function.from_parent(
                parent=session,
                name=f"test_steps[{menu}-{submenu}-{test_case_id}]",
                callobj=lambda page: test_steps(page, offical_steps),
                fixturenames=["login"],
            )
        )
        items.append(
            pytest.Function.from_parent(
                parent=session,
                name=f"test_assertions[{menu}-{submenu}-{test_case_id}]",
                callobj=lambda page: test_assertions(page, assert_steps, test_case),
                fixturenames=["login"],
            )
        )
    
    logger.info(f"动态收集测试用例完成: {len(test_cases)} 个用例 for {menu} -> {submenu}")