import pytest
import allure
import uuid

from base.base_test import BaseTest

from utils.assertions import *
from utils.payload_builder import *
from utils.headers_builder import build_headers

@allure.suite("Comments module regression")
@pytest.mark.regression
class TestCommentsRegression(BaseTest):

    @allure.title("Get all comments")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of comments in JSON format")
    def test_get_all_comments(self, headers):
        resp = self.CommentsAPI.get_all_comments(headers)
        assert resp.status_code == 200

        comment_list = resp.json()
        assert isinstance(comment_list, list)

        for comment in comment_list:
            assert_comment_response(comment)

    @allure.title("Pagination support for comments")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of comments in JSON format, after changing the page parameter, a different set of comments is returned.")
    def test_pagination(self, headers):
        first_page = self.CommentsAPI.get_all_comments(headers)
        second_page = self.CommentsAPI.get_all_comments(headers, page = 2)

        assert first_page.status_code == 200
        assert second_page.status_code == 200

        assert len(first_page.json()) == 10
        assert len(second_page.json()) == 10

        first_ids = {comment["id"] for comment in first_page.json()}
        second_ids = {comment["id"] for comment in second_page.json()}

        assert first_ids.isdisjoint(second_ids), "Comment IDs overlap between page 1 and page 2"

    @allure.title("Set custom comments per page (per_page)")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of comments in JSON format, the number of comments in response matches the per_page parameter value")
    def test_set_comments_per_page(self, headers):
        resp = self.CommentsAPI.get_all_comments(headers, per_page=30)
        assert resp.status_code == 200

        comment_list = resp.json()
        assert len(comment_list) == 30
    
    @allure.title("Get a single comment")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the comment.\nThis test also covers CR-GOR-6")
    def test_get_comment(self, headers, random_comment_id):
        resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert resp.status_code == 200

        assert_comment_response(resp.json())

    @allure.title("Get a single comment with invalid comment_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("comment_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_get_comment_with_invalid_commentid(self, headers, comment_id):
        resp = self.CommentsAPI.get_comment(comment_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {comment_id} value"

    @allure.title("Get comments for a post")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of comments for the post in JSON format")
    def test_get_comments_for_post(self, headers, post_with_comments):
        resp = self.CommentsAPI.get_post_comments(post_with_comments, headers)
        assert resp.status_code == 200

        comment_list = resp.json()
        assert isinstance(comment_list, list)

        for comment in comment_list:
            assert_comment_response(comment)

    @allure.title("Get comments for a post with no comments")
    @allure.description("Expected result: The server returns HTTP 200 OK and an empty list")
    def test_get_comments_for_post_with_no_comments(self, headers, random_user_id):
        body = PostBuilder().build()
        new_post_id = self.PostsAPI.create_post(random_user_id, headers, body).json()["id"]

        resp = self.CommentsAPI.get_post_comments(new_post_id, headers)

        assert resp.status_code == 200
        assert resp.json() == []

    @allure.title("Get comments for a post with invalid post id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("post_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_get_comments_for_post_with_invalid_postid(self, headers, post_id):
        resp = self.CommentsAPI.get_post_comments(post_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {post_id} value"

    @allure.title("Create a comment")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created comment, this comment can be retrieved via GET request")
    def test_create_comment(self, headers, random_post_id):
        body = CommentBuilder().build()

        create_comment_resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert create_comment_resp.status_code == 201
        assert_comment_response(create_comment_resp.json())

        comment_id = create_comment_resp.json()["id"]

        get_comment_resp = self.CommentsAPI.get_comment(comment_id, headers)
        assert get_comment_resp.status_code == 200

        created = create_comment_resp.json()
        fetched = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a comment with letters in different cases in email field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created comment, email field is converted to lowercase\nThis comment can be retrieved via GET request")
    def test_create_comment_with_email_different_letter_case(self, headers, random_post_id):
        builder = CommentBuilder()
        base_email = builder.payload["email"]

        email_upper = base_email.upper()
        expected = email_upper.lower()

        body = builder.email(email_upper).build()

        create_comment_resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert create_comment_resp.status_code == 201

        created_comment = create_comment_resp.json()
        assert created_comment["email"] == expected
        assert_comment_response(created_comment)

        comment_id = created_comment["id"]

        get_comment_resp = self.CommentsAPI.get_comment(comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["email"] == expected

    @allure.title("Create a comment with leading/trailing spaces in name field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created comment, the system trims spaces in the name field.\nThe comment can be retrieved via GET request")
    def test_create_comment_with_spaces_in_name(self, headers, random_post_id):
        name = " User Name"
        expected = name.strip()

        body = CommentBuilder().name(name).build()

        create_comment_resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert create_comment_resp.status_code == 201

        created_comment = create_comment_resp.json()
        assert created_comment["name"] == expected
        assert_comment_response(created_comment)

        comment_id = created_comment["id"]

        get_comment_resp = self.CommentsAPI.get_comment(comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["name"] == expected

    @allure.title("Create a comment with leading/trailing spaces in email field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created comment, the system trims spaces in the email field.\nThe comment can be retrieved via GET request")
    def test_create_comment_with_spaces_in_email(self, headers, random_post_id):
        builder = CommentBuilder()
        base_email = builder.payload["email"]

        email_with_spaces = f"  {base_email}"
        expected = email_with_spaces.strip()

        body = builder.email(email_with_spaces).build()

        create_comment_resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert create_comment_resp.status_code == 201

        created_comment = create_comment_resp.json()
        assert created_comment["email"] == expected
        assert_comment_response(created_comment)

        comment_id = created_comment["id"]

        get_comment_resp = self.CommentsAPI.get_comment(comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["email"] == expected

    @allure.title("Create a comment with invalid post id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("post_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_create_comment_with_invalid_postid(self, headers, post_id):
        body = CommentBuilder().build()

        resp = self.CommentsAPI.create_comment(post_id, headers, body)
        assert resp.status_code == 404, f"Wrong status code with {post_id} value"

    @allure.title("Create a comment with invalid data in name field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_create_comment_with_invalid_name(self, headers, random_post_id, data):
        body = CommentBuilder().name(data).build()

        resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a comment with invalid data in email field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("invalidmail.com"), ("invalidmail")])
    def test_create_comment_with_invalid_email(self, headers, random_post_id, data):
        body = CommentBuilder().email(data).build()

        resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a comment with invalid email without proper domain")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not created\nThis test uses dynamically generated email without a valid domain")
    def test_create_comment_with_email_without_domain(self, headers, random_post_id):

        invalid_email = f"{uuid.uuid4()}@com"
        body = CommentBuilder().email(invalid_email).build()

        resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {invalid_email} value"

    @allure.title("Create a comment without request body")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not created")
    def test_create_comment_without_body(self, headers, random_post_id):
        resp = self.CommentsAPI.create_comment(random_post_id, headers, body=None)
        assert resp.status_code == 422

    @allure.title("Create a comment with malformed JSON")
    @allure.description("Expected result: The server returns HTTP 400 Bad Request and an error message, comment is not created")
    def test_create_comment_with_malformed_json(self, headers, random_post_id):
        body = "{'name': 'invalid name'"

        resp = self.CommentsAPI.create_comment_raw(random_post_id, headers, body)
        assert resp.status_code == 400

    @allure.title("Create a comment with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the comment is not created.\nThis test covers both tests, CR-GOR-19 and CR-GOR-20")
    @pytest.mark.parametrize("data", [(None), ("asfkmewasdgk23kk23uigfi2mk23fi88mti219kffiaisfmasmd3f")])
    def test_create_comment_with_invalid_auth(self, random_post_id, data):
        headers = build_headers(token=data)
        body = CommentBuilder().build()

        resp = self.CommentsAPI.create_comment(random_post_id, headers, body)
        assert resp.status_code == 401, f"Wrong status code with {data} value"

    @allure.title("Update a comment")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated comment\nThe existing comment is updated and can be retrieved via GET request")
    def test_full_comment_update(self, headers, random_comment_id):
        body = CommentBuilder().build()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200
        assert_comment_response(update_comment_resp.json())

        updated_comment = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        for field in ["name", "email", "body"]:
            assert updated_comment[field] == body[field], f"{field} is invalid"

    @allure.title("Update a comment with identical body")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the comment\nThe comment data is not updated and can be retrieved via GET request")
    def test_full_comment_update_idempotence(self, headers, random_comment_id):
        body = CommentBuilder().build()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200
        assert_comment_response(update_comment_resp.json())

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp_2 = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp_2.status_code == 200
        assert_comment_response(update_comment_resp_2.json())

        comment_after = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("PUT request updates only provided fields")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated comment, only the specified fields are updated.\nThe updated comment can be retrieved via GET request")
    def test_put_updates_provided_fields(self, headers, random_comment_id):
        body = {"name": "Username"}

        random_comment = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200
        assert_comment_response(update_comment_resp.json())

        updated_comment = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        assert updated_comment["name"] == body["name"]

        for field in ["id", "post_id", "email", "body"]:
            assert updated_comment[field] == random_comment[field]

    @allure.title("Update a comment with letters in different cases in email field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated comment, email field is converted to lowercase\nThis comment can be retrieved via GET request")
    def test_full_comment_update_with_email_different_letter_case(self, headers, random_comment_id):
        builder = CommentBuilder()
        base_email = builder.payload["email"]
        email_upper = base_email.upper()
        expected = email_upper.lower()

        body = builder.email(email_upper).build()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200

        updated_comment = update_comment_resp.json()
        assert updated_comment["email"] == expected
        assert_comment_response(updated_comment)

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["email"] == expected

    @allure.title("Update a comment with leading/trailing spaces in name field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated comment, the system trims spaces in the name field.\nUpdated comment can be retrieved via GET request")
    def test_full_comment_update_with_spaces_in_name(self, headers, random_comment_id):
        name = " User Name "
        expected = name.strip()

        body = CommentBuilder().name(name).build()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200

        updated_comment = update_comment_resp.json()
        assert updated_comment["name"] == expected
        assert_comment_response(updated_comment)

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["name"] == expected

    @allure.title("Update a comment with leading/trailing spaces in email field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated comment, the system trims spaces in the email field.\nUpdated comment can be retrieved via GET request")
    def test_full_comment_update_with_spaces_in_email(self, headers, random_comment_id):
        builder = CommentBuilder()
        base_email = builder.payload["email"]

        email_with_spaces = f"  {base_email}"
        expected = email_with_spaces.strip()

        body = builder.email(email_with_spaces).build()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200

        updated_comment = update_comment_resp.json()
        assert updated_comment["email"] == expected
        assert_comment_response(updated_comment)

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["email"] == expected

    @allure.title("Update a comment with invalid comment id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("comment_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_full_comment_update_with_invalid_commentid(self, headers, comment_id):
        body = CommentBuilder().build()
        resp = self.CommentsAPI.full_update_comment(comment_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {comment_id} value"

    @allure.title("Update a comment with invalid data in email field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("invalidmail.com"), ("invalidmail")])
    def test_full_comment_update_with_invalid_email(self, headers, random_comment_id, data):
        body = CommentBuilder().email(data).build()

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 422

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment with invalid email without proper domain")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not updated\nThis test uses dynamically generated email without a valid domain")
    def test_full_comment_update_with_email_without_domain(self, headers, random_comment_id):
        invalid_email = f"{uuid.uuid4()}@com"
        body = CommentBuilder().email(invalid_email).build()

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 422

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment with invalid data in body field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_full_comment_update_with_invalid_body(self, headers, random_comment_id, data):
        body = CommentBuilder().body(data).build()

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 422

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment without request body")
    @allure.description("Expected result: The comment is not updated, the server returns 200 OK, and the previous data remains unchanged")
    def test_full_comment_update_without_body(self, headers, random_comment_id):
        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment(random_comment_id, headers, body=None)
        assert update_comment_resp.status_code == 200

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"
    
    @allure.title("Update a comment with malformed JSON")
    @allure.description("Expected result: The server returns HTTP 400 Bad Request and an error message, comment is not updated")
    def test_full_comment_update_with_malformed_json(self, headers, random_comment_id):
        body = "{'name': 'invalid name'"

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment_raw(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 400

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the comment is not updated.\nThis test covers both tests, CR-GOR-32 and CR-GOR-33")
    @pytest.mark.parametrize("data", [(None), ("asfkmewasdgk23kk23uigfi2mk23fi88mti219kffiaisfmasmd3f")])
    def test_full_comment_update_with_invalid_auth(self, headers, public_random_comment_id, data):
        invalid_headers = build_headers(token=data)
        body = CommentBuilder().build()

        comment_before = self.CommentsAPI.get_comment(public_random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.full_update_comment(public_random_comment_id, invalid_headers, body)
        assert update_comment_resp.status_code == 401

        get_comment_resp = self.CommentsAPI.get_comment(public_random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment partially")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated comment, only the specified fields are updated.\nThe updated comment can be retrieved via GET request")
    def test_part_comment_update(self, headers, random_comment_id):
        body = {"body": "comment body"}

        random_comment = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.part_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200
        assert_comment_response(update_comment_resp.json())

        updated_comment = self.CommentsAPI.get_comment(random_comment_id, headers).json()
        
        for field in ["id", "post_id", "name", "email"]:
            assert updated_comment[field] == random_comment[field]
        
        assert updated_comment["body"] == body["body"]

    @allure.title("Update a comment partially with letters in different cases in the email field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated comment, email field is converted to lowercase\nThis comment can be retrieved via GET request")
    def test_part_comment_update_with_email_different_letter_case(self, headers, random_comment_id):
        builder = CommentBuilder()
        base_email = builder.payload["email"]

        email_upper = base_email.upper()
        expected = email_upper.lower()

        body = builder.without("name").email(email_upper).without("body").build()

        update_comment_resp = self.CommentsAPI.part_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200

        updated_comment = update_comment_resp.json()
        assert updated_comment["email"] == expected
        assert_comment_response(updated_comment)

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["email"] == expected
    
    @allure.title("Update a comment partially with leading/trailing spaces in email field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated comment, the system trims spaces in the email field.\nUpdated comment can be retrieved via GET request")
    def test_part_comment_update_with_spaces_in_email(self, headers, random_comment_id):
        builder = CommentBuilder()
        base_email = builder.payload["email"]

        email_with_spaces = f"  {base_email}"
        expected = email_with_spaces.strip()

        body = builder.without("name").email(email_with_spaces).without("body").build()

        update_comment_resp = self.CommentsAPI.part_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 200

        updated_comment = update_comment_resp.json()
        assert updated_comment["email"] == expected
        assert_comment_response(updated_comment)

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200

        assert get_comment_resp.json()["email"] == expected

    @allure.title("Update a comment partially with invalid comment_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("comment_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_part_comment_update_with_invalid_commentid(self, headers, comment_id):
        body = CommentBuilder().without("email").without("body").build()
        resp = self.CommentsAPI.part_update_comment(comment_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {comment_id} value"

    @allure.title("Update a comment partially with invalid data in email field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("invalidmail.com"), ("invalidmail")])
    def test_part_comment_update_with_invalid_email(self, headers, random_comment_id, data):
        body = CommentBuilder().without("name").email(data).without("body").build()

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.part_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 422

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment partially with invalid email without proper domain")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, comment is not updated\nThis test uses dynamically generated email without a valid domain")
    def test_part_comment_update_with_email_without_domain(self, headers, random_comment_id):
        invalid_email = f"{uuid.uuid4()}@com"
        body = CommentBuilder().without("name").email(invalid_email).without("body").build()

        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.part_update_comment(random_comment_id, headers, body)
        assert update_comment_resp.status_code == 422

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment partially without request body")
    @allure.description("Expected result: The comment is not updated, the server returns 200 OK, and the previous data remains unchanged")
    def test_part_comment_update_without_body(self, headers, random_comment_id):
        comment_before = self.CommentsAPI.get_comment(random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.part_update_comment(random_comment_id, headers, body=None)
        assert update_comment_resp.status_code == 200

        get_comment_resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Update a comment partially with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the comment is not updated.\nThis test covers both tests, CR-GOR-40 and CR-GOR-41")
    @pytest.mark.parametrize("data", [(None), ("asfkmewasdgk23kk23uigfi2mk23fi88mti219kffiaisfmasmd3f")])
    def test_part_comment_update_with_invalid_auth(self, headers, public_random_comment_id, data):
        invalid_headers = build_headers(token=data)
        body = CommentBuilder().build()

        comment_before = self.CommentsAPI.get_comment(public_random_comment_id, headers).json()

        update_comment_resp = self.CommentsAPI.part_update_comment(public_random_comment_id, invalid_headers, body)
        assert update_comment_resp.status_code == 401

        get_comment_resp = self.CommentsAPI.get_comment(public_random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"

    @allure.title("Delete a comment")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the comment is deleted, and it cannot be retrieved via GET request.")
    def test_delete_comment(self, headers, random_comment_id):
        resp = self.CommentsAPI.delete_comment(random_comment_id, headers)
        assert resp.status_code == 204

        deleted_comment = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert deleted_comment.status_code == 404

    @allure.title("Delete the same comment multiple times")
    @allure.description("Expected result: The server returns HTTP 204 No Content, on the second try server returns 404 Not Found\nThe comment is deleted and cannot be retrieved via GET request")
    def test_delete_comment_idempotence(self, headers, random_comment_id):
        delete_comment_resp = self.CommentsAPI.delete_comment(random_comment_id, headers)
        assert delete_comment_resp.status_code == 204

        delete_comment_resp_2 = self.CommentsAPI.delete_comment(random_comment_id, headers)
        assert delete_comment_resp_2.status_code == 404

        deleted_comment = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert deleted_comment.status_code == 404

    @allure.title("Delete a comment with invalid comment id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("comment_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_delete_comment_with_invalid_commentid(self, headers, comment_id):
        resp = self.CommentsAPI.delete_comment(comment_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {comment_id} value"

    @allure.title("Delete a comment with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the comment is not deleted. This test covers both tests, CR-GOR-45 and CR-GOR-46")
    @pytest.mark.parametrize("data", [(None), ("asfkmewasdgk23kk23uigfi2mk23fi88mti219kffiaisfmasmd3f")])
    def test_delete_comment_with_invalid_auth(self, headers, public_random_comment_id, data):
        invalid_headers = build_headers(token=data)

        comment_before = self.CommentsAPI.get_comment(public_random_comment_id, headers).json()

        delete_comment_resp = self.CommentsAPI.delete_comment(public_random_comment_id, invalid_headers)
        assert delete_comment_resp.status_code == 401

        get_comment_resp = self.CommentsAPI.get_comment(public_random_comment_id, headers)
        assert get_comment_resp.status_code == 200
        assert_comment_response(get_comment_resp.json())

        comment_after = get_comment_resp.json()

        for field in ["id", "post_id", "name", "email", "body"]:
            assert comment_before[field] == comment_after[field], f"{field} is invalid"