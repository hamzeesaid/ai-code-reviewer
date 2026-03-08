import json
import os
import anthropic
from app.prompts import REVIEW_SYSTEM_PROMPT

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def review_diff(filename: str, diff: str, language: str = "") -> list:
    prompt = f"File: {filename} ({language})\n\nDiff:\n```\n{diff[:3000]}\n```"
    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2000,
            system=REVIEW_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.content[0].text
        start = content.find("[")
        end = content.rfind("]") + 1
        if start >= 0 and end > start:
            return json.loads(content[start:end])
    except Exception as e:
        return [{"summary": True, "overall_assessment": f"Review error: {e}", "approve": False, "score": 0}]
    return []


def format_comment(issue: dict) -> str:
    icons = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
    icon = icons.get(issue.get("severity", "low"), "💡")
    return (
        f"**{icon} AI Review — {issue.get('title', 'Issue')}**\n\n"
        f"{issue.get('description', '')}\n\n"
        f"**Suggestion:**\n{issue.get('suggestion', 'No suggestion provided.')}"
    )
