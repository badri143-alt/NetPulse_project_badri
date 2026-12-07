# 🎯 Where to Run Commands - Complete Guide

## 📂 Project Structure & Command Locations

```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri\
├── 🔧 Backend (Python)
│   ├── app/
│   ├── tests/
│   ├── scripts/
│   ├── requirements.txt
│   ├── pytest.ini
│   └── .env
├── 🎨 Frontend (React)
│   ├── frontend/
│   │   ├── src/
│   │   ├── package.json
│   │   ├── vite.config.js
│   │   └── node_modules/
│   └── [OTHER FRONTEND FILES]
└── 📚 Documentation
    └── [All .md files]
```

---

## ✅ Command Execution Locations

### COMMAND 1: `python -m pytest -q`

**Where to Run:** **Project Root**

```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri>
python -m pytest -q
```

**Full Command Sequence:**
```powershell
# Step 1: Navigate to project root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# Step 2: Run tests (quiet mode)
python -m pytest -q
```

**What It Does:**
- Runs all 30 automated tests (19 unit + 11 integration)
- `-q` = quiet mode (minimal output)
- Tests backend code (authentication, RBAC, security)

**Expected Output:**
```
........................
30 passed in X.XXs
```

**Alternative (More Verbose):**
```powershell
python -m pytest -v
```

---

### COMMAND 2: `git diff --check`

**Where to Run:** **Project Root**

```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri>
git diff --check
```

**Full Command Sequence:**
```powershell
# Step 1: Navigate to project root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# Step 2: Check for whitespace issues in staged changes
git diff --check
```

**What It Does:**
- Checks for trailing whitespace
- Checks for mixed line endings
- Validates staged changes before commit

**Expected Output:**
```
(no output = everything is good!)
```

**Note:** Only works if this is a Git repository. If you get "fatal: not a git repository", you need to initialize git first:
```powershell
git init
git add .
```

---

### COMMAND 3: `cd frontend`

**Where to Run:** **Project Root** (Before this command)

```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri>
cd frontend
```

**Full Command Sequence:**
```powershell
# Step 1: Navigate to project root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# Step 2: Change to frontend directory
cd frontend
```

**What It Does:**
- Navigates into the React frontend directory
- Prepares you to run frontend commands

**New Location After Command:**
```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri\frontend>
```

**What You'll See:**
- `src/` - React source code
- `package.json` - Frontend dependencies
- `vite.config.js` - Build configuration
- `node_modules/` - Installed packages

---

### COMMAND 4: `npm run build`

**Where to Run:** **Frontend Directory** (After `cd frontend`)

```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri\frontend>
npm run build
```

**Full Command Sequence:**
```powershell
# Step 1: Navigate to project root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# Step 2: Change to frontend directory
cd frontend

# Step 3: Build the React application
npm run build
```

**What It Does:**
- Builds optimized production bundle
- Compiles React components
- Bundles with Vite
- Outputs to `dist/` folder

**Expected Output:**
```
vite v4.X.X building for production...
✓ 150 modules transformed.
dist/index.html                   0.45 kB
dist/assets/index-abc123.js    125.34 kB
✓ built in X.XXs
```

**After Build:**
- Generates `frontend/dist/` folder
- Contains production-ready files
- Can be deployed to web server

---

### COMMAND 5: `cd ..`

**Where to Run:** **Frontend Directory** (After build command)

```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri\frontend>
cd ..
```

**Full Command Sequence:**
```powershell
# Step 1: Navigate to project root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# Step 2: Change to frontend directory
cd frontend

# Step 3: Build the React application
npm run build

# Step 4: Go back to project root
cd ..
```

**What It Does:**
- Goes up one directory level
- Returns to project root

**New Location After Command:**
```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri>
```

**You're Back At:**
- Project root
- Ready to run backend tests or other commands

---

## 🎯 Complete Workflow (All Commands in Sequence)

```powershell
# ============================================================
# STEP 1: Navigate to Project Root
# ============================================================
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# ============================================================
# STEP 2: Check Git Whitespace Issues
# ============================================================
git diff --check
# Expected: (no output)

# ============================================================
# STEP 3: Run Backend Tests
# ============================================================
python -m pytest -q
# Expected: 30 passed

# ============================================================
# STEP 4: Navigate to Frontend
# ============================================================
cd frontend

# ============================================================
# STEP 5: Build Frontend (Production Bundle)
# ============================================================
npm run build
# Expected: ✓ built in X.XXs

# ============================================================
# STEP 6: Return to Project Root
# ============================================================
cd ..

# ============================================================
# DONE! You're back at project root
# ============================================================
```

