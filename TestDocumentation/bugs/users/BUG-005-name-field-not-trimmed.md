# Leading/trailing spaces are not trimmed in name field

When creating or updating a user, leading and trailing spaces in the name field are not trimmed. The user is created/updated with extra spaces.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST request with body that contains leading and/or trailing spaces in the name field. Example body:
     ```
    {
	    "name": " Michael     ",
	    "email": "MichaelScott3@gmail.com",
	    "gender": "male",
	    "status": "active"
	}
     ```
    2. Observe the server response  
    3. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The system trims leading and trailing spaces in the name field before saving the user
- Actual result: Spaces are stored as entered, e.g. “ Michael “ instead of “Michael”, user is created/updated with extra spaces in the name field.
- Severity/priority: Medium/normal