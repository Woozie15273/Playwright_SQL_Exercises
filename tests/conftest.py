# /test/conftest.py

import pytest
from playwright.sync_api import expect
from src.utils.context_manager import BrowserContext
from src.pages.base_page import BasePage

@pytest.fixture(scope="function")
def page():
    """
    Use the custom context manager with the 'with' block.
    When the 'with' block ends (after the yield), __exit__ is automatically called.
    The 'yield' pauses the fixture and passes the page object to the test.
    """
    with BrowserContext() as page_object:        
        yield page_object

@pytest.fixture(scope="function")
def base_page(page): 
    """
    Initializes BasePage and runs necessary setup.
    This fixture depends on the 'page' fixture.
    """
    base = BasePage(page)
    base.initiate() 
    yield base

@pytest.fixture(scope="function")
def sql_actions(base_page):
    return QueryActions(base_page)

class QueryActions:
    def __init__(self, base_page):
        self.base_page = base_page

    def run(self, query: str):
        self.base_page.run_sql(query)
        self._query_error_screening()

    def assert_that(self, assertion_step, error_msg_func):
        try: 
            assertion_step()
        except AssertionError:
            pytest.fail(error_msg_func(), pytrace=False)

    def _query_error_screening(self):
        self.assert_that(
            lambda: expect(self.base_page.get_sql_error_element()).to_have_count(0),
            lambda: f"{self.base_page.get_sql_error_text()}"
        )

    def common_assertion(self, expect_empty_table: bool, query: str, error_details: str):
        """
        A regular assertion without customized requirements
        """
        self.run(query)
        table_assertion = self.assert_table_empty if expect_empty_table else self.assert_table_not_empty
        
        self.assert_that(
            lambda: table_assertion(),
            lambda: self.base_page.get_error_details(error_details)
        )

    def assert_table_empty(self):
        expect(self.base_page.get_result_table()).to_be_empty()

    def assert_table_not_empty(self):
        expect(self.base_page.get_result_table()).not_to_be_empty()


