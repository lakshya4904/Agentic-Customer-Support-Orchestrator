# 🚀 GitHub Setup Guide

## Scenario

You have:
- **Workplace account** connected to Gitea (main account)
- **Personal GitHub account** for this project
- SSH config at `C:\Users\lakshya.upadhyay\.ssh\config`

This guide helps you add this project to GitHub without affecting your Gitea setup.

---

## Step 1: Check Your SSH Config

Open your SSH config file:
```powershell
notepad C:\Users\lakshya.upadhyay\.ssh\config
```

You should see something like:
```ssh
# Gitea (Workplace)
Host gitea
    HostName gitea.yourcompany.com
    User git
    IdentityFile ~/.ssh/id_rsa_work

# GitHub (Personal)
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_rsa_github
```

---

## Step 2: Generate GitHub SSH Key (If Needed)

If you don't have a GitHub SSH key yet:

```powershell
# Generate new SSH key for GitHub
ssh-keygen -t ed25519 -C "your.personal.email@gmail.com" -f C:\Users\lakshya.upadhyay\.ssh\id_ed25519_github

# Or RSA if ed25519 not supported
ssh-keygen -t rsa -b 4096 -C "your.personal.email@gmail.com" -f C:\Users\lakshya.upadhyay\.ssh\id_rsa_github
```

---

## Step 3: Add GitHub SSH Key to SSH Config

Add this to your `C:\Users\lakshya.upadhyay\.ssh\config`:

```ssh
# GitHub Personal Account
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
```

**Important:** Use `IdentitiesOnly yes` to prevent SSH from trying your work key first.

---

## Step 4: Add SSH Key to GitHub

1. **Copy your public key:**
```powershell
type C:\Users\lakshya.upadhyay\.ssh\id_ed25519_github.pub
```

2. **Go to GitHub:**
   - Visit: https://github.com/settings/keys
   - Click "New SSH key"
   - Title: "Personal Laptop"
   - Paste the public key
   - Click "Add SSH key"

---

## Step 5: Test GitHub Connection

```powershell
ssh -T git@github.com
```

**Expected output:**
```
Hi YourUsername! You've successfully authenticated, but GitHub does not provide shell access.
```

---

## Step 6: Configure Git for This Project

Set your personal email for this project (not your work email):

```powershell
cd "D:\Playground\Agentic Customer Support Orchestrator"

# Set personal email for this project only
git config user.name "Your Name"
git config user.email "your.personal.email@gmail.com"

# Verify
git config user.name
git config user.email
```

**Note:** This sets email only for this project, not globally.

---

## Step 7: Create .gitignore

Create a `.gitignore` file to exclude sensitive and unnecessary files:

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
.venv/
venv/
ENV/
env/

# Environment variables
.env
.env.local

# Logs
logs/
*.log

