import allure

from base.base_request import BaseRequest

class UsersAPI(BaseRequest):

    @allure.step("Get all users")
    def get_all_users(self, headers, page = 1, per_page = 10):
        params = {"page": page, "per_page": per_page}
        return self.get("/users", headers, params)

    @allure.step("Get a single user")
    def get_user(self, user_id, headers):
        return self.get(f"/users/{user_id}", headers)

    @allure.step("Create a user")
    def create_user(self, headers, body):
        return self.post("/users", headers, body)
    
    @allure.step("Create a user with raw body")
    def create_user_raw(self, headers, body):
        return self.post_raw("/users", headers, body)

    @allure.step("Update a user (full update)")
    def full_update_user(self, user_id, headers, body):
        return self.put(f"/users/{user_id}", headers, body)

    @allure.step("Update a user (full update) with raw body")
    def full_update_user_raw(self, user_id, headers, body):
        return self.put_raw(f"/users/{user_id}", headers, body)

    @allure.step("Update a user (partial update)")
    def part_update_user(self, user_id, headers, body):
        return self.patch(f"/users/{user_id}", headers, body)

    @allure.step("Delete a user")
    def delete_user(self, user_id, headers):
        return self.delete(f"/users/{user_id}", headers)