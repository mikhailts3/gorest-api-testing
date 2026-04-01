# Invalid user_id returns 422 instead of 404 when creating a todo item

When using invalid values in the user_id (e.g. 9999999, -1, 0, abc) and trying to create a todo item, the server returns HTTP 422 Unprocessable Entity instead of HTTP 404 Not Found.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users/invalid_user_id/todos request with a valid request body. invalid_user_id can be 9999999, -1, abc
    2. Observe the server response
- Expected result: The server returns HTTP 404 Not Found with error message indicating that the user is not found
- Actual result: The server returns HTTP 422 Unprocessable Entity with error message indicating that the user must exist
- Severity/priority: Minor/low