# Database
*.db
*.sqlite
*.sqlite3
data/database/*.db

# ChromaDB
database/knowledge_base/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
desktop.ini

# Temporary files
*.tmp
*.bak
*.cache

# UV lock file (optional - include if you want reproducible builds)
# uv.lock

# Archive
archive/

# Test files
test_*.py
*_test.py
```

---

## Step 8: Initialize Git Repository

```powershell
cd "D:\Playground\Agentic Customer Support Orchestrator"

# Initialize git (if not already initialized)
git init

# Add .gitignore
# (Create the file first using the content above)

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Agentic Customer Support Orchestrator

Features:
- LangChain/LangGraph agent with Groq LLM
- Gradio web UI with chat, order management, and policy management
- SQLite database for orders
- ChromaDB for policy knowledge base
- Comprehensive logging system
- Real-time streaming chat responses
- Full CRUD operations for orders and policies"
```

---

## Step 9: Create GitHub Repository

1. **Go to GitHub:**
   - Visit: https://github.com/new
   - Repository name: `agentic-customer-support`
   - Description: "AI-powered customer support agent with LangChain, LangGraph, and Gradio UI"
   - Visibility: **Public** or **Private** (your choice)
   - **Don't** initialize with README (we already have one)
   - Click "Create repository"

---

## Step 10: Push to GitHub

```powershell
# Add GitHub as remote
git remote add origin git@github.com:YourUsername/agentic-customer-support.git

# Verify remote
git remote -v

# Push to GitHub
git push -u origin main

# Or if your branch is named 'master'
git push -u origin master
```

---

## Troubleshooting

### Issue 1: "Permission denied (publickey)"

**Solution:**
```powershell
# Test SSH connection
ssh -T git@github.com

# If fails, check SSH agent
ssh-add -l

# Add your key
ssh-add C:\Users\lakshya.upadhyay\.ssh\id_ed25519_github
```

### Issue 2: "Could not resolve hostname"

**Solution:**
Check your SSH config has correct `HostName`:
```ssh
Host github.com
    HostName github.com  # Must be exactly "github.com"
```

### Issue 3: Using work email by mistake

**Solution:**
```powershell
# Check current config
git config user.email

# Fix for this project only
git config user.email "your.personal.email@gmail.com"

# Amend last commit if needed
git commit --amend --reset-author
```

### Issue 4: SSH key conflict with Gitea

**Solution:**
Add `IdentitiesOnly yes` to both configs:
```ssh
Host gitea
    HostName gitea.yourcompany.com
    User git
    IdentityFile ~/.ssh/id_rsa_work
    IdentitiesOnly yes

Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
```

---

## Recommended SSH Config

Here's a complete example SSH config:

```ssh
# Gitea (Workplace)
Host gitea
    HostName gitea.yourcompany.com
    User git
    IdentityFile ~/.ssh/id_rsa_work
    IdentitiesOnly yes
    PreferredAuthentications publickey

# GitHub (Personal)
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
    PreferredAuthentications publickey

# GitHub Personal (Alternative alias)
Host github-personal
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
    PreferredAuthentications publickey
```

**Benefits:**
- `IdentitiesOnly yes` - Only use specified key
- `PreferredAuthentications publickey` - Use SSH key only
- Separate aliases prevent conflicts

---

## Using Multiple GitHub Accounts (Bonus)

If you also have a work GitHub account:

```ssh
# GitHub Work
Host github-work
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_rsa_github_work
    IdentitiesOnly yes

# GitHub Personal
Host github-personal
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
```

**Usage:**
```powershell
# Personal project
git remote add origin git@github-personal:YourUsername/repo.git

# Work project
git remote add origin git@github-work:CompanyName/repo.git
```

---

## Keeping Secrets Safe

### Files to NEVER commit:

1. **`.env`** - Contains API keys
2. **`*.db`** - Database files
3. **`logs/`** - Log files
4. **`.venv/`** - Virtual environment
5. **`database/knowledge_base/`** - ChromaDB data

### Already committed secrets?

**Remove from history:**
```powershell
# Remove .env from history
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch .env" --prune-empty --tag-name-filter cat -- --all

# Force push (DANGEROUS - only if repo is private and you're the only user)
git push origin --force --all
```

**Better:** Rotate the API keys and start fresh.

---

## Repository Structure

Your GitHub repo will look like:
```
agentic-customer-support/
├── .gitignore
├── README.md
├── START.md
├── GETTING_STARTED.md
├── GRADIO_UI_GUIDE.md
├── LOGGING_GUIDE.md
├── requirements.txt
├── pyproject.toml
├── gradio_app.py
├── quick_start.py
├── core/
├── tools/
├── data/
├── tests/
├── api/
└── utils/
```

**Not included (in .gitignore):**
- `.env` (secrets)
- `logs/` (log files)
- `.venv/` (virtual environment)
- `*.db` (databases)
- `database/knowledge_base/` (ChromaDB)

---

## Adding a Great README Badge

Add these badges to your README.md:

```markdown
# 🤖 Agentic Customer Support Orchestrator

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1+-green.svg)](https://python.langchain.com/)
[![Gradio](https://img.shields.io/badge/Gradio-4.0+-orange.svg)](https://gradio.app/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
```

---

## Post-Push Checklist

After pushing to GitHub:

- [ ] Repository is public/private as intended
- [ ] README.md displays correctly
- [ ] .env is NOT in the repository
- [ ] Database files are NOT in the repository
- [ ] Logs are NOT in the repository
- [ ] Add topics/tags: `langchain`, `langgraph`, `gradio`, `ai-agent`, `customer-support`
- [ ] Add description to repository
- [ ] Add website link (if deployed)
- [ ] Create LICENSE file (MIT recommended)
- [ ] Star your own repo 😄

---

## Future Updates

To push updates:

```powershell
# Make changes to your code
# ...

# Stage changes
git add .

# Commit
git commit -m "Add feature: XYZ"

# Push
git push
```

---

## Quick Reference

```powershell
# Check current remote
git remote -v

# Check current branch
git branch

# Check status
git status

# View commit history
git log --oneline

# Create new branch
git checkout -b feature/new-feature

# Switch branch
git checkout main

# Pull latest changes
git pull origin main
```

---

## Summary

1. ✅ Check/update SSH config
2. ✅ Generate GitHub SSH key (if needed)
3. ✅ Add key to GitHub
4. ✅ Test connection
5. ✅ Set personal email for project
6. ✅ Create .gitignore
7. ✅ Initialize git
8. ✅ Create GitHub repo
9. ✅ Push to GitHub
10. ✅ Verify everything works

---

**Need help?** Check the troubleshooting section or run:
```powershell
ssh -vT git@github.com  # Verbose SSH test
```

**Ready to push!** 🚀
