# Integer and boolean values accepted in name field

When creating or updating a user with integer (-1, 999999) or boolean (true, false) values in the name field, the system accepts the data and creates/updates the user with invalid data instead of returning a validation error

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users request with invalid data in the name field. Example body:   
	```
	{
	    "name": -1,
	    "email": "alexsmith124@gmail.com",
	    "gender": "male",
	    "status": "active"
	}
	```
    2. Observe the server response  
    3. Repeat the same with other invalid values (e.g. 999999, true, false)  
	4. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The server returns HTTP 422 Unprocessable Entity and an error message indicating that the name is invalid. The user is not created/updated
- Actual result: The server returns HTTP 201 Created (or 200 OK when updating), user is created/updated with invalid data in the name field
- Severity/priority: Major/High