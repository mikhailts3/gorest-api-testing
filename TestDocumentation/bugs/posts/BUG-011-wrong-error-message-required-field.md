# Incorrect error message returned when required field is missing

When creating a post without one of the required fields, the server returns error message indicating that the missing field is “blank”, instead of error message indicating that missing field is missing

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/{user_id}/posts request with one of the required fields missing. Example body:
     ```
     {
	     "title": "test"
     }
     ```
    2. Observe the server response
- Expected result: The server returns error message indicating that the required field is missing
- Actual result: The server returns a validation message stating that the missing field "can't be blank"
- Severity/priority: Minor/Low