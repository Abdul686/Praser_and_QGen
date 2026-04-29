"""
================================================================================
  FIXED UDEMY SCRAPER - Balanced Filtering
  Extracts module titles and lecture names for ISTQB AI Testing course
================================================================================
"""

import os
import sys
import re
import asyncio
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

# ═════════════════════════════════════════════════════════════════════════════
COURSE_URL = "https://azirotechnologies.udemy.com/course/isqtb-ai-testing-ct-ai/"
UDEMY_EMAIL = "traininguser31@azirolearn.com"
UDEMY_PASSWORD = "User@31"
# ═════════════════════════════════════════════════════════════════════════════

# Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "Syllabus")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "syllabus.txt")

HEADLESS_MODE = False
DEBUG_MODE = True
WAIT_TIMEOUT = 45000

# ─────────────────────────────────────────────
# TEXT CLEANING
# ─────────────────────────────────────────────
def clean_text(text):
    """Remove timestamps and clean whitespace"""
    if not text:
        return ""
    
    # Remove time indicators
    text = re.sub(r"•\s*\d+:\d+", "", text)
    text = re.sub(r"\d+\s*lectures?\s*•\s*\d+min", "", text)
    text = re.sub(r"\d+\s*lectures?", "", text)
    text = re.sub(r"\d+h\s*\d+m", "", text)
    text = re.sub(r"\d+\s*min", "", text)
    text = re.sub(r"\(\d+:\d+\)", "", text)
    
    # Clean whitespace
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()

def is_valid_curriculum_item(text):
    """Check if text is valid curriculum content"""
    if not text or len(text) < 3:
        return False
    
    text_lower = text.lower().strip()
    
    # STRICT BLOCKLIST - UI elements and metadata only
    strict_blocklist = [
        # Exact matches for UI navigation
        'overview', 'curriculum', 'instructor', 'reviews',
        'add to interests', 'show less', 'show more', 'show all',
        
        # Page elements
        'get the app', 'about us', 'terms', 'privacy policy',
        'cookie', 'sitemap', 'accessibility', 'helpful?',
        
        # Metadata indicators
        'students', 'ratings', 'bestseller', 'days ago', 'week ago',
        'total hours', 'total mins',
        
        # Generic marketing (not curriculum)
        'requirements', 'who this course',
        'thank you', 'good course', 'explanation is nice',
    ]
    
    # Check exact matches
    if text_lower in strict_blocklist:
        return False
    
    # Check partial matches for obvious UI text
    ui_patterns = [
        r'^(none\.|yes|no)$',
        r'^\d+,?\d*$',  # Just numbers
        r'^[\d\s\.,•\-]+$',  # Only numbers and punctuation
    ]
    
    for pattern in ui_patterns:
        if re.match(pattern, text_lower):
            return False
    
    # Reject very long strings (likely descriptions)
    if len(text) > 200:
        return False
    
    return True

