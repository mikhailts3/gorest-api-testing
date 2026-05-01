import pytest
import allure
import random
import uuid

from base.base_test import BaseTest

from utils.assertions import *
from utils.payload_builder import *
from utils.headers_builder import build_headers

@allure.suite("Users module regression")
@pytest.mark.regression
class TestUsersRegression(BaseTest):

    @allure.title("Get all users")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of users in JSON format")
    def test_get_all_users(self, headers):
        resp = self.UsersAPI.get_all_users(headers)
        assert resp.status_code == 200

        user_list = resp.json()
        assert isinstance(user_list, list)
    
        for user in user_list:
            assert_user_response(user)

    @allure.title("Pagination support for users")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of users in JSON format, after changing the page parameter, a different set of users is returned.")
    def test_pagination(self, headers):

        first_page = self.UsersAPI.get_all_users(headers)
        second_page = self.UsersAPI.get_all_users(headers, page=2)

        assert first_page.status_code == 200
        assert second_page.status_code == 200

        assert len(first_page.json()) == 10
        assert len(second_page.json()) == 10

        first_ids = {user["id"] for user in first_page.json()}
        second_ids = {user["id"] for user in second_page.json()}

        assert first_ids.isdisjoint(second_ids), "User IDs overlap between page 1 and page 2"

    @allure.title("Set custom users per page (per_page)")
    @allure.description("Expected result: The server returns HTTP 200 OK and a list of users in JSON format, the number of users in response matches the per_page parameter value")
    def test_set_users_per_page(self, headers):
        resp = self.UsersAPI.get_all_users(headers, per_page=30)
        assert resp.status_code == 200

        user_list = resp.json()
        assert len(user_list) == 30

    @allure.title("Get a single user")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the user.\nThis test also covers UR-GOR-6")
    def test_get_user(self, headers, random_user_id):
        resp = self.UsersAPI.get_user(random_user_id, headers)
        assert resp.status_code == 200

        assert_user_response(resp.json())

    @allure.title("Get a single user with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_get_user_with_invalid_userid(self, headers, user_id):
        resp = self.UsersAPI.get_user(user_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {user_id} value"
    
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

    @allure.title("Create a user with already existing email")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created")
    def test_create_user_with_existing_email(self, headers, random_user_id):
        user = self.UsersAPI.get_user(random_user_id, headers).json()
        used_email = user["email"]

        body = UserBuilder().email(used_email).build()

        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 422

    @allure.title("Create a user with already existing email using different letter case")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created")
    def test_create_user_with_existing_email_different_letter_case(self, headers, random_user_id):
        user = self.UsersAPI.get_user(random_user_id, headers).json()
        
        used_email = user["email"]
        used_email_upper = used_email.upper()

        body = UserBuilder().email(used_email_upper).build()

        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 422

    @allure.title("Create a user with leading/trailing spaces in name field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created user, the system trims spaces in the name field.\nThe user can be retrieved via GET request")
    def test_create_user_with_spaces_in_name(self, headers):
        name = "   Test name "
        expected = name.strip()

        body = UserBuilder().name(name).build()

        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 201

        created_user = create_user_resp.json()
        assert created_user["name"] == expected
        assert_user_response(created_user)

        user_id = created_user["id"]

        get_user_resp = self.UsersAPI.get_user(user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["name"] == expected
    
    @allure.title("Create a user with leading/trailing spaces in email field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created user, the system trims spaces in the email field.\nThe user can be retrieved via GET request")
    def test_create_user_with_spaces_in_email(self, headers):
        builder = UserBuilder()
        base_email = builder.payload["email"]

        email_with_spaces = f"    {base_email}    "
        expected = email_with_spaces.strip()

        body = builder.email(email_with_spaces).build()
        
        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 201

        created_user = create_user_resp.json()
        assert created_user["email"] == expected
        assert_user_response(created_user)

        user_id = created_user["id"]

        get_user_resp = self.UsersAPI.get_user(user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["email"] == expected

    @allure.title("Create a user with leading/trailing spaces in gender field")
    @allure.description("Expected result: The server returns HTTP 201 Created and a JSON object of the created user, the system trims spaces in the gender field.\nThe user can be retrieved via GET request")
    def test_create_user_with_spaces_in_gender(self, headers):
        gender = " female  "
        expected = gender.strip()

        body = UserBuilder().gender(gender).build()

        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 201

        created_user = create_user_resp.json()
        assert created_user["gender"] == expected
        assert_user_response(created_user)

        user_id = created_user["id"]

        get_user_resp = self.UsersAPI.get_user(user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["gender"] == expected

    @allure.title("Create a user without request body")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created")
    def test_create_user_without_body(self, headers):
        resp = self.UsersAPI.create_user(headers, body=None)
        assert resp.status_code == 422

    @allure.title("Create a user with invalid data in name field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_create_user_with_invalid_name(self, headers, data):
        body = UserBuilder().name(data).build()
        
        resp = self.UsersAPI.create_user(headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a user with invalid data in email field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("email.com"), ("email")])
    def test_create_user_with_invalid_email(self, headers, data):
        body = UserBuilder().email(data).build()
        
        resp = self.UsersAPI.create_user(headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a user with invalid email without proper domain")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created\nThis test uses dynamically generated email without a valid domain")
    def test_create_user_with_email_without_domain(self, headers):

        invalid_email = f"{uuid.uuid4()}@com"
        body = UserBuilder().email(invalid_email).build()

        resp = self.UsersAPI.create_user(headers, body)
        assert resp.status_code == 422

    @allure.title("Create a user with invalid data in status field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not created")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("abc")])
    def test_create_user_with_invalid_status(self, headers, data):
        body = UserBuilder().status(data).build()
        
        resp = self.UsersAPI.create_user(headers, body)
        assert resp.status_code == 422, f"Wrong status code with {data} value"

    @allure.title("Create a user with malformed JSON")
    @allure.description("Expected result: The server returns HTTP 400 Bad Request and an error message, user is not created")
    def test_create_user_with_malformed_json(self, headers):
        body = "{'name': 'wrongname'}"

        resp = self.UsersAPI.create_user_raw(headers, body)
        assert resp.status_code == 400

    @allure.title("Create a user with extra field")
    @allure.description("The server returns HTTP 201 Created and a JSON object of the created user, all extra fields are ignored\nThis user can be retrieved via GET request")
    def test_create_user_with_extra_field(self, headers):
        body = UserBuilder().build()
        body["extra"] = "field"

        create_user_resp = self.UsersAPI.create_user(headers, body)
        assert create_user_resp.status_code == 201
        assert_user_response(create_user_resp.json())

        user_id = create_user_resp.json()["id"]

        get_user_resp = self.UsersAPI.get_user(user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        created = create_user_resp.json()
        fetched = get_user_resp.json()

        assert "extra" not in created
        assert "extra" not in fetched

        for field in ["id", "name", "email", "gender", "status"]:
            assert created[field] == fetched[field], f"{field} is invalid"

    @allure.title("Create a user with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the user is not created.\nThis test covers both tests, UR-GOR-19 and UR-GOR-20.")
    @pytest.mark.parametrize("data", [(None), ("asoijeoijeowvgnfkcnbvjbnfu9yrrhokasp12u8r9")])
    def test_create_user_with_invalid_auth(self, data):
        headers = build_headers(token=data)
        body = UserBuilder().build()

        resp = self.UsersAPI.create_user(headers, body)
        assert resp.status_code == 401, f"Wrong status code with {data} value"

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

    @allure.title("Update a user with identical user body")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the user\nThe user data is not updated and can be retrieved via GET request")
    def test_full_user_update_idempotence(self, headers, random_user_id):
        body = UserBuilder().build()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200
        assert_user_response(update_user_resp.json())

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp_2 = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp_2.status_code == 200
        assert_user_response(update_user_resp_2.json())

        user_after = self.UsersAPI.get_user(random_user_id, headers).json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("PUT request updates only provided fields")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of updated user\nOnly the specified fields are updated.\nThe updated user can be retrieved via GET request")
    def test_put_updates_provided_fields(self, headers, random_user_id):
        body = {"name": "New name"}

        random_user = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200
        assert_user_response(update_user_resp.json())

        updated_user = self.UsersAPI.get_user(random_user_id, headers).json()

        assert updated_user["name"] == body["name"]

        for field in ["id", "email", "gender", "status"]:
            assert updated_user[field] == random_user[field], f"{field} is invalid"

    @allure.title("Update a user with already existing email")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    def test_full_user_update_with_existing_email(self, headers, random_user_id):
        user = self.UsersAPI.get_user(random_user_id, headers).json()
        used_email = user["email"]

        body = UserBuilder().email(used_email).build()

        user_list = self.UsersAPI.get_all_users(headers, page=2, per_page=30).json()
        another_random_user = random.choice(user_list)
        another_random_user_id = another_random_user["id"]

        update_user_resp = self.UsersAPI.full_update_user(another_random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(another_random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        for field in ["id", "name", "email", "gender", "status"]:
            assert another_random_user[field] == get_user_resp.json()[field], f"{field} is invalid"

    @allure.title("Update a user with already existing email using different letter case")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    def test_full_user_update_with_existing_email_different_letter_case(self, headers, random_user_id):
        user = self.UsersAPI.get_user(random_user_id, headers).json()
        used_email = user["email"]
        used_email_upper = used_email.upper()

        body = UserBuilder().email(used_email_upper).build()

        user_list = self.UsersAPI.get_all_users(headers, page=3, per_page=30).json()
        another_random_user = random.choice(user_list)
        another_random_user_id = another_random_user["id"]

        update_user_resp = self.UsersAPI.full_update_user(another_random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(another_random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        for field in ["id", "name", "email", "gender", "status"]:
            assert another_random_user[field] == get_user_resp.json()[field], f"{field} is invalid"

    @allure.title("Update a user with leading/trailing spaces in name field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated user, the system trims spaces in the name field.\nThe existing user is updated and can be retrieved via GET request")
    def test_full_user_update_with_spaces_in_name(self, headers, random_user_id):
        name = "  Updated name "
        expected = name.strip()

        body = UserBuilder().name(name).build()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200

        updated_user = update_user_resp.json()
        assert updated_user["name"] == expected
        assert_user_response(updated_user)

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["name"] == expected

    @allure.title("Update a user with leading/trailing spaces in email field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated user, the system trims spaces in the email field.\nThe existing user is updated and can be retrieved via GET request")
    def test_full_user_update_with_spaces_in_email(self, headers, random_user_id):
        builder = UserBuilder()
        base_email = builder.payload["email"]

        email_with_spaces = f"   {base_email}   "
        expected = email_with_spaces.strip()

        body = builder.email(email_with_spaces).build()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200

        updated_user = update_user_resp.json()
        assert updated_user["email"] == expected
        assert_user_response(updated_user)

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["email"] == expected

    @allure.title("Update a user with leading/trailing spaces in gender field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated user, the system trims spaces in the gender field.\nThe existing user is updated and can be retrieved via GET request")
    def test_full_user_update_with_spaces_in_gender(self, headers, random_user_id):
        gender = "male "
        expected = gender.strip()

        body = UserBuilder().gender(gender).build()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200

        updated_user = update_user_resp.json()
        assert updated_user["gender"] == expected
        assert_user_response(updated_user)

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["gender"] == expected

    @allure.title("Update a user with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_full_user_update_with_invalid_userid(self, headers, user_id):
        body = UserBuilder().build()
        resp = self.UsersAPI.full_update_user(user_id, headers, body)

        assert resp.status_code == 404, f"Wrong status code with {user_id} value"

    @allure.title("Update a user with invalid data in name field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False)])
    def test_full_user_update_with_invalid_name(self, headers, random_user_id, data):
        body = UserBuilder().name(data).build()

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user with invalid data in email field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("email.com"), ("email")])
    def test_full_user_update_with_invalid_email(self, headers, random_user_id, data):
        body = UserBuilder().email(data).build()

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user with invalid email without proper domain")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated\nThis test uses dynamically generated email without a valid domain")
    def test_full_user_update_with_email_without_domain(self, headers, random_user_id):
        invalid_email = f"{uuid.uuid4()}@com"
        body = UserBuilder().email(invalid_email).build()

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user with invalid data in gender field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("abc")])
    def test_full_user_update_with_invalid_gender(self, headers, random_user_id, data):
        body = UserBuilder().gender(data).build()

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user with malformed JSON")
    @allure.description("Expected result: The server returns HTTP 400 Bad Request and an error message, user is not updated")
    def test_full_user_update_with_malformed_json(self, headers, random_user_id):
        body = "{'name': 'wrongname'"

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user_raw(random_user_id, headers, body)
        assert update_user_resp.status_code == 400

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user without request body")
    @allure.description("Expected result: The server returns HTTP 200 OK, user is not updated")
    def test_full_user_update_without_body(self, headers, random_user_id):
        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(random_user_id, headers, body=None)
        assert update_user_resp.status_code == 200

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"
    
    @allure.title("Update a user with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the user is not updated.\nThis test covers both tests, UR-GOR-35 and UR-GOR-36")
    @pytest.mark.parametrize("data", [(None), ("asoijeoijeowvgnfkcnbvjbnfu9yrrhokasp12u8r9")])
    def test_full_user_update_with_invalid_auth(self, headers, public_random_user_id, data):
        invalid_headers = build_headers(token=data)
        body = UserBuilder().build()

        user_before = self.UsersAPI.get_user(public_random_user_id, headers).json()

        update_user_resp = self.UsersAPI.full_update_user(public_random_user_id, invalid_headers, body)
        assert update_user_resp.status_code == 401

        get_user_resp = self.UsersAPI.get_user(public_random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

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

    @allure.title("Update a user partially with already existing email using different letter case")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    def test_part_user_update_with_existing_email_different_letter_case(self, headers, random_user_id):
        user = self.UsersAPI.get_user(random_user_id, headers).json()
        used_email = user["email"]
        used_email_upper = used_email.upper()

        body = UserBuilder().without("name").email(used_email_upper).without("gender").without("status").build()

        user_list = self.UsersAPI.get_all_users(headers, page=4, per_page=30).json()
        another_random_user = random.choice(user_list)
        another_random_user_id = another_random_user["id"]

        update_user_resp = self.UsersAPI.part_update_user(another_random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(another_random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        for field in ["id", "name", "email", "gender", "status"]:
            assert another_random_user[field] == get_user_resp.json()[field], f"{field} is invalid"

    @allure.title("Update a user partially with leading/trailing spaces in email field")
    @allure.description("Expected result: The server returns HTTP 200 OK and a JSON object of the updated user, the system trims spaces in the email field.\nThe existing user is updated and can be retrieved via GET request")
    def test_part_user_update_with_spaces_in_email(self, headers, random_user_id):
        builder = UserBuilder()
        base_email = builder.payload["email"]

        email_with_spaces = f"    {base_email}    "

        body = builder.without("name").email(email_with_spaces).without("gender").without("status").build()
        
        expected = email_with_spaces.strip()

        update_user_resp = self.UsersAPI.part_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 200

        updated_user = update_user_resp.json()
        assert updated_user["email"] == expected
        assert_user_response(updated_user)

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200

        assert get_user_resp.json()["email"] == expected

    @allure.title("Update a user partially with invalid data in email field")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated")
    @pytest.mark.parametrize("data", [(-1), (999999), (""), (" "), (None), (True), (False), ("email.com"), ("email")])
    def test_part_user_update_with_invalid_email(self, headers, random_user_id, data):
        body = UserBuilder().without("name").email(data).without("gender").without("status").build()

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.part_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user partially with invalid email without proper domain")
    @allure.description("Expected result: The server returns HTTP 422 Unprocessable Entity and an error message, user is not updated\nThis test uses dynamically generated email without a valid domain")
    def test_part_user_update_with_email_without_domain(self, headers, random_user_id):
        invalid_email = f"{uuid.uuid4()}@com"
        body = UserBuilder().without("name").email(invalid_email).without("gender").without("status").build()

        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.part_update_user(random_user_id, headers, body)
        assert update_user_resp.status_code == 422

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user partially without request body")
    @allure.description("Expected result: The server returns HTTP 200 OK, user is not updated")
    def test_part_user_update_without_body(self, headers, random_user_id):
        user_before = self.UsersAPI.get_user(random_user_id, headers).json()

        update_user_resp = self.UsersAPI.part_update_user(random_user_id, headers, body=None)
        assert update_user_resp.status_code == 200

        get_user_resp = self.UsersAPI.get_user(random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"

    @allure.title("Update a user partially with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the user is not updated.\nThis test covers both tests, UR-GOR-42 and UR-GOR-43")
    @pytest.mark.parametrize("data", [(None), ("asoijeoijeowvgnfkcnbvjbnfu9yrrhokasp12u8r9")])
    def test_part_user_update_with_invalid_auth(self, headers, public_random_user_id, data):
        invalid_headers = build_headers(token=data)
        body = UserBuilder().build()

        user_before = self.UsersAPI.get_user(public_random_user_id, headers).json()

        update_user_resp = self.UsersAPI.part_update_user(public_random_user_id, invalid_headers, body)
        assert update_user_resp.status_code == 401

        get_user_resp = self.UsersAPI.get_user(public_random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"
    
    @allure.title("Delete a user")
    @allure.description("Expected result: The server returns HTTP 204 No Content, the user is deleted and cannot be retrieved via GET request")
    def test_delete_user(self, headers, random_user_id):
        resp = self.UsersAPI.delete_user(random_user_id, headers)
        assert resp.status_code == 204

        deleted_user = self.UsersAPI.get_user(random_user_id, headers)
        assert deleted_user.status_code == 404

    @allure.title("Delete the same user multiple times")
    @allure.description("Expected result: The server returns HTTP 204 No Content, on the second try server returns 404 Not Found\nThe user is deleted and cannot be retrieved via GET request")
    def test_delete_user_idempotence(self, headers, random_user_id):
        delete_user_resp = self.UsersAPI.delete_user(random_user_id, headers)
        assert delete_user_resp.status_code == 204

        delete_user_resp_2 = self.UsersAPI.delete_user(random_user_id, headers)
        assert delete_user_resp_2.status_code == 404

        deleted_user = self.UsersAPI.get_user(random_user_id, headers)
        assert deleted_user.status_code == 404

    @allure.title("Delete a user with invalid user_id")
    @allure.description("Expected result: The server returns HTTP 404 Not Found and an error message")
    @pytest.mark.parametrize("user_id", [(-1), (0), (9999999), ("abcabcabc"), ("$$$$")])
    def test_delete_user_with_invalid_userid(self, headers, user_id):
        resp = self.UsersAPI.delete_user(user_id, headers)
        assert resp.status_code == 404, f"Wrong status code with {user_id} value"

    @allure.title("Delete a user with invalid authorization")
    @allure.description("Expected result: The server returns HTTP 401 Unauthorized, the user is not deleted.\nThis test covers both tests, UR-GOR-47 and UR-GOR-48")
    @pytest.mark.parametrize("data", [(None), ("asoijeoijeowvgnfkcnbvjbnfu9yrrhokasp12u8r9")])
    def test_delete_user_with_invalid_auth(self, headers, public_random_user_id, data):
        invalid_headers = build_headers(token=data)

        user_before = self.UsersAPI.get_user(public_random_user_id, headers).json()

        delete_user_resp = self.UsersAPI.delete_user(public_random_user_id, invalid_headers)
        assert delete_user_resp.status_code == 401

        get_user_resp = self.UsersAPI.get_user(public_random_user_id, headers)
        assert get_user_resp.status_code == 200
        assert_user_response(get_user_resp.json())

        user_after = get_user_resp.json()

        for field in ["id", "name", "email", "gender", "status"]:
            assert user_before[field] == user_after[field], f"{field} is invalid"