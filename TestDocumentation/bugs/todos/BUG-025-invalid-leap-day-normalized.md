# Invalid leap day in due_on is normalized instead of being set to null

When creating or updating a TODO item with an invalid leap day in the due_on field (e.g. 2025-02-29T00:00:00+05:30), the server automatically normalizes the value to a valid date instead of treating the input as invalid.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/todos request with body that contains invalid leap day in the due_on field. Example body:
    ```
    {
	    "title": "TODO task title",
	    "due_on": "2025-02-29T00:00:00+05:30",
	    "status": "pending"
	}
    ```
    2. Observe the server response
    3. Repeat the same with PUT /todos/{todo_id} and PATCH requests
- Expected result: The server returns HTTP 201 Created (or 200 OK when updating) and a JSON object of the created/updated TODO item, the due_on field is set to null
- Actual result: The server returns HTTP 201 Created (or 200 OK when updating) and a JSON object of the created/updated TODO item, the server converts the invalid leap day into a valid date (due_on field is set to 2025-03-01T00:00:00.000+05:30)
- Severity/priority: Medium/normal