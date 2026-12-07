# 🖥️ Terminal Testing Guide - Login & Dashboards

## ✅ What We'll Test

1. **Login Screen** - Authentication endpoints
2. **Admin Dashboard** - Full write access to devices
3. **Viewer Dashboard** - Read-only access to devices

---

## 📋 Prerequisites

Before starting, make sure you're in the project directory:

```bash
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri
```

Activate virtual environment:

```bash
.\.venv\Scripts\Activate.ps1
```

---

## 🚀 STEP 1: Start Backend Server

**Terminal 1 - Backend Server:**

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
Press CTRL+C to quit
```

✅ **Backend is ready!** API docs available at: http://127.0.0.1:8000/docs

---

## 🔐 STEP 2: Create Demo Accounts

**Terminal 2 - Demo Account Setup:**

```bash
python scripts/create_demo_accounts.py
```

Expected output:
```
✅ Admin account created: admin_user / admin@netpulse.local
✅ Viewer account created: viewer_user / viewer@netpulse.local
```

If accounts already exist:
```
[-] Existing: admin_user (admin@netpulse.local)
[-] Existing: viewer_user (viewer@netpulse.local)
```

This is **OK** - accounts are reusable across test runs.

---

## 🧪 STEP 3: Test Authentication Endpoints (Terminal)

### A. Register a New User

```bash
curl -X POST http://127.0.0.1:8000/auth/register ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"testuser\",\"email\":\"test@example.com\",\"password\":\"TestPassword123\"}"
```

Expected response:
```json
{
  "user_id": "uuid-here",
  "username": "testuser",
  "email": "test@example.com",
  "role": "viewer"
}
```

### B. Login as Admin

```bash
curl -X POST http://127.0.0.1:8000/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"admin_user\",\"password\":\"AdminPassword123!\"}"
```

Expected response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "user_id": "uuid-here",
    "username": "admin_user",
    "email": "admin@netpulse.local",
    "role": "admin"
  }
}
```

**Save the access_token!** You'll use it for the next requests.

### C. Login as Viewer

```bash
curl -X POST http://127.0.0.1:8000/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"viewer_user\",\"password\":\"ViewerPassword123!\"}"
```

Expected response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "user_id": "uuid-here",
    "username": "viewer_user",
    "email": "viewer@netpulse.local",
    "role": "viewer"
  }
}
```

---

## 🎯 STEP 4: Test Admin Dashboard (Full Access)

### Save Admin Token (replace YOUR_ADMIN_TOKEN with actual token)

In PowerShell, set a variable:

```powershell
$adminToken = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### A. Admin - Get All Devices (Read)

```bash
curl -X GET http://127.0.0.1:8000/devices ^
  -H "Authorization: Bearer $adminToken"
```

Expected: ✅ 200 OK with device list

### B. Admin - Create New Device (Write)

```bash
curl -X POST http://127.0.0.1:8000/devices ^
  -H "Authorization: Bearer $adminToken" ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Admin-Test-Router\",\"device_type\":\"router\",\"ip_address\":\"192.168.100.1\"}"
```

Expected: ✅ 201 Created with device details

### C. Admin - Update Device Status (Write)

```bash
# First, get a device_id from the GET /devices response above, then:
curl -X PATCH "http://127.0.0.1:8000/devices/DEVICE_ID/status" ^
  -H "Authorization: Bearer $adminToken" ^
  -H "Content-Type: application/json" ^
  -d "{\"status\":\"offline\"}"
```

Expected: ✅ 200 OK with updated device

### D. Admin - See All Analytics (Read)

```bash
curl -X GET http://127.0.0.1:8000/analytics/devices ^
  -H "Authorization: Bearer $adminToken"
```

Expected: ✅ 200 OK with analytics data

---

## 👁️ STEP 5: Test Viewer Dashboard (Read-Only)

### Save Viewer Token

```powershell
$viewerToken = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### A. Viewer - Get All Devices (Read) ✅ ALLOWED

```bash
curl -X GET http://127.0.0.1:8000/devices ^
  -H "Authorization: Bearer $viewerToken"
```

Expected: ✅ 200 OK with device list

### B. Viewer - Try to Create Device (Write) ❌ DENIED

```bash
curl -X POST http://127.0.0.1:8000/devices ^
  -H "Authorization: Bearer $viewerToken" ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Viewer-Test-Router\",\"device_type\":\"router\",\"ip_address\":\"192.168.200.1\"}"
```

Expected: ❌ **403 Forbidden**
```json
{
  "detail": "Not enough permissions"
}
```

### C. Viewer - Try to Update Device Status (Write) ❌ DENIED

```bash
curl -X PATCH "http://127.0.0.1:8000/devices/DEVICE_ID/status" ^
  -H "Authorization: Bearer $viewerToken" ^
  -H "Content-Type: application/json" ^
  -d "{\"status\":\"offline\"}"
```

Expected: ❌ **403 Forbidden**
```json
{
  "detail": "Not enough permissions"
}
```

### D. Viewer - See All Analytics (Read) ✅ ALLOWED

```bash
curl -X GET http://127.0.0.1:8000/analytics/devices ^
  -H "Authorization: Bearer $viewerToken"
```

Expected: ✅ 200 OK with analytics data

---

## 🧪 STEP 6: Test Authentication Errors

### A. No Token - Try to Access Protected Route

```bash
curl -X GET http://127.0.0.1:8000/devices
```

Expected: ❌ **403 Forbidden**
```json
{
  "detail": "Not authenticated"
}
```

### B. Invalid Token

```bash
curl -X GET http://127.0.0.1:8000/devices ^
  -H "Authorization: Bearer invalid-token-here"
