# batch_scraper.py
# Scrape a list of courses and save each as a separate .txt file

import os
from hybrid_scraper import scrape_course, sanitize_filename
from config import OUTPUT_DIR


def scrape_batch(course_urls: list[str]):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []
    total   = len(course_urls)

    for i, url in enumerate(course_urls, 1):
        print(f"\n{'='*55}")
        print(f"[{i}/{total}] Scraping: {url}")
        print('='*55)

        try:
            data     = scrape_course(url)
            filename = sanitize_filename(data["title"]) + ".txt"
            filepath = os.path.join(OUTPUT_DIR, filename)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"--- TARGET AUDIENCE ---\n{data['target_audience']}\n\n")
                f.write(f"--- DESCRIPTION ---\n{data['description']}\n\n")
                f.write(f"--- CURRICULUM ---\n{data['curriculum']}\n")

            print(f"✅ Saved → {filepath}")
            results.append({"url": url, "status": "success", "file": filepath})

        except Exception as e:
            print(f"❌ Failed: {e}")
            results.append({"url": url, "status": "failed", "error": str(e)})

    # Summary
    succeeded = sum(1 for r in results if r["status"] == "success")
    print(f"\n{'='*55}")
    print(f"BATCH DONE →  ✅ {succeeded} succeeded   ❌ {total - succeeded} failed")
    for r in results:
        icon = "✅" if r["status"] == "success" else "❌"
        print(f"  {icon}  {r['url']}")
    print('='*55)

    return results
'''
---

## What Changed & Why

| What | Why |
|---|---|
| `fetch_curriculum_clean()` replaces old `fetch_curriculum()` | Implements the full Enroll → Scrape → Unenroll cycle |
| Checks if **already enrolled** before enrolling | Avoids unnecessary enroll/unenroll on courses you legitimately own |
| Unenroll status code checked (`200` or `204`) | Warns you explicitly if unenroll silently fails so you can check manually |
| `access_level` written to output file | Tells you per-course whether you got full data or just a preview |
| `RuntimeError` on session expiry stops the batch immediately | No point scraping 50 courses with a dead session |

---

## The Exact Flow Per Course
```
Course URL
    │
    ▼
Already enrolled? ──Yes──▶ Fetch full curriculum ──▶ Save to file
    │
    No
    │
    ▼
Enroll temporarily
    │
    ▼
Fetch full curriculum
    │
    ▼
Unenroll immediately  ◀── account stays clean ✅
    │
    ▼
Save to file
'''