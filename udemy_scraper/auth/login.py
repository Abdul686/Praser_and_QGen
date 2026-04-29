# import json
# from playwright.sync_api import sync_playwright

# LOGIN_URL = "https://www.udemy.com/join/login-popup/"

# def login_and_save():
#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=False)
#         context = browser.new_context()

#         page = context.new_page()
#         page.goto(LOGIN_URL)

#         print("👉 Login manually...")
#         input("Press ENTER after login...")

#         cookies = context.cookies()
#         with open("data/cookies.json", "w") as f:
#             json.dump(cookies, f)

#         print("✅ Cookies saved")
#         browser.close()

# if __name__ == "__main__":
#     login_and_save()


from playwright.sync_api import sync_playwright
import json
import os

ORG_URL = "https://azirotechnologies.udemy.com"

def save_session():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()

        page = context.new_page()
        page.goto(ORG_URL)

        print("\n👉 Login manually in browser...")
        input("✅ Press ENTER after login completes...")

        cookies = context.cookies()

        # ⭐ Build project-safe path
        base_dir = os.path.dirname(__file__)
        cookie_path = os.path.join(base_dir, "..", "data", "cookies.json")
        cookie_path = os.path.abspath(cookie_path)

        with open(cookie_path, "w", encoding="utf-8") as f:
            json.dump(cookies, f, indent=4)

        print(f"🎉 Cookies saved at {cookie_path}")
        browser.close()

if __name__ == "__main__":
    save_session()