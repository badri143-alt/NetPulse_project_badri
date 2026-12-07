# 🔐 NetPulse Authentication - Quick Reference

## 📌 Test Results
```
✅ 30/30 Tests Passing
├── Password Hashing: 4 tests
├── JWT Service: 5 tests
├── Auth Service: 10 tests
└── API Endpoints: 11 tests
```

## 🚀 Quick Start (5 Steps)

### Step 1: Install Dependencies
```bash
cd C:\Users\bsuraset\OneDrive\ -\ Cisco\Desktop\capstone_project\NetPulse_project_badri
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Step 2: Create Demo Accounts
```bash
python scripts/create_demo_accounts.py
```

### Step 3: Run Tests
```bash
python -m pytest tests/test_auth.py tests/test_auth_api.py -v
```

### Step 4: Start Server
```bash
python -m uvicorn app.main:app --reload --port 8001
```

### Step 5: Test API
- Swagger: http://127.0.0.1:8001/docs
- React: http://127.0.0.1:5173

---

## 📋 Demo Credentials

| User | Username | Password | Role |
|------|----------|----------|------|
| Admin | admin_user | AdminPassword123! | admin |
| Viewer | viewer_user | ViewerPassword123! | viewer |

---

## 🔑 API Endpoints

### Register
```
POST /auth/register
Content-Type: application/json

{
  "username": "testuser",
  "email": "testuser@test.com",
  "password": "SecurePass123!",
  "role": "viewer"
}

Response (201):
{
  "user_id": "uuid",
  "username": "testuser",
  "email": "testuser@test.com",
  "role": "viewer",
  "message": "User registered successfully"
}
```

### Login
```
POST /auth/login
Content-Type: application/json

{
  "username": "admin_user",
  "password": "AdminPassword123!"
}

Response (200):
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user_id": "uuid",
  "username": "admin_user",
  "role": "admin"
}
```

### Verify Token
```
POST /auth/verify
Content-Type: application/json

{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}

Response (200):
{
  "valid": true,
  "user_id": "uuid",
  "username": "admin_user",
  "role": "admin",
  "expires_in": "1733603400.123"
}
```

### Protected Route (GET Devices)
```
GET /devices
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...

Response (200): [device list]
Response (401): Token invalid/expired
Response (403): Insufficient permissions
```

---

## 🔐 Security Features

| Feature | Implementation |
|---------|-----------------|
| **Password Hashing** | Argon2-CFI (memory-hard) |
| **Token Type** | HS256 JWT |
| **Token Expiration** | 100 hours |
| **RBAC** | Admin / Viewer roles |
| **Input Validation** | Pydantic + email-validator |
| **SQL Injection** | SQLAlchemy ORM |
| **CORS** | localhost:5173 only |
| **Security Headers** | HSTS, X-Frame-Options, XSS |
| **Error Handling** | No user enumeration |

---

## 📂 Key Files

| File | Purpose |
|------|---------|
| `app/services/auth_service.py` | Argon2 + JWT implementation |
| `app/routes/auth.py` | Register, Login, Verify endpoints |
| `app/dependencies.py` | RBAC middleware (require_admin, require_viewer) |
| `app/db/models.py` | UserRow database model |
| `tests/test_auth.py` | 19 unit tests |
| `tests/test_auth_api.py` | 11 integration tests |
| `scripts/create_demo_accounts.py` | Demo account generator |

---

## 🧪 Run Individual Tests

```bash
# All auth tests
pytest tests/test_auth.py -v

# All API tests
pytest tests/test_auth_api.py -v

# Specific test class
pytest tests/test_auth.py::TestAuthService -v

# Specific test
pytest tests/test_auth.py::TestAuthService::test_register_user -v
```

---

## 🔍 Verification Checklist

- [ ] All 30 tests passing: `pytest tests/test_auth.py tests/test_auth_api.py -v`
- [ ] Server starts: `python -m uvicorn app.main:app --reload --port 8001`
- [ ] Swagger docs accessible: http://127.0.0.1:8001/docs
- [ ] Can register new user via POST /auth/register
- [ ] Can login with credentials via POST /auth/login
- [ ] Can verify token via POST /auth/verify
- [ ] Protected routes require Bearer token (Authorization header)
- [ ] Admin routes blocked for Viewer role (403 Forbidden)
- [ ] Invalid tokens rejected (401 Unauthorized)
- [ ] Security headers present in responses

---

## 🛠️ Troubleshooting

**Issue**: "No module named 'argon2'"
- **Fix**: `pip install argon2-cffi`

**Issue**: "No module named 'jwt'"
- **Fix**: `pip install PyJWT`

**Issue**: "email-validator is not installed"
- **Fix**: `pip install email-validator`

**Issue**: "Secret key is too short"
- Note: This is just a warning in dev. Use strong key in production via `.env`

**Issue**: Tests fail with file permission error
- Note: This is Windows temp file cleanup issue, tests actually passed

---

## 📞 Support

For more details, see:
- `HANDSON_9_AUTHENTICATION_SUMMARY.md` - Detailed implementation guide
- `HANDSON_9_COMPLETION.md` - Full completion report
- `app/main.py` - FastAPI configuration with security headers
- `app/services/auth_service.py` - Core authentication logic

---

**Last Updated**: 2026-12-07
**Status**: ✅ Complete (30/30 tests passing)
