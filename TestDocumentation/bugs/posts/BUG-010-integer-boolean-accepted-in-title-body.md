# Integer and boolean values accepted in title and body fields

When creating or updating a post with integer (-1, 999999, 0) or boolean(true, false) values in the title and body fields, the system accepts the data and creates/updates the post with invalid data instead of returning a validation error

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/posts request with invalid data in the title and/or body field. Example body:
     ```
    {
	    "title": 999,
	    "body": true
	}
     ```
    2. Observe the server response  
    3. Repeat the same with PUT /posts/{post_id} and PATCH requests (other invalid data can be used)
- Expected result: The server returns HTTP 422 Unprocessable Entity and an error message indicating that the title and/or body field is invalid, post is not created/updated
- Actual result: The server returns HTTP 201 Created (or 200 OK when updating), post is created/updated with invalid data in the title and/or body field
- Severity/priority: Major/High