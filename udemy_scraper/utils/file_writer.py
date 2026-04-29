# def save_txt(course_title, content):
#     filename = f"data/outputs/{course_title.replace(' ','_')}.txt"

#     with open(filename, "w", encoding="utf-8") as f:
#         f.write(f"COURSE: {course_title}\n")
#         f.write(content)

#     print(f"✅ Saved {filename}")

import os
import re
from pathlib import Path


# Base project root (Q_GEN/udemy_scraper)
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "data" / "outputs"


def clean_filename(name: str) -> str:
    """
    Remove invalid characters for Windows/Linux filenames
    """
    name = name.strip()
    name = re.sub(r'[\\/*?:"<>|]', "", name)  # remove invalid chars
    name = name.replace(" ", "_")             # replace spaces
    return name


def save_txt(course_title, content):
    try:
        # Ensure output directory exists
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        safe_title = clean_filename(course_title)
        filepath = OUTPUT_DIR / f"{safe_title}.txt"

        # If syllabus is list, convert to string
        if isinstance(content, list):
            content = "\n".join(content)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"COURSE: {course_title}\n\n")
            f.write(content)

        print(f"✅ Saved successfully at: {filepath}")

    except Exception as e:
        print(f"❌ Error saving file: {e}")