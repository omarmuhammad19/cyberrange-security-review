# Fix history

Every finding was fixed on its own branch, opened as a pull request that closes its issue, and merged into main. The repository is public, so each link below opens the real issue and pull request.

| Finding | Issue | Branch | Pull request | Fix commit | Regression test |
|---------|-------|--------|--------------|------------|-----------------|
| F-01 role escalation | [#14](https://github.com/omarmuhammad19/cyberrange-security-review/issues/14) | fix/issue-14-profile-role-escalation | [#15](https://github.com/omarmuhammad19/cyberrange-security-review/pull/15) | 4c076722 | tests/test_f01_profile_role.py |
| F-02 SQL injection | [#16](https://github.com/omarmuhammad19/cyberrange-security-review/issues/16) | fix/issue-16-login-sql-injection | [#17](https://github.com/omarmuhammad19/cyberrange-security-review/pull/17) | afda4344 | tests/test_f02_login_sqli.py |
| F-03 API over-exposure | [#18](https://github.com/omarmuhammad19/cyberrange-security-review/issues/18) | fix/issue-18-api-overexposure | [#19](https://github.com/omarmuhammad19/cyberrange-security-review/pull/19) | 121fee11 | tests/test_f03_api_overexposure.py |
| F-04 duplicate scoring | [#20](https://github.com/omarmuhammad19/cyberrange-security-review/issues/20) | fix/issue-20-duplicate-scoring | [#22](https://github.com/omarmuhammad19/cyberrange-security-review/pull/22) | 5e12a783 | tests/test_f04_duplicate_scoring.py |
| F-05 SSTI in /search | [#21](https://github.com/omarmuhammad19/cyberrange-security-review/issues/21) | fix/issue-21-ssti-search | [#23](https://github.com/omarmuhammad19/cyberrange-security-review/pull/23) | 7776d0c5 | tests/test_f05_search_ssti.py |
| F-06 path traversal | [#24](https://github.com/omarmuhammad19/cyberrange-security-review/issues/24) | fix/issue-24-path-traversal | [#25](https://github.com/omarmuhammad19/cyberrange-security-review/pull/25) | e3974e53 | tests/test_f06_path_traversal.py |
| F-07 unpublished challenges | [#26](https://github.com/omarmuhammad19/cyberrange-security-review/issues/26) | fix/issue-26-unpublished-exposed | [#27](https://github.com/omarmuhammad19/cyberrange-security-review/pull/27) | de820457 | tests/test_f07_unpublished_challenges.py |
| F-08 hardcoded SECRET_KEY, debug=True | [#28](https://github.com/omarmuhammad19/cyberrange-security-review/issues/28) | fix/restore-f08-secret-key-debug | [#30](https://github.com/omarmuhammad19/cyberrange-security-review/pull/30) | f93f2539 | tests/test_f08_secret_key_debug.py |

Notes:

- F-08 has a second pull request, [#29](https://github.com/omarmuhammad19/cyberrange-security-review/pull/29) on fix/issue-28-secret-key-debug. It was the first attempt, closed as a duplicate; the fix on main came in through #30.