---

## 📋 Directory Locations Summary

| Command | Run From | Current Directory | After Command |
|---------|----------|-------------------|----------------|
| `python -m pytest -q` | Project Root | `NetPulse_project_badri>` | Same |
| `git diff --check` | Project Root | `NetPulse_project_badri>` | Same |
| `cd frontend` | Project Root | `NetPulse_project_badri>` | `frontend>` |
| `npm run build` | Frontend Dir | `frontend>` | Same |
| `cd ..` | Frontend Dir | `frontend>` | `NetPulse_project_badri>` |

---

## ✅ Detailed Step-by-Step Instructions

### For Windows PowerShell

**Step 1: Open PowerShell**
```powershell
# Open PowerShell or Windows Terminal
```

**Step 2: Navigate to Project**
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
```

**Step 3: Verify You're in Right Place**
```powershell
pwd  # Should show: C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri
ls   # Should show: app, frontend, scripts, requirements.txt, etc.
```

**Step 4: Run Tests (Backend)**
```powershell
python -m pytest -q
```

**Step 5: Check Git Issues**
```powershell
git diff --check
```

**Step 6: Go to Frontend**
```powershell
cd frontend
pwd  # Should show: ...NetPulse_project_badri\frontend
```

**Step 7: Build Frontend**
```powershell
npm run build
```

**Step 8: Return to Root**
```powershell
cd ..
pwd  # Back to NetPulse_project_badri
```

---

## 🔧 What Each Command Verifies

| Command | Verifies | Purpose |
|---------|----------|---------|
| `python -m pytest -q` | Backend Code | Runs 30 tests (auth, RBAC, security) |
| `git diff --check` | Code Quality | Checks for whitespace/formatting issues |
| `cd frontend` | Navigation | Moves to frontend directory |
| `npm run build` | Frontend Build | Creates production-ready React bundle |
| `cd ..` | Navigation | Returns to project root |

---

## 🎯 Why Run These Commands?

### `python -m pytest -q`
✅ Verifies:
- Authentication working (Argon2 + JWT)
- RBAC enforcement (Admin/Viewer access)
- Password hashing & validation
- Token generation & verification

### `git diff --check`
✅ Checks:
- No trailing whitespace
- Consistent line endings
- Code formatting standards

### `cd frontend` + `npm run build`
✅ Verifies:
- React components compile without errors
- No build warnings/errors
- Production bundle created successfully
- Frontend ready for deployment

---

## ⚠️ Common Issues & Fixes

### Issue 1: "python command not found"
**Solution:** Use venv python directly
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

### Issue 2: "git not found" or "not a git repository"
**Solution:** Initialize git
```powershell
git init
git add .
git config user.email "test@example.com"
git config user.name "Test User"
git commit -m "Initial commit"
```

### Issue 3: "npm not found"
**Solution:** Install Node.js from https://nodejs.org/
Then run: `npm install`

### Issue 4: "frontend/node_modules not found"
**Solution:** Install dependencies
```powershell
cd frontend
npm install
npm run build
cd ..
```

### Issue 5: "tests failed"
**Solution:** Check if demo accounts created
```powershell
.\.venv\Scripts\python.exe scripts/create_demo_accounts.py
python -m pytest -q
```

---

## ✅ Full Verification Checklist

Run these in order to verify everything:

```powershell
# 1. Navigate to root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# 2. Verify backend tests ✅
python -m pytest -q
# Expected: 30 passed

# 3. Check git formatting ✅
git diff --check
# Expected: (no output)

# 4. Build frontend ✅
cd frontend
npm run build
# Expected: ✓ built in X.XXs

# 5. Return to root ✅
cd ..

# 6. Verify you're back ✅
pwd
# Expected: ...NetPulse_project_badri
```

---

## 🎓 Summary

| When | What to Run | Where |
|------|-------------|-------|
| Check Backend | `python -m pytest -q` | Project Root |
| Check Git Issues | `git diff --check` | Project Root |
| Prepare Frontend | `cd frontend` | Project Root |
| Build Frontend | `npm run build` | Frontend Dir |
| Return to Root | `cd ..` | Frontend Dir |

---

## 🚀 Final Command Sequence (Copy-Paste Ready)

```powershell
# Full workflow - copy and paste
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
python -m pytest -q
git diff --check
cd frontend
npm run build
cd ..
echo "✅ All verification complete!"
```

---

**All commands should complete successfully with no errors! ✅**
