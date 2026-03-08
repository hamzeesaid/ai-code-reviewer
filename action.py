#!/usr/bin/env python3
"""GitHub Action entry point — run AI code review on a PR."""
import os
import sys
from github import Github
from app.reviewer import review_diff, format_comment

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
REPO_NAME = os.environ["REPO_NAME"]
PR_NUMBER = int(os.environ["PR_NUMBER"])

g = Github(GITHUB_TOKEN)
repo = g.get_repo(REPO_NAME)
pr = repo.get_pull(PR_NUMBER)

print(f"Reviewing PR #{PR_NUMBER}: {pr.title}")

all_issues = []
for file in pr.get_files():
    if not file.patch:
        continue
    ext = file.filename.split(".")[-1] if "." in file.filename else ""
    language = {"py": "Python", "js": "JavaScript", "ts": "TypeScript", "go": "Go", "java": "Java"}.get(ext, ext)
    issues = review_diff(file.filename, file.patch, language)

    for issue in issues:
        if issue.get("summary"):
            score = issue.get("score", 0)
            body = (
                f"## 🤖 AI Code Review\n\n"
                f"**Quality Score: {score}/100**\n\n"
                f"{issue.get('overall_assessment', '')}\n\n"
                f"{'✅ Approved' if issue.get('approve') else '❌ Changes Requested'}"
            )
            pr.create_issue_comment(body)
        elif "line" in issue:
            try:
                pr.create_review_comment(
                    body=format_comment(issue),
                    commit=list(pr.get_commits())[-1],
                    path=file.filename,
                    line=issue["line"],
                )
            except Exception:
                all_issues.append(f"- **{file.filename}:{issue.get('line')}** — {issue.get('title')}")

if all_issues:
    pr.create_issue_comment("## AI Review — Additional Issues\n\n" + "\n".join(all_issues))

print("Review complete!")
