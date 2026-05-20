# ⚡ Quick GitHub Setup

## Option 1: Automated Setup (Recommended)

```powershell
# Run the setup script
.\setup_github.ps1
```

Follow the prompts and you're done! 🎉

---

## Option 2: Manual Setup (5 Minutes)

### 1. Test GitHub SSH
```powershell
ssh -T git@github.com
```

**Expected:** `Hi YourUsername! You've successfully authenticated...`

**If fails:** See [GITHUB_SETUP_GUIDE.md](GITHUB_SETUP_GUIDE.md) for SSH setup

---

### 2. Configure Git
```powershell
git config user.name "Your Name"
git config user.email "your.personal.email@gmail.com"
```

---

### 3. Initialize & Commit
```powershell
# Initialize
git init

# Stage all files
git add .

# Commit
git commit -m "Initial commit: Agentic Customer Support Orchestrator"
```

---

### 4. Create GitHub Repository

1. Go to: https://github.com/new
2. Name: `agentic-customer-support`
3. Description: `AI-powered customer support agent with LangChain, LangGraph, and Gradio`
4. Choose Public or Private
5. **Don't** initialize with README
6. Click "Create repository"

---

### 5. Push to GitHub
```powershell
# Add remote (replace YourUsername)
git remote add origin git@github.com:YourUsername/agentic-customer-support.git

# Push
git push -u origin main
```

---

## Verify .gitignore

Make sure these are in `.gitignore`:
- ✅ `.env` (API keys)
- ✅ `logs/` (log files)
- ✅ `*.db` (databases)
- ✅ `.venv/` (virtual environment)
- ✅ `database/knowledge_base/` (ChromaDB)

---

## Common Issues

### "Permission denied (publickey)"
```powershell
# Add your SSH key
ssh-add C:\Users\lakshya.upadhyay\.ssh\id_ed25519_github
```

### "Remote origin already exists"
```powershell
# Remove and re-add
git remote remove origin
git remote add origin git@github.com:YourUsername/repo.git
```

### Using work email by mistake
```powershell
# Fix email
git config user.email "your.personal.email@gmail.com"

# Amend last commit
git commit --amend --reset-author
```

---

## Future Updates

```powershell
# Make changes...

# Stage, commit, push
git add .
git commit -m "Add new feature"
git push
```

---

## Need Help?

- **Full guide:** [GITHUB_SETUP_GUIDE.md](GITHUB_SETUP_GUIDE.md)
- **SSH issues:** Check your `C:\Users\lakshya.upadhyay\.ssh\config`
- **Test SSH:** `ssh -vT git@github.com` (verbose mode)

---

**Ready to push!** 🚀
