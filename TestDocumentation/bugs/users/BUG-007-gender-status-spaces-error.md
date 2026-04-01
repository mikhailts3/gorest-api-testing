# Leading/trailing spaces in gender and status fields trigger incorrect validation

When creating or updating a user, leading and trailing spaces in the gender and status fields are not trimmed. The server returns validation error message indicating that gender or status field is blank.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users request that contains spaces in the gender or status field. Example body:
     ```
    {
	    "name": "Sam Smith",
	    "email": "samsmith2454@gmail.com",
	    "gender": " male",
	    "status": "active"
	}
     ```
    2. Observe the server response  
    3. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The system trims spaces in the gender and status fields, user is created/updated
- Actual result: The server returns HTTP 422 Unprocessable Entity and validation error message indicating that gender/status is blank, user is not created/updated
- Severity/priority: Medium/Normal