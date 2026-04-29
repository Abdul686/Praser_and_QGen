import os
from google import genai
from dotenv import load_dotenv

# Load API key
load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Paths
PROMPT_PATH = os.path.join("prompts", "python_3+years.txt")
OUTPUT_DIR = os.path.join("outputs", "yaml")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "python_3plus_questions.yaml")

# Read prompt
with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    prompt = f.read()

print("Generating coding questions...")

try:
    # response = client.models.generate_content(
    #     model="gemma-3-1b-it",
    #     contents=prompt
    # )
    response = client.models.generate_content(
    model="gemma-3-1b-it",
    contents=prompt,
    config={
        "temperature": 0.3,
        "max_output_tokens": 4000
    }
)


    yaml_output = response.text.strip()

    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Save YAML
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(yaml_output)

    print(f"Saved successfully to: {OUTPUT_FILE}")

except Exception as e:
    print("Error:", e)
