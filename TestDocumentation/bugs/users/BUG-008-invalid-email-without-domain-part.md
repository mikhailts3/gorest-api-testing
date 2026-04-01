# Invalid email without domain part is accepted

When creating or updating a user with invalid email address without domain part, the server accepts the data and creates/updates the user instead of returning validation error.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users request with body that contains invalid email address without the domain part. Example body:
     ```
    {
	    "name": "Jane Smith",
	    "email": "janesmith999@com",
	    "gender": "female",
	    "status": "inactive"
	}
     ```
    2. Observe the server response  
    3. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The server returns HTTP 422 Unprocessable Entity and validation error message indicating that email is invalid, user is not created/updated
- Actual result: The server returns HTTP 201 Created (or HTTP 200 OK when updating), user is created/updated with invalid email in the email field
- Severity/priority: Major/high