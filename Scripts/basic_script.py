import os
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize client
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Load prompt from file
prompt_path = os.path.join("prompts", "basic_questions.txt")

with open(prompt_path, "r", encoding="utf-8") as f:
    prompt = f.read()

print("--- Running Basic Script ---")

try:
    response = client.models.generate_content(
        model="gemma-3-1b-it",
        contents=prompt
    )

    print(response.text)

    # Save output
    txt_output_dir = os.path.join("outputs", "txt")
    os.makedirs(txt_output_dir, exist_ok=True)

    output_path = os.path.join(txt_output_dir, "basic_questions.txt")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(response.text)

    print(f"\nSaved to {output_path}")
except Exception as e:
    print(f"Error: {e}")
