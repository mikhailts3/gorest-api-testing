# Duplicate emails allowed with different letter case

The server allows creating or updating users with duplicate emails that differ only by letter case in email field, instead of returning validation error

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Copy already used email of any user
    2. Send a POST /users request with email from step 1 in different letter casing. Example body:
     ```
	{
	    "name": "Test User",
	    "email": "Johnsmail@gmail.com",
	    "gender": "male",
	    "status": "active"
	}
     ```
    3. Observe the server response  
    4. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The server returns HTTP 422 Unprocessable Entity and error message indicating that email is already taken, user is not created/updated
- Actual result: The server returns HTTP 201 Created (or 200 OK if updating) and the email is saved with the provided letter casing, user is created/updated
- Severity/priority: Critical/High

NOTE: the original email was johnsmail@gmail.com