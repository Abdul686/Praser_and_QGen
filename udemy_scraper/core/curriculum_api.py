import requests
from auth.cookie_loader import load_cookies

BASE = "https://www.udemy.com/api-2.0/courses/{}/subscriber-curriculum-items/"

def fetch_curriculum(course_id):
    cookies = load_cookies()

    params = {
        "page_size": 1000,
        "fields[lecture]": "title",
        "fields[chapter]": "title",
    }

    url = BASE.format(course_id)
    r = requests.get(url, cookies=cookies, params=params)

    return r.json()