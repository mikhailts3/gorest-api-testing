# Leading/trailing spaces in status field trigger incorrect validation

When creating or updating a TODO item, leading and trailing spaces in the status field are not trimmed. The server returns validation error message indicating that the status field is blank.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/todos request that contains spaces in the status field. Example body:
    ```
    {
	    "title": "Test todo title",
	    "due_on": null,
	    "status": "pending "
	}
    ```
    2. Observe the server response
    3. Repeat the same with PUT /todos/{todo_id} and PATCH requests
- Expected result: The system trims spaces in the status field, TODO item is created/updated
- Actual result: The server returns 422 Unprocessable Entity and validation error message indicating that the status field can’t be blank, TODO item is not created/updated
- Severity/priority: Medium/Normal