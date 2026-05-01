import allure

from base.base_request import BaseRequest

class TodosAPI(BaseRequest):

    @allure.step("Get all TODOs")
    def get_all_todos(self, headers, page = 1, per_page = 10):
        params = {"page": page, "per_page": per_page}
        return self.get("/todos", headers, params)

    @allure.step("Get a single TODO item")
    def get_todo(self, todo_id, headers):
        return self.get(f"/todos/{todo_id}", headers)

    @allure.step("Get TODOs for a user")
    def get_user_todos(self, user_id, headers):
        return self.get(f"/users/{user_id}/todos", headers)

    @allure.step("Create a TODO")
    def create_todo(self, user_id, headers, body):
        return self.post(f"/users/{user_id}/todos", headers, body)

    @allure.step("Create a TODO with raw body")
    def create_todo_raw(self, user_id, headers, body):
        return self.post_raw(f"/users/{user_id}/todos", headers, body)

    @allure.step("Update a TODO (full update)")
    def full_update_todo(self, todo_id, headers, body):
        return self.put(f"/todos/{todo_id}", headers, body)

    @allure.step("Update a TODO (partial update)")
    def part_update_todo(self, todo_id, headers, body):
        return self.patch(f"/todos/{todo_id}", headers, body)

    @allure.step("Delete a TODO")
    def delete_todo(self, todo_id, headers):
        return self.delete(f"/todos/{todo_id}", headers)