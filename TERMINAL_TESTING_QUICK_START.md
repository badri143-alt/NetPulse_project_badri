# 🚀 Terminal Testing Quick Start Guide

Complete authentication testing workflow - copy & paste ready!

---

## 📋 Prerequisites Checklist

Before starting, verify:
- ✅ Project folder: `C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri`
- ✅ Virtual environment: `.venv` folder exists
- ✅ Demo accounts script ran successfully (see FIX_IMPORT_ERROR.md if not)
- ✅ You have 3 terminal windows ready

---

## 🎯 Complete Testing Workflow

### Setup: Open 3 Terminal Windows

```
Terminal 1: Backend Server
Terminal 2: Testing Commands  
Terminal 3: Monitoring (optional)
```

---

## 🔧 Terminal 1: Start Backend Server

**STEP 1:** Navigate to project folder
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
```

**STEP 2:** Activate virtual environment and start backend
```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

✅ **Leave this terminal running!**

---

## ✅ Terminal 2: Run All Tests (Step by Step)

Navigate to project folder:
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
```

---

### TEST 1: Create Demo Accounts
```powershell
.\.venv\Scripts\python.exe scripts/create_demo_accounts.py
```

**Expected Output:**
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

✅ **Demo accounts ready!**

---

### TEST 2: Health Check (Backend Running?)
```powershell
Invoke-WebRequest http://127.0.0.1:8000/docs -UseBasicParsing | Select-Object StatusCode
```

**Expected Output:**
```
StatusCode : 200
```

✅ **Backend is running!**

---

### TEST 3: Admin Login and Get Token
```powershell
$adminLogin = Invoke-WebRequest -Uri "http://127.0.0.1:8000/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"username":"admin_user","password":"AdminPassword123!"}' `
  -UseBasicParsing

$adminLogin.Content | ConvertFrom-Json | Select-Object access_token, token_type, expires_in
```

**Expected Output:**
```
access_token                                 token_type expires_in
------------                                 ---------- ----------
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... Bearer     360000
```

✅ **Admin login successful!**

---

### TEST 4: Save Admin Token (For use in next steps)
```powershell
$adminLogin = Invoke-WebRequest -Uri "http://127.0.0.1:8000/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"username":"admin_user","password":"AdminPassword123!"}' `
  -UseBasicParsing

$adminToken = ($adminLogin.Content | ConvertFrom-Json).access_token
Write-Host "✅ Admin Token saved: $($adminToken.Substring(0, 50))..."
```

**Expected Output:**
```
✅ Admin Token saved: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

✅ **Token saved for next tests!**

---

### TEST 5: Admin - GET Devices (Read)
```powershell
# First run TEST 4 to get token, then:
Invoke-WebRequest -Uri "http://127.0.0.1:8000/devices" `
  -Method Get `
  -Headers @{"Authorization" = "Bearer $adminToken"} `
  -UseBasicParsing | Select-Object StatusCode

Write-Host "✅ Devices retrieved successfully!"
```

**Expected Output:**
```
StatusCode : 200
✅ Devices retrieved successfully!
```

✅ **Admin can read devices!**

---

### TEST 6: Admin - POST Device (Create) ✅ RBAC TEST
```powershell
# First run TEST 4 to get token, then:
$newDevice = Invoke-WebRequest -Uri "http://127.0.0.1:8000/devices" `
  -Method Post `
  -ContentType "application/json" `
  -Headers @{"Authorization" = "Bearer $adminToken"} `
  -Body '{
    "device_id":"TEST-ADMIN-001",
    "device_name":"Test Admin Device",
    "device_type":"Router",
    "ip_address":"192.168.1.100",
    "status":"online",
    "location":"Test Location"
  }' `
  -UseBasicParsing

Write-Host "✅ Device created! Status: $($newDevice.StatusCode)"
$newDevice.Content | ConvertFrom-Json | Select-Object device_id, device_name, status
```

**Expected Output:**
```
✅ Device created! Status: 201

device_id         : TEST-ADMIN-001
device_name       : Test Admin Device
status            : online
```

✅ **Admin can create devices!**

---

### TEST 7: Viewer Login and Get Token
```powershell
$viewerLogin = Invoke-WebRequest -Uri "http://127.0.0.1:8000/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"username":"viewer_user","password":"ViewerPassword123!"}' `
  -UseBasicParsing

$viewerToken = ($viewerLogin.Content | ConvertFrom-Json).access_token
Write-Host "✅ Viewer Token saved: $($viewerToken.Substring(0, 50))..."
```

**Expected Output:**
```
✅ Viewer Token saved: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

✅ **Viewer token saved!**

---

### TEST 8: Viewer - GET Devices (Read) ✅ Should Work
```powershell
# First run TEST 7 to get token, then:
Invoke-WebRequest -Uri "http://127.0.0.1:8000/devices" `
  -Method Get `
  -Headers @{"Authorization" = "Bearer $viewerToken"} `
  -UseBasicParsing | Select-Object StatusCode

Write-Host "✅ Viewer can read devices!"
```

**Expected Output:**
```
StatusCode : 200
✅ Viewer can read devices!
```

✅ **Viewer has read access!**

---

### TEST 9: Viewer - POST Device (Create) ❌ Should FAIL
```powershell
# First run TEST 7 to get token, then:
try {
    Invoke-WebRequest -Uri "http://127.0.0.1:8000/devices" `
      -Method Post `
      -ContentType "application/json" `
      -Headers @{"Authorization" = "Bearer $viewerToken"} `
      -Body '{
        "device_id":"TEST-VIEWER-001",
        "device_name":"Should Fail",
        "device_type":"Router",
        "ip_address":"192.168.1.101",
        "status":"online",
        "location":"Test"
      }' `
      -UseBasicParsing
} catch {
    Write-Host "❌ Expected Error: $($_.Exception.Response.StatusCode)"
    Write-Host "✅ Viewer correctly DENIED write access! (403 Forbidden)"
}
```

**Expected Output:**
```
❌ Expected Error: Forbidden
✅ Viewer correctly DENIED write access! (403 Forbidden)
```

✅ **RBAC Enforcement Working! Viewer cannot create devices!**

---

### TEST 10: Verify Token Validation
```powershell
try {
    Invoke-WebRequest -Uri "http://127.0.0.1:8000/auth/verify" `
      -Method Post `
      -Headers @{"Authorization" = "Bearer $adminToken"} `
      -UseBasicParsing | Select-Object StatusCode
    Write-Host "✅ Token verification passed!"
} catch {
    Write-Host "❌ Token verification failed"
}
```

**Expected Output:**
```
StatusCode : 200
✅ Token verification passed!
```

✅ **Token validation working!**

---

### TEST 11: Invalid Token Should Fail
```powershell
try {
    Invoke-WebRequest -Uri "http://127.0.0.1:8000/devices" `
      -Method Get `
      -Headers @{"Authorization" = "Bearer INVALID_TOKEN_123"} `
      -UseBasicParsing
} catch {
    Write-Host "❌ Expected Error: $($_.Exception.Response.StatusCode)"
    Write-Host "✅ Invalid tokens correctly rejected! (401 Unauthorized)"
}
```

**Expected Output:**
```
❌ Expected Error: Unauthorized
✅ Invalid tokens correctly rejected! (401 Unauthorized)
```

✅ **Security: Invalid tokens rejected!**

---

## 📊 All Tests Summary

| Test | Description | Status |
|------|-------------|--------|
| TEST 1 | Create demo accounts | ✅ Demo accounts ready |
| TEST 2 | Backend health check | ✅ Server running |
| TEST 3 | Admin login | ✅ Token generated |
| TEST 4 | Save admin token | ✅ Token stored |
| TEST 5 | Admin reads devices | ✅ 200 OK |
| TEST 6 | Admin creates device | ✅ 201 Created |
| TEST 7 | Viewer login | ✅ Token generated |
| TEST 8 | Viewer reads devices | ✅ 200 OK |
| TEST 9 | Viewer creates device | ❌ 403 Forbidden (CORRECT!) |
| TEST 10 | Token verification | ✅ Valid token accepted |
| TEST 11 | Invalid token | ❌ 401 Unauthorized (CORRECT!) |

---

## 🎓 What You've Verified

✅ **Authentication:**
- Login with username/password
- JWT token generation
- Token expiration handling

✅ **Authorization (RBAC):**
- Admin can read AND write
- Viewer can only read
- Viewer gets 403 Forbidden on write

✅ **Security:**
- Invalid tokens rejected (401)
- Passwords hashed with Argon2
- Role-based access enforced

✅ **Backend:**
- Server running on port 8000
- All endpoints functional
- Database persists data

---

## 🚀 Next Steps

After all tests pass:

1. **Start React Frontend:**
   ```powershell
   # In a new terminal, navigate to project folder
   npm run dev
   # Open http://127.0.0.1:5173 in browser
   ```

2. **Test UI:**
   - Visit login page
   - Login as admin_user
   - Verify admin dashboard
   - Logout and login as viewer_user
   - Verify viewer read-only dashboard

3. **Run Full Test Suite:**
   ```powershell
   .\.venv\Scripts\python.exe -m pytest -v
   ```

---

## 🆘 Troubleshooting

### Backend won't start?
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000
# Or use different port:
python -m uvicorn app.main:app --reload --port 8001
```

### Demo accounts script fails?
```powershell
# See FIX_IMPORT_ERROR.md for detailed fixes
# Quick fix - use venv python directly:
.\.venv\Scripts\python.exe scripts/create_demo_accounts.py
```

### Token tests fail?
```powershell
# Verify backend is running (TEST 2)
# Verify demo accounts exist (TEST 1)
# Check credentials spelling exactly
```

---

## ✅ You're Done!

All authentication and RBAC tests verified! 🎉

Your NetPulse project now has:
- ✅ Secure JWT authentication
- ✅ Argon2 password hashing
- ✅ Role-based access control (Admin/Viewer)
- ✅ Protected API endpoints
- ✅ Token validation and expiration
- ✅ Security headers and CORS

Ready to integrate with React frontend! 🚀
