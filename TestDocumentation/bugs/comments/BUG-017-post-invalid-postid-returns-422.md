# Invalid post_id returns 422 instead of 404 when creating a comment

When using invalid values in the post_id (e.g. 999999, -1, 0, abc) and trying to create a comment, the server returns HTTP 422 Unprocessabe Entity instead of HTTP 404 Not Found.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a POST /posts/invalid_post_id/comments request with a valid request body. invalid_post_id can be 999999, -1, abc
    2. Observe the server response  
- Expected result: The server returns HTTP 404 Not Found with error message indicating that the post is not found
- Actual result: The server returns HTTP 422 Unprocessable Entity with error message indicating that the post must exist
- Severity/priority: Minor/low