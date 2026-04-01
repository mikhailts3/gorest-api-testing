# Test summary report for the Todos module - GoRest API v2
---
### Goal of testing

The main goal was to perform manual functional testing of the Todos module in the GoRest API (v2). Testing aimed to verify that the endpoints of the Todos module comply with the API documentation, handle input data correctly, and maintain expected behavior during CRUD operations.

---
### Testing Objects

Base URL: `https://gorest.co.in/public/v2`

The following endpoints of the todos module (/todos) were tested:

- `GET /todos` — Retrieve a list of all TODOs
- `GET /todos/{todo_id}` — Retrieve a TODO by ID
- `GET /users/{user_id}/todos` — Retrieve a list of all TODOs for a user
- `POST /users/{user_id}/todos` — Create a TODO
- `PUT /todos/{todo_id}` — Update a TODO (full update)
- `PATCH /todos/{todo_id}` — Update a TODO (partial update)
- `DELETE /todos/{todo_id}` — Delete a TODO

Additional testing includes:
- Pagination for the `GET /todos` request (page, per_page parameters)

---
### Types of Testing

- **Smoke Testing** - basic verification of core functionality
- **Functional testing** - validation of endpoint behavior according to API documentation
- **Regression Testing** - re-testing existing functionality to make sure it still works correctly

---
### Test Coverage

**Type of tests:** Manual

**Todos feature testing:**
- Total tests: 95
- Tests passed: 77
- Tests failed: 18
- Tests skipped: 0

**Todos regression testing:**
- Total tests: 49
- Tests passed: 34
- Tests failed: 15
- Tests skipped: 0

---
### Found Bugs

| **ID**  | **Name**                                                                            | **Status** | **Severity** |
| ------- | ----------------------------------------------------------------------------------- | ---------- | ------------ |
| BUG-022 | Invalid user_id returns 200 OK instead of 404 when retrieving todo items for a user | Open       | Minor        |
| BUG-023 | Invalid user_id returns 422 instead of 404 when creating a todo item                | Open       | Minor        |
| BUG-024 | Integer and boolean values accepted in title field                                  | Open       | Major        |
| BUG-025 | Invalid leap day in due_on is normalized instead of being set to null               | Open       | Medium       |
| BUG-026 | Partial date values in due_on are accepted and normalized                           | Open       | Major        |
| BUG-027 | Leading/trailing spaces in status field trigger incorrect validation                | Open       | Medium       |
| BUG-028 | Non-ISO date formats in due_on are accepted and normalized                          | Open       | Major        |
| BUG-029 | Incorrect status code returned for malformed JSON                                   | Open       | Minor        |

---
### Tools used

- **Postman** - Manual API testing
- **Google sheets** - Testing documentation (checklists)
- **Jira** - Bug reporting
- **Confluence** - Project documentation

---
### Conclusion and Recommendations

The Todos module is generally stable and fully covered by manual tests. Basic functionality works as expected. However, data validation issues and incorrect server responses were identified during testing. It is highly recommended to fix all major defects, and then perform a regression test run. It is also recommended to fix all medium and minor defects for better user experience. After successful re-testing and validation, the module can be safely released to production.