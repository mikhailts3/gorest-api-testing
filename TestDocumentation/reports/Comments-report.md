# Test summary report for the Comments module - GoRest API v2
---
### Goal of testing

The main goal was to perform manual functional testing of the Comments module in the GoRest API (v2). Testing aimed to verify that the endpoints of the Comments module comply with the API documentation, handle input data correctly, and maintain expected behavior during CRUD operations.

---
### Testing Objects

Base URL: `https://gorest.co.in/public/v2`

The following endpoints of the comments module (/comments) were tested:

- `GET /comments` — Retrieve a list of all comments
- `GET /comments/{comment_id}` — Retrieve a comment by ID
- `GET /posts/{post_id}/comments` — Retrieve a list of all comments for a post
- `POST /posts/{post_id}/comments` — Create a comment
- `PUT /comments/{comment_id}` — Update a comment (full update)
- `PATCH /comments/{comment_id}` — Update a comment (partial update)
- `DELETE /comments/{comment_id}` — Delete a comment

Additional testing includes:
- Pagination for the `GET /comments` request (page, per_page parameters)

---
### Types of Testing

- **Smoke Testing** - basic verification of core functionality
- **Functional testing** - validation of endpoint behavior according to API documentation
- **Regression Testing** - re-testing existing functionality to make sure it still works correctly

---
### Test Coverage

**Type of tests:** Manual

**Comments feature testing:**
- Total tests: 78
- Tests passed: 57
- Tests failed: 21
- Tests skipped: 0

**Comments regression testing:**
- Total tests: 46
- Tests passed: 30
- Tests failed: 16
- Tests skipped: 0

---
### Found Bugs

| **ID**  | **Name**                                                                          | **Status** | **Severity** |
| ------- | --------------------------------------------------------------------------------- | ---------- | ------------ |
| BUG-014 | Invalid post_id returns 200 OK instead of 404 when retrieving comments for a post | Open       | Minor        |
| BUG-015 | Leading/trailing spaces are not trimmed in name field                             | Open       | Medium       |
| BUG-016 | Leading/trailing spaces in email field cause validation error                     | Open       | Medium       |
| BUG-017 | Invalid post_id returns 422 instead of 404 when creating a comment                | Open       | Minor        |
| BUG-018 | Integer and boolean values accepted in name and body fields                       | Open       | Major        |
| BUG-019 | Invalid email without domain part is accepted                                     | Open       | Major        |
| BUG-020 | Incorrect status code returned for malformed JSON                                 | Open       | Minor        |
| BUG-021 | Email field is not converting to lowercase                                        | Open       | Major        |

---
### Tools used

- **Postman** - Manual API testing
- **Google sheets** - Testing documentation (checklists)
- **Jira** - Bug reporting
- **Confluence** - Project documentation

---
### Conclusion and Recommendations

The Comments module is generally stable and fully covered by manual tests. Basic functionality works as expected. However, data validation issues and incorrect server responses were identified during testing. It is highly recommended to fix all major defects, and then perform a regression test run. After successful re-testing and validation, the module can be safely released to production.