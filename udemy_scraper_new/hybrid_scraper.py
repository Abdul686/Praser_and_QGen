# # hybrid_scraper.py
# # Reverted to original working browser-based DOM extraction via Playwright.
# # The API/hybrid approach was overengineered — this is simpler and proven to work.

# import re
# from playwright.sync_api import sync_playwright
# from config import USER_DATA_DIR, PAGE_LOAD_TIMEOUT, EMAIL, PASSWORD


# # ── Helpers ───────────────────────────────────────────────────────────────────

# def sanitize_filename(name: str) -> str:
#     return re.sub(r'[<>:"/\\|?*]', '', name).strip()


# def clean_syllabus_text(raw_text: str) -> str:
#     """Remove timestamps, Preview tags, quiz labels — leave only topic names."""
#     no_times   = re.sub(r'\b\d{1,2}:\d{2}(:\d{2})?\b', '', raw_text)
#     no_preview = re.sub(r'Preview|quiz', '', no_times, flags=re.IGNORECASE)
#     lines      = [line.strip() for line in no_preview.split('\n') if line.strip()]
#     return '\n'.join(lines)


# # ── Core Scraper ──────────────────────────────────────────────────────────────

# def scrape_course(course_url: str) -> dict:
#     """
#     Scrape a single Udemy course using Playwright (browser DOM extraction).
#     Uses persistent session. Falls back to credential login if session expired.
#     """
#     with sync_playwright() as p:
#         print("[Browser] Launching...")
#         context = p.chromium.launch_persistent_context(
#             USER_DATA_DIR,
#             headless=False,   # ← set to True once confirmed working
#             viewport={"width": 1280, "height": 800}
#         )
#         page = context.new_page()

#         print(f"[Browser] Navigating to: {course_url}")
#         page.goto(course_url)

#         # ── Step 1: Handle login only if session expired ──────────────────────
#         try:
#             if page.locator("input[name='email']").is_visible(timeout=5000):
#                 print("[Browser] Session expired. Logging in with credentials...")
#                 page.fill("input[name='email']", EMAIL)
#                 page.fill("input[name='password']", PASSWORD)
#                 page.click("button[type='submit']")
#                 page.wait_for_url(course_url, timeout=60000)
#                 print("[Browser] Login successful ✅")
#             else:
#                 print("[Browser] Session active. Skipping login ✅")
#         except Exception:
#             print("[Browser] Already logged in. Proceeding...")

#         # ── Step 2: Wait for curriculum to load ───────────────────────────────
#         print("[Browser] Waiting for curriculum to load...")
#         try:
#             page.wait_for_selector(
#                 '[data-purpose="course-curriculum"]',
#                 timeout=PAGE_LOAD_TIMEOUT
#             )
#             print("[Browser] Curriculum found ✅")
#         except Exception:
#             print("[Browser] Warning: curriculum selector timed out. Extracting whatever is loaded...")

#         # ── Step 3: Expand all sections ───────────────────────────────────────
#         try:
#             expand_btn = page.locator(
#                 'button[data-purpose="expand-toggle"], button:has-text("Expand all sections")'
#             ).first
#             if expand_btn.is_visible(timeout=3000):
#                 print("[Browser] Expanding all sections...")
#                 expand_btn.click()
#                 page.wait_for_timeout(1500)
#         except Exception:
#             print("[Browser] Expand button not found — may already be expanded.")

#         # ── Step 4: Extract data directly from DOM ────────────────────────────
#         print("[Browser] Extracting content from DOM...")

#         # Curriculum / Syllabus
#         curriculum_raw = ""
#         cur_loc = page.locator('[data-purpose="course-curriculum"]')
#         if cur_loc.count() > 0:
#             curriculum_raw = cur_loc.inner_text()
#         clean_curriculum = clean_syllabus_text(curriculum_raw)

#         # Target Audience
#         audience_raw = ""
#         aud_loc = page.locator('[data-purpose="target-audience"]')
#         if aud_loc.count() > 0:
#             audience_raw = aud_loc.inner_text()

#         # Description
#         desc_raw = ""
#         desc_loc = page.locator('[data-purpose="course-description"]')
#         if desc_loc.count() > 0:
#             desc_raw = desc_loc.inner_text()

#         # Title from page <title> tag
#         title = page.title().replace("| Udemy", "").strip()

#         context.close()

