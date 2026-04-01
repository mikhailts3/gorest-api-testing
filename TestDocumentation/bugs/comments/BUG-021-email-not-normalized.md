# Email field is not converting to lowercase

When creating or updating a comment with uppercase letters in the email field, the server doesn’t convert the email field value to lowercase

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /posts/{post_id}/comments request with uppercase letters in the email field. Example:
    ```
    {
	    "name": "John",
	    "email": "JohNDoe@gmail.com",
	    "body": "comment text here"
	}
    ```
    2. Observe the server response  
    3. Repeat the same with PUT /comments/{comment_id} and PATCH requests
- Expected result: The server converts the email value to lowercase before saving the comment
- Actual result: Email value is saved with the provided letter casing
- Severity/priority: Major/High