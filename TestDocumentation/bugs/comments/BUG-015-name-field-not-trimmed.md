# Leading/trailing spaces are not trimmed in name field

When creating or updating a comment, leading and trailing spaces in the name field are not trimmed. The comment is created/updated with extra spaces.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /posts/{post_id}/comments request with request body that contains spaces in name field. Example request body:
	 ```
	{
	    "name": "  Test name       ",
	    "email": "testmail1@gmail.com",
	    "body": "test"
	}
	 ```
    2. Observe the server response
    3. Repeat the same with PUT /comments/{comment_id} and PATCH requests
- Expected result: The system trims leading and trailing spaces in the name field before saving the comment.
- Actual result: Spaces are stored as entered, e.g. “ John “ instead of “John”, comment is created/updated with extra spaces in the name field
- Severity/priority: Medium/normal