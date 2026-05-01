import pytest
import allure

from base.base_test import BaseTest

from utils.assertions import *
from utils.payload_builder import *
from utils.headers_builder import build_headers

@allure.suite("Smoke tests")
@pytest.mark.smoke
class TestSmoke(BaseTest):
    
    ################################################################### Users module tests ###################################################################

    @allure.title("Get all users")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of users in JSON format")
    def test_get_all_users(self, headers):
        resp = self.UsersAPI.get_all_users(headers)
        assert resp.status_code == 200

        user_list = resp.json()
        assert isinstance(user_list, list)
    
        for user in user_list:
            assert_user_response(user)

    @allure.title("Get a single user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the user. This test also covers S-GOR-3.")
    def test_get_user(self, headers, random_user_id):
        resp = self.UsersAPI.get_user(random_user_id, headers)
        assert resp.status_code == 200

        assert_user_response(resp.json())
    
    @allure.title("Create a user")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created user, this user can be retrieved via GET request")
    def test_create_user(self, headers):
        body = UserBuilder().build()

        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 201
        assert_user_response(create_user_resp.json())
        
        user_id = create_user_resp.json()["id"]

        get_user_resp = self.UsersAPI.get_user(user_id, headers)
        assert get_user_resp.status_code == 200
        
        created = create_user_resp.json()
        fetched = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Update a user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated user, the existing user is updated and can be retrieved via GET request")
    def test_full_user_update(self, headers, random_user_id):
        body = UserBuilder().build()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200
        assert_user_response(update_user_resp.json())

        updated_user = self.UsersAPI.get_user(random_user_id, headers).json()

        for field in ["name", "email", "gender", "status"]:
            assert updated_user[field] == body[field], f"{field} is invalid"

    @allure.title("Update a user partially")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated user, only the specified fields are updated.\nThe updated user can be retrieved via GET request")
    def test_part_user_update(self, headers, random_user_id):
        body = {"name": "Updated Name"}

        random_user = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.part_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200
        assert_user_response(update_user_resp.json())

        updated_user = self.UsersAPI.get_user(random_user_id, headers).json()

        assert updated_user["name"] == body["name"]

        for field in ["id", "email", "gender", "status"]:
            assert updated_user[field] == random_user[field], f"{field} is invalid"
    
    @allure.title("Delete a user")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the user is deleted and cannot be retrieved via GET request")
    def test_delete_user(self, headers, random_user_id):
        resp = self.UsersAPI.delete_user(random_user_id, headers)
        assert resp.status_code == 204

        deleted_user = self.UsersAPI.get_user(random_user_id, headers)
        assert deleted_user.status_code == 404

    @allure.title("Create a user without authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the user is not created")
    def test_create_user_without_auth(self): 
        headers = build_headers(token=None)
        body = UserBuilder().build()

        resp = self.UsersAPI.create_user(headers, body)
        assert resp.status_code == 401

    ################################################################### Posts module tests ###################################################################

    @allure.title("Get all posts")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of posts in JSON format")
    def test_get_all_posts(self, headers):
        resp = self.PostsAPI.get_all_posts(headers)
        assert resp.status_code == 200

        post_list = resp.json()
        assert isinstance(post_list, list)

        for post in post_list:
            assert_post_response(post)

    @allure.title("Get a single post")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the post. This test also covers S-GOR-10")
    def test_get_post(self, headers, random_post_id):
        resp = self.PostsAPI.get_post(random_post_id, headers)
        assert resp.status_code == 200

        assert_post_response(resp.json())

    @allure.title("Get posts for a user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of posts for the user in JSON format")
    def test_get_posts_for_user(self, headers, user_with_posts):
        resp = self.PostsAPI.get_user_posts(user_with_posts, headers)
        assert resp.status_code == 200

        post_list = resp.json()
        assert isinstance(post_list, list)

        for post in post_list:
            assert_post_response(post)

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

    @allure.title("Delete a post")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the post is deleted and cannot be retrieved via GET request")
    def test_delete_post(self, headers, random_post_id):
        resp = self.PostsAPI.delete_post(random_post_id, headers)
        assert resp.status_code == 204

        deleted_post = self.PostsAPI.get_post(random_post_id, headers)
        assert deleted_post.status_code == 404

    ################################################################### Comments module tests ###################################################################

    @allure.title("Get all comments")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of comments in JSON format")
    def test_get_all_comments(self, headers):
        resp = self.CommentsAPI.get_all_comments(headers)
        assert resp.status_code == 200

        comment_list = resp.json()
        assert isinstance(comment_list, list)

        for comment in comment_list:
            assert_comment_response(comment)
    
    @allure.title("Get a single comment")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the comment. This test also covers S-GOR-19")
    def test_get_comment(self, headers, random_comment_id):
        resp = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert resp.status_code == 200

        assert_comment_response(resp.json())

    @allure.title("Get comments for a post")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of comments for the post in JSON format")
    def test_get_comments_for_post(self, headers, post_with_comments):
        resp = self.CommentsAPI.get_post_comments(post_with_comments, headers)
        assert resp.status_code == 200

        comment_list = resp.json()
        assert isinstance(comment_list, list)

        for comment in comment_list:
            assert_comment_response(comment)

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

    @allure.title("Delete a comment")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the comment is deleted, and it cannot be retrieved via GET request.")
    def test_delete_comment(self, headers, random_comment_id):
        resp = self.CommentsAPI.delete_comment(random_comment_id, headers)
        assert resp.status_code == 204

        deleted_comment = self.CommentsAPI.get_comment(random_comment_id, headers)
        assert deleted_comment.status_code == 404

    ################################################################### Todos module tests ###################################################################

    @allure.title("Get all TODOs")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of todos in JSON format")
    def test_get_all_todos(self, headers):
        resp = self.TodosAPI.get_all_todos(headers)
        assert resp.status_code == 200

        todo_list = resp.json()
        assert isinstance(todo_list, list)

        for todo in todo_list:
            assert_todo_response(todo)
    
    @allure.title("Get a single TODO item")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the todo. This test also covers S-GOR-27")
    def test_get_todo_item(self, headers, random_todo_id):
        resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert resp.status_code == 200

        assert_todo_response(resp.json())

    @allure.title("Get todos for a user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of todos for the user in JSON format")
    def test_get_todos_for_user(self, headers, user_with_todos):
        resp = self.TodosAPI.get_user_todos(user_with_todos, headers)
        assert resp.status_code == 200

        todo_list = resp.json()
        assert isinstance(todo_list, list)

        for todo in todo_list:
            assert_todo_response(todo)

    @allure.title("Create a TODO")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO item, this TODO item can be retrieved via GET request")
    def test_create_todo(self, headers, random_user_id):
        body = TodoBuilder().build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201
        assert_todo_response(create_todo_resp.json())

        todo_id = create_todo_resp.json()["id"]
        
        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200

        created = create_todo_resp.json()
        fetched = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Update a TODO")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated TODO item\nThe existing TODO item is updated and can be retrieved via GET request")
    def test_full_todo_update(self, headers, random_todo_id):
        body = TodoBuilder().build()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())

        updated_todo = self.TodosAPI.get_todo(random_todo_id, headers).json()

        assert updated_todo["title"] == body["title"]
        assert updated_todo["due_on"] is not None
        assert updated_todo["status"] == body["status"]

    @allure.title("Update a TODO partially")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated TODO item, only the specified fields are updated.\nThe updated TODO can be retrieved via GET request")
    def test_part_todo_update(self, headers, random_todo_id):
        body = {"title": "TODO item title 1"}

        random_todo = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.part_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())

        updated_todo = self.TodosAPI.get_todo(random_todo_id, headers).json()

        assert updated_todo["title"] == body["title"]

        for field in ["id", "user_id", "due_on", "status"]:
            assert updated_todo[field] == random_todo[field]

    @allure.title("Delete a TODO")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the TODO is deleted, and it cannot be retrieved via GET request.")
    def test_delete_todo(self, headers, random_todo_id):
        resp = self.TodosAPI.delete_todo(random_todo_id, headers)
        assert resp.status_code == 204

        deleted_todo = self.TodosAPI.get_todo(random_todo_id, headers)
        assert deleted_todo.status_code == 404