# Security Findings

Each finding is confirmed manually against the running application (http://127.0.0.1:5000) before it is fixed.

## F-01: Any user can promote themselves to admin

| Field | Value |
|-------|-------|
| Route / function | POST /profile, profile() in app.py |
| Attacker role | Any registered player |
| Preconditions | A valid account (self-registration is open) |
| Assets affected | User roles, challenge management, all competition data |
| STRIDE | Elevation of Privilege |
| Severity | Critical |
| Severity justification | Any visitor can register and become admin in two requests, which gives full control of challenges and announcements |
| Threat model link | M1 |

**Steps to reproduce**
1. Log in as maya (a player).
2. Open /manage. The server answers 403.
3. Open /profile, change the Role preference field to admin, and press Save.
4. Open /manage again.

**Expected:** the role cannot be changed by the user and /manage stays forbidden.
**Actual:** /manage loads and the account is an admin.

**Impact:** full takeover of the platform's management functions.

**Evidence before fix:** docs/evidence/F-01-before-403.png, docs/evidence/F-01-before-admin.png

**Fix:** to be added.
**Evidence after fix:** to be added.
**Regression test:** to be add
## F-02: SQL Injection in /login leads to full authentication bypass

| Field | Value |
|-------|-------|
| Route / function | POST /login, login() in app.py |
| Attacker role | Anonymous visitor, no account needed |
| Preconditions | None |
| Assets affected | All user accounts, all data reachable after login |
| STRIDE | Spoofing, Elevation of Privilege |
| Severity | Critical |
| Severity justification | Any unauthenticated visitor can log in as an arbitrary role (e.g. admin) with no valid credentials |
| Threat model link | Potential Lack of Input Validation for P1 Authentication |

**Steps to reproduce**
1. Go to /login.
2. In "Username or email" enter:
   `nobody' UNION SELECT 1,'x','x','pbkdf2:sha256:1$x$c1c954fd75a235060514385a27983e5476d5bde1cff538a96c20777d0142f339','admin' --`
3. In "Password" enter: `x`
4. Click Sign in.

**Expected:** "Invalid credentials", since the account "nobody" does not exist.
**Actual:** Login succeeds. /api/me shows role "admin" for a fabricated identity. /manage is accessible.

**Root cause:** app.py builds the SQL query with Python string formatting (`"... = '%s' ..." % (identity, identity)`) instead of parameterized queries, so the UNION SELECT and the attacker-chosen password_hash value are injected directly into the query.

**Impact:** complete authentication bypass; any role can be assumed without credentials.

**Evidence before fix:** docs/evidence/F-02-login-success.png, docs/evidence/F-02-api-me-admin.png

**Fix:** to be added.
**Evidence after fix:** to be added.
**Regression test:** to be added.
