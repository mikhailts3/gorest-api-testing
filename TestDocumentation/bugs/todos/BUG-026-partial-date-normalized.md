# Partial date values in due_on are accepted and normalized

When creating or updating a TODO item, if the due_on field contains a partial or incomplete date (e.g. 01-2001 or 2025-11), the server automatically converts the value into a valid ISO 8601 date instead of setting it to null.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/todos request with the following body:
    ```
    {
	    "title": "TODO test",
	    "due_on": "01-2001",
	    "status": "pending"
	}
    ```
    2. Observe the server response
    3. Repeat the same with PUT /todos/{todo_id} and PATCH requests
- Expected result: The server treats the due_on value as invalid and sets it to null.
- Actual result: The server accepts the value and converts it into unrelated ISO 8601 date, the due_on field is not set to null
- Severity/priority: Major/normal