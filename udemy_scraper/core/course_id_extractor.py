# import requests
# from auth.cookie_loader import load_cookies

# def get_course_id(course_url):
#     cookies = load_cookies()
#     r = requests.get(course_url, cookies=cookies)

#     marker = '"courseId":'
#     idx = r.text.find(marker)

#     start = idx + len(marker)
#     end = r.text.find(",", start)

#     return r.text[start:end].strip()

from urllib.parse import urlparse
import requests
from auth.cookie_loader import load_cookies




def extract_slug(course_url: str):
    path = urlparse(course_url.strip()).path

    # Remove trailing slash
    path = path.rstrip("/")

    parts = path.split("/")

    if "course" in parts:
        idx = parts.index("course")
        if idx + 1 < len(parts):
            return parts[idx + 1]

    raise ValueError(f"Invalid Udemy course URL: {course_url}")


def get_base_url(course_url: str):
    parsed = urlparse(course_url)
    return f"{parsed.scheme}://{parsed.netloc}"


def get_course_id(course_url: str):
    slug = extract_slug(course_url)
    base_url = get_base_url(course_url)

    cookies = load_cookies()

    api = f"{base_url}/api-2.0/courses/{slug}/"

    r = requests.get(api, cookies=cookies)
    r.raise_for_status()

    return r.json()["id"]