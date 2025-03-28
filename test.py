# import re
# from playwright.sync_api import Playwright, sync_playwright, expect


# def run(playwright: Playwright) -> None:
#     browser = playwright.chromium.launch(headless=False)
#     context = browser.new_context()
#     page = context.new_page()
#     page.goto("https://test-admin.edianzu.cn/login")
#     page.get_by_role("textbox", name="邮箱账号").click()
#     page.get_by_role("textbox", name="邮箱账号").fill("wuyue")
#     page.get_by_role("textbox", name="请输入密码").click()
#     page.get_by_role("textbox", name="请输入密码").fill("11223344aA")
#     page.get_by_role("button", name="登 录").click()
#     with page.expect_popup() as page1_info:
#         page.get_by_role("link", name="X-PIMS").click()
#     page1 = page1_info.value
#     page1.locator("span").filter(has_text="生产管理").first.click()
#     page1.get_by_role("menuitem", name="出厂设备物料编码").locator("a").click()
#     page1.locator("xpath=/html/body/div[1]/section/section/main/div[1]/div/div/div/div/div/div/div/div/div/div/div[1]/div/div/form/div/div[9]/div/div[2]/div/div/div/div[1]/span[1]/input").click()
#     scroll_container = page1.locator('div.ant-select-dropdown') 

#     scroll_container.hover()
#     for _ in range(6):  # 滚动5次，每次滚动10单位
#         page1.mouse.wheel(0, 300)
#         page1.wait_for_timeout(500)  # 等待500毫秒，模拟人手滑动

#     page1.get_by_role("button", name="查 询").click()

#     # ---------------------
#     context.close()
#     browser.close()


# with sync_playwright() as playwright:
#     run(playwright)


# import re
# from playwright.sync_api import Playwright, sync_playwright, expect


# def run(playwright: Playwright) -> None:
#     browser = playwright.chromium.launch(headless=False)
#     context = browser.new_context()
#     page = context.new_page()
#     page.goto("https://test-admin.edianzu.cn/login")
#     page.get_by_role("textbox", name="邮箱账号").click()
#     page.get_by_role("textbox", name="邮箱账号").fill("wuyue")
#     page.get_by_role("textbox", name="请输入密码").click()
#     page.get_by_role("textbox", name="请输入密码").fill("11223344aA")
#     page.get_by_role("button", name="登 录").click()
#     with page.expect_popup() as page1_info:
#         page.get_by_role("link", name="行为审计UAS").click()
#     page1 = page1_info.value
#     page1.locator("span").filter(has_text="数据加解密").first.click()
#     page1.get_by_text("下载地址管理").click()
#     page1.get_by_role("combobox", name="系统名称").click()
#     page1.get_by_title("易学习").locator("div").click()
#     page1.get_by_role("button", name="查 询").click()
#     expect(page1.locator("form")).to_contain_text("易学习")
#     page1.get_by_role("textbox", name="域名").click()
#     page1.get_by_role("textbox", name="域名").fill("32423423423")
#     page1.get_by_text("重 置查 询折叠").click()
#     expect(page1.get_by_role("textbox", name="域名")).to_have_value("32423423423")

#     # ---------------------
#     context.close()
#     browser.close()


# with sync_playwright() as playwright:
#     run(playwright)


import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://test-admin.edianzu.cn/login")
    page.get_by_role("textbox", name="邮箱账号").click()
    page.get_by_role("textbox", name="邮箱账号").fill("wuyue")
    page.get_by_role("textbox", name="请输入密码").fill("11223344aA")
    page.get_by_role("button", name="登 录").click()
    with page.expect_popup() as page1_info:
        page.get_by_role("link", name="X-PIMS").click()
    page1 = page1_info.value
    page1.get_by_role("menuitem", name="送料单通知").locator("a").click()
    page1.locator('xpath=/html/body/div[1]/section/section/main/div[1]/div/div/div/div/div/div/div/div/div[2]/div/div[2]/div/div/div/div/div[2]/table/tbody/tr[2]/td[1]').click()
    page1.wait_for_timeout(2000)
    page1.get_by_role("button", name="Close").click()
    page1.get_by_text("SMN2025032700001").click()
    page1.get_by_role("button", name="Close").click()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
