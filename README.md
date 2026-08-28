# GoRest API Testing Project

**This project contains test artifacts for testing the GoRest API, including both manual test documentation and automated tests.**

The goal of the project was to practice API testing, build a portfolio, and document the testing process in a simple and structured way.
## About the project

**GoRest is a public testing API service, so it is not a real production system. Because of that, some tests that would normally exist in a real application may not be available here.**

The project was tested using a black-box approach. The expected behavior was defined using the information on [GoRest API site](https://gorest.co.in/), common sense, and sometimes AI-assisted analysis of the API behavior.

After completing manual testing and creating test documentation, smoke and regression tests were automated using Python.
## What was tested

**Base URL for all requests**: https://gorest.co.in/public/v2

If you want to send a request to the service, it is important to obtain authorization token on [GoRest API site](https://gorest.co.in/), you need to register and then you can get your token on Access tokens page.

**The following modules were tested:**
- Users - module for working with users
- Posts - module for working with posts, may depend on the users module
- Comments - module for working with comments, may depend on the posts module
- Todos - module for working with TODO items, may depend on the users module

**The project includes the following types of testing:**
- **Feature testing** - Detailed functional tests for each module
- **Regression testing** - Core functionality tests, tests related to known bugs, tests that are likely to fail after changes
- **Smoke testing** - Basic verification of critical core functionality

Feature and regression testing checklists include both positive and negative tests.
## Testing approach

**Checklists are the main test artifact used in this project**. Expected results were added to make the checklists easier to use and to make test flow more understandable.

**Feature testing**

The feature testing checklists contain detailed tests, including positive and negative scenarios. There are 4 feature testing checklists in total, for each module.

**Regression testing**

The regression checklists were built from the feature tests. There are 4 regression testing checklists for each module. Only the most critical tests were kept, including:
- core functionality
- high-risk areas
- tests related to known bugs
- tests that are likely to fail after changes

**Smoke testing**

Smoke testing checklist covers critical core functionality such as CRUD operations. There is one smoke testing checklist for the whole project, and it covers all 4 modules (Users, Posts, Comments, Todos)

**Automated testing**

Automated tests were implemented based on smoke and regression checklists.
- Some tests from checklists were split into multiple autotests for better coverage and test stability
- Some autotests combine multiple tests from checklists using parametrization

Allure titles and descriptions are also based on checklists for traceability. You can read more about autotests in `autotests` folder.
## Structure

**Checklists**

The smoke, feature and regression testing checklists are stored in `TestDocumentation/checklists` folder. All checklists are in .xlsx format. Each checklist contains:
- main sheet with tests
- second sheet (README) with additional information

**Bug reports**

Bug reports are stored in `TestDocumentation/bugs` folder. This folder contains a README file with a bug index and a short description of common issues found during testing. All bug reports are written in markdown format, so they can be easily viewed inside the repository.

**Test summary reports**

Test summary reports describe how each module was tested, how many tests passed/failed, bugs found, and what conclusion was made. They are not too formal on purpose, the idea was to keep them readable and useful as a compact summary of the testing work. Test summary reports are also written in markdown format and stored in `TestDocumentation/reports` folder.

**Postman collection**

My postman collection contains the requests used during API testing. Also, each request includes a description for convenience. Mostly, these descriptions were generated using Postbot (built-in AI tool in Postman) and then slightly edited. They are included mainly as helper notes and should not be considered formal API documentation. Collection is stored in `TestDocumentation/postman` folder.

**Autotests**

`autotests` folder contains python-based automated tests. Main components:
- API clients for each module (users, posts, comments, todos)
- Tests (smoke and regression)
- Utilities (payload and header builders, assertions)
- Essential fixtures for tests

You can read more about autotests in `autotests` folder.
## Tools used

**Manual testing:**
- **Postman** - Manual API testing
- **Google Sheets** - Test documentation, including smoke, feature and regression testing checklists 
- **Jira** - Bug reporting
- **Confluence** - Test documentation and test summary reports

**Automated testing:**
- **pytest** - testing framework
- **requests** - HTTP client for API interaction
- **allure** - test reporting
- **faker, lorem-text** - test data generation libraries
## Notes

Checklists were originally created in Google Sheets, because of that some table sizing may look different depending on the viewer. If a sheet opens with row heights that do not fit the content, resize the rows to fit the data.
## Project improvements

The project is considered complete and is unlikely to receive any major updates.

The automation project was refactored to improve readability, reduce duplication, and make test failures easier to understand:
- Added `assert_status_code` helper function and implemented it throughout the tests
- Added `BaseBuilder` class to reduce duplicated behavior in payload builders
- Added `assert_fields_equal` to compare selected fields between two resources
- Renamed some test methods to make their purpose clearer
- Renamed some API client methods for more consistent naming
- Reduced the delay between tests in `autotests/conftest.py` after confirming that the shorter delay works reliably
- Added `autotests/pytest.ini` to register the `smoke` and `regression` markers and remove related warnings

The project also received smaller cosmetic and readability improvements in the test files and utilities.