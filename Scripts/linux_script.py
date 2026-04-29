"""
================================================================================
  generate_mcq_questions.py
  Reads  : Q_GEN/Syllabus/syllabus.txt
           prompts/mcq_linux_prompt_template.txt
  Writes : Q_GEN/outputs/json/linux_mcq_questions.json
           Q_GEN/outputs/json/linux_mcq_questions_YYYYMMDD_HHMMSS.json  (backup)
================================================================================
"""

import os
import json
import time
import re
from datetime import datetime
from google import genai
from dotenv import load_dotenv

# ─────────────────────────────────────────────
# CONFIGURATION  ← edit these as needed
# ─────────────────────────────────────────────
SYLLABUS_FILE    = os.path.join("Q_GEN", "Syllabus", "syllabus.txt")
PROMPT_TEMPLATE  = os.path.join("prompts", "linux.prompt.txt")
OUTPUT_DIR       = os.path.join("Q_GEN", "outputs", "json")
OUTPUT_FILE      = os.path.join(OUTPUT_DIR, "linux_mcq_questions.json")

TOTAL_QUESTIONS      = 200
QUESTIONS_PER_BATCH  = 20                        # 10 batches × 20 = 200
TOTAL_BATCHES        = TOTAL_QUESTIONS // QUESTIONS_PER_BATCH

MODEL_NAME           = "gemma-3-27b-it"
MAX_OUTPUT_TOKENS    = 3000
TEMPERATURE          = 0.4
RETRY_LIMIT          = 3                         # retries per failed batch
RETRY_DELAY          = 5                         # seconds between retries
CHUNK_CHARS          = 6000                      # syllabus chars fed per batch

# ─────────────────────────────────────────────
# SETUP
# ─────────────────────────────────────────────
load_dotenv()
os.makedirs(OUTPUT_DIR, exist_ok=True)

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# ─────────────────────────────────────────────
# LOAD FILES
# ─────────────────────────────────────────────
print("=" * 60)
print("  Linux MCQ Generator")
print("=" * 60)

if not os.path.exists(SYLLABUS_FILE):
    raise FileNotFoundError(
        f"Syllabus not found at: {SYLLABUS_FILE}\n"
        "Run the Udemy scraper first to generate syllabus.txt"
    )

with open(SYLLABUS_FILE, "r", encoding="utf-8") as f:
    syllabus_text = f.read()

with open(PROMPT_TEMPLATE, "r", encoding="utf-8") as f:
    prompt_template = f.read()

total_chars = len(syllabus_text)
print(f"✔  Syllabus loaded   : {SYLLABUS_FILE}  ({total_chars} chars)")
print(f"✔  Prompt template   : {PROMPT_TEMPLATE}")
print(f"✔  Target questions  : {TOTAL_QUESTIONS}  ({TOTAL_BATCHES} batches × {QUESTIONS_PER_BATCH})")
print(f"✔  Output path       : {OUTPUT_FILE}")
print()

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def get_syllabus_chunk(batch_index: int) -> str:
    """
    Slice the syllabus into overlapping chunks so each batch gets
    a different portion, ensuring full coverage across 10 batches.
    """
    step = max(1, (total_chars - CHUNK_CHARS) // (TOTAL_BATCHES - 1))
    start = min(batch_index * step, total_chars - CHUNK_CHARS)
    start = max(0, start)
    return syllabus_text[start: start + CHUNK_CHARS]


def build_prompt(batch_index: int) -> str:
    start_id   = batch_index * QUESTIONS_PER_BATCH + 1
    chunk      = get_syllabus_chunk(batch_index)
    return (
        prompt_template
        .replace("{QUESTIONS_PER_BATCH}", str(QUESTIONS_PER_BATCH))
        .replace("{BATCH_NUMBER}",        str(batch_index + 1))
        .replace("{TOTAL_BATCHES}",       str(TOTAL_BATCHES))
        .replace("{START_ID}",            str(start_id))
        .replace("{SYLLABUS_CHUNK}",      chunk)
    )


def extract_json(raw: str) -> list:
    """
    Robustly extract a JSON array from model output even if it is wrapped
    in markdown fences or has a short preamble.
    """
    # Strip markdown code fences
    raw = re.sub(r"```(?:json)?", "", raw, flags=re.IGNORECASE).strip()

    # Try direct parse first
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Find first '[' … last ']'
    start = raw.find("[")
    end   = raw.rfind("]")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(raw[start: end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError("Could not extract valid JSON array from model output.")


def validate_question(q: dict) -> bool:
    """Check a question dict has all required fields in the correct shape."""
    required = {"question", "options", "answer", "explanation", "difficulty", "topic"}
    if not required.issubset(q.keys()):
        return False
    if not isinstance(q["options"], list) or len(q["options"]) != 4:
        return False
    if q["answer"] not in q["options"]:
        return False
    return True


def deduplicate(questions: list) -> list:
    """Remove questions with duplicate text (case-insensitive)."""
    seen  = set()
    clean = []
    for q in questions:
        key = q.get("question", "").lower().strip()
        if key and key not in seen:
            seen.add(key)
            clean.append(q)
    return clean


def renumber(questions: list) -> list:
    """Reassign sequential IDs after deduplication."""
    for idx, q in enumerate(questions, start=1):
        q["id"] = idx
    return questions

# ─────────────────────────────────────────────
# MAIN GENERATION LOOP
# ─────────────────────────────────────────────
all_questions  = []
failed_batches = []

for batch_idx in range(TOTAL_BATCHES):
    batch_num  = batch_idx + 1
    prompt_str = build_prompt(batch_idx)

    print(f"[Batch {batch_num:>2}/{TOTAL_BATCHES}] Generating {QUESTIONS_PER_BATCH} questions …", end=" ", flush=True)

    success = False
    for attempt in range(1, RETRY_LIMIT + 1):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt_str,
                config={
                    "temperature":       TEMPERATURE,
                    "max_output_tokens": MAX_OUTPUT_TOKENS,
                }
            )
            raw_text = response.text.strip()
            batch    = extract_json(raw_text)

            # Validate each question; keep only well-formed ones
            valid   = [q for q in batch if validate_question(q)]
            invalid = len(batch) - len(valid)

            all_questions.extend(valid)
            status = f"✔  {len(valid)} valid"
            if invalid:
                status += f"  (⚠ {invalid} malformed, skipped)"
            print(status)
            success = True
            break

        except Exception as exc:
            if attempt < RETRY_LIMIT:
                print(f"\n   ⚠  Attempt {attempt} failed: {exc}. Retrying in {RETRY_DELAY}s …", end=" ")
                time.sleep(RETRY_DELAY)
            else:
                print(f"\n   ❌  Batch {batch_num} failed after {RETRY_LIMIT} attempts: {exc}")
                failed_batches.append(batch_num)

    # Small cooldown to avoid rate-limiting
    time.sleep(1.2)

# ─────────────────────────────────────────────
# POST-PROCESS
# ─────────────────────────────────────────────
print()
print("─" * 60)
print("Post-processing …")

all_questions = deduplicate(all_questions)
all_questions = renumber(all_questions)

print(f"  Total unique questions : {len(all_questions)}")
if failed_batches:
    print(f"  Failed batches         : {failed_batches}  ← rerun to fill gaps")

# ─────────────────────────────────────────────
# SAVE OUTPUT
# ─────────────────────────────────────────────
# Primary output
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(all_questions, f, indent=2, ensure_ascii=False)

# Timestamped backup  (so reruns don't overwrite)
ts          = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_name = f"linux_mcq_questions_{ts}.json"
backup_path = os.path.join(OUTPUT_DIR, backup_name)
with open(backup_path, "w", encoding="utf-8") as f:
    json.dump(all_questions, f, indent=2, ensure_ascii=False)

# ─────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────
print()
print("=" * 60)
print("  DONE")
print("=" * 60)
print(f"  Primary file   : {OUTPUT_FILE}")
print(f"  Backup file    : {backup_path}")
print(f"  Total saved    : {len(all_questions)} questions")

# Difficulty breakdown
diff_counts = {"easy": 0, "intermediate": 0, "hard": 0}
for q in all_questions:
    diff_counts[q.get("difficulty", "easy")] = (
        diff_counts.get(q.get("difficulty", "easy"), 0) + 1
    )
print(f"  Easy           : {diff_counts['easy']}")
print(f"  Intermediate   : {diff_counts['intermediate']}")
print(f"  Hard           : {diff_counts['hard']}")
print()

# Preview first 2 questions
print("── Preview ──────────────────────────────────────────")
for q in all_questions[:2]:
    print(f"\n  [{q['id']}] [{q['difficulty'].upper()}] {q['question']}")
    for i, opt in enumerate(q["options"], 1):
        marker = "✓" if opt == q["answer"] else " "
        print(f"      {marker} {i}. {opt}")
    print(f"      💡 {q['explanation']}")
print()