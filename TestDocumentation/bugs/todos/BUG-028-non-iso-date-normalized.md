# Non-ISO date formats in due_on are accepted and normalized

When creating or updating a TODO item with non-ISO 8601 date formats (e.g. “15-11-2026”, “15/11/2026”, “November 15, 2026”) in the due_on field, the server automatically converts the value into a normalized ISO 8601 date instead of treating the input as invalid.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/todos request with invalid non-ISO 8601 datetime format. Example body:
    ```
    {
	    "title": "Test todo title 1",
	    "due_on": "15/11/2026",
	    "status": "pending"
	}
    ```
    2. Observe the server response
    3. Repeat the same with PUT /todos/{todo_id} and PATCH requests
- Expected result: The server accepts only ISO 8601 format for the due_on field, invalid formats should be rejected and the due_on field should be set to null
- Actual result: The server accepts invalid datetime format in the due_on field and normalizes it, TODO item is created/updated with normalized value in the due_on field
- Severity/priority: Major/Normal