from services.users.users_api import UsersAPI
from services.posts.posts_api import PostsAPI
from services.comments.comments_api import CommentsAPI
from services.todos.todos_api import TodosAPI

class BaseTest:

    def setup_method(self):
        self.UsersAPI = UsersAPI()
        self.PostsAPI = PostsAPI()
        self.CommentsAPI = CommentsAPI()
        self.TodosAPI = TodosAPI()