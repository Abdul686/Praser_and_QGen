import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

prompt = """
Act as a Senior Technical Recruiter and Engineering Lead. 
Generate 20 Python coding interview questions for candidates with 3-7 years of experience.

**Requirements:**
1. Output MUST be in valid YAML format.
2. Structure must strictly follow the example below.
3. Difficulty levels should be diverse: EASY, MEDIUM, HARD.
4. Total Questions: 20.
5. Each question must have exactly 15 test cases.
6. Do NOT include markdown formatting (like ```yaml). Just raw YAML text.

**Strict Output Format (Example):**
- id: 1
  title: Reverse a Number

  description: Write a program to reverse a number without using any inbuilt function.
  function:
    python: 'def solve(n):'
  tests_cases:
    - input: 123
      expected: 321
    - input: -456
      expected: -654
    - input: 0
      expected: 0
    - input: 1000
      expected: 1
    - input: 7
      expected: 7
    - input: 123456
      expected: 654321
    ... (generate 9 more tests)

**Generate the full YAML content now:**
"""

print("--- Requesting Coding Challenges from Gemma-3-27b-it ---")

try:
    response = client.models.generate_content(
        model='gemma-3-27b-it', 
        contents=prompt
    )
    
    yaml_content = response.text
    
    if yaml_content.startswith("```yaml"):
        yaml_content = yaml_content.replace("```yaml", "").replace("```", "")
    
    print("\nGenerated Content (Preview first 500 chars):\n")
    print(yaml_content[:500] + "...\n")
    
    filename = "Coding_Questions.yaml"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(yaml_content)
        
    print(f"\n Success! 20 Questions saved to: {filename}")

except Exception as e:
    print(f" An error occurred: {e}")