# Udemy Scraper

A hybrid Udemy course scraper combining API and browser automation.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

2. **Save login session (run once):**
   ```bash
   python login_helper.py
   ```
   This opens a browser where you manually log into Udemy. Session is saved for future use.

3. **Scrape a course:**
   ```bash
   python main.py "https://www.udemy.com/course/your-course-slug/"
   ```

4. **Batch scrape multiple courses:**
   ```bash
   python batch_scraper.py courses.txt
   ```
   Where `courses.txt` contains one URL per line.

## Directory Structure

```
udemy_scraper_new/
│
├── login_helper.py          # Run ONCE to save session
├── hybrid_scraper.py        # Core scraping logic
├── batch_scraper.py         # Scrape multiple courses at once
├── main.py                  # Entry point
├── config.py                # All settings in one place
├── requirements.txt         # Dependencies
├── README.md                # Documentation
└── output/                  # Auto-created, scraped results go here
    ├── Course_Title_1.txt   # Human-readable format
    ├── Course_Title_1.json  # Structured JSON
    ├── Course_Title_2.txt
    └── Course_Title_2.json
```

## Files

- **config.py** - All settings in one place (paths, timeouts, headers)
- **login_helper.py** - Save authenticated session (run once before scraping)
- **hybrid_scraper.py** - Core scraping logic (API + Browser modes)
- **batch_scraper.py** - Batch processing multiple courses at once
- **main.py** - Interactive CLI or direct URL argument entry point
- **requirements.txt** - Dependencies (playwright, requests)
- **output/** - Scraped results directory (auto-created on first run)

## Output

Results are saved as:
- `output/Course_Title.txt` - Human-readable format
- `output/Course_Title.json` - Structured JSON format

## Features

✅ API mode (fast, limited data)
✅ Browser mode (slow, complete data)
✅ Persistent login session
✅ Batch processing
✅ JSON + TXT export
