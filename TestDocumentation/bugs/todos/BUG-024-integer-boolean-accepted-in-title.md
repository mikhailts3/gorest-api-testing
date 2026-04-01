# Integer and boolean values accepted in title field

When creating or updating a TODO item with integer (-1, 999999, 0) or boolean (true, false) values in the title field, the system accepts the data and creates/updates the TODO item with invalid data instead of returning a validation error

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/todos request with invalid data in the title field. Example body:
    ```
    {
	    "title": -1,
	    "due_on": "2026-11-01T00:00:00.000+05:30",
	    "status": "completed"
	}
    ```
    2. Observe the server response
    3. Repeat the same with other invalid values (99999, true, false)
    4. Repeat the same with PUT /todos/{todo_id} and PATCH requests
- Expected result: The server returns HTTP 422 Unprocessable Entity and an error message indicating that the title field is invalid, TODO item is not created/updated
- Actual result: The server returns HTTP 201 Created (or HTTP 200 OK when updating), TODO item is created/updated with invalid data in the title field
- Severity/priority: Major/high