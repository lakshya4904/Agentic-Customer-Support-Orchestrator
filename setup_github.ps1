# GitHub Setup Script for Agentic Customer Support Orchestrator
# This script helps you push this project to GitHub

Write-Host ""
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "  GitHub Setup - Agentic Customer Support Orchestrator" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check if git is installed
Write-Host "Step 1: Checking Git installation..." -ForegroundColor Yellow
try {
    $gitVersion = git --version
    Write-Host "  ✅ Git installed: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "  ❌ Git is not installed!" -ForegroundColor Red
    Write-Host "  Please install Git from: https://git-scm.com/download/win" -ForegroundColor Red
    exit 1
}

# Step 2: Check SSH connection to GitHub
Write-Host ""
Write-Host "Step 2: Testing GitHub SSH connection..." -ForegroundColor Yellow
$sshTest = ssh -T git@github.com 2>&1
if ($sshTest -match "successfully authenticated") {
    Write-Host "  ✅ GitHub SSH connection successful!" -ForegroundColor Green
    Write-Host "  $sshTest" -ForegroundColor Gray
} else {
    Write-Host "  ⚠️  GitHub SSH not configured or failed" -ForegroundColor Yellow
    Write-Host "  $sshTest" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  Please follow GITHUB_SETUP_GUIDE.md to set up SSH keys" -ForegroundColor Yellow
    $continue = Read-Host "  Continue anyway? (y/n)"
    if ($continue -ne "y") {
        exit 1
    }
}

# Step 3: Get user information
Write-Host ""
Write-Host "Step 3: Git configuration..." -ForegroundColor Yellow
$userName = Read-Host "  Enter your name (for commits)"
$userEmail = Read-Host "  Enter your email (personal, not work)"

# Step 4: Initialize git repository
Write-Host ""
Write-Host "Step 4: Initializing Git repository..." -ForegroundColor Yellow
if (Test-Path ".git") {
    Write-Host "  ℹ️  Git already initialized" -ForegroundColor Cyan
} else {
    git init
    Write-Host "  ✅ Git repository initialized" -ForegroundColor Green
}

# Step 5: Configure git for this project
Write-Host ""
Write-Host "Step 5: Configuring Git for this project..." -ForegroundColor Yellow
git config user.name "$userName"
git config user.email "$userEmail"
Write-Host "  ✅ Git configured:" -ForegroundColor Green
Write-Host "     Name: $userName" -ForegroundColor Gray
Write-Host "     Email: $userEmail" -ForegroundColor Gray

# Step 6: Check .gitignore
Write-Host ""
Write-Host "Step 6: Checking .gitignore..." -ForegroundColor Yellow
if (Test-Path ".gitignore") {
    Write-Host "  ✅ .gitignore exists" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  .gitignore not found!" -ForegroundColor Yellow
    Write-Host "  Please create .gitignore before committing" -ForegroundColor Yellow
}

# Step 7: Check for sensitive files
Write-Host ""
Write-Host "Step 7: Checking for sensitive files..." -ForegroundColor Yellow
$sensitiveFiles = @()
if (Test-Path ".env") { $sensitiveFiles += ".env" }
if (Test-Path "*.db") { $sensitiveFiles += "*.db" }

if ($sensitiveFiles.Count -gt 0) {
    Write-Host "  ⚠️  Sensitive files detected:" -ForegroundColor Yellow
    foreach ($file in $sensitiveFiles) {
        Write-Host "     - $file" -ForegroundColor Yellow
    }
    Write-Host "  Make sure .gitignore excludes these files!" -ForegroundColor Yellow
} else {
    Write-Host "  ✅ No obvious sensitive files in root" -ForegroundColor Green
}

# Step 8: Stage files
Write-Host ""
Write-Host "Step 8: Staging files..." -ForegroundColor Yellow
git add .
$stagedFiles = git diff --cached --name-only
$fileCount = ($stagedFiles | Measure-Object).Count
Write-Host "  ✅ Staged $fileCount files" -ForegroundColor Green

# Show what will be committed
Write-Host ""
Write-Host "  Files to be committed (first 20):" -ForegroundColor Cyan
$stagedFiles | Select-Object -First 20 | ForEach-Object {
    Write-Host "     - $_" -ForegroundColor Gray
}
if ($fileCount -gt 20) {
    Write-Host "     ... and $($fileCount - 20) more files" -ForegroundColor Gray
}

# Check for .env in staged files
if ($stagedFiles -match "\.env") {
    Write-Host ""
    Write-Host "  ❌ ERROR: .env file is staged!" -ForegroundColor Red
    Write-Host "  This contains API keys and should NOT be committed!" -ForegroundColor Red
    Write-Host "  Run: git reset HEAD .env" -ForegroundColor Yellow
    exit 1
}