#     return {
#         "title":           title,
#         "curriculum":      clean_curriculum,
#         "target_audience": audience_raw,
#         "description":     desc_raw,
#     }

# hybrid_scraper.py
# Browser-based DOM extraction via Playwright using real Chrome (bypasses Cloudflare).

import re
from playwright.sync_api import sync_playwright
from config import USER_DATA_DIR, PAGE_LOAD_TIMEOUT, EMAIL, PASSWORD


# ── Helpers ───────────────────────────────────────────────────────────────────

def sanitize_filename(name: str) -> str:
    return re.sub(r'[<>:"/\\|?*]', '', name).strip()


def clean_syllabus_text(raw_text: str) -> str:
    """Remove timestamps, Preview tags, quiz labels — leave only topic names."""
    no_times   = re.sub(r'\b\d{1,2}:\d{2}(:\d{2})?\b', '', raw_text)
    no_preview = re.sub(r'Preview|quiz', '', no_times, flags=re.IGNORECASE)
    lines      = [line.strip() for line in no_preview.split('\n') if line.strip()]
    return '\n'.join(lines)


# ── Core Scraper ──────────────────────────────────────────────────────────────

def scrape_course(course_url: str) -> dict:
    """
    Scrape a single Udemy course using Playwright (browser DOM extraction).
    Uses real Chrome to bypass Cloudflare bot detection.
    Uses persistent session. Falls back to credential login if session expired.
    """
    with sync_playwright() as p:
        print("[Browser] Launching...")
        # context = p.chromium.launch_persistent_context(
        #     USER_DATA_DIR,
        #     headless=False,          # ← set to True once confirmed working
        #     channel="chrome",        # ← uses real installed Chrome (bypasses Cloudflare)
        #     viewport={"width": 1280, "height": 800}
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
                viewport={"width": 1280, "height": 800}
            )
        page = context.new_page()

        print(f"[Browser] Navigating to: {course_url}")
        page.goto(course_url)

        # ── Step 1: Handle login only if session expired ──────────────────────
        try:
            if page.locator("input[name='email']").is_visible(timeout=5000):
                print("[Browser] Session expired. Logging in with credentials...")
                page.fill("input[name='email']", EMAIL)
                page.fill("input[name='password']", PASSWORD)
                page.click("button[type='submit']")
                page.wait_for_url(course_url, timeout=60000)
                print("[Browser] Login successful ✅")
            else:
                print("[Browser] Session active. Skipping login ✅")
        except Exception:
            print("[Browser] Already logged in. Proceeding...")

        # ── Step 2: Wait for curriculum to load ───────────────────────────────
        print("[Browser] Waiting for curriculum to load...")
        try:
            page.wait_for_selector(
                '[data-purpose="course-curriculum"]',
                timeout=PAGE_LOAD_TIMEOUT
            )
            print("[Browser] Curriculum found ✅")
        except Exception:
            print("[Browser] Warning: curriculum selector timed out. Extracting whatever is loaded...")

        # ── Step 3: Expand all sections ───────────────────────────────────────
        try:
            expand_btn = page.locator(
                'button[data-purpose="expand-toggle"], button:has-text("Expand all sections")'
            ).first
            if expand_btn.is_visible(timeout=3000):
                print("[Browser] Expanding all sections...")
                expand_btn.click()
                page.wait_for_timeout(1500)
        except Exception:
            print("[Browser] Expand button not found — may already be expanded.")

        # ── Step 4: Extract data directly from DOM ────────────────────────────
        print("[Browser] Extracting content from DOM...")

        # Curriculum / Syllabus
        curriculum_raw = ""
        cur_loc = page.locator('[data-purpose="course-curriculum"]')
        if cur_loc.count() > 0:
            curriculum_raw = cur_loc.inner_text()
        clean_curriculum = clean_syllabus_text(curriculum_raw)

        # Target Audience
        audience_raw = ""
        aud_loc = page.locator('[data-purpose="target-audience"]')
        if aud_loc.count() > 0:
            audience_raw = aud_loc.inner_text()

        # Description
        desc_raw = ""
        desc_loc = page.locator('[data-purpose="course-description"]')
        if desc_loc.count() > 0:
            desc_raw = desc_loc.inner_text()

        # Title from page <title> tag
        title = page.title().replace("| Udemy", "").strip()

        context.close()

    return {
        "title":           title,
        "curriculum":      clean_curriculum,
        "target_audience": audience_raw,
        "description":     desc_raw,
    }