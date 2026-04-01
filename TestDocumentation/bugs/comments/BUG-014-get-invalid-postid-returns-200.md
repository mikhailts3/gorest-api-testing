# Invalid post_id returns 200 OK instead of 404 when retrieving comments for a post

When retrieving comments for a post with an invalid post_id (e.g. 999999, -1, 0, abc), the server returns HTTP 200 OK with an empty list instead of HTTP 404 Not found.

- Environment: Windows 10, Postman, GoRest API v2
- Preconditions: Authorization token is included in request headers.
- Steps to reproduce:  
    1. Send a GET /posts/invalid_post_id/comments request. invalid_post_id can be -1, 999999, 0, abc  
    2. Observe the server response
- Expected result: The server returns HTTP 404 Not Found with an error message indicating that the post is not found
- Actual result: The server returns HTTP 200 OK and an empty list
- Severity/priority: Minor/low