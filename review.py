import argparse
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, Field

load_dotenv()

MODEL_ID = "gemini-3.5-flash-lite"


class CodeIssue(BaseModel):
    line_hint: str = Field(description="Function name or approximate line/section")
    severity: str = Field(description="Must be 'low', 'medium', or 'high'")
    problem: str = Field(description="Concise explanation of the bug or flaw")
    fix: str = Field(description="Actionable fix")


class CodeReview(BaseModel):
    file_name: str
    quality_score: int = Field(description="Score from 1 to 10")
    summary: str = Field(description="One-sentence overall assessment")
    issues: list[CodeIssue]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI-powered local code reviewer")
    parser.add_argument("filepath", type=Path, help="Path to the code file to review")
    parser.add_argument(
        "--save",
        action="store_true",
        help="Save the JSON report to review_report.json",
    )
    return parser.parse_args()


def review_code(file_path: Path) -> CodeReview:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env file.")
        sys.exit(1)

    if not file_path.is_file():
        print(f"Error: File not found -> {file_path}")
        sys.exit(1)

    code_content = file_path.read_text(encoding="utf-8")
    prompt = f"Review this file ({file_path.name}):\n\n```\n{code_content}\n```"

    client = genai.Client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction="You are a senior Python engineer doing a strict, practical code review.",
                temperature=0.2,
                response_mime_type="application/json",
                response_schema=CodeReview,
            ),
        )
    finally:
        client.close()

    if not isinstance(response.parsed, CodeReview):
        print("Error: Model failed to return a valid structured review.")
        sys.exit(1)

    return response.parsed


def main() -> None:
    args = parse_args()
    print(f"Reviewing {args.filepath}...\n")

    try:
        report = review_code(args.filepath)
    except APIError as e:
        print(f"[API Error]: {e.message}")
        sys.exit(1)

    print(f"File: {report.file_name} | Score: {report.quality_score}/10")
    print(f"Summary: {report.summary}\n")

    if not report.issues:
        print("No issues found.")
    else:
        for i, issue in enumerate(report.issues, start=1):
            print(f"{i}. [{issue.severity.upper()}] ({issue.line_hint})")
            print(f"   Problem: {issue.problem}")
            print(f"   Fix:     {issue.fix}\n")

    if args.save:
        out_path = Path("review_report.json")
        out_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        print(f"Saved JSON report to {out_path}")


if __name__ == "__main__":
    main()