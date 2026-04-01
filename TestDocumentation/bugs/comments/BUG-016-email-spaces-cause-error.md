# Leading/trailing spaces in email field cause validation error

When attempting to create or update a comment with leading/trailing spaces in the email field, the server returns validation error message indicating that the email is invalid.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /posts/{post_id}/comments request with request body that contains spaces in the email field. Example request body:
    ```
    {
	    "name": "Test name",
	    "email": "   testmail1213@gmail.com ",
	    "body": "Hello world"
	}
    ```
    2. Observe the server response
    3. Repeat the same with PUT /comments/{comment_id} and PATCH requests
- Expected result: The system trims spaces in the email field, comment is created/updated
- Actual result: The server returns HTTP 422 Unprocessable Entity with validation error indicating that the email is invalid, comment is not created/updated
- Severity/priority: Medium/High