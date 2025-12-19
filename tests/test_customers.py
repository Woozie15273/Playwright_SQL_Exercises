# /test/test_customer.py

from conftest import *

class TestCustomers:
    
    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_verify_customer_order_exist(self):
        '''
        •	Context: Ensure every customer who has placed an order is correctly linked in the Orders table.
        •	Exercise: Write a query to find customers in Customers who do not appear in Orders.
        •	QA Angle: Detect orphan records and validate referential integrity.
        '''

        query = """
        SELECT CustomerName
        FROM Customers c
        WHERE NOT EXISTS (
            SELECT 1 
            FROM Orders o 
            WHERE o.CustomerID = c.CustomerID
        );
        """
        
        error_details = "Orphaned Customers:"

        self.action.common_assertion(True, query, error_details)

    def test_detect_duplicate_customer_records(self):
        '''
        •	Context: Duplicate customer entries can cause billing/shipping errors.
        •	Exercise: Query Customers to find duplicate names and addresses.
        •	QA Angle: Test deduplication logic and data quality.
        '''

        query = """
        SELECT CustomerName, Address
        FROM Customers
        GROUP BY CustomerName, Address
        HAVING COUNT(*) > 1
        """

        error_details = "Duplicated Customers:"

        self.action.common_assertion(True, query, error_details)

    def test_regional_sales_distribution(self):
        '''
        •	Context: Business wants to analyze sales by country.
        •	Exercise: Write a query to count orders grouped by Customers.Country.
        •	QA Angle: Validate reporting queries and ensure data supports analytics.
        '''

        query = '''
        SELECT 
            c.Country, 
            SUM(od.Quantity * p.Price) AS TotalSales
        FROM Customers c
        JOIN Orders o ON c.CustomerID = o.CustomerID
        JOIN OrderDetails od ON o.OrderID = od.OrderID
        JOIN Products p ON od.ProductID = p.ProductID
        GROUP BY c.Country
        ORDER BY TotalSales DESC;
        '''

        self.action.run(query)

        self.action.assert_that(
            lambda: self.action.assert_table_not_empty(),
            lambda: f"Failed to load the result of query"
            )

        sales_str = self.action.base_page.get_result_table_text_by_column(2)
        sales_floats = [float(s) for s in sales_str]
        assert all(x != 0.0 for x in sales_floats) , f"Failed during calculation: Total sale shouldn't have any value as 0"

    def test_validate_customer_contact(self):
        '''
        Context: Missing or incomplete customer contact details can prevent successful order confirmations and lead to poor customer experience.
        Exercise: Query the Customers table to identify any records where CustomerName, ContactName, or Country fields are null or empty.
        QA Angle: Validate data integrity by ensuring all critical fields are populated.
        '''
        
        query = """
        SELECT 
            CustomerID, 
            CustomerName, 
            ContactName, 
            Country
        FROM Customers
        WHERE (CustomerName IS NULL OR TRIM(CustomerName) = '')
        OR (ContactName IS NULL OR TRIM(ContactName) = '')
        OR (Country IS NULL OR TRIM(Country) = '');
        """

        error_details = "Invalid contact details for CustomerID:"

        self.action.common_assertion(True, query, error_details)
    
    def test_customers_served(self):
        '''
        Context: Each customer must be linked to exactly one sales representative.
        Exercise: Query the Customers table to find customers with no assigned representative or more than one.
        QA Angle: Validate referential integrity and enforce the business rule of one-to-one assignment.
        '''

        query = """
        SELECT 
            c.CustomerName,
            c.CustomerID,
            COUNT(DISTINCT o.EmployeeID) AS UniqueRepCount
        FROM Customers c
        LEFT JOIN Orders o ON c.CustomerID = o.CustomerID
        GROUP BY c.CustomerName, c.CustomerID
        HAVING COUNT(DISTINCT o.EmployeeID) <> 1;
        """

        error_details = "Customer without 0 or more than 1 assigned rep:"

        self.action.common_assertion(True, query, error_details)

    



        
        
        


        