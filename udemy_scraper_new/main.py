# main.py  — the only file you need to edit day-to-day

from batch_scraper import scrape_batch

COURSES = [
    "https://azirotechnologies.udemy.com/course/the-ai-ethics-course-2025-work-with-ai-responsibly/",
    "https://azirotechnologies.udemy.com/course/claude-code-the-practical-guide/",
    # Add more URLs here...
]

if __name__ == "__main__":
    scrape_batch(COURSES)