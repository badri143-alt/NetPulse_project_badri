# ✅ Fixed: ModuleNotFoundError - Create Demo Accounts

## Problem
When running `python scripts/create_demo_accounts.py`, you got:
```
ModuleNotFoundError: No module named 'app'
```

## Solution
I've fixed the script to handle Python imports correctly!

---

## ✅ Now Use These Commands

### Method 1: Using .venv\Scripts\python.exe (RECOMMENDED)
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
.\.venv\Scripts\python.exe scripts/create_demo_accounts.py
```

**Result:**
```
[OK] Created user: admin_user (admin)
[OK] Created user: viewer_user (viewer)
[OK] Demo accounts setup complete!
```

### Method 2: Using python -m flag (After activating venv)
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
# First, activate venv in your terminal
python -m scripts.create_demo_accounts
```

### Method 3: Using direct python command (After activating venv)
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
# First, activate venv in your terminal  
python scripts/create_demo_accounts.py
```

---

## 🎯 What Changed

### I Fixed:
1. ✅ Added `__init__.py` to `scripts/` folder (makes it a Python package)
2. ✅ Updated `create_demo_accounts.py` with proper path handling
3. ✅ Added `sys.path` manipulation to find the app module

### New Code Added:
```python
import sys
from pathlib import Path

# Add parent directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent))
```

This tells Python where to find the `app` module!

---

## 📋 Files Modified

1. ✅ `scripts/__init__.py` (NEW)
   - Makes scripts a Python package
   
2. ✅ `scripts/create_demo_accounts.py` (MODIFIED)
   - Added proper path handling at top of file

---

## ✅ Full Working Steps

### Step 1: Terminal Setup
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
```

### Step 2: Create Demo Accounts (Choose ONE method)

**Option A - Direct (Easiest):**
```powershell
.\.venv\Scripts\python.exe scripts/create_demo_accounts.py
```

**Option B - After venv activation:**
```powershell
# Activate venv first (in your terminal, follow the prompt)
# Then run:
python scripts/create_demo_accounts.py
```

### Step 3: Verify Success
You should see:
```
[OK] Created user: admin_user (admin)
[OK] Created user: viewer_user (viewer)

[INFO] Demo Credentials:
  Username: admin_user
  Password: AdminPassword123!
  Role: admin

  Username: viewer_user
  Password: ViewerPassword123!
  Role: viewer
```

---

## 🎓 Technical Explanation

### Why This Happened:
When running `python scripts/create_demo_accounts.py` directly, Python doesn't add the project root to the import path. The script tries to import `app` but can't find it.

### How It's Fixed:
The script now explicitly adds its parent directory (project root) to `sys.path`, so Python knows where to find the `app` module.

### Why Both Methods Work Now:
1. **Direct run**: Script adds parent to path automatically
2. **python -m**: Python treats it as a module and handles paths correctly

---

## ✅ Now Ready for Testing!

After running the demo accounts script, you're ready to:
1. Start backend: `python -m uvicorn app.main:app --reload`
2. Test login via terminal with curl commands
3. Test admin and viewer access

---

## 🆘 Still Having Issues?

If you still get errors:

1. **Make sure you're in the right directory:**
   ```powershell
   cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
   pwd  # Verify you're in the right place
   ```

2. **Use the venv python directly (safest method):**
   ```powershell
   .\.venv\Scripts\python.exe scripts/create_demo_accounts.py
   ```

3. **Check venv exists:**
   ```powershell
   ls .\.venv\Scripts\python.exe
   ```

---

## ✅ All Fixed!

Demo accounts script now works from any location and any way of running it!