# ─────────────────────────────────────────────
# MAIN FUNCTION
# ─────────────────────────────────────────────
async def scrape_curriculum():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("=" * 70)
    print("  UDEMY SCRAPER - ISTQB AI TESTING")
    print("=" * 70)
    print(f"  Course: {COURSE_URL}")
    print(f"  Output: {OUTPUT_FILE}")
    print("=" * 70)
    print()
    
    async with async_playwright() as p:
        print("🚀  Launching browser...")
        browser = await p.chromium.launch(headless=HEADLESS_MODE)
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        
        page = await context.new_page()
        
        # Login
        print("🔐  Logging in...")
        login_url = "https://azirotechnologies.udemy.com/join/login-popup/"
        await page.goto(login_url, timeout=WAIT_TIMEOUT)
        await asyncio.sleep(2)
        
        await page.fill('input[name="email"]', UDEMY_EMAIL)
        await page.fill('input[name="password"]', UDEMY_PASSWORD)
        
        try:
            await page.click('button[type="submit"]', timeout=3000)
            print("✔  Login submitted")
        except:
            pass
        
        await asyncio.sleep(5)
        
        # Navigate to course
        print("🌐  Loading course...")
        await page.goto(COURSE_URL, timeout=WAIT_TIMEOUT)
        await asyncio.sleep(3)
        
        # Wait for curriculum
        print("⏳  Waiting for curriculum...")
        try:
            await page.wait_for_selector("[data-purpose='curriculum-section-container']", timeout=20000)
            print("✔  Curriculum loaded")
        except:
            print("⚠  Using alternate wait")
        
        # Scroll
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(2)
        
        # Expand sections
        print("🔽  Expanding sections...")
        for i in range(25):
            collapsed = await page.query_selector_all("[aria-expanded='false']")
            if not collapsed:
                break
            
            expanded_this_round = 0
            for elem in collapsed:
                try:
                    await elem.click(timeout=500)
                    expanded_this_round += 1
                    await asyncio.sleep(0.1)
                except:
                    pass
            
            if DEBUG_MODE and expanded_this_round > 0:
                print(f"   Round {i+1}: Expanded {expanded_this_round}")
            
            if expanded_this_round == 0:
                break
        
        print("✔  Expansion complete")
        await asyncio.sleep(2)
        
        # Save debug HTML
        if DEBUG_MODE:
            debug_file = os.path.join(OUTPUT_DIR, "debug_page.html")
            html = await page.content()
            with open(debug_file, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"🐛  Saved: {debug_file}")
        
        # Extract curriculum
        print("📋  Extracting curriculum...")
        
        results = []
        sections = await page.query_selector_all("[data-purpose='curriculum-section-container']")
        
        if not sections:
            sections = await page.query_selector_all("div.ud-accordion-panel")
        
        if not sections:
            print("   ⚠  No section containers found, trying alternate method...")
            sections = await page.query_selector_all("div[class*='curriculum-section']")
        
        print(f"   → Found {len(sections)} sections")
        
        for idx, sec in enumerate(sections, 1):
            # Extract section title
            section_title = None
            
            title_selectors = [
                "[data-purpose='section-title']",
                "span[class*='section-title']",
                "button[class*='section'] span",
            ]
            
            for sel in title_selectors:
                try:
                    elem = await sec.query_selector(sel)
                    if elem:
                        raw = await elem.inner_text()
                        cleaned = clean_text(raw)
                        if cleaned and len(cleaned) > 3:
                            section_title = cleaned
                            break
                except:
                    pass
            
            # Extract lectures
            lectures = []
            
            lecture_selectors = [
                "span[data-purpose='item-title']",
                "[data-purpose='item-title']",
                "span[class*='item-title']",
            ]
            
            for sel in lecture_selectors:
                try:
                    lec_elems = await sec.query_selector_all(sel)
                    for elem in lec_elems:
                        raw = await elem.inner_text()
                        cleaned = clean_text(raw)
                        
                        if cleaned and is_valid_curriculum_item(cleaned):
                            lectures.append(cleaned)
                except:
                    pass
            
            # Deduplicate
            lectures = list(dict.fromkeys(lectures))
            
            if section_title and lectures:
                results.append((section_title, lectures))
                if DEBUG_MODE:
                    print(f"   ✓ Section {idx}: {section_title} ({len(lectures)} lectures)")
        
        await browser.close()
        print("✔  Browser closed")
        
        # Post-process
        print("🧹  Post-processing...")
        
        clean_results = []
        for title, lectures in results:
            # Remove lectures that are actually section metadata
            clean_lecs = []
            for lec in lectures:
                lec_lower = lec.lower()
                
                # Skip if it's section metadata
                if any(x in lec_lower for x in ['quiz', 'supplementary', 'articles for chapter']):
                    continue
                
                # Skip if duplicate of title
                if lec_lower == title.lower():
                    continue
                
                clean_lecs.append(lec)
            
            if clean_lecs:
                clean_results.append((title, clean_lecs))
        
        if not clean_results:
            print()
            print("=" * 70)
            print("❌  NO CONTENT EXTRACTED")
            print("=" * 70)
            print("    Check debug_page.html to see what was on the page")
            sys.exit(1)
        
        # Format output
        output_lines = []
        
        for idx, (title, lectures) in enumerate(clean_results, start=1):
            # Check if title has Chapter/Module prefix
            has_prefix = bool(re.match(r'^(chapter|module|section)\s+\d+', title, re.I))
            
            if has_prefix:
                output_lines.append(title)
            else:
                output_lines.append(f"Module {idx} - {title}")
            
            # Add lectures
            for lec in lectures:
                output_lines.append(f"    {lec}")
            
            output_lines.append("")
        
        # Remove trailing blank
        while output_lines and output_lines[-1] == "":
            output_lines.pop()
        
        # Save
        final_output = "\n".join(output_lines)
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(final_output)
        
        # Summary
        total_modules = len(clean_results)
        total_lectures = sum(len(lecs) for _, lecs in clean_results)
        
        print()
        print("=" * 70)
        print("✅  EXTRACTION SUCCESSFUL")
        print("=" * 70)
        print(f"  File: {OUTPUT_FILE}")
        print(f"  Modules: {total_modules}")
        print(f"  Lectures: {total_lectures}")
        print("=" * 70)
        print()
        print("Preview (first 60 lines):")
        print("-" * 70)
        for line in output_lines[:60]:
            print(line)
        if len(output_lines) > 60:
            print("...")
        print()

if __name__ == "__main__":
    try:
        asyncio.run(scrape_curriculum())
    except KeyboardInterrupt:
        print("\n⚠  Interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌  Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)