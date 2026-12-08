# AI Code Reviewer

A command-line tool that reviews local code files using the Google GenAI SDK (`google-genai`) and Pydantic. It outputs a quality score, summary, and actionable bug/improvement feedback, with an option to export the structured review as JSON.

## Features

- Reviews any local source code file passed via the command line
- Enforces structured JSON output using Pydantic schemas (`CodeReview` and `CodeIssue`)
- Prints severity-ranked issues (`low`, `medium`, `high`) with line/function hints and fixes
- Optional `--save` flag to export the full report to `review_report.json`

## Setup

1. Clone the repository and enter the project folder:
   ```bash
   git clone [https://github.com/hassannoor-dev/ai-code-reviewer.git](https://github.com/hassannoor-dev/ai-code-reviewer.git)
   cd ai-code-reviewer
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the root directory and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## Usage

Run a review on any file:
```bash
python review.py path/to/file.py
```

Save the structured output to `review_report.json`:
```bash
python review.py path/to/file.py --save
```

## Configuration

To change the Gemini model, update `MODEL_ID` at the top of `review.py` (default: `gemini-3.5-flash-lite`).