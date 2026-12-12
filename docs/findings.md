# Security Findings

Each finding is confirmed manually against the running application (http://127.0.0.1:5000) before it is fixed.

## Priority order

| Rank | Finding | Severity | Why it ranks here | Taught in class |
|------|---------|----------|-------------------|-----------------|
| 1 | F-02 SQL injection in /login | Critical | No account needed. One request returns an admin session, so everything else on this list becomes reachable. | Yes |
| 2 | F-01 Role escalation via /profile | Critical | Any self-registered player becomes admin in two requests, without touching the database. | No |
| 3 | F-05 SSTI in /search | Critical | Any logged-in user reads SECRET_KEY out of the page, which is a session-forgery primitive for every role. | Yes |
| 4 | F-06 Path traversal in /challenge-file | Critical | Any logged-in user reads app.py, which hands over the database path, the key handling and every other flaw. | Yes |
| 5 | F-08 Hardcoded SECRET_KEY and debug=True | Critical | Forging a session needs no account at all, and debug=True turns any server error into a code-execution console. Below the three above because it needs the app started without SECRET_KEY set, or an error triggered. | Yes |
| 6 | F-03 API over-exposure | High | Read-only, but a player can pull the flag hash of every challenge and other teams' submitted flags, which breaks the competition itself. | No |
| 7 | F-04 Duplicate scoring | High | A team inflates its own score without limit. No scanner finds it and no other finding depends on it. | No |
| 8 | F-07 Unpublished challenges exposed | High | Players see and can solve challenges before release. Content leak, not a path to another flaw. | No |

Post-fix evidence: [CyberRange regression tests passed on main (cb52dd58)](https://github.com/omarmuhammad19/cyberrange-security-review/actions/runs/48990312053).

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

Fix: PR #15 (closes #14). /profile no longer reads a role field from the request: the POST handler only updates email, and the page renders the role as read-only text. tests/test_f01_profile_role.py asserts the role stays "player" and /manage still returns 403.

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
| Threat model link | Tool-generated: Potential Lack of Input Validation for P1 Authentication |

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

**Evidence before fix:** docs/evidence/F-02-login-success.png, docs/evidence/F-02-api-me-admin.png, docs/evidence/F-02-manage-access.png

Fix: PR #17 (closes #16). login() now runs a parameterized query with bound parameters, so the UNION payload is matched as a literal username and the login is rejected. tests/test_f02_login_sqli.py replays the original payload and asserts "Invalid credentials".

## F-03: API endpoints leak data beyond the caller's authorization

| Field | Value |
|-------|-------|
| Route / function | GET /api/challenge/<cid> (api_challenge), GET /api/team/<tid>/activity (api_team_activity) |
| Attacker role | Any logged-in player |
| Preconditions | A valid account (any role) |
| Assets affected | Challenge flag hashes, unpublished challenge content, other teams' submitted flags |
| STRIDE | Information Disclosure |
| Severity | High |
| Severity justification | Any logged-in player can read the correct-flag hash and every other team's submitted flags, breaking the fairness of the competition without needing any special privilege |
| Threat model link | M3, M4 |

**Steps to reproduce (part A: flag_hash and unpublished challenges)**
1. Log in as maya (a player).
2. Open /api/challenge/1 and note the full JSON, including `flag_hash`.
3. Open /api/challenge/3 ("Team Spirit", is_published = 0 in the database). The full challenge body is returned even though it is unpublished.

**Expected:** the response should only contain fields safe for a player (title, description, points) for published challenges, and 404 for unpublished ones.
**Actual:** api_challenge() returns `jsonify(dict(c))`, the entire database row, for any challenge ID, published or not.

**Steps to reproduce (part B: cross-team activity)**
1. Log in as omar (member of team 2, PacketPirates) in one session and submit any flag on /challenge/1.
2. Log in as maya (member of team 1, NullPointers) in another session.
3. Open /api/team/2/activity.

**Expected:** 403, since maya is not a member of team 2.
**Actual:** the full submission history of team 2 is returned, including omar's submitted flag text, with no membership check at all.

**Root cause:** both endpoints only check @login_required and never verify the caller's relationship to the resource (challenge visibility, team membership) before returning the full database row.

**Impact:** any player can read the answer hash of every challenge before unpublished ones go live, and can see what flags every other team has been trying, undermining the competition.

**Evidence before fix:** docs/evidence/F-03-api-flag-leak.png, docs/evidence/F-03-unpublished-leak.png, docs/evidence/F-03-team-activity-leak.png

Fix: PR #19 (closes #18). api_challenge() returns a fixed set of safe fields (no flag_hash, no unpublished rows) and 404s anything unpublished; api_team_activity() checks team membership first (403) and no longer selects submitted_flag. tests/test_f03_api_overexposure.py covers both endpoints.

## F-04: Duplicate scoring on repeated correct flag submissions

| Field | Value |
|-------|-------|
| Route / function | POST /submit/<challenge_id>, submit() in app.py |
| Attacker role | Any player who is a member of a team |
| Preconditions | A team has already solved a challenge once |
| Assets affected | Leaderboard integrity, competition scores |
| STRIDE | Tampering |
| Severity | High |
| Severity justification | Any team can inflate its own score without limit simply by resubmitting a flag it already knows is correct, directly undermining the fairness of the competition |
| Threat model link | M2 |

**Steps to reproduce**
1. Log in as maya (team NullPointers) and open /leaderboard/1. Score is 0.
2. Submit the correct flag `flag{cookie_crumbs}` on /challenge/1. Leaderboard score becomes 100.
3. Submit the exact same correct flag again on /challenge/1.
4. Reload /leaderboard/1.

**Expected:** the score stays at 100, since the team already solved this challenge; the server should recognize the challenge is already solved and award no further points (or reject the duplicate submission).
**Actual:** the score becomes 200. Each correct submission inserts a new row into `solves` and adds the challenge's points again, with no check for an existing solve.

**Root cause:** submit() in app.py always runs `INSERT INTO solves(...)` when the flag is correct, with no prior check such as `SELECT 1 FROM solves WHERE team_id=? AND challenge_id=?`, and the `solves` table has no UNIQUE(team_id, challenge_id) constraint to prevent it at the database level either.

**Impact:** any team can achieve an unbounded leaderboard score by resubmitting a flag it already solved, making the competition's scoring meaningless.

**Evidence before fix:** docs/evidence/F-04-leaderboard-before-dup.png
**Evidence of the vulnerability (duplicate accepted before the fix):** docs/evidence/F-04-leaderboard-after-dup.png

Fix: PR #22 (closes #20). submit() inserts the solve with INSERT OR IGNORE and only awards points when the insert actually happened, and SCHEMA now creates UNIQUE(team_id, challenge_id) on solves, so a repeated or racing submission cannot score twice. tests/test_f04_duplicate_scoring.py resubmits the same correct flag and asserts the score stays at 100.

## F-05: Server-Side Template Injection (SSTI) in /search

| Field | Value |
|-------|-------|
| Route / function | GET /search, search() in app.py, via page() -> render_template_string |
| Attacker role | Any logged-in user |
| Preconditions | A valid account (any role) |
| Assets affected | Application secrets (SECRET_KEY), potentially full server compromise |
| STRIDE | Elevation of Privilege |
| Severity | Critical |
| Severity justification | An authenticated user can execute Jinja2 expressions on the server and read internal configuration, including SECRET_KEY, which in turn allows forging authenticated sessions for any role |
| Threat model link | M6 |

**Steps to reproduce**
1. Log in with any account.
2. Open `http://127.0.0.1:5000/search?q={{7*7}}`.
3. Open `http://127.0.0.1:5000/search?q={{config}}`.

**Expected:** the search box echoes the literal text typed (e.g. the page shows `{{7*7}}` as plain text).
**Actual:** step 2 shows `49` instead of `{{7*7}}`, proving the input is evaluated as a Jinja2 template. Step 3 shows the Flask app's internal config object, including the value of `SECRET_KEY`, in the page.

**Root cause:** `page()` wraps every HTML body (built with raw f-strings containing user input such as the search text) in `render_template_string()`, which compiles and executes the string as a Jinja2 template rather than treating it as plain text to escape.

**Impact:** an authenticated user can read server secrets, and with SECRET_KEY exposed can forge a signed session cookie claiming any role (e.g. admin), bypassing authentication entirely. This also implies a path to remote code execution through further Jinja2 payloads, which was not exploited further to avoid damaging the environment.

**Evidence before fix:** docs/evidence/F-05-ssti-calc.png, docs/evidence/F-05-ssti-config-leak.png

Fix: PR #23 (closes #21). page() no longer compiles user content as a template: every page passes user data in as template variables instead of building the template source out of it, and /search parameterizes its LIKE query. tests/test_f05_search_ssti.py sends {{7*7}} and {{config}} and asserts both come back literally.

## F-06: Path Traversal in /challenge-file allows reading arbitrary server files

| Field | Value |
|-------|-------|
| Route / function | GET /challenge-file/<path:filename>, challenge_file() in app.py |
| Attacker role | Any logged-in user |
| Preconditions | A valid account (any role) |
| Assets affected | Full application source code (app.py), potentially the SQLite database file and any other file readable by the server process |
| STRIDE | Information Disclosure |
| Severity | Critical |
| Severity justification | Any authenticated user can read any file on the server that the Flask process can access, including the full source code, which exposes every other vulnerability's implementation details and any hardcoded secrets |
| Threat model link | M8 |

**Steps to reproduce**
1. Log in with any account (reproduced here with curl so the browser does not normalize the ".." path):
curl -i -c cookies.txt -d "identity=maya" -d "password=MayaPass!2026" http://127.0.0.1:5000/login
2. Request a file outside the uploads folder using URL-encoded traversal:
curl -i -b cookies.txt "http://127.0.0.1:5000/challenge-file/..%2f..%2fapp.py"

**Expected:** 404 Not Found, since app.py is not inside instance/uploads.
**Actual:** `HTTP/1.1 200 OK` with `Content-Disposition: attachment; filename=app.py` and the full 17097-byte source file returned.

**Root cause:** challenge_file() builds the file path with `os.path.join(UPLOAD_FOLDER, filename)` directly from the URL, with no check that the resolved path stays inside UPLOAD_FOLDER (e.g. no use of `os.path.realpath` plus a prefix check, and no filename sanitization such as `werkzeug.utils.secure_filename`).

**Impact:** any authenticated user can read any file the server process can access, most critically the full application source code, which reveals SECRET_KEY, the database path, and the implementation of every other vulnerability.

**Evidence before fix:** docs/evidence/F-06-path-traversal-response.png

Fix: PR #25 (closes #24). challenge_file() resolves the requested path with os.path.realpath and aborts 404 unless the result stays inside the realpath of the uploads folder, so a traversal path is refused. tests/test_f06_path_traversal.py asserts the traversal 404s and a legitimate file still downloads.

## F-07: Unpublished challenges are exposed through the normal pages (Broken Access Control)

| Field | Value |
|-------|-------|
| Route / function | GET /competition/<cid> (competition()), GET /challenge/<challenge_id> (challenge()) |
| Attacker role | Any logged-in player |
| Preconditions | A valid account (any role) |
| Assets affected | Unpublished challenge content (title, description, hint, flag submission) |
| STRIDE | Information Disclosure |
| Severity | High |
| Severity justification | Any player, using only the normal UI and no tools, can see and attempt challenges the competition organizers have not released yet, giving some players an unfair advantage |
| Threat model link | M5 |

**Steps to reproduce**
1. Log in as maya (a regular player, not author or admin).
2. Open /competition/1 and look at the list of challenges.
3. Open /challenge/3 directly ("Team Spirit", is_published = 0 in the database).

**Expected:** "Team Spirit" should not appear in the competition's challenge list, and opening /challenge/3 directly should return 404 for a player.
**Actual:** the unpublished challenge appears in the normal list alongside published ones, and its full page (description, hint, flag submission form) loads normally.

**Root cause:** competition() runs `SELECT * FROM challenges WHERE competition_id=?` and challenge() runs `SELECT * FROM challenges WHERE id=?`, neither filtering on `is_published`. The published/unpublished distinction is only enforced in the admin management screens, not on the player-facing read paths.

**Impact:** organizers cannot stage or hide challenges before a competition goes live; any player can see and solve challenges meant to be hidden, undermining the competition's fairness independently of the API over-exposure in F-03.

**Evidence before fix:** docs/evidence/F-07-unpublished-in-list.png, docs/evidence/F-07-unpublished-challenge-page.png

Fix: PR #27 (closes #26). competition() and challenge() now filter on is_published for players and return 404 for an unpublished challenge requested directly, while admin and author still see everything. tests/test_f07_unpublished_challenges.py covers the list, direct access, the published case and the admin preview.

## F-08: Hardcoded default SECRET_KEY and debug=True in a reachable configuration

| Field | Value |
|-------|-------|
| Route / function | Application configuration (lines near the top of app.py) and app.run() |
| Attacker role | Any logged-in user (for the traceback), or anyone who reads the public source repository (for the key) |
| Preconditions | The app is run without a SECRET_KEY environment variable set, which is the default way it starts |
| Assets affected | Session integrity (role spoofing), source code and file paths, and an interactive remote code execution console |
| STRIDE | Elevation of Privilege, Information Disclosure |
| Severity | Critical |
| Severity justification | debug=True exposes Werkzeug's interactive debugger to any request that triggers a server error, which can allow arbitrary code execution; the hardcoded SECRET_KEY lets anyone who has read the source (or extracted it via F-06, or read it via F-05's {{config}}) forge a signed session cookie for any role |
| Threat model link | M10 |

**Steps to reproduce**
1. Log in with any account.
2. Open `http://127.0.0.1:5000/search?q={{1/0}}` (using the SSTI confirmed in F-05 to trigger a genuine Python exception).

**Expected:** a generic error page with no internal details, because a production server should never expose stack traces or a code-execution console to users.
**Actual:** Werkzeug's interactive debugger page is shown, including the full Python traceback, server file paths, and (depending on the Werkzeug version/PIN state) an interactive console capable of running arbitrary Python on the server.

**Root cause:** `app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "cyberrange-dev-secret-change-me")` falls back to a fixed, publicly-known value whenever the SECRET_KEY environment variable is not set, which is how the app is normally started. Separately, `app.run(host="127.0.0.1", port=5000, debug=True)` is hardcoded to always run in debug mode.

**Impact:** combined with any flaw that triggers a server-side exception (such as the SSTI in F-05), an attacker gets a remote Python console on the server. Independently, the hardcoded SECRET_KEY allows forging a session cookie that claims any role (e.g. admin) without ever needing valid credentials.

**Evidence before fix:** docs/evidence/F-08-debug-traceback.png

Fix: PR #30 (closes #28). SECRET_KEY is read from the environment and otherwise generated fresh per start with secrets.token_hex(32), so the published default is gone, and debug mode is on only when FLASK_DEBUG=1. tests/test_f08_secret_key_debug.py imports app.py in a clean interpreter and asserts the key is never the old default and that debug=True is not hardcoded.

## Known remaining issues (not fixed in this project)

| ID | Issue | Threat model | Why it is not fixed |
|----|-------|--------------|---------------------|
| R1 | No rate limiting on /login, /submit or /team/join, so passwords and invite codes can be brute forced | M9 | Needs a rate-limit store and middleware, outside the eight findings |
| R2 | A user can join several teams and scoring silently uses the first one | M11 | Needs UNIQUE(user_id) on members and a product decision about which team scores |
| R3 | requirements.txt pins Flask 3.1.0 and Werkzeug 3.1.3, which the review agent reports as dependency findings | - | Accepted for a local-only teaching app; the fix is the pin bump |
| R4 | Stored XSS: a challenge description is rendered with the Jinja `safe` filter, and announcement titles and bodies are inserted into the dashboard HTML unescaped, so an author can run script in a player's browser | M7 | Every page builds its HTML with f-strings; fixing it means moving those pages to real templates, which was outside the eight findings |