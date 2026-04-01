# Invalid email without domain part is accepted

When creating or updating a comment with invalid email address without domain part, the server accepts the data and creates/updates the comment instead of returning validation error.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /posts/{post_id}/comments request with the following body:
    ```
    {
	    "name": "John Doe",
	    "email": "johndoe183541@mail",
	    "body": "comment"
	}
    ```
    2. Observe the server response  
    3. Repeat the same with PUT /comments/{comment_id} and PATCH requests
- Expected result: The server returns HTTP 422 Unprocessable Entity and validation error message indicating that email is invalid, comment is not created/updated
- Actual result: The server returns HTTP 201 Created (or HTTP 200 OK when updating), comment is created/updated with invalid email
- Severity/Priority: Major/high