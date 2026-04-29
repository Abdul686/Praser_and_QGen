# # login_helper.py
# # Run this ONCE before anything else to save your login session.

# from playwright.sync_api import sync_playwright
# from config import USER_DATA_DIR, BASE_URL
# import os

# def run_manual_login():
#     os.makedirs(USER_DATA_DIR, exist_ok=True)

#     with sync_playwright() as p:
#         context = p.chromium.launch_persistent_context(
#             USER_DATA_DIR,
#             headless=False,
#             args=["--start-maximized"]
#         )
#         page = context.new_page()
#         page.goto(BASE_URL)

#         print("\n" + "="*55)
#         print("  ACTION REQUIRED")
#         print("="*55)
#         print("  1. Log in manually in the browser window")
#         print("  2. Complete SSO / 2FA if prompted")
#         print("  3. Make sure you reach the Udemy dashboard")
#         print("  4. Come back here and press Enter")
#         print("="*55 + "\n")

#         input("Press Enter after you are fully logged in...")

#         context.storage_state(path="auth.json")
#         context.close()
#         print("\n✅ Session saved! You won't need to log in again unless it expires.")

# if __name__ == "__main__":
#     run_manual_login()

# login_helper.py
# Run this ONCE before anything else to save your login session.

from playwright.sync_api import sync_playwright
from config import USER_DATA_DIR, BASE_URL
import os

def run_manual_login():
    os.makedirs(USER_DATA_DIR, exist_ok=True)

    with sync_playwright() as p:
        # context = p.chromium.launch_persistent_context(
        #     USER_DATA_DIR,
        #     headless=False,
        #     channel="chrome",        # ← uses your real installed Chrome (bypasses Cloudflare)
        #     args=["--start-maximized"]
        # )
        context = p.chromium.launch_persistent_context(
                    USER_DATA_DIR,
                    headless=False,
                    channel="chrome",
                    args=[
                        "--start-maximized",
                        "--disable-blink-features=AutomationControlled",
                        "--no-first-run",
                        "--no-default-browser-check",
                    ],
                    ignore_default_args=["--enable-automation"],
                )
        page = context.new_page()
        page.goto(BASE_URL)

        print("\n" + "="*55)
        print("  ACTION REQUIRED")
        print("="*55)
        print("  1. Wait for the page to fully load")
        print("  2. Log in manually (SSO / 2FA)")
        print("  3. Make sure you reach the Udemy dashboard")
        print("  4. Come back here and press Enter")
        print("="*55 + "\n")

        input("Press Enter after you are fully logged in...")

        context.storage_state(path="auth.json")
        context.close()
        print("\n✅ Session saved! You won't need to log in again unless it expires.")

if __name__ == "__main__":
    run_manual_login()