# 🔍 AI Code Reviewer

Automated GitHub PR code review powered by LLMs. Posts inline comments, security warnings, and improvement suggestions directly on pull requests — deployed as a GitHub Action or standalone webhook.

## 🚀 Features

- **Inline PR Comments**: Posts review comments on specific lines
- **Security Analysis**: Detects OWASP Top 10 vulnerabilities
- **Code Quality**: Complexity, naming, documentation issues
- **Performance Tips**: Identifies slow patterns
- **Best Practices**: Language-specific recommendations
- **Summary Report**: Overall PR assessment with severity ratings
- **GitHub Action**: Drop-in workflow file for any repo

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| AI | Anthropic Claude claude-sonnet-4-6 |
| GitHub Integration | GitHub REST API (PyGitHub) |
| Webhook Server | FastAPI |
| Deployment | GitHub Actions / Railway |

## 📁 Project Structure

```
ai-code-reviewer/
├── .github/
│   └── workflows/
│       └── ai-review.yml      # GitHub Action definition
├── app/
│   ├── main.py                # FastAPI webhook server
│   ├── reviewer.py            # Core review logic
│   ├── github_client.py       # GitHub API client
│   └── prompts.py             # Review prompts
├── action.py                  # Standalone review script
├── requirements.txt
└── .env.example
```

## ⚡ Setup — GitHub Action

1. Add to your repo's `.github/workflows/ai-review.yml` (see file)
2. Add secrets:
   - `ANTHROPIC_API_KEY`
   - `GITHUB_TOKEN` (automatic)

That's it — every PR gets AI review comments automatically!

## ⚡ Setup — Webhook Server

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Add webhook URL to your GitHub repo: `Settings > Webhooks`

## 💬 Example Review Comment

> **[AI Review]** 🔴 Security Issue — Line 42
>
> This query is vulnerable to SQL injection. User input is concatenated directly into the query string.
>
> **Suggested fix:**
> ```python
> cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
> ```

## 📊 Review Categories

| Icon | Category |
|------|---------|
| 🔴 | Critical security vulnerability |
| 🟠 | Performance issue |
| 🟡 | Code quality / best practice |
| 🟢 | Minor suggestion |
| 💡 | Improvement idea |

## 📄 License

MIT
