import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Read prompt
with open("prompts/intermediate_json.txt", "r", encoding="utf-8") as f:
    prompt = f.read()

try:
    response = client.models.generate_content(
        model="gemma-3-1b-it",
        contents=prompt
    )

    raw_output = response.text.strip()

    print("\n--- RAW MODEL OUTPUT ---\n")
    print(raw_output)
    print("\n------------------------\n")

    # Clean markdown JSON if present
    if raw_output.startswith("```"):
        raw_output = raw_output.split("```")[1]
        if raw_output.startswith("json"):
            raw_output = raw_output[4:]
        raw_output = raw_output.strip()

    structured_json = json.loads(raw_output)

    os.makedirs("outputs/json", exist_ok=True)
    os.makedirs("outputs/txt", exist_ok=True)

    with open("outputs/json/intermediate_questions.json", "w", encoding="utf-8") as f:
        json.dump(structured_json, f, indent=4)

    with open("outputs/txt/intermediate_questions.txt", "w", encoding="utf-8") as f:
        for q in structured_json["questions"]:
            f.write(f"Question {q['question_number']}: {q['question']}\n")
            for key, value in q["options"].items():
                f.write(f"{key}. {value}\n")
            f.write(f"Correct Answer: {q['correct_answer']}\n")
            f.write("-" * 50 + "\n")

    print("✅ Saved structured JSON and formatted TXT successfully.")

except Exception as e:
    print("Error:", e)
