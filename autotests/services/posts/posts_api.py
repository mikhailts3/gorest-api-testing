import allure

from base.base_request import BaseRequest

class PostsAPI(BaseRequest):

    @allure.step("Get all posts")
    def get_all_posts(self, headers, page = 1, per_page = 10):
        params = {"page": page, "per_page": per_page}
        return self.get("/posts", headers, params)

    @allure.step("Get a single post")
    def get_post(self, post_id, headers):
        return self.get(f"/posts/{post_id}", headers)

    @allure.step("Get posts for a user")
    def get_user_posts(self, user_id, headers):
        return self.get(f"/users/{user_id}/posts", headers)

    @allure.step("Create a post")
    def create_post(self, user_id, headers, body):
        return self.post(f"/users/{user_id}/posts", headers, body)

    @allure.step("Create a post with raw body")
    def create_post_raw(self, user_id, headers, body):
        return self.post_raw(f"/users/{user_id}/posts", headers, body)

    @allure.step("Update a post (full update)")
    def full_update_post(self, post_id, headers, body):
        return self.put(f"/posts/{post_id}", headers, body)

    @allure.step("Update a post (partial update)")
    def part_update_post(self, post_id, headers, body):
        return self.patch(f"/posts/{post_id}", headers, body)

    @allure.step("Delete a post")
    def delete_post(self, post_id, headers):
        return self.delete(f"/posts/{post_id}", headers)