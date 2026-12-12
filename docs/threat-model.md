# CyberRange Threat Model

![CyberRange Level 1 DFD](level1-dfd.jpg)

## 1. Assets

| ID | Asset | Why it matters |
|----|-------|----------------|
| A1 | User accounts and password hashes (users table) | Account takeover, privacy |
| A2 | User roles (player / author / admin) | Controls who can manage the platform |
| A3 | Challenge flags (flag_hash) and hidden challenges | Leaking them ruins the competition |
| A4 | Scores and leaderboard (solves table) | Competition fairness and integrity |
| A5 | Team data and invite codes | Unauthorized team access |
| A6 | Flag submissions history (submissions table) | Contains other teams' attempted flags |
| A7 | Uploaded challenge files (instance/uploads) | File integrity and server file access |
| A8 | Session cookie and SECRET_KEY | Session forgery, impersonation |
| A9 | SQLite database file | Holds everything above |
## 2. Actors

| Actor | Trust level | Notes |
|-------|-------------|-------|
| Anonymous visitor | None | Can reach /login and /register only |
| Player | Low | Registered user, can solve challenges and join teams |
| Author | Medium | Can create challenges and upload files |
| Admin | High | Manages the competition |
| Attacker | None | Any of the above acting maliciously |
## 3. Entry Points

| # | Route | Method | Access required | Input accepted |
|---|-------|--------|-----------------|----------------|
| E1 | /register | GET, POST | None | username, email, password |
| E2 | /login | GET, POST | None | identity, password |
| E3 | /logout | GET | None | none |
| E4 | /dashboard | GET | Logged in | none |
| E5 | /competition/<id> | GET | Logged in | id in URL |
| E6 | /challenge/<id> | GET | Logged in | id in URL |
| E7 | /submit/<id> | POST | Logged in | flag |
| E8 | /leaderboard/<id> | GET | Logged in | id in URL |
| E9 | /team/<id> | GET | Logged in | id in URL |
| E10 | /team/join | POST | Logged in | team_id, invite_code |
| E11 | /profile | GET, POST | Logged in | email, role |
| E12 | /challenge-file/<path> | GET | Logged in | filename in URL |
| E13 | /search | GET | Logged in | q |
| E14 | /manage | GET | Admin or author | none |
| E15 | /manage/new | GET, POST | Admin or author | title, category, description, points, flag, hint, file |
| E16 | /manage/announcement | POST | Admin or author | title, body |
| E17 | /api/me | GET | Logged in | none |
| E18 | /api/challenge/<id> | GET | Logged in | id in URL |
| E19 | /api/team/<id>/activity | GET | Logged in | id in URL |

## 4. Processes

| ID | Process | Routes | What it does |
|----|---------|--------|--------------|
| P1 | Authentication and session | /register, /login, /logout | Creates accounts, checks passwords, sets the session cookie |
| P2 | Challenge browsing and search | /dashboard, /competition/<id>, /challenge/<id>, /search | Shows competitions, challenges and announcements |
| P3 | Flag submission and scoring | /submit/<id>, /leaderboard/<id> | Checks flags, records submissions and solves, shows scores |
| P4 | Team management | /team/<id>, /team/join | Shows teams and adds members using invite codes |
| P5 | Profile management | /profile | Updates email and role preference |
| P6 | Challenge administration | /manage, /manage/new, /manage/announcement | Authors and admins create challenges, upload files, post announcements |
| P7 | File delivery | /challenge-file/<path> | Sends challenge files to users |
| P8 | JSON API | /api/me, /api/challenge/<id>, /api/team/<id>/activity | Returns data as JSON |

## 5. Data Stores

| ID | Data store | Contents |
|----|-----------|----------|
| D1 | SQLite database (instance/cyberrange.sqlite) | users, teams, members, competitions, challenges, submissions, solves, announcements |
| D2 | Uploads folder (instance/uploads) | Challenge files uploaded by authors |
| D3 | Session cookie (stored in the browser) | user_id and role, signed with SECRET_KEY |

## 6. Trust Boundaries

| ID | Boundary | Between | Why it is a boundary |
|----|----------|---------|----------------------|
| TB1 | Internet boundary | Browser (any user) and the Flask app | All input from the browser is untrusted |
| TB2 | Database boundary | Flask app and SQLite (D1) | User input must not change the meaning of queries |
| TB3 | File system boundary | Flask app and uploads folder (D2) | Filenames and file contents come from users |
| TB4 | Privilege boundary | Player and Author/Admin functions | Roles decide who can manage challenges |

## 7. Data Flows

| ID | From | To | Data | Crosses |
|----|------|----|------|---------|
| F1 | Visitor | P1 | username, email, password | TB1 |
| F2 | Visitor | P1 | login identity and password | TB1 |
| F3 | P1 | Browser | session cookie (D3) | TB1 |
| F4 | P1 | D1 | user lookup and creation | TB2 |
| F5 | Player | P2 | challenge ID, search text | TB1 |
| F6 | P2 | D1 | queries on challenges and announcements | TB2 |
| F7 | Player | P3 | submitted flag | TB1 |
| F8 | P3 | D1 | submissions and solves | TB2 |
| F9 | Player | P4 | team ID, invite code | TB1 |
| F10 | P4 | D1 | members table | TB2 |
| F11 | Player | P5 | email and role fields | TB1 |
| F12 | P5 | D1 | updates to users table | TB2 |
| F13 | Author/Admin | P6 | challenge data, flag, uploaded file | TB1, TB4 |
| F14 | P6 | D2 | file saved to disk | TB3 |
| F15 | P6 | D1 | new challenge or announcement | TB2 |
| F16 | Player | P7 | filename in URL | TB1 |
| F17 | P7 | D2 | file read from disk | TB3 |
| F18 | Player | P8 | API request with ID | TB1 |
| F19 | P8 | D1 | challenge and submission queries | TB2 |


## 8. Review of Generated Threats

The Microsoft Threat Modeling Tool generated 160 threats from the Level 1 DFD. The tool draws 17 connectors: F1 and F2 share one, and the session-cookie flow F3 is not drawn, which is why the tool sees 17 of the 19 data flows listed in section 7.

All 160 were reviewed by hand. 56 were marked Not Applicable in the tool, each with a written justification, and the remaining 104 stay at AutoGenerated: they are the generic infrastructure threats the tool raises for every DFD, and the ones that matter for this application are covered by the manual threats M1-M11 in section 9. The review states are saved in docs/cyberrange-threat-model.tm7.

`cyberrange-threat-report.htm` is an earlier export of the same model, taken when 50 threats had been marked; `cyberrange-threat-model.tm7` is the current copy.

## 9. Threats Not Generated by the Tool

The tool only reasons about the flows that were drawn. It has no knowledge of business rules or of what each response contains, so the following threats were added manually after reading `app.py`.

| ID | Threat | STRIDE | Where | Why the tool missed it |
|----|--------|--------|-------|------------------------|
| M1 | A user changes their own role to admin by posting a `role` field | Elevation of Privilege | P5, POST /profile | Generic EoP threats do not know the role is client-controlled |
| M2 | Points awarded repeatedly for the same challenge: no uniqueness check and no UNIQUE(team_id, challenge_id) on solves; also exploitable with simultaneous requests | Tampering | P3, POST /submit/<id> | Business logic |
| M3 | API returns the full challenge row (flag_hash, hint, unpublished challenges) to any logged-in user | Information Disclosure | P8, GET /api/challenge/<id> | Response contents are not modeled |
| M4 | Any logged-in user reads the submitted flags of any team (no membership check) | Information Disclosure | P8, GET /api/team/<id>/activity | Authorization is not modeled |
| M5 | Unpublished challenges are visible to every player | Information Disclosure | P2, /competition/<id> and /challenge/<id> | Business logic |
| M6 | Server-side template injection: user data (search text, usernames, announcement bodies) is concatenated into a template string rendered by render_template_string | Elevation of Privilege | P2, P4, P6 via page() | The tool lists generic RCE only |
| M7 | Stored and reflected XSS: description rendered with the safe filter, unescaped announcements, team and user names | Tampering | P2, P4, P6 | Generic input-validation threat only |
| M8 | Path traversal: arbitrary file read through the filename in the URL, and arbitrary file write through the uploaded filename | Information Disclosure, Tampering | P7, P6 | Only the generic input-validation threat is generated |
| M9 | No rate limiting on login, flag submission and team invite codes (brute force) | Spoofing, Denial of Service | P1, P3, P4 | Generic resource threat only |
| M10 | Session forgery from the default SECRET_KEY fallback, and Werkzeug debugger exposed with debug=True | Spoofing, Elevation of Privilege | Application configuration | Configuration is outside the DFD |
| M11 | A user can join several teams, and scoring silently uses the first one | Tampering | P4 and P3 | Business logic |