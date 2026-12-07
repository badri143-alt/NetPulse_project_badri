# 🎯 Complete Command Sequence - Copy & Paste Ready

## ✅ All 5 Commands in Correct Order

Just copy and paste this entire block into PowerShell:

```powershell
# Navigate to project root
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"

# Run backend tests
python -m pytest -q

# Check git formatting
git diff --check

# Navigate to frontend
cd frontend

# Build frontend React app
npm run build

# Return to project root
cd ..

# Done!
Write-Host "✅ All commands completed!"
```

---

## 🎯 Commands Individually (If Running One at a Time)

### COMMAND 1: Backend Tests
**Run From:** Project Root
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
python -m pytest -q
```
✅ Expected: `30 passed in X.XXs`

---

### COMMAND 2: Git Formatting Check
**Run From:** Project Root
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
git diff --check
```
✅ Expected: `(no output)`

---

### COMMAND 3: Navigate to Frontend
**Run From:** Project Root
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
cd frontend
```
✅ Expected: `...NetPulse_project_badri\frontend>`

---

### COMMAND 4: Build Frontend
**Run From:** Frontend Directory
```powershell
npm run build
```
✅ Expected: `✓ built in X.XXs`

---

### COMMAND 5: Return to Root
**Run From:** Frontend Directory
```powershell
cd ..
```
✅ Expected: `...NetPulse_project_badri>`

---

## 📊 What Each Command Verifies

| # | Command | Verifies | Pass Condition |
|---|---------|----------|----------------|
| 1 | `python -m pytest -q` | Backend tests | 30 passed |
| 2 | `git diff --check` | Code formatting | No output |
| 3 | `cd frontend` | Navigation | Correct path |
| 4 | `npm run build` | Frontend build | ✓ built in X.XXs |
| 5 | `cd ..` | Navigation | Back to root |

---

## 🗂️ Folder Navigation Visual

```
START: C:\...\NetPulse_project_badri>
│
├─ Run: python -m pytest -q
│  └─ STAY: C:\...\NetPulse_project_badri>
│
├─ Run: git diff --check
│  └─ STAY: C:\...\NetPulse_project_badri>
│
├─ Run: cd frontend
│  └─ NOW AT: C:\...\NetPulse_project_badri\frontend>
│
├─ Run: npm run build
│  └─ STAY: C:\...\NetPulse_project_badri\frontend>
│
└─ Run: cd ..
   └─ BACK TO: C:\...\NetPulse_project_badri>

END: C:\...\NetPulse_project_badri>
```

---

## ⚡ Quick Reference Card

### Copy-Paste All at Once (Recommended)
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri" && python -m pytest -q && git diff --check && cd frontend && npm run build && cd ..
```

### Or Run These in Sequence:
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
```
Then:
```powershell
python -m pytest -q
```
Then:
```powershell
git diff --check
```
Then:
```powershell
cd frontend
```
Then:
```powershell
npm run build
```
Then:
```powershell
cd ..
```

---

## 🆘 Troubleshooting

### If `python -m pytest -q` fails
```powershell
# Use venv python directly
.\.venv\Scripts\python.exe -m pytest -q
```

### If `npm run build` fails
```powershell
# Install dependencies first
npm install
npm run build
```

### If `git diff --check` fails (not a git repo)
```powershell
# Initialize git first
git init
git add .
git config user.email "test@example.com"
git config user.name "Test"
git commit -m "Initial"
git diff --check
```

---

## ✅ Success Checklist

After running all commands, verify:

- [ ] `python -m pytest -q` → Shows `30 passed`
- [ ] `git diff --check` → No output (all good!)
- [ ] `cd frontend` → Navigates successfully
- [ ] `npm run build` → Shows `✓ built in X.XXs`
- [ ] `cd ..` → Back to project root

**If all checked:** ✅ **ALL COMMANDS PASSED!**

---

## 📌 Remember

1. **Always start from:** Project Root (`NetPulse_project_badri>`)
2. **Commands 1-2 (pytest, git):** Run from Project Root
3. **Command 3 (cd frontend):** Navigates you to Frontend
4. **Command 4 (npm build):** Run from Frontend Dir
5. **Command 5 (cd ..):** Returns to Project Root

---

## 🎯 Final Workflow

```
✅ START at: C:\...\NetPulse_project_badri>
│
├─ ✅ python -m pytest -q (30 passed)
├─ ✅ git diff --check (no output)
├─ ✅ cd frontend (navigate)
├─ ✅ npm run build (✓ built)
├─ ✅ cd .. (return)
│
✅ END at: C:\...\NetPulse_project_badri>
```

**All commands executed successfully! 🎉**
