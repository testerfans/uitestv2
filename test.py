import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://test-admin.edianzu.cn/login")
    page.get_by_role("textbox", name="邮箱账号").click()
    page.get_by_role("textbox", name="邮箱账号").fill("wuyue")
    page.get_by_role("textbox", name="请输入密码").click()
    page.get_by_role("textbox", name="请输入密码").fill("11223344aA")
    page.get_by_role("button", name="登 录").click()
    with page.expect_popup() as page1_info:
        page.get_by_role("link", name="X-PIMS").click()
    page1 = page1_info.value
    page1.locator("span").filter(has_text="生产管理").first.click()
    page1.get_by_role("menuitem", name="出厂设备物料编码").locator("a").click()
    page1.locator("#rc_select_5").click()
    page1.get_by_title("内存盖").locator("div").click()
    page1.get_by_role("button", name="查 询").click()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
