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