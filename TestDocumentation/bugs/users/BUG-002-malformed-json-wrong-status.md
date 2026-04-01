# Incorrect status code returned for malformed JSON

When using malformed JSON in request body, the server returns HTTP 401 Not Authorized instead of 400 Bad request when creating a user

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users request with malformed json in body. Example body:
     ```
    {
	    "name": test,
	    "email": "testmail@gmail.com",
	    "gender": "male",
	    "status": "active"
	}
     ```
    2. Observe the server response
- Expected result: The server returns HTTP 400 Bad Request and an error message indicating that body is malformed  
- Actual result: The server returns HTTP 401 Not Authorized and an error message indicating that auth is failed
- Severity/priority: Minor/Low