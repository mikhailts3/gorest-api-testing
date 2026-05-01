import allure

from base.base_request import BaseRequest

class CommentsAPI(BaseRequest):

    @allure.step("Get all comments")
    def get_all_comments(self, headers, page = 1, per_page = 10):
        params = {"page": page, "per_page": per_page}
        return self.get("/comments", headers, params)

    @allure.step("Get a single comment")
    def get_comment(self, comment_id, headers):
        return self.get(f"/comments/{comment_id}", headers)

    @allure.step("Get comments for a post")
    def get_post_comments(self, post_id, headers):
        return self.get(f"/posts/{post_id}/comments", headers)

    @allure.step("Create a comment")
    def create_comment(self, post_id, headers, body):
        return self.post(f"/posts/{post_id}/comments", headers, body)

    @allure.step("Create a comment with raw body")
    def create_comment_raw(self, post_id, headers, body):
        return self.post_raw(f"/posts/{post_id}/comments", headers, body)

    @allure.step("Update a comment (full update)")
    def full_update_comment(self, comment_id, headers, body):
        return self.put(f"/comments/{comment_id}", headers, body)

    @allure.step("Update a comment (full update) with raw body")
    def full_update_comment_raw(self, comment_id, headers, body):
        return self.put_raw(f"/comments/{comment_id}", headers, body)

    @allure.step("Update a comment (partial update)")
    def part_update_comment(self, comment_id, headers, body):
        return self.patch(f"/comments/{comment_id}", headers, body)

    @allure.step("Delete a comment")
    def delete_comment(self, comment_id, headers):
        return self.delete(f"/comments/{comment_id}", headers)