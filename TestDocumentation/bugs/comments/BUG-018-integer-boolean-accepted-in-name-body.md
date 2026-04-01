# Integer and boolean values accepted in name and body fields

When creating or updating the comment with integer (999999, -1, 0) or boolean (true, false) values in the name and body fields, the system accepts the data and creates/updates the comment instead of returning a validation error.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /posts/{post_id}/comments request with invalid data in the name or body field. Example body:
    ```
    {
	    "name": false,
	    "email": "mailtest3@gmail.com",
	    "body": 999
	}
    ```
    2. Observe the server response  
    3. Repeat the same with other invalid values (e.g. -1, true)  
    4. Repeat the same with PUT /comments/{comment_id} or PATCH requests
- Expected result: The server returns HTTP 422 Unprocessable Entity and an error message indicating that the name and/or body field is invalid, comment is not created/updated
- Actual result: The server returns HTTP 201 Created (or HTTP 200 OK when updating), comment is created/updated with invalid data in the name and/or body field
- Severity/priority: Major/High