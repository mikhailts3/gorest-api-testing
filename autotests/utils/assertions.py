import allure

@allure.step("Validate user response schema")
def assert_user_response(data):
    assert isinstance(data, dict)
    assert isinstance(data["id"], int)
    assert isinstance(data["name"], str)
    assert isinstance(data["email"], str)
    assert isinstance(data["gender"], str)
    assert isinstance(data["status"], str)

@allure.step("Validate post response schema")
def assert_post_response(data):
    assert isinstance(data, dict)
    assert isinstance(data["id"], int)
    assert isinstance(data["user_id"], int)
    assert isinstance(data["title"], str)
    assert isinstance(data["body"], str)

@allure.step("Validate comment response schema")
def assert_comment_response(data):
    assert isinstance(data, dict)
    assert isinstance(data["id"], int)
    assert isinstance(data["post_id"], int)
    assert isinstance(data["name"], str)
    assert isinstance(data["email"], str)
    assert isinstance(data["body"], str)

@allure.step("Validate todo response schema")
def assert_todo_response(data):
    assert isinstance(data, dict)
    assert isinstance(data["id"], int)
    assert isinstance(data["user_id"], int)
    assert isinstance(data["title"], str)
    assert data["due_on"] is None or isinstance(data["due_on"], str)
    assert isinstance(data["status"], str)