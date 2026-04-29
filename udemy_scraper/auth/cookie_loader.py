import json
from pathlib import Path

def load_cookies():
    # Try both locations
    cookies_paths = [
        Path(__file__).parent / "cookies.json",  # d:\Desktop\Q_Gen\udemy_scraper\auth\cookies.json
        Path(__file__).parent.parent / "data" / "cookies.json"  # d:\Desktop\Q_Gen\udemy_scraper\data\cookies.json
    ]
    
    cookies_data = None
    for path in cookies_paths:
        try:
            with open(path, 'r') as f:
                cookies_data = json.load(f)
                print(f"✅ Loaded cookies from: {path}")
                break
        except FileNotFoundError:
            continue
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON in: {path}")
            continue
    
    if not cookies_data:
        print("❌ Cookies file not found in either location")
        return {}
    
    # Convert array format to dict format for requests
    if isinstance(cookies_data, list):
        cookies_dict = {}
        for cookie in cookies_data:
            cookies_dict[cookie['name']] = cookie['value']
        return cookies_dict
    
    # If already in dict format
    return cookies_data