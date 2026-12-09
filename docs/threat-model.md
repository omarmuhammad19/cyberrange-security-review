# CyberRange Threat Model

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
