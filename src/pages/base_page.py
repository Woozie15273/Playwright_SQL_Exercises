# /src/pages/base_page.py

from re import findall

class BasePage:
    
    def __init__(self, page):
        self.page = page
        self.target_url = "https://www.w3schools.com/sql/trysql.asp?filename=trysql_editor"
        self._frame = None

    def initiate(self):       
        if not self.target_url:
            raise ValueError("No target_url defined for this page.")
        self.page.goto(self.target_url) # launch w3school's SQL tryit editor

    def _get_result_frame(self):
        if self._frame is None:
            self._frame = self.page.frame_locator("//iframe[@id='iframeResultSQL']")
        return self._frame
    
    def _wait_for_update(self):
        # Listen to API for less flasky
        self.page.wait_for_event(
        "response",
        lambda r: "trysql_view" in r.url and r.status == 200
    )

    def get_number_of_records(self):
        header = self._get_result_frame().locator("//*[contains(text(), 'Number of Records:')]").inner_text()
        return int("".join(findall(r'\d+', header)))

    def get_result_table(self):        
        return self._get_result_frame().locator("table")
     
    def get_result_table_text_by_column(self, index: int):
        """
        Returns text of all <td> elements in a specific column.
        :param index: 1-based index of the column
        """
        return self.get_result_table().locator(f"td:nth-child({index})").all_text_contents()
    
    def get_error_details(self, helper_text: str):
        '''
        A helper to extract the first column from the output of a failed test with customized helper to provide information
        '''
        names = self.get_result_table_text_by_column(1)
        error_details = f"{helper_text}\n{'\n'.join(names)}"
        return error_details
    
    def get_sql_error_element(self):
        return self._get_result_frame().locator("//*[text()='Error in SQL:']")
    
    def get_sql_error_text(self):
        return self._get_result_frame().locator("body").all_text_contents()
    
    def _type_in(self, statement: str):
        # use CodeMirror API for instant reset
        self.page.evaluate(
            """(sql) => {
                const cmEl = document.querySelector('.CodeMirror');
                if (cmEl && cmEl.CodeMirror) {
                    cmEl.CodeMirror.setValue(sql);
                    cmEl.CodeMirror.refresh();
                }
            }""",
            statement
        )

    def run_sql(self, statement: str):
        self._type_in(statement)        
        self.page.locator("//button[contains(text(), 'Run SQL')]").click()
        self._wait_for_update()
    
    def _to_table(self, tablename: str):
        self.page.locator(f"//td[text()='{tablename}']").click()

    def select_customers_table(self):
        self._to_table("Customers")

    def select_categories_table(self):
        self._to_table("Categories")

    def select_employees_table(self):
        self._to_table("Employees")

    def select_order_details_table(self):
        self._to_table("OrderDetails")

    def select_orders_table(self):
        self._to_table("Orders")

    def select_products_table(self):
        self._to_table("Products")

    def select_shippers_table(self):
        self._to_table("Shippers")

    def select_suppliers_table(self):
        self._to_table("Suppliers")    

