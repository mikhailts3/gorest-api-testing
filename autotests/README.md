# GoRest API Autotests

## About

**This project contains automated tests for the GoRest API, covering smoke and regression tests.**

The following tools are used:
- **pytest** - testing framework
- **requests** - HTTP client for API interaction
- **allure** - test reporting
- **faker, lorem-text** - test data generation libraries
## Structure

The project uses an API client-based structure (similar to Page Object model, but for APIs):

**base:**
- base_request.py - wrapper over requests with allure logging
- base_test.py - BaseTest class with API initialization

**data:**
- config.py - Configuration (loading token from .env)

**services:**
- users_api.py - Users API client
- posts_api.py - Posts API client
- comments_api.py - Comments API client
- todos_api.py - Todos API client

**tests:**
- test_smoke.py
- test_users_regression
- test_posts_regression
- test_comments_regression
- test_todos_regression

**Note:** Assertion messages in tests are added in some places to simplify debugging, but not everywhere

**utils:**
- assertions.py - response validation helpers
- headers_builder.py - function for building request headers
- payload_builder - builder classes for building request payloads

conftest.py file contains essential fixtures for test execution. 

**Notes:**
- Delay fixture (3 seconds) is applied after each test to avoid API rate limits
- Some fixtures provide public resource IDs instead of just all random IDs for test stability and isolation
## Test coverage

Autotests are based on checklists located in the `TestDocumentation/checklists` folder. **Only smoke and regression tests are automated.** 

Some differences between manual checklists and autotests are intentional. For example, one checklist scenario is split into a couple of automated tests (e.g. invalid data in email field). Also, some autotests can cover couple of checklist scenarios (e.g. invalid auth is covered by a single test with multiple parametrized inputs)

Allure titles and descriptions are based on checklists, minor wording differences may exist just for clarity.

For more details about specific tests, refer to the checklists in the `TestDocumentation/checklists` folder
## Running tests

Before running tests, create `.env` file:

```
TOKEN=your_gorest_api_token_here
```

**Using docker:**

Build image:

```
docker build -t gorest-tests .
```

Run tests:

```
docker run --network=host -v .:/app --env-file .env gorest-tests
```

Explanation:
- **--network=host** - avoids network issues with the API
- **-v .:/app** - allows saving allure results to the host machine
- **--env-file** - loads API token

Optionally, you can add --rm flag if you want to automatically remove the container after execution

**Running locally:**

Install dependencies:

```
pip install -r requirements.txt
```

Run tests:

```
pytest -v -m smoke --alluredir=allure-results && pytest -v -m regression --alluredir=allure-results
```

Smoke tests run first, regression starts only if smoke tests pass

**Allure reports:**

After test execution, generate a report:

```
allure serve allure-results
```

This is the recommended way to analyze results, as it provides structured and detailed report about test-run

It is recommended to use Allure Report **V2**, you can get it here: [link](https://allurereport.org/docs/v2/install/)
## Notes

Autotests can be further improved (e.g. additional assertions, refactoring)