# Step 9: Create initial commit
Write-Host ""
Write-Host "Step 9: Creating initial commit..." -ForegroundColor Yellow
$commitMessage = @"
Initial commit: Agentic Customer Support Orchestrator

Features:
- LangChain/LangGraph agent with Groq LLM
- Gradio web UI with chat, order management, and policy management
- SQLite database for orders
- ChromaDB for policy knowledge base
- Comprehensive logging system with nested folders
- Real-time streaming chat responses
- Full CRUD operations for orders and policies
- Safety guardrails and validation
"@

git commit -m "$commitMessage"
Write-Host "  ✅ Initial commit created" -ForegroundColor Green

# Step 10: Get GitHub repository URL
Write-Host ""
Write-Host "Step 10: GitHub repository setup..." -ForegroundColor Yellow
Write-Host "  Please create a repository on GitHub first:" -ForegroundColor Cyan
Write-Host "  1. Go to: https://github.com/new" -ForegroundColor Cyan
Write-Host "  2. Repository name: agentic-customer-support" -ForegroundColor Cyan
Write-Host "  3. Description: AI-powered customer support agent" -ForegroundColor Cyan
Write-Host "  4. Choose Public or Private" -ForegroundColor Cyan
Write-Host "  5. Do NOT initialize with README" -ForegroundColor Cyan
Write-Host "  6. Click 'Create repository'" -ForegroundColor Cyan
Write-Host ""

$repoUrl = Read-Host "  Enter your GitHub repository URL (e.g., git@github.com:username/repo.git)"

if ($repoUrl -eq "") {
    Write-Host "  ⚠️  No URL provided. Skipping remote setup." -ForegroundColor Yellow
    Write-Host "  You can add it later with: git remote add origin <url>" -ForegroundColor Yellow
} else {
    # Step 11: Add remote
    Write-Host ""
    Write-Host "Step 11: Adding GitHub remote..." -ForegroundColor Yellow
    
    # Check if remote already exists
    $existingRemote = git remote get-url origin 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ℹ️  Remote 'origin' already exists: $existingRemote" -ForegroundColor Cyan
        $replace = Read-Host "  Replace it? (y/n)"
        if ($replace -eq "y") {
            git remote remove origin
            git remote add origin $repoUrl
            Write-Host "  ✅ Remote updated" -ForegroundColor Green
        }
    } else {
        git remote add origin $repoUrl
        Write-Host "  ✅ Remote added: $repoUrl" -ForegroundColor Green
    }
    
    # Step 12: Push to GitHub
    Write-Host ""
    Write-Host "Step 12: Pushing to GitHub..." -ForegroundColor Yellow
    Write-Host "  This will push your code to GitHub..." -ForegroundColor Cyan
    $push = Read-Host "  Continue? (y/n)"
    
    if ($push -eq "y") {
        # Determine branch name
        $branch = git branch --show-current
        if ($branch -eq "") {
            $branch = "main"
        }
        
        Write-Host "  Pushing to branch: $branch" -ForegroundColor Cyan
        git push -u origin $branch
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "  ✅ Successfully pushed to GitHub!" -ForegroundColor Green
        } else {
            Write-Host ""
            Write-Host "  ❌ Push failed. Check the error above." -ForegroundColor Red
            Write-Host "  Common issues:" -ForegroundColor Yellow
            Write-Host "  - SSH key not added to GitHub" -ForegroundColor Yellow
            Write-Host "  - Wrong repository URL" -ForegroundColor Yellow
            Write-Host "  - Branch protection rules" -ForegroundColor Yellow
        }
    } else {
        Write-Host "  ⚠️  Push skipped. You can push later with: git push -u origin main" -ForegroundColor Yellow
    }
}

# Summary
Write-Host ""
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Verify your repository on GitHub" -ForegroundColor White
Write-Host "  2. Add topics/tags: langchain, langgraph, gradio, ai-agent" -ForegroundColor White
Write-Host "  3. Add a description to your repository" -ForegroundColor White
Write-Host "  4. Consider adding a LICENSE file (MIT recommended)" -ForegroundColor White
Write-Host ""
Write-Host "To push future updates:" -ForegroundColor Yellow
Write-Host "  git add ." -ForegroundColor White
Write-Host "  git commit -m 'Your commit message'" -ForegroundColor White
Write-Host "  git push" -ForegroundColor White
Write-Host ""
Write-Host "For help, see: GITHUB_SETUP_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
