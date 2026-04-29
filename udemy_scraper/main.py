# from core.course_id_extractor import get_course_id
# from core.curriculum_api import fetch_curriculum
# from core.syllabus_parser import parse_syllabus
# from utils.file_writer import save_txt
# from auth.cookie_loader import load_cookies
# import requests


# def get_course_title(url):
#     cookies = load_cookies()
#     r = requests.get(url, cookies=cookies)

#     marker = '"title":"'
#     idx = r.text.find(marker)

#     start = idx + len(marker)
#     end = r.text.find('"', start)

#     return r.text[start:end]


# def run(course_url):
#     print("🔎 Extracting course_id...")
#     course_id = get_course_id(course_url)

#     print("📡 Fetching curriculum...")
#     data = fetch_curriculum(course_id)

#     print("🧠 Parsing syllabus...")
#     syllabus = parse_syllabus(data)

#     title = get_course_title(course_url)

#     print("💾 Saving TXT...")
#     save_txt(title, syllabus)


# if __name__ == "__main__":
#     url = input("Enter course URL:").strip()
#     run(url)

# import sys
# import os
# from pathlib import Path

# # Add the project root to Python path
# PROJECT_ROOT = Path(__file__).parent.parent
# sys.path.insert(0, str(PROJECT_ROOT))

# from udemy_scraper.core.course_id_extractor import get_course_id
# from udemy_scraper.core.curriculum_api import fetch_curriculum
# from udemy_scraper.core.syllabus_parser import parse_syllabus
# from udemy_scraper.utils.file_writer import save_txt
# from udemy_scraper.auth.cookie_loader import load_cookies
# import requests


# def get_course_title(url):
#     try:
#         cookies = load_cookies()
#         r = requests.get(url, cookies=cookies, timeout=10)
#         r.raise_for_status()

#         marker = '"title":"'
#         idx = r.text.find(marker)

#         if idx == -1:
#             return "Unknown Course"

#         start = idx + len(marker)
#         end = r.text.find('"', start)

#         return r.text[start:end]
#     except Exception as e:
#         print(f"❌ Error fetching course title: {e}")
#         return "Unknown Course"


# def run(course_url):
#     try:
#         print("🔎 Extracting course_id...")
#         course_id = get_course_id(course_url)
#         if not course_id:
#             print("❌ Could not extract course ID")
#             return

#         print("📡 Fetching curriculum...")
#         data = fetch_curriculum(course_id)
        
#         # DEBUG: Print the actual response
#         print(f"DEBUG - API Response: {data}")
#         print(f"DEBUG - Response type: {type(data)}")
#         print(f"DEBUG - Response keys: {data.keys() if isinstance(data, dict) else 'Not a dict'}")
        
#         if not data:
#             print("❌ Could not fetch curriculum")
#             return

#         print("🧠 Parsing syllabus...")
#         syllabus = parse_syllabus(data)
#         if not syllabus:
#             print("❌ Could not parse syllabus")
#             return

#         title = get_course_title(course_url)

#         print("💾 Saving TXT...")
#         save_txt(title, syllabus)
#         print("✅ Done!")

#     except Exception as e:
#         print(f"❌ Error in run(): {e}")
#         import traceback
#         traceback.print_exc()


# if __name__ == "__main__":
#     try:
#         url = input("Enter course URL: ").strip()
#         if not url:
#             print("❌ URL cannot be empty")
#             sys.exit(1)
#         run(url)
#     except KeyboardInterrupt:
#         print("\n⚠️  Interrupted by user")
#         sys.exit(0)
#     except Exception as e:
#         print(f"❌ Fatal error: {e}")
#         sys.exit(1)

import sys
from pathlib import Path
from urllib.parse import urlparse
import requests

# Add project root to Python path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from udemy_scraper.core.course_id_extractor import get_course_id
from udemy_scraper.core.curriculum_api import fetch_curriculum
from udemy_scraper.core.syllabus_parser import parse_syllabus
from udemy_scraper.utils.file_writer import save_txt
from udemy_scraper.auth.cookie_loader import load_cookies


def get_base_url(course_url: str):
    parsed = urlparse(course_url)
    return f"{parsed.scheme}://{parsed.netloc}"


def get_course_title(course_url: str, course_id: int):
    """
    Fetch course title directly from Udemy API
    (Reliable method – no HTML parsing)
    """
    try:
        cookies = load_cookies()
        base_url = get_base_url(course_url)

        api_url = f"{base_url}/api-2.0/courses/{course_id}/"
        params = {
            "fields[course]": "title"
        }

        r = requests.get(api_url, params=params, cookies=cookies, timeout=10)
        r.raise_for_status()

        return r.json().get("title", "Unknown Course")

    except Exception as e:
        print(f"❌ Error fetching course title: {e}")
        return "Unknown Course"


def run(course_url: str):
    try:
        print("🔎 Extracting course_id...")
        course_id = get_course_id(course_url)

        if not course_id:
            print("❌ Could not extract course ID")
            return

        print(f"✅ Course ID: {course_id}")

        print("📡 Fetching curriculum...")
        data = fetch_curriculum(course_id)

        if not data:
            print("❌ Could not fetch curriculum")
            return

        print("🧠 Parsing syllabus...")
        syllabus = parse_syllabus(data)

        if not syllabus:
            print("❌ Could not parse syllabus")
            return

        print("🏷 Fetching course title...")
        title = get_course_title(course_url, course_id)

        print("💾 Saving TXT...")
        save_txt(title, syllabus)

        print("✅ Done Successfully!")

    except Exception as e:
        print(f"❌ Error in run(): {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        url = input("Enter course URL: ").strip()

        if not url:
            print("❌ URL cannot be empty")
            sys.exit(1)

        run(url)

    except KeyboardInterrupt:
        print("\n⚠️ Interrupted by user")
        sys.exit(0)

    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)