# Q_Gen

`Q_Gen` is a Python workspace for two related tasks:

1. Generating technical interview questions and MCQs with Google GenAI.
2. Scraping Udemy course curriculum/content to use as source material.

This repository is a collection of scripts rather than a packaged application, so the main workflow is to update a prompt or course URL and run the relevant script directly.

## What Is In This Repo

- `Scripts/`: question-generation scripts for basic, intermediate, Linux, JSON, and YAML outputs.
- `prompts/`: reusable prompt files used by the generation scripts.
- `outputs/`: generated text, JSON, and YAML files.
- `Syllabus/`: scraped syllabus text and debug artifacts.
- `Scrapper/`: older Selenium/Playwright scraping experiments.
- `udemy_scraper/`: older API/cookie-based Udemy scraper.
- `udemy_scraper_new/`: newer Playwright-based Udemy scraper that uses a saved browser session.
- `Question_Gen/`: generated question output snapshots.

## Requirements

- Python 3.10+
- Google GenAI API key
- Google Chrome installed
- Playwright browsers installed for scraping workflows

Top-level Python dependencies are listed in `requirements.txt`:

- `google-genai`
- `python-dotenv`
- `pyyaml`
- `selenium`
- `webdriver-manager`
- `playwright`

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
playwright install
```

### 3. Add environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_genai_key
```

## Main Workflows

### 1. Generate Questions With GenAI

These scripts read a prompt from `prompts/` and save generated output to `outputs/` or the repo root.

Common examples:

```powershell
python Scripts\basic_script.py
python Scripts\intermediate_script.py
python Scripts\generate_yaml.py
python Scripts\Code_yaml.py
python Scripts\linux_script.py
```

What they do:

- `Scripts/basic_script.py`: generates basic questions and saves them to `outputs/txt/basic_questions.txt`.
- `Scripts/intermediate_script.py`: generates intermediate MCQs and saves both TXT and JSON.
- `Scripts/generate_yaml.py`: generates YAML coding questions from `prompts/python_3+years.txt`.
- `Scripts/Code_yaml.py`: writes a YAML question bank to `Coding_Questions.yaml`.
- `Scripts/linux_script.py`: creates a larger Linux MCQ JSON set based on a scraped syllabus.

Notes:

- Most scripts use `GOOGLE_API_KEY` from `.env`.
- Prompt text is stored separately in `prompts/`, so editing prompts usually changes behavior faster than editing code.
- Some scripts use hardcoded model names such as `gemma-3-1b-it` or `gemma-3-27b-it`.

### 2. Scrape Udemy Course Content

There are two scraper implementations in this repo.

### Recommended: `udemy_scraper_new/`

This is the cleaner day-to-day scraper. It uses Playwright with a saved Chrome session and writes course output into `udemy_scraper_new/output/`.

Setup:

```powershell
cd udemy_scraper_new
pip install -r requirements.txt
playwright install
```

Save your login session once:

```powershell
python login_helper.py
```

Then scrape courses:

```powershell
python main.py
```

Current behavior:

- Edit `udemy_scraper_new/main.py` and update the `COURSES` list.
- The batch runner calls `scrape_batch(...)`.
- Output is saved as one `.txt` file per course in `udemy_scraper_new/output/`.

Important config:

- `udemy_scraper_new/config.py` contains the base URL, session directory, output directory, and login-related settings.
- Review those paths before running on another machine.

### Legacy: `udemy_scraper/`

This version uses cookies plus Udemy API endpoints.

Typical flow:

```powershell
python udemy_scraper\auth\login.py
python udemy_scraper\main.py
```

This older implementation is still useful for reference, but `udemy_scraper_new/` appears to be the main maintained path in this repo.

## Example Output Locations

- `outputs/txt/`: plain-text generated questions
- `outputs/json/`: generated MCQ JSON files
- `outputs/yaml/`: YAML question banks
- `udemy_scraper_new/output/`: scraped Udemy course summaries/curriculum
- `udemy_scraper/data/outputs/`: legacy scraper output
- `Syllabus/syllabus.txt`: scraped syllabus text used by some generation scripts

## Typical End-to-End Flow

For Linux or course-based question generation:

1. Scrape a course syllabus into `Syllabus/syllabus.txt`.
2. Adjust the prompt in `prompts/linux.prompt.txt`.
3. Run `python Scripts\linux_script.py`.
4. Review the generated JSON in `outputs/json/`.

For coding question generation:

1. Edit the relevant prompt in `prompts/`.
2. Run the matching script in `Scripts/`.
3. Review the generated TXT, JSON, or YAML output.

## Repo Notes

- This repo includes generated outputs and local session artifacts.
- `venv/` is currently present in the workspace, but it is usually better not to commit virtual environments.
- Some scraper files contain machine-specific paths or org-specific configuration, so review them before reuse.
- If Playwright login stops working, rerun `udemy_scraper_new/login_helper.py` to refresh the saved session.

## Suggested Next Cleanup

If you want to evolve this project further, the highest-value cleanup would be:

- move secrets and login details fully into `.env`
- add one unified CLI entrypoint
- normalize paths so scripts do not depend on machine-specific folders
- separate legacy scrapers from the current supported workflow