```

Expected: ❌ **403 Forbidden**
```json
{
  "detail": "Invalid authentication credentials"
}
```

### C. Wrong Password

```bash
curl -X POST http://127.0.0.1:8000/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"admin_user\",\"password\":\"WrongPassword\"}"
```

Expected: ❌ **401 Unauthorized**
```json
{
  "detail": "Invalid credentials"
}
```

### D. User Not Found

```bash
curl -X POST http://127.0.0.1:8000/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"nonexistent\",\"password\":\"password\"}"
```

Expected: ❌ **401 Unauthorized**
```json
{
  "detail": "Invalid credentials"
}
```

---

## 🌐 STEP 7: View API Documentation (Browser)

**Visit:**
```
http://127.0.0.1:8000/docs
```

You'll see the **Swagger UI** with all endpoints:

- ✅ **Green** endpoints = Implemented
- Authentication endpoints at top:
  - `POST /auth/register`
  - `POST /auth/login`
  - `POST /auth/verify`

**To test from Swagger UI:**

1. Click "Authorize" button
2. Paste your token: `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
3. Click "Try it out" on any endpoint
4. Click "Execute"

---

## 📊 STEP 8: Run Automated Tests

**Terminal 3 - Run All Tests:**

```bash
python -m pytest -v
```

Should see:
```
test_auth.py ..................... (19 tests)
test_auth_api.py .............. (11 tests)
test_devices.py ................. (others)

====== 30 passed in X.XXs ======
```

**Run Only Auth Tests:**

```bash
python -m pytest tests/test_auth.py -v
```

**Run Only Auth API Tests:**

```bash
python -m pytest tests/test_auth_api.py -v
```

---

## 🎨 STEP 9: Start Frontend (React Dashboard)

**Terminal 4 - Frontend:**

```bash
cd frontend
npm install
npm run dev
```

Expected output:
```
  VITE v5.0.0  ready in XXX ms

  ➜  Local:   http://127.0.0.1:5173/
  ➜  Press h + enter to show help
```

**Visit:** http://127.0.0.1:5173

This shows the **Device Inventory Dashboard**

---

## 📋 Complete Workflow (All Steps Together)

Copy and run all these commands in sequence:

### Terminal 1:
```bash
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8000
```

### Terminal 2:
```bash
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri
.\.venv\Scripts\Activate.ps1
python scripts/create_demo_accounts.py
```

### Terminal 3:
```bash
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri
.\.venv\Scripts\Activate.ps1
# Login as Admin
curl -X POST http://127.0.0.1:8000/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"admin_user\",\"password\":\"AdminPassword123!\"}"

# Save the token and use it in subsequent requests
```

### Terminal 4:
```bash
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri
.\.venv\Scripts\Activate.ps1
python -m pytest -v
```

### Terminal 5:
```bash
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\capstone_project\NetPulse_project_badri\frontend
npm install
npm run dev
```

---

## 🎯 Quick Reference Table

| Test Case | Endpoint | Method | Expected | Admin | Viewer |
|-----------|----------|--------|----------|-------|--------|
| Login | `/auth/login` | POST | 200 + token | ✅ | ✅ |
| Get Devices | `/devices` | GET | 200 + list | ✅ | ✅ |
| Create Device | `/devices` | POST | 201 | ✅ | ❌ |
| Update Status | `/devices/{id}/status` | PATCH | 200 | ✅ | ❌ |
| Get Analytics | `/analytics/devices` | GET | 200 + data | ✅ | ✅ |
| No Token | Any | Any | 403 | ❌ | ❌ |
| Wrong Token | Any | Any | 403 | ❌ | ❌ |

---

## 🔑 Demo Account Credentials

**Admin User:**
```
Username: admin_user
Email: admin@netpulse.local
Password: AdminPassword123!
Role: admin
Permissions: Read + Write (create, update, delete)
```

**Viewer User:**
```
Username: viewer_user
Email: viewer@netpulse.local
Password: ViewerPassword123!
Role: viewer
Permissions: Read-only (get, list, analytics)
```

---

## 🐛 Troubleshooting

### "Connection refused"
- Ensure backend is running in Terminal 1
- Check port 8000 is available: `netstat -ano | findstr :8000`

### "Invalid credentials"
- Verify username and password are correct
- Run `python scripts/create_demo_accounts.py` again

### "Not enough permissions"
- Use admin token for write operations
- Viewer users cannot create/update devices

### "Invalid token"
- Token expired (100-hour expiration)
- Login again to get fresh token
- Ensure token format: `Bearer <token>`

### CORS Error
- Backend and frontend must be running
- Frontend expects API at `http://127.0.0.1:8000`

---

## ✅ Success Criteria

After completing all tests, verify:

- ✅ Admin can login and get token
- ✅ Viewer can login and get token
- ✅ Admin can create/update devices
- ✅ Viewer cannot create/update devices
- ✅ Both can read devices
- ✅ Both can read analytics
- ✅ All 30 tests passing
- ✅ API documentation visible at /docs
- ✅ Frontend loads at http://127.0.0.1:5173

---

## 📚 Additional Resources

- **API Docs**: http://127.0.0.1:8000/docs
- **OpenAPI JSON**: http://127.0.0.1:8000/openapi.json
- **Backend Logs**: Check Terminal 1 output
- **Test Results**: Run `python -m pytest -v`
- **Frontend**: http://127.0.0.1:5173

---

**All tests completed successfully? Great! Your authentication system is working perfectly!** 🎉
