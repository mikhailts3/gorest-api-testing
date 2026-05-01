import pytest
import allure

from base.base_test import BaseTest

from utils.assertions import *
from utils.payload_builder import *
from utils.headers_builder import build_headers

@allure.suite("Posts module regression")
@pytest.mark.regression
class TestPostsRegression(BaseTest):
    
    @allure.title("Get all posts")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of posts in JSON format")
    def test_get_all_posts(self, headers):
        resp = self.PostsAPI.get_all_posts(headers)
        assert resp.status_code == 200

        post_list = resp.json()
        assert isinstance(post_list, list)

        for post in post_list:
            assert_post_response(post)

    @allure.title("Pagination support for posts")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of posts in JSON format, after changing the page parameter, a different set of posts is returned.")
    def test_pagination(self, headers):
        first_page = self.PostsAPI.get_all_posts(headers)
        second_page = self.PostsAPI.get_all_posts(headers, page = 2)

        assert first_page.status_code == 200
        assert second_page.status_code == 200

        assert len(first_page.json()) == 10
        assert len(second_page.json()) == 10

        first_ids = {post["id"] for post in first_page.json()}
        second_ids = {post["id"] for post in second_page.json()}

        assert first_ids.isdisjoint(second_ids), "Post IDs overlap between page 1 and page 2"

    @allure.title("Set custom posts per page (per_page)")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of posts in JSON format, the number of posts in response matches the per_page parameter value")
    def test_set_posts_per_page(self, headers):
        resp = self.PostsAPI.get_all_posts(headers, per_page=30)
        assert resp.status_code == 200

        post_list = resp.json()
        assert len(post_list) == 30

    @allure.title("Get non-existent posts page")
    @allure.description("Expected result: The server returns HTTP 200 OK and an empty list")
    def test_get_non_existent_posts_page(self, headers):
        resp = self.PostsAPI.get_all_posts(headers, page=999999)
        assert resp.status_code == 200

        assert resp.json() == []

    @allure.title("Get a single post")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the post.\nThis test also covers PR-GOR-7")
    def test_get_post(self, headers, random_post_id):
        resp = self.PostsAPI.get_post(random_post_id, headers)
        assert resp.status_code == 200

        assert_post_response(resp.json())

    @allure.title("Get a single post with invalid post_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("post_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_get_post_with_invalid_postid(self, headers, post_id):
        resp = self.PostsAPI.get_post(post_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {post_id} value"

    @allure.title("Get posts for a user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of posts for the user in JSON format")
    def test_get_posts_for_user(self, headers, user_with_posts):
        resp = self.PostsAPI.get_user_posts(user_with_posts, headers)
        assert resp.status_code == 200

        post_list = resp.json()
        assert isinstance(post_list, list)

        for post in post_list:
            assert_post_response(post)

    @allure.title("Get posts for a user with no posts")
    @allure.description("Expected result: The server returns HTTP 200 OK and an empty list")
    def test_get_posts_for_user_with_no_posts(self, headers):
        body = UserBuilder().build()
        new_user_id = self.UsersAPI.create_user(headers, body).json()["id"]

        resp = self.PostsAPI.get_user_posts(new_user_id, headers)
        
        assert resp.status_code == 200
        assert resp.json() == []

    @allure.title("Get posts for a user with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_get_post_for_user_with_invalid_userid(self, headers, user_id):
        resp = self.PostsAPI.get_user_posts(user_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {user_id} value"

    @allure.title("Create a post")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created post, this post can be retrieved via GET request")
    def test_create_post(self, headers, random_user_id):
        body = PostBuilder().build()

        create_post_resp = self.PostsAPI.create_post(random_user_id, headers, body)
        assert create_post_resp.status_code == 201
        assert_post_response(create_post_resp.json())

        post_id = create_post_resp.json()["id"]

        get_post_resp = self.PostsAPI.get_post(post_id, headers)
        assert get_post_resp.status_code == 200

        created = create_post_resp.json()
        fetched = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a post with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_create_post_with_invalid_userid(self, headers, user_id):
        body = PostBuilder().build()

        resp = self.PostsAPI.create_post(user_id, headers, body)
        assert resp.status_code == 404, f"Wrong status code with {user_id} value"
 
    @allure.title("Create a post without request body")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, post is not created")
    def test_create_post_without_body(self, headers, random_user_id):
        resp = self.PostsAPI.create_post(random_user_id, headers, body=None)
        assert resp.status_code == 422

    @allure.title("Create a post with invalid data in title field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, post is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_create_post_with_invalid_title(self, headers, random_user_id, data):
        body = PostBuilder().title(data).build()

        resp = self.PostsAPI.create_post(random_user_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a post with invalid data in body field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, post is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_create_post_with_invalid_body(self, headers, random_user_id, data):
        body = PostBuilder().body(data).build()

        resp = self.PostsAPI.create_post(random_user_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a post with malformed JSON")
    @allure.description("Expected result: The server returns HTTP 400 Bad Request and an error message, post is not created")
    def test_create_post_with_malformed_json(self, headers, random_user_id):
        body = "{'title': 'wrong title"

        resp = self.PostsAPI.create_post_raw(random_user_id, headers, body)
        assert resp.status_code == 400

    @allure.title("Create a post with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the post is not created.\nThis test covers both tests, PR-GOR-17 and PR-GOR-18")
    @pytest.mark.parametrize("data", [(None), ("dsfknewo2p3jr89juijasdfoqw21k4ke21kkkffsas")])
    def test_create_post_with_invalid_auth(self, random_user_id, data):
        headers = build_headers(token=data)
        body = PostBuilder().build()

        resp = self.PostsAPI.create_post(random_user_id, headers, body)
        assert resp.status_code == 401, f"Wrong status code with {data} value"

    @allure.title("Update a post")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated post, the existing post is updated and can be retrieved via GET request")
    def test_full_post_update(self, headers, random_post_id):
        body = PostBuilder().build()

        update_post_resp = self.PostsAPI.full_update_post(random_post_id, headers, body)
        assert update_post_resp.status_code == 200
        assert_post_response(update_post_resp.json())

        updated_post = self.PostsAPI.get_post(random_post_id, headers).json()

        assert updated_post["title"] == body["title"]
        assert updated_post["body"] == body["body"]

    @allure.title("Update a post with identical body")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the post\nThe post data is not updated and can be retrieved via GET request")
    def test_full_post_update_idempotence(self, headers, random_post_id):
        body = PostBuilder().build()

        update_post_resp = self.PostsAPI.full_update_post(random_post_id, headers, body)
        assert update_post_resp.status_code == 200
        assert_post_response(update_post_resp.json())

        post_before = self.PostsAPI.get_post(random_post_id, headers).json()

        update_post_resp_2 = self.PostsAPI.full_update_post(random_post_id, headers, body)
        assert update_post_resp_2.status_code == 200
        assert_post_response(update_post_resp_2.json())

        post_after = self.PostsAPI.get_post(random_post_id, headers).json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Update a post with invalid post_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("post_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_full_post_update_with_invalid_postid(self, headers, post_id):
        body = PostBuilder().build()
        resp = self.PostsAPI.full_update_post(post_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {post_id} value"

    @allure.title("Update a post without request body")
    @allure.description("Expected result: The server returns HTTP 200 OK, post is not updated")
    def test_full_post_update_without_body(self, headers, random_post_id):
        post_before = self.PostsAPI.get_post(random_post_id, headers).json()

        update_post_resp = self.PostsAPI.full_update_post(random_post_id, headers, body=None)
        assert update_post_resp.status_code == 200

        get_post_resp = self.PostsAPI.get_post(random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Update a post with invalid data in title field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, post is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_full_post_update_with_invalid_title(self, headers, random_post_id, data):
        body = PostBuilder().title(data).build()

        post_before = self.PostsAPI.get_post(random_post_id, headers).json()

        update_post_resp = self.PostsAPI.full_update_post(random_post_id, headers, body)
        assert update_post_resp.status_code == 422

        get_post_resp = self.PostsAPI.get_post(random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Update a post with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the post is not updated.\nThis test covers both tests, PR-GOR-24 and PR-GOR-25")
    @pytest.mark.parametrize("data", [(None), ("dsfknewo2p3jr89juijasdfoqw21k4ke21kkkffsas")])
    def test_full_post_update_with_invalid_auth(self, headers, public_random_post_id, data):
        invalid_headers = build_headers(token=data)
        body = PostBuilder().build()

        post_before = self.PostsAPI.get_post(public_random_post_id, headers).json()

        update_post_resp = self.PostsAPI.full_update_post(public_random_post_id, invalid_headers, body)
        assert update_post_resp.status_code == 401

        get_post_resp = self.PostsAPI.get_post(public_random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Update a post partially")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated post, only the specified fields are updated.\nThe updated post can be retrieved via GET request")
    def test_part_post_update(self, headers, random_post_id):
        body = {"title": "New title for the post"}

        random_post = self.PostsAPI.get_post(random_post_id, headers).json()

        update_post_resp = self.PostsAPI.part_update_post(random_post_id, headers, body)
        assert update_post_resp.status_code == 200
        assert_post_response(update_post_resp.json())

        updated_post = self.PostsAPI.get_post(random_post_id, headers).json()

        assert updated_post["title"] == body["title"]

        for field in ["id", "user_id", "body"]:
            assert updated_post[field] == random_post[field]

    @allure.title("Update a post partially with invalid post_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("post_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_part_post_update_with_invalid_postid(self, headers, post_id):
        body = PostBuilder().without("body").build()
        resp = self.PostsAPI.part_update_post(post_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {post_id} value"

    @allure.title("Update a post partially with invalid data in body field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, post is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_part_post_update_with_invalid_body(self, headers, random_post_id, data):
        body = PostBuilder().without("title").body(data).build()

        post_before = self.PostsAPI.get_post(random_post_id, headers).json()

        update_post_resp = self.PostsAPI.part_update_post(random_post_id, headers, body)
        assert update_post_resp.status_code == 422

        get_post_resp = self.PostsAPI.get_post(random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Update a post partially without request body")
    @allure.description("Expected result: The server returns HTTP 200 OK, post is not updated")
    def test_part_post_update_without_body(self, headers, random_post_id):
        post_before = self.PostsAPI.get_post(random_post_id, headers).json()

        update_post_resp = self.PostsAPI.part_update_post(random_post_id, headers, body=None)
        assert update_post_resp.status_code == 200

        get_post_resp = self.PostsAPI.get_post(random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Update a post partially with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the post is not updated.\nThis test covers both tests, PR-GOR-30 and PR-GOR-31")
    @pytest.mark.parametrize("data", [(None), ("dsfknewo2p3jr89juijasdfoqw21k4ke21kkkffsas")])
    def test_part_post_update_with_invalid_auth(self, headers, public_random_post_id, data):
        invalid_headers = build_headers(token=data)
        body = PostBuilder().without("title").build()

        post_before = self.PostsAPI.get_post(public_random_post_id, headers).json()

        update_post_resp = self.PostsAPI.part_update_post(public_random_post_id, invalid_headers, body)
        assert update_post_resp.status_code == 401

        get_post_resp = self.PostsAPI.get_post(public_random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"

    @allure.title("Delete a post")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the post is deleted and cannot be retrieved via GET request")
    def test_delete_post(self, headers, random_post_id):
        resp = self.PostsAPI.delete_post(random_post_id, headers)
        assert resp.status_code == 204

        deleted_post = self.PostsAPI.get_post(random_post_id, headers)
        assert deleted_post.status_code == 404

    @allure.title("Delete the same post multiple times")
    @allure.description("Expected result: The server returns HTTP 204 No Content, on the second try server returns 404 Not Found\nThe post is deleted and cannot be retrieved via GET request")
    def test_delete_post_idempotence(self, headers, random_post_id):
        delete_post_resp = self.PostsAPI.delete_post(random_post_id, headers)
        assert delete_post_resp.status_code == 204

        delete_post_resp_2 = self.PostsAPI.delete_post(random_post_id, headers)
        assert delete_post_resp_2.status_code == 404

        deleted_post = self.PostsAPI.get_post(random_post_id, headers)
        assert deleted_post.status_code == 404

    @allure.title("Delete a post with invalid post_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("post_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_delete_post_with_invalid_postid(self, headers, post_id):
        resp = self.PostsAPI.delete_post(post_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {post_id} value"

    @allure.title("Delete a post with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the post is not deleted.\nThis test covers both tests, PR-GOR-35 and PR-GOR-36")
    @pytest.mark.parametrize("data", [(None), ("dsfknewo2p3jr89juijasdfoqw21k4ke21kkkffsas")])
    def test_delete_post_with_invalid_auth(self, headers, public_random_post_id, data):
        invalid_headers = build_headers(token=data)

        post_before = self.PostsAPI.get_post(public_random_post_id, headers).json()

        delete_post_resp = self.PostsAPI.delete_post(public_random_post_id, invalid_headers)
        assert delete_post_resp.status_code == 401

        get_post_resp = self.PostsAPI.get_post(public_random_post_id, headers)
        assert get_post_resp.status_code == 200
        assert_post_response(get_post_resp.json())

        post_after = get_post_resp.json()

        for field in ["id", "user_id", "title", "body"]:
            assert post_before[field] == post_after[field], f"{field} is invalid"