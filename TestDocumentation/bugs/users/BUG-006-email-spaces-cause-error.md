# Leading/trailing spaces in email field cause validation error

When attempting to create or update a user with leading and/or trailing spaces in the email field, the server returns validation error message indicating that email is invalid.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users request with body that contains leading and/or trailing spaces in the email. Example body:
	 ```
    {
	    "name": "Joshua",
	    "email": "joshmail@gmail.com ",
	    "gender": "male",
	    "status": "active"
	}
     ```
    2. Observe the server response  
    3. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The system trims spaces in the email field, user is created/updated
- Actual result: The server returns HTTP 422 Unprocessable Entity with validation error indicating that email is invalid, user is not created/updated
- Severity/priority: Medium/High