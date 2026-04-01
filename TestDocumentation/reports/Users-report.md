# Test summary report for the Users module - GoRest API v2
---
### Goal of testing

The main goal was to perform manual functional testing of the Users module in the GoRest API (v2). Testing aimed to verify that the endpoints of the Users module comply with the API documentation, handle input data correctly, and maintain expected behavior during CRUD operations.

---
### Testing objects

Base URL: `https://gorest.co.in/public/v2`

The following endpoints of the Users module (/users) were tested:

- `GET /users` — Retrieve a list of all users
- `GET /users/{user_id}` — Retrieve a user by ID
- `POST /users` — Create a user
- `PUT /users/{user_id}` — Update a user (full update)
- `PATCH /users/{user_id}` — Update a user (partial update)
- `DELETE /users/{user_id}` — Delete a user

Additional testing includes:
- Pagination for the `GET /users` request (page, per_page parameters)

---
### Types of testing

- **Smoke Testing** - basic verification of core functionality
- **Functional testing** - validation of endpoint behavior according to API documentation
- **Regression Testing** - re-testing existing functionality to make sure it still works correctly

---
### Test coverage

**Type of tests:** Manual

**Users feature testing:**
- Total tests: 90
- Tests passed: 68
- Tests failed: 22
- Tests skipped: 0

**Users regression testing:**
- Total tests: 48
- Tests passed: 31
- Tests failed: 17
- Tests skipped: 0

---
### Found bugs

| **ID**  | **Name**                                                                         | **Status** | **Severity** |
| ------- | -------------------------------------------------------------------------------- | ---------- | ------------ |
| BUG-001 | Integer and boolean values accepted in name field                                | Open       | Major        |
| BUG-002 | Incorrect status code returned for malformed JSON                                | Open       | Minor        |
| BUG-003 | Incorrect error message returned for invalid gender/status values                | Open       | Minor        |
| BUG-004 | Duplicate emails allowed with different letter case                              | Open       | Critical     |
| BUG-005 | Leading/trailing spaces are not trimmed in name field                            | Open       | Medium       |
| BUG-006 | Leading/trailing spaces in email field cause validation error                    | Open       | Medium       |
| BUG-007 | Leading/trailing spaces in gender and status fields trigger incorrect validation | Open       | Medium       |
| BUG-008 | Invalid email without domain part is accepted                                    | Open       | Major        |

---
### Tools

- **Postman** - Manual API testing
- **Google sheets** - Testing documentation (checklists)
- **Jira** - Bug reporting
- **Confluence** - Project documentation

---
### Conclusion and Recommendations

The Users module is generally stable and covered by manual tests. Core functionality works as expected. However, several validation issues and incorrect server responses were identified during testing. It is highly recommended to fix all critical and major defects, especially those marked as high priority, and then perform a regression test run. After successful re-testing and validation, the module can be safely released to production.