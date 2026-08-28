import random

from utils.base_builder import BaseBuilder
from lorem_text import lorem
from faker import Faker

fake = Faker()

class UserBuilder(BaseBuilder):
    
    def __init__(self):
        super().__init__()

        self.payload = {
            "name": fake.name(),
            "email": fake.email(),
            "gender": random.choice(["male", "female"]),
            "status": random.choice(["active", "inactive"])
        }

    def name(self, name: str):
        self.payload["name"] = name
        return self
    
    def email(self, email: str):
        self.payload["email"] = email
        return self

    def gender(self, gender: str):
        self.payload["gender"] = gender
        return self

    def status(self, status: str):
        self.payload["status"] = status
        return self
    
class PostBuilder(BaseBuilder):

    def __init__(self):
        super().__init__()
        self.payload = {
            "title": lorem.words(10),
            "body": lorem.words(20)
        }

    def title(self, title: str):
        self.payload["title"] = title
        return self

    def body(self, body: str):
        self.payload["body"] = body
        return self
    
class CommentBuilder(BaseBuilder):

    def __init__(self):
        super().__init__()
        self.payload = {
            "name": fake.name(),
            "email": fake.email(),
            "body": lorem.words(15)
        }

    def name(self, name: str):
        self.payload["name"] = name
        return self

    def email(self, email: str):
        self.payload["email"] = email
        return self

    def body(self, body: str):
        self.payload["body"] = body
        return self
    
class TodoBuilder(BaseBuilder):

    def __init__(self):
        super().__init__()
        self.payload = {
            "title": lorem.words(15),
            "due_on": fake.iso8601(),
            "status": random.choice(["pending", "completed"])
        }

    def title(self, title: str):
        self.payload["title"] = title
        return self
    
    def due_on(self, due_on: str):
        self.payload["due_on"] = due_on
        return self
    
    def status(self, status: str):
        self.payload["status"] = status
        return self