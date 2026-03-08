"""Webhook server mode — receive GitHub webhooks and trigger reviews."""
import hashlib
import hmac
import json
import os
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from github import Github
from app.reviewer import review_diff, format_comment

app = FastAPI(title="AI Code Reviewer Webhook", version="1.0.0")
WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


def verify_signature(payload: bytes, signature: str) -> bool:
    if not WEBHOOK_SECRET:
        return True
    expected = "sha256=" + hmac.new(WEBHOOK_SECRET.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def run_review(repo_name: str, pr_number: int):
    g = Github(GITHUB_TOKEN)
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    for file in pr.get_files():
        if not file.patch:
            continue
        issues = review_diff(file.filename, file.patch)
        for issue in issues:
            if not issue.get("summary") and "line" in issue:
                try:
                    pr.create_review_comment(
                        body=format_comment(issue),
                        commit=list(pr.get_commits())[-1],
                        path=file.filename,
                        line=issue["line"],
                    )
                except Exception:
                    pass


@app.post("/webhook")
async def webhook(request: Request, background_tasks: BackgroundTasks):
    body = await request.body()
    sig = request.headers.get("X-Hub-Signature-256", "")
    if not verify_signature(body, sig):
        raise HTTPException(403, "Invalid signature")

    event = request.headers.get("X-GitHub-Event", "")
    if event != "pull_request":
        return {"status": "ignored"}

    data = json.loads(body)
    if data.get("action") not in ("opened", "synchronize"):
        return {"status": "ignored"}

    repo_name = data["repository"]["full_name"]
    pr_number = data["pull_request"]["number"]
    background_tasks.add_task(run_review, repo_name, pr_number)
    return {"status": "review_queued", "pr": pr_number}
