import time
import pytest
import random

from data.config import TOKEN
from utils.headers_builder import build_headers

from services.users.users_api import UsersAPI
from services.posts.posts_api import PostsAPI
from services.comments.comments_api import CommentsAPI
from services.todos.todos_api import TodosAPI

PER_PAGE = 30

################################################################### COMMON ###################################################################

# Tests can fail because of rate limits
@pytest.fixture(autouse=True)
def delay_after_test():
    yield
    time.sleep(3)

@pytest.fixture(scope="session")
def headers():
    return build_headers(TOKEN)

################################################################### RANDOM IDs ###################################################################

@pytest.fixture(scope="function")
def random_user_id(headers):
    users_api = UsersAPI()

    user_list = users_api.get_all_users(headers, per_page=PER_PAGE).json()

    return random.choice(user_list)["id"]

@pytest.fixture(scope="function")
def random_post_id(headers):
    posts_api = PostsAPI()

    post_list = posts_api.get_all_posts(headers, per_page=PER_PAGE).json()

    return random.choice(post_list)["id"]

@pytest.fixture(scope="function")
def random_comment_id(headers):
    comments_api = CommentsAPI()

    comment_list = comments_api.get_all_comments(headers, per_page=PER_PAGE).json()

    return random.choice(comment_list)["id"]

@pytest.fixture(scope="function")
def random_todo_id(headers):
    todos_api = TodosAPI()

    todo_list = todos_api.get_all_todos(headers, per_page=PER_PAGE).json()

    return random.choice(todo_list)["id"]

################################################################### RANDOM PUBLIC IDs ###################################################################
# Using public resources (not created by current user) because GoRest API returns 404 for own resources without auth, and 401 for public resources

@pytest.fixture(scope="function")
def public_random_user_id():
    headers = build_headers()
    users_api = UsersAPI()

    user_list = users_api.get_all_users(headers, per_page=PER_PAGE).json()

    return random.choice(user_list)["id"]

@pytest.fixture(scope="function")
def public_random_post_id():
    headers = build_headers()
    posts_api = PostsAPI()

    post_list = posts_api.get_all_posts(headers, per_page=PER_PAGE).json()

    return random.choice(post_list)["id"]

@pytest.fixture(scope="function")
def public_random_comment_id():
    headers = build_headers()
    comments_api = CommentsAPI()

    comment_list = comments_api.get_all_comments(headers, per_page=PER_PAGE).json()

    return random.choice(comment_list)["id"]

@pytest.fixture(scope="function")
def public_random_todo_id():
    headers = build_headers()
    todos_api = TodosAPI()

    todo_list = todos_api.get_all_todos(headers, per_page=PER_PAGE).json()

    return random.choice(todo_list)["id"]

################################################################### RELATIONS ###################################################################

@pytest.fixture(scope="function")
def user_with_posts(headers):
    posts_api = PostsAPI()

    post_list = posts_api.get_all_posts(headers, per_page=PER_PAGE).json()

    return random.choice(post_list)["user_id"]

@pytest.fixture(scope="function")
def user_with_todos(headers):
    todos_api = TodosAPI()
    
    todo_list = todos_api.get_all_todos(headers, per_page=PER_PAGE).json()

    return random.choice(todo_list)["user_id"]

@pytest.fixture(scope="function")
def post_with_comments(headers):
    comments_api = CommentsAPI()

    comment_list = comments_api.get_all_comments(headers, per_page=PER_PAGE).json()

    return random.choice(comment_list)["post_id"]