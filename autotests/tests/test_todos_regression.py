import pytest
import allure

from base.base_test import BaseTest
from datetime import datetime, timezone

from utils.assertions import *
from utils.payload_builder import *
from utils.headers_builder import build_headers

@allure.suite("Todos module regression")
@pytest.mark.regression
class TestTodosRegression(BaseTest):
    
    @allure.title("Get all TODOs")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of todos in JSON format.\nThis test also covers TR-GOR-2")
    def test_get_all_todos(self, headers):
        resp = self.TodosAPI.get_all_todos(headers)
        assert resp.status_code == 200

        todo_list = resp.json()
        assert len(todo_list) == 10
        assert isinstance(todo_list, list)

        for todo in todo_list:
            assert_todo_response(todo)

    @allure.title("Pagination support for todos")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of todos in JSON format, after changing the page parameter, a different set of todos is returned.")
    def test_pagination(self, headers):
        first_page = self.TodosAPI.get_all_todos(headers)
        second_page = self.TodosAPI.get_all_todos(headers, page = 2)

        assert first_page.status_code == 200
        assert second_page.status_code == 200

        assert len(first_page.json()) == 10
        assert len(second_page.json()) == 10

        first_ids = {todo["id"] for todo in first_page.json()}
        second_ids = {todo["id"] for todo in second_page.json()}

        assert first_ids.isdisjoint(second_ids), "Todo IDs overlap between page 1 and page 2"

    @allure.title("Set custom todos per page (per_page)")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of todos in JSON format, the number of todos in response matches the per_page parameter value")
    def test_set_todos_per_page(self, headers):
        resp = self.TodosAPI.get_all_todos(headers, per_page = 30)
        assert resp.status_code == 200

        todo_list = resp.json()
        assert len(todo_list) == 30

    @allure.title("Get a single TODO item")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the todo.\nThis test also covers TR-GOR-7")
    def test_get_todo_item(self, headers, random_todo_id):
        resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert resp.status_code == 200

        assert_todo_response(resp.json())

    @allure.title("Get a single TODO item with invalid todo_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("todo_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_get_todo_item_with_invalid_todoid(self, headers, todo_id):
        resp = self.TodosAPI.get_todo(todo_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {todo_id} value"

    @allure.title("Get todos for a user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of todos for the user in JSON format")
    def test_get_todos_for_user(self, headers, user_with_todos):
        resp = self.TodosAPI.get_user_todos(user_with_todos, headers)
        assert resp.status_code == 200

        todo_list = resp.json()
        assert isinstance(todo_list, list)

        for todo in todo_list:
            assert_todo_response(todo)

    @allure.title("Get todos for a user with no todos")
    @allure.description("Expected result: The server returns HTTP 200 OK and an empty list")
    def test_get_todos_for_user_with_no_todos(self, headers):
        body = UserBuilder().build()
        new_user_id = self.UsersAPI.create_user(headers, body).json()["id"]

        resp = self.TodosAPI.get_user_todos(new_user_id, headers)
        
        assert resp.status_code == 200
        assert resp.json() == []

    @allure.title("Get todos for a user with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_get_todos_for_user_with_invalid_userid(self, headers, user_id):
        resp = self.TodosAPI.get_user_todos(user_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {user_id} value"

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

    @allure.title("Create a todo with leading/trailing spaces in due_on field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO, the system trims spaces in the due_on field.\nThe TODO item can be retrieved via GET request")
    def test_create_todo_with_spaces_in_due_on(self, headers, random_user_id):
        builder = TodoBuilder()
        base_due_on = builder.payload["due_on"]

        due_on_with_spaces = f" {base_due_on} "
        expected_dt = datetime.fromisoformat(base_due_on)

        body = builder.due_on(due_on_with_spaces).build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201

        created_todo = create_todo_resp.json()
        actual_dt = datetime.fromisoformat(created_todo["due_on"])

        assert expected_dt.replace(microsecond=0, tzinfo=None) == actual_dt.replace(microsecond=0, tzinfo=None)
        assert_todo_response(created_todo)

        todo_id = created_todo["id"]

        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200

        actual_dt_fetched = datetime.fromisoformat(get_todo_resp.json()["due_on"])
        assert expected_dt.replace(microsecond=0, tzinfo=None) == actual_dt_fetched.replace(microsecond=0, tzinfo=None)
    
    @allure.title("Create a todo with leading/trailing spaces in status field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO, the system trims spaces in the status field.\nThe TODO item can be retrieved via GET request")
    def test_create_todo_with_spaces_in_status(self, headers, random_user_id):
        status = " active  "
        expected = status.strip()

        body = TodoBuilder().status(status).build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201

        created_todo = create_todo_resp.json()
        assert created_todo["status"] == expected
        assert_todo_response(created_todo)

        todo_id = created_todo["id"]

        get_user_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["status"] == expected

    @allure.title("Create a TODO with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_create_todo_with_invalid_userid(self, headers, user_id):
        body = TodoBuilder().build()
        resp = self.TodosAPI.create_todo(user_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {user_id} value"

    @allure.title("Create a TODO without due_on field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    def test_create_todo_without_due_on(self, headers, random_user_id):
        body = TodoBuilder().without("due_on").build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201
        assert_todo_response(create_todo_resp.json())

        todo_id = create_todo_resp.json()["id"]
        
        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200

        created = create_todo_resp.json()
        fetched = get_todo_resp.json()

        assert created["due_on"] is None, "due_on should be None when not provided"

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a TODO with invalid data in title field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, TODO is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_create_todo_with_invalid_title(self, headers, random_user_id, data):
        body = TodoBuilder().title(data).build()

        resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a TODO with UTC time in due_on field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO item\nThis TODO item can be retrieved via GET request")
    def test_create_todo_with_utc_time(self, headers, random_user_id):
        utc_dt = datetime.now(timezone.utc).replace(microsecond=0)
        utc_str = utc_dt.isoformat()

        body = TodoBuilder().due_on(utc_str).build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201

        created_todo = create_todo_resp.json()

        server_dt = datetime.fromisoformat(created_todo["due_on"])
        assert server_dt.astimezone(timezone.utc) == utc_dt

        todo_id = created_todo["id"]

        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200
        
        fetched_todo = get_todo_resp.json()
        fetched_dt = datetime.fromisoformat(fetched_todo["due_on"])

        assert fetched_dt.astimezone(timezone.utc) == utc_dt

    @allure.title("Create a TODO with invalid leap day in due_on field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    def test_create_todo_with_invalid_leap_day(self, headers, random_user_id):
        body = TodoBuilder().due_on("2025-02-29T00:00:00+05:30").build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201
        assert_todo_response(create_todo_resp.json())

        todo_id = create_todo_resp.json()["id"]
        
        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200

        created = create_todo_resp.json()
        fetched = get_todo_resp.json()

        assert created["due_on"] is None, "due_on should be None when not provided"

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a TODO with invalid date format")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    @pytest.mark.parametrize("data", [("15-11-2026"), ("15/11/2026"), ("November 15, 2026"), ("12-2026-24")])
    def test_create_todo_with_invalid_date_format(self, headers, random_user_id, data):
        body = TodoBuilder().due_on(data).build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201
        assert_todo_response(create_todo_resp.json())

        todo_id = create_todo_resp.json()["id"]
        
        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200

        created = create_todo_resp.json()
        fetched = get_todo_resp.json()

        assert created["due_on"] is None, "due_on should be None when not provided"

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a TODO with invalid data in due_on field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    @pytest.mark.parametrize("data", [(-1), (0), (999999), ("abcabcabc"), (""), (" "), (True), (False), ("01-2001"), ("00-00-0000"), ("99-99-9999")])
    def test_create_todo_with_invalid_due_on(self, headers, random_user_id, data):
        body = TodoBuilder().due_on(data).build()

        create_todo_resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert create_todo_resp.status_code == 201
        assert_todo_response(create_todo_resp.json())

        todo_id = create_todo_resp.json()["id"]
        
        get_todo_resp = self.TodosAPI.get_todo(todo_id, headers)
        assert get_todo_resp.status_code == 200

        created = create_todo_resp.json()
        fetched = get_todo_resp.json()

        assert created["due_on"] is None, "due_on should be None when not provided"

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a TODO with invalid data in status field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, TODO is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("abc")])
    def test_create_todo_with_invalid_status(self, headers, random_user_id, data):
        body = TodoBuilder().status(data).build()

        resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a TODO without request body")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, TODO is not created")
    def test_create_todo_without_request_body(self, headers, random_user_id):
        resp = self.TodosAPI.create_todo(random_user_id, headers, body=None)
        assert resp.status_code == 422

    @allure.title("Create a TODO with malformed JSON")
    @allure.description("Expected result: The server returns HTTP 400 Bad Request and an error message, TODO item is not created")
    def test_create_todo_with_malformed_json(self, headers, random_user_id):
        body = "'title': 'invalid title'}"

        resp = self.TodosAPI.create_todo_raw(random_user_id, headers, body)
        assert resp.status_code == 400

    @allure.title("Create a TODO with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the TODO is not created.\nThis test covers both tests, TR-GOR-24 and TR-GOR-25")
    @pytest.mark.parametrize("data", [(None), ("kdfkewfk2kgfmksdwfoii239iofsmfqwdgmewmgkewgkdjudhsj1m86tm28t2kg")])
    def test_create_todo_with_invalid_auth(self, random_user_id, data):
        headers = build_headers(token=data)
        body = TodoBuilder().build()

        resp = self.TodosAPI.create_todo(random_user_id, headers, body)
        assert resp.status_code == 401, f"Wrong status code with {data} value"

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

    @allure.title("Update a TODO with identical body")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the TODO item\nThe TODO item data is not updated and can be retrieved via GET request")
    def test_full_todo_update_idempotence(self, headers, random_todo_id):
        body = TodoBuilder().build()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())

        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp_2 = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp_2.status_code == 200
        assert_todo_response(update_todo_resp_2.json())

        todo_after = self.TodosAPI.get_todo(random_todo_id, headers).json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a todo with leading/trailing spaces in status field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated TODO, the system trims spaces in the status field.\nThe TODO item can be retrieved via GET request")
    def test_full_todo_update_with_spaces_in_status(self, headers, random_todo_id):
        status = " inactive "
        expected = status.strip()

        body = TodoBuilder().status(status).build()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200

        updated_todo = update_todo_resp.json()
        assert updated_todo["status"] == expected
        assert_todo_response(updated_todo)

        get_user_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["status"] == expected

    @allure.title("Update a TODO with invalid todo_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("todo_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_full_todo_update_with_invalid_todoid(self, headers, todo_id):
        body = TodoBuilder().build()
        resp = self.TodosAPI.full_update_todo(todo_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {todo_id} value"

    @allure.title("Update a TODO with invalid data in title field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, TODO is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_full_todo_update_with_invalid_title(self, headers, random_todo_id, data):
        body = TodoBuilder().title(data).build()

        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 422

        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a TODO with invalid leap day in due_on field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    def test_full_todo_update_with_invalid_leap_day(self, headers, random_todo_id):
        body = TodoBuilder().due_on("2025-02-29T00:00:00+05:30").build()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())
        
        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        updated_todo = get_todo_resp.json()

        assert updated_todo["due_on"] is None, "due_on should be None for invalid value"

        assert updated_todo["title"] == body["title"]
        assert updated_todo["status"] == body["status"]

    @allure.title("Update a TODO with invalid date format")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    @pytest.mark.parametrize("data", [("15-11-2026"), ("15/11/2026"), ("November 15, 2026"), ("12-2026-24")])
    def test_full_todo_update_with_invalid_date_format(self, headers, random_todo_id, data):
        body = TodoBuilder().due_on(data).build()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())
        
        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        updated_todo = get_todo_resp.json()

        assert updated_todo["due_on"] is None, "due_on should be None for invalid value"

        assert updated_todo["title"] == body["title"]
        assert updated_todo["status"] == body["status"]

    @allure.title("Update a TODO with invalid data in due_on field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    @pytest.mark.parametrize("data", [(-1), (0), (999999), ("abcabcabc"), (""), (" "), (True), (False), ("01-2001"), ("00-00-0000"), ("99-99-9999")])
    def test_full_todo_update_with_invalid_due_on(self, headers, random_todo_id, data):
        body = TodoBuilder().due_on(data).build()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())
        
        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        updated_todo = get_todo_resp.json()

        assert updated_todo["due_on"] is None, "due_on should be None for invalid value"

        assert updated_todo["title"] == body["title"]
        assert updated_todo["status"] == body["status"]

    @allure.title("Update a TODO with invalid data in status field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, TODO is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_full_todo_update_with_invalid_status(self, headers, random_todo_id, data):
        body = TodoBuilder().status(data).build()

        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 422

        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a TODO without request body")
    @allure.description("Expected result: The TODO is not updated, the server returns 200 OK, and the previous data remains unchanged")
    def test_full_todo_update_without_body(self, headers, random_todo_id):
        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.full_update_todo(random_todo_id, headers, body=None)
        assert update_todo_resp.status_code == 200

        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a TODO with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the TODO is not updated.\nThis test covers both tests, TR-GOR-36 and TR-GOR-37")
    @pytest.mark.parametrize("data", [(None), ("kdfkewfk2kgfmksdwfoii239iofsmfqwdgmewmgkewgkdjudhsj1m86tm28t2kg")])
    def test_full_todo_update_with_invalid_auth(self, headers, public_random_todo_id, data):
        invalid_headers = build_headers(token=data)
        body = TodoBuilder().build()

        todo_before = self.TodosAPI.get_todo(public_random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.full_update_todo(public_random_todo_id, invalid_headers, body)
        assert update_todo_resp.status_code == 401

        get_todo_resp = self.TodosAPI.get_todo(public_random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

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
            assert updated_todo[field] == random_todo[field], f"{field} is invalid"

    @allure.title("Update a TODO with invalid todo_id partially")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("todo_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_part_todo_update_with_invalid_todoid(self, headers, todo_id):
        body = TodoBuilder().without("due_on").without("status").build()
        resp = self.TodosAPI.part_update_todo(todo_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {todo_id} value"

    @allure.title("Update a TODO partially with invalid date format")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    @pytest.mark.parametrize("data", [("15-11-2026"), ("15/11/2026"), ("November 15, 2026"), ("12-2026-24")])
    def test_part_todo_update_with_invalid_date_format(self, headers, random_todo_id, data):
        body = TodoBuilder().without("title").due_on(data).without("status").build()

        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.part_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())
        
        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        assert todo_after["due_on"] is None, "due_on should be None for invalid value"

        for field in ["id", "user_id", "title", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a TODO with invalid data in due_on field partially")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated TODO item, the due_on field is set to null\nThis TODO item can be retrieved via GET request")
    @pytest.mark.parametrize("data", [(-1), (0), (999999), ("abcabcabc"), (""), (" "), (True), (False), ("01-2001"), ("00-00-0000"), ("99-99-9999")])
    def test_part_todo_update_with_invalid_due_on(self, headers, random_todo_id, data):
        body = TodoBuilder().without("title").due_on(data).without("status").build()

        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.part_update_todo(random_todo_id, headers, body)
        assert update_todo_resp.status_code == 200
        assert_todo_response(update_todo_resp.json())
        
        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        assert todo_after["due_on"] is None, "due_on should be None for invalid value"

        for field in ["id", "user_id", "title", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a TODO partially without request body")
    @allure.description("Expected result: The TODO is not updated, the server returns 200 OK, and the previous data remains unchanged")
    def test_part_todo_update_without_body(self, headers, random_todo_id):
        todo_before = self.TodosAPI.get_todo(random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.part_update_todo(random_todo_id, headers, body=None)
        assert update_todo_resp.status_code == 200

        get_todo_resp = self.TodosAPI.get_todo(random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Update a TODO partially with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the TODO is not updated.\nThis test covers both tests, TR-GOR-43 and TR-GOR-44")
    @pytest.mark.parametrize("data", [(None), ("kdfkewfk2kgfmksdwfoii239iofsmfqwdgmewmgkewgkdjudhsj1m86tm28t2kg")])
    def test_part_todo_update_with_invalid_auth(self, headers, public_random_todo_id, data):
        invalid_headers = build_headers(token=data)
        body = TodoBuilder().without("due_on").without("status").build()

        todo_before = self.TodosAPI.get_todo(public_random_todo_id, headers).json()

        update_todo_resp = self.TodosAPI.part_update_todo(public_random_todo_id, invalid_headers, body)
        assert update_todo_resp.status_code == 401

        get_todo_resp = self.TodosAPI.get_todo(public_random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"

    @allure.title("Delete a TODO")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the TODO is deleted, and it cannot be retrieved via GET request.")
    def test_delete_todo(self, headers, random_todo_id):
        resp = self.TodosAPI.delete_todo(random_todo_id, headers)
        assert resp.status_code == 204

        deleted_todo = self.TodosAPI.get_todo(random_todo_id, headers)
        assert deleted_todo.status_code == 404

    @allure.title("Delete the same TODO multiple times")
    @allure.description("Expected result: The server returns HTTP 204 No Content, on the second try server returns 404 Not Found\nThe TODO item is deleted and cannot be retrieved via GET request")
    def test_delete_todo_idempotence(self, headers, random_todo_id):
        delete_todo_resp = self.TodosAPI.delete_todo(random_todo_id, headers)
        assert delete_todo_resp.status_code == 204

        delete_todo_resp_2 = self.TodosAPI.delete_todo(random_todo_id, headers)
        assert delete_todo_resp_2.status_code == 404

        deleted_todo = self.TodosAPI.get_todo(random_todo_id, headers)
        assert deleted_todo.status_code == 404

    @allure.title("Delete a TODO with invalid todo_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("todo_id", [(-1), (0), (999999), ("abcabcabc"), ("$$$$")])
    def test_delete_todo_with_invalid_todoid(self, headers, todo_id):
        resp = self.TodosAPI.delete_todo(todo_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {todo_id} value"

    @allure.title("Delete a TODO with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the TODO item is not deleted\nThis test covers both tests, TR-GOR-48 and TR-GOR-49")
    @pytest.mark.parametrize("data", [(None), ("kdfkewfk2kgfmksdwfoii239iofsmfqwdgmewmgkewgkdjudhsj1m86tm28t2kg")])
    def test_delete_todo_with_invalid_auth(self, headers, public_random_todo_id, data):
        invalid_headers = build_headers(token=data)

        todo_before = self.TodosAPI.get_todo(public_random_todo_id, headers).json()

        delete_todo_resp = self.TodosAPI.delete_todo(public_random_todo_id, invalid_headers)
        assert delete_todo_resp.status_code == 401

        get_todo_resp = self.TodosAPI.get_todo(public_random_todo_id, headers)
        assert get_todo_resp.status_code == 200
        assert_todo_response(get_todo_resp.json())

        todo_after = get_todo_resp.json()

        for field in ["id", "user_id", "title", "due_on", "status"]:
            assert todo_before[field] == todo_after[field], f"{field} is invalid"