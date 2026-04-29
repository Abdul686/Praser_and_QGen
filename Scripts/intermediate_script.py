import os
import json
from datetime import datetime
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize client
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# File paths
PROMPT_FILE = os.path.join("prompts", "intermediate.txt")
TXT_FOLDER = os.path.join("outputs", "txt")
JSON_FOLDER = os.path.join("outputs", "json")

# Read prompt from file
with open(PROMPT_FILE, "r", encoding="utf-8") as f:
    prompt = f.read()

print("--- Requesting MCQs from model ---")

try:
    response = client.models.generate_content(
        model="gemma-3-1b-it",
        contents=prompt
    )

    mcq_text = response.text
    print("\nGenerated Content:\n")
    print(mcq_text)

    # Ensure output directories exist
    os.makedirs(TXT_FOLDER, exist_ok=True)
    os.makedirs(JSON_FOLDER, exist_ok=True)

    # Unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    txt_path = os.path.join(TXT_FOLDER, f"mcq_{timestamp}.txt")
    json_path = os.path.join(JSON_FOLDER, f"mcq_{timestamp}.json")

    # Save TXT
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(mcq_text)

    # Save JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"questions": mcq_text}, f, indent=2)

    print(f"\nSaved TXT to: {txt_path}")
    print(f"Saved JSON to: {json_path}")

except Exception as e:
    print(f"Error: {e}")
