# Test summary report for the Posts module - GoRest API v2
---
### Goal of testing

The main goal was to perform manual functional testing of the Posts module in the GoRest API (v2). Testing aimed to verify that the endpoints of the Posts module comply with the API documentation, handle input data correctly, and maintain expected behavior during CRUD operations.

---
### Testing objects

Base URL: `https://gorest.co.in/public/v2`

The following endpoints of the Posts module (/posts) were tested:

- `GET /posts` — Retrieve a list of posts
- `GET /posts/{post_id}` — Retrieve a post by ID
- `GET /users/{user_id}/posts` — Retrieve a list of posts for the user
- `POST /users/{user_id}/posts` — Create a post
- `PUT /posts/{post_id}` — Update a post (full update)
- `PATCH /posts/{post_id}` — Update a post (partial update)
- `DELETE /posts/{post_id}` — Delete a post

Additional testing includes:
- Pagination for the `GET /posts` request (page, per_page parameters)

---
### Types of testing

- **Smoke Testing** - basic verification of core functionality
- **Functional testing** - validation of endpoint behavior according to API documentation
- **Regression Testing** - re-testing existing functionality to make sure it still works correctly

---
### Test coverage

**Type of tests:** Manual

**Posts feature testing:**
- Total tests: 59
- Tests passed: 50
- Tests failed: 9
- Tests skipped: 0

**Posts regression testing:**
- Total tests: 36
- Tests passed: 29
- Tests failed: 7
- Tests skipped: 0

---
### Found bugs

| **ID**  | **Name**                                                                       | **Status** | **Severity** |
| ------- | ------------------------------------------------------------------------------ | ---------- | ------------ |
| BUG-009 | Invalid user_id returns 200 OK instead of 404 when retrieving posts for a user | Open       | Minor        |
| BUG-010 | Integer and boolean values accepted in title and body fields                   | Open       | Major        |
| BUG-011 | Incorrect error message returned when required field is missing                | Open       | Minor        |
| BUG-012 | Incorrect status code returned for malformed JSON                              | Open       | Minor        |
| BUG-013 | Invalid user_id returns 422 instead of 404 when creating a post                | Open       | Minor        |

---
### Tools

- **Postman** - Manual API testing
- **Google sheets** - Testing documentation (checklists)
- **Jira** - Bug reporting
- **Confluence** - Project documentation

---
### Conclusion and Recommendations

The posts module is generally stable and covered by manual tests. Core functionality works as expected. However, a data validation issue in text fields (title and body) and several incorrect server responses were identified during testing. It is highly recommended to fix the major data validation defect, and then perform a regression test run. It is also recommended to fix all issues related to incorrect server responses, as these issues are relatively easy to fix. After successful re-testing and validation, the module can be safely released to production.