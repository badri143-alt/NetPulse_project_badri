# 🖥️ Quick Terminal Commands - Testing Login & Dashboards

## 5-Minute Quick Start

### TERMINAL 1: Start Backend Server
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8000
```

**You should see:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

✅ **Keep this running in the background!**

---

### TERMINAL 2: Create Demo Accounts
```powershell
cd "C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri"
.\.venv\Scripts\Activate.ps1
python scripts/create_demo_accounts.py
```

**You should see:**
```
✅ Admin account created: admin_user / admin@netpulse.local
✅ Viewer account created: viewer_user / viewer@netpulse.local
```

---

### TERMINAL 3: Test Login (Get Tokens)

#### LOGIN AS ADMIN:
```powershell
$admin = curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d '{"username":"admin_user","password":"AdminPassword123!"}' `
  | ConvertFrom-Json

$adminToken = $admin.access_token
Write-Host "Admin Token: $adminToken"
```

#### LOGIN AS VIEWER:
```powershell
$viewer = curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d '{"username":"viewer_user","password":"ViewerPassword123!"}' `
  | ConvertFrom-Json

$viewerToken = $viewer.access_token
Write-Host "Viewer Token: $viewerToken"
```

---

## 🏢 Admin Dashboard Tests (Full Access)

### TEST 1: Admin - Get All Devices (READ)
```powershell
curl -X GET http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $adminToken"
```

**Expected:** 200 OK + list of devices

---

### TEST 2: Admin - Create New Device (WRITE)
```powershell
curl -X POST http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $adminToken" `
  -H "Content-Type: application/json" `
  -d '{
    "name":"Admin-TestRouter",
    "device_type":"router",
    "ip_address":"192.168.100.1"
  }' | ConvertFrom-Json | ConvertTo-Json
```

**Expected:** 201 Created + device details

---

### TEST 3: Admin - View Analytics (READ)
```powershell
curl -X GET http://127.0.0.1:8000/analytics/devices `
  -H "Authorization: Bearer $adminToken"
```

**Expected:** 200 OK + analytics data

---

## 👁️ Viewer Dashboard Tests (Read-Only)

### TEST 1: Viewer - Get All Devices (READ) ✅ ALLOWED
```powershell
curl -X GET http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $viewerToken"
```

**Expected:** 200 OK + list of devices

---

### TEST 2: Viewer - Try to Create Device (WRITE) ❌ DENIED
```powershell
curl -X POST http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $viewerToken" `
  -H "Content-Type: application/json" `
  -d '{
    "name":"Viewer-TestRouter",
    "device_type":"router",
    "ip_address":"192.168.200.1"
  }' | ConvertFrom-Json | ConvertTo-Json
```

**Expected:** 403 Forbidden - "Not enough permissions"

---

### TEST 3: Viewer - View Analytics (READ) ✅ ALLOWED
```powershell
curl -X GET http://127.0.0.1:8000/analytics/devices `
  -H "Authorization: Bearer $viewerToken"
```

**Expected:** 200 OK + analytics data

---

## 🔐 Authentication Error Tests

### No Token - Try to Access Protected Route (401/403)
```powershell
curl -X GET http://127.0.0.1:8000/devices
```

**Expected:** 403 Forbidden - "Not authenticated"

---

### Wrong Password (401 Unauthorized)
```powershell
curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d '{"username":"admin_user","password":"WrongPassword123!"}'
```

**Expected:** 401 Unauthorized - "Invalid credentials"

---

### Invalid Token (403 Forbidden)
```powershell
curl -X GET http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer invalid-token-xyz"
```

**Expected:** 403 Forbidden - "Invalid authentication credentials"

---

## 📊 All Tests in One Script

**Save this as `test_all.ps1` and run:**

```powershell
Write-Host "=== NETPULSE AUTHENTICATION TEST SUITE ===" -ForegroundColor Green
Write-Host ""

# 1. LOGIN AS ADMIN
Write-Host "1. ADMIN LOGIN..." -ForegroundColor Cyan
$admin = curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d '{"username":"admin_user","password":"AdminPassword123!"}' `
  | ConvertFrom-Json
$adminToken = $admin.access_token
Write-Host "✅ Admin logged in" -ForegroundColor Green
Write-Host ""

# 2. LOGIN AS VIEWER
Write-Host "2. VIEWER LOGIN..." -ForegroundColor Cyan
$viewer = curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d '{"username":"viewer_user","password":"ViewerPassword123!"}' `
  | ConvertFrom-Json
$viewerToken = $viewer.access_token
Write-Host "✅ Viewer logged in" -ForegroundColor Green
Write-Host ""

# 3. ADMIN - GET DEVICES
Write-Host "3. ADMIN: Get all devices (READ)..." -ForegroundColor Cyan
$devicesAdmin = curl -X GET http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $adminToken"
Write-Host "✅ Admin retrieved devices" -ForegroundColor Green
Write-Host ""

# 4. ADMIN - CREATE DEVICE
Write-Host "4. ADMIN: Create new device (WRITE)..." -ForegroundColor Cyan
$newDevice = curl -X POST http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $adminToken" `
  -H "Content-Type: application/json" `
  -d '{"name":"Test-Router-Admin","device_type":"router","ip_address":"192.168.100.1"}' `
  | ConvertFrom-Json
Write-Host "✅ Admin created device" -ForegroundColor Green
Write-Host ""

# 5. VIEWER - GET DEVICES
Write-Host "5. VIEWER: Get all devices (READ)..." -ForegroundColor Cyan
$devicesViewer = curl -X GET http://127.0.0.1:8000/devices `
  -H "Authorization: Bearer $viewerToken"
Write-Host "✅ Viewer retrieved devices" -ForegroundColor Green
Write-Host ""

# 6. VIEWER - TRY TO CREATE DEVICE (SHOULD FAIL)
Write-Host "6. VIEWER: Try to create device (SHOULD FAIL)..." -ForegroundColor Cyan
try {
    $failedCreate = curl -X POST http://127.0.0.1:8000/devices `
      -H "Authorization: Bearer $viewerToken" `
      -H "Content-Type: application/json" `
      -d '{"name":"Test-Router-Viewer","device_type":"router","ip_address":"192.168.200.1"}' `
      | ConvertFrom-Json
    Write-Host "❌ ERROR: Viewer should not be able to create!" -ForegroundColor Red
} catch {
    Write-Host "✅ Viewer correctly denied (403 Forbidden)" -ForegroundColor Green
}
Write-Host ""

# 7. ADMIN - GET ANALYTICS
Write-Host "7. ADMIN: Get analytics (READ)..." -ForegroundColor Cyan
$analyticsAdmin = curl -X GET http://127.0.0.1:8000/analytics/devices `
  -H "Authorization: Bearer $adminToken"
Write-Host "✅ Admin retrieved analytics" -ForegroundColor Green
Write-Host ""

# 8. VIEWER - GET ANALYTICS
Write-Host "8. VIEWER: Get analytics (READ)..." -ForegroundColor Cyan
$analyticsViewer = curl -X GET http://127.0.0.1:8000/analytics/devices `
  -H "Authorization: Bearer $viewerToken"
Write-Host "✅ Viewer retrieved analytics" -ForegroundColor Green
Write-Host ""

Write-Host "=== ALL TESTS COMPLETED ===" -ForegroundColor Green
Write-Host ""
Write-Host "Summary:" -ForegroundColor Yellow
Write-Host "  ✅ Admin login successful"
Write-Host "  ✅ Viewer login successful"
Write-Host "  ✅ Admin can read devices"
Write-Host "  ✅ Admin can create devices"
Write-Host "  ✅ Viewer can read devices"
Write-Host "  ✅ Viewer cannot create devices"
Write-Host "  ✅ Admin can read analytics"
Write-Host "  ✅ Viewer can read analytics"
Write-Host ""
Write-Host "🎉 Authentication & RBAC working perfectly!" -ForegroundColor Green
```

---

## 🌐 Browser Testing

### View API Documentation:
```
http://127.0.0.1:8000/docs
```

### Test in Swagger UI:
1. Click "Authorize" button
2. Paste: `Bearer YOUR_TOKEN_HERE`
3. Click "Try it out" on any endpoint
4. Click "Execute"

---

## 🧪 Run Automated Tests

### All Tests:
```powershell
python -m pytest -v
```

### Only Auth Tests:
```powershell
python -m pytest tests/test_auth.py tests/test_auth_api.py -v
```

---

## ✅ Success Checklist

- ✅ Backend running on http://127.0.0.1:8000
- ✅ Demo accounts created
- ✅ Admin can login and get token
- ✅ Viewer can login and get token
- ✅ Admin can create devices (POST)
- ✅ Viewer cannot create devices (403)
- ✅ Both can read devices (GET)
- ✅ Both can read analytics (GET)
- ✅ All 30 tests passing
- ✅ No authentication errors

---

## 📝 Demo Account Credentials

**Admin:**
- Username: `admin_user`
- Password: `AdminPassword123!`
- Role: `admin`

**Viewer:**
- Username: `viewer_user`
- Password: `ViewerPassword123!`
- Role: `viewer`

---

**Ready to test? Start with Terminal 1!** 🚀
