
# Bug reports

This folder contains bug reports discovered during testing of the GoRest API.

Bug reports were originally created in Jira and then exported to markdown format for easier reading inside the repository. Each bug report contains title, description, environment, preconditions, steps to reproduce, expected result, actual result and severity/priority of the bug.

File names are slightly simplified compared to the original bug titles. They are shortened for easier navigation in the repository, full bug titles are listed in the Bug index below.

## Known issues

During testing several common issues were identified across different modules:
- Input validation issues - the server accepts non-string values (e.g. integer and boolean) in text fields such as "name", "title", "body"
- Email normalization issues - the server does not normalize the email field. For example, system should convert emails to lowercase, but it doesn't, because of that duplicate emails with different letter cases are possible. Also, the server accepts emails without domain part (e.g. john1@mail)
- Whitespace handling issues - the server does not trim leading or trailing spaces where it is expected (the due_on field is an exception), because of that, some requests fail validation while others store values with unnecessary spaces
- Incorrect server responses - the server sometimes returns wrong status codes or validation messages. For example, the server returns 401 instead of 400 when creating any resource with malformed JSON in request body. When creating posts, comments, todos using an invalid user_id or post_id, the server returns 422 instead of 404

## Bug index

Users module:

| File name                                         | Title of the bug                                                                 |
| ------------------------------------------------- | -------------------------------------------------------------------------------- |
| BUG-001-integer-boolean-accepted-in-name          | Integer and boolean values accepted in name field                                |
| BUG-002-malformed-json-wrong-status               | Incorrect status code returned for malformed JSON                                |
| BUG-003-wrong-error-message-invalid-gender-status | Incorrect error message returned for invalid gender/status values                |
| BUG-004-duplicate-emails-case-sensitive           | Duplicate emails allowed with different letter case                              |
| BUG-005-name-field-not-trimmed                    | Leading/trailing spaces are not trimmed in name field                            |
| BUG-006-email-spaces-cause-error                  | Leading/trailing spaces in email field cause validation error                    |
| BUG-007-gender-status-spaces-error                | Leading/trailing spaces in gender and status fields trigger incorrect validation |
| BUG-008-invalid-email-without-domain-part         | Invalid email without domain part is accepted                                    |

Posts module:

| File name                                      | Title of the bug                                                               |
| ---------------------------------------------- | ------------------------------------------------------------------------------ |
| BUG-009-get-invalid-userid-returns-200         | Invalid user_id returns 200 OK instead of 404 when retrieving posts for a user |
| BUG-010-integer-boolean-accepted-in-title-body | Integer and boolean values accepted in title and body fields                   |
| BUG-011-wrong-error-message-required-field     | Incorrect error message returned when required field is missing                |
| BUG-012-malformed-json-wrong-status            | Incorrect status code returned for malformed JSON                              |
| BUG-013-post-invalid-userid-returns-422        | Invalid user_id returns 422 instead of 404 when creating a post                |

Comments module:

| File name                                     | Title of the bug                                                                  |
| --------------------------------------------- | --------------------------------------------------------------------------------- |
| BUG-014-get-invalid-postid-returns-200        | Invalid post_id returns 200 OK instead of 404 when retrieving comments for a post |
| BUG-015-name-field-not-trimmed                | Leading/trailing spaces are not trimmed in name field                             |
| BUG-016-email-spaces-cause-error              | Leading/trailing spaces in email field cause validation error                     |
| BUG-017-post-invalid-postid-returns-422       | Invalid post_id returns 422 instead of 404 when creating a comment                |
| BUG-018-integer-boolean-accepted-in-name-body | Integer and boolean values accepted in name and body fields                       |
| BUG-019-invalid-email-without-domain-part     | Invalid email without domain part is accepted                                     |
| BUG-020-malformed-json-wrong-status           | Incorrect status code returned for malformed JSON                                 |
| BUG-021-email-not-normalized                  | Email field is not converting to lowercase                                        |

Todos module:

| File name                                 | Title of the bug                                                                    |
| ----------------------------------------- | ----------------------------------------------------------------------------------- |
| BUG-022-get-invalid-userid-returns-200    | Invalid user_id returns 200 OK instead of 404 when retrieving todo items for a user |
| BUG-023-post-invalid-userid-returns-422   | Invalid user_id returns 422 instead of 404 when creating a todo item                |
| BUG-024-integer-boolean-accepted-in-title | Integer and boolean values accepted in title field                                  |
| BUG-025-invalid-leap-day-normalized       | Invalid leap day in due_on is normalized instead of being set to null               |
| BUG-026-partial-date-normalized           | Partial date values in due_on are accepted and normalized                           |
| BUG-027-status-spaces-error               | Leading/trailing spaces in status field trigger incorrect validation                |
| BUG-028-non-iso-date-normalized           | Non-ISO date formats in due_on are accepted and normalized                          |
| BUG-029-malformed-json-wrong-status       | Incorrect status code returned for malformed JSON                                   |

