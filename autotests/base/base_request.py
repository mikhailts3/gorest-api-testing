import allure
import json
import requests

class BaseRequest:
    def __init__(self):
        self.base_url = "https://gorest.co.in/public/v2"

    def _attach_response(self, response):

        allure.attach(str(response.status_code), name="Status code", attachment_type=allure.attachment_type.TEXT)

        try:
            formatted = json.dumps(response.json(), indent=2, ensure_ascii=False)
            allure.attach(formatted, name="Response JSON", attachment_type=allure.attachment_type.JSON)
        except Exception:
            allure.attach(response.text, name="Response text", attachment_type=allure.attachment_type.TEXT)

    def get(self, endpoint, headers, params=None):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.get(url=full_url, headers=headers, params=params, timeout=10)

        self._attach_response(response)

        return response

    def post(self, endpoint, headers, body):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.post(url=full_url, headers=headers, json=body, timeout=10)

        self._attach_response(response)

        return response

    # Used for sending malformed payloads (json= parameter always serializes valid JSON)
    def post_raw(self, endpoint, headers, body):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.post(url=full_url, headers=headers, data=body, timeout=10)

        self._attach_response(response)

        return response

    def put(self, endpoint, headers, body):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.put(url=full_url, headers=headers, json=body, timeout=10)
        
        self._attach_response(response)

        return response

    # Used for sending malformed payloads (json= parameter always serializes valid JSON)
    def put_raw(self, endpoint, headers, body):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.put(url=full_url, headers=headers, data=body, timeout=10)
        
        self._attach_response(response)

        return response

    def patch(self, endpoint, headers, body):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.patch(url=full_url, headers=headers, json=body, timeout=10)

        self._attach_response(response)

        return response

    def delete(self, endpoint, headers):
        full_url = f"{self.base_url}/{endpoint}"
        response = requests.delete(url=full_url, headers=headers, timeout=10)

        self._attach_response(response)

        return response