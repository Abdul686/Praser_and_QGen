import os

# Root is current project (Q_GEN)
ROOT = os.getcwd()

dirs = [
    "udemy_scraper",
    "udemy_scraper/auth",
    "udemy_scraper/core",
    "udemy_scraper/utils",
    "udemy_scraper/data",
    "udemy_scraper/data/outputs"
]

files = [
    "udemy_scraper/main.py",
    "udemy_scraper/auth/login.py",
    "udemy_scraper/auth/cookie_loader.py",
    "udemy_scraper/core/course_id_extractor.py",
    "udemy_scraper/core/curriculum_api.py",
    "udemy_scraper/core/syllabus_parser.py",
    "udemy_scraper/utils/file_writer.py",
    "udemy_scraper/data/cookies.json",
    "udemy_scraper/requirements.txt"
]

# Create directories
for d in dirs:
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)

# Create empty files
for f in files:
    path = os.path.join(ROOT, f)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as file:
            file.write("")

print("✅ udemy_scraper created inside Q_GEN")