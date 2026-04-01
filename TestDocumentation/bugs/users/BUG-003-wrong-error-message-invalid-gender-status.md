# Incorrect error message returned for invalid gender/status values

When creating or updating a user with invalid values in gender and status fields, the server returns error message indicating that field can’t be blank, instead of error message indicating that value in the field is invalid

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /users request with body that contains invalid data in the gender or status field. Example body:
     ```
    {
	    "name": "Alex Smith",
	    "email": "alex312541@gmail.com",
	    "gender": "male",
	    "status": "abcabc"
	}
     ```
    2. Observe the server response
    3. Repeat the same with other invalid values (e.g. -1, true)
    4. Repeat the same with PUT /users/{user_id} and PATCH requests
- Expected result: The server returns error message indicating that value in the field is invalid
- Actual result: The server returns error message indicating that the field can’t be blank
- Severity/priority: Minor/Low