# /test/test_orders.py

from conftest import *

class TestOrders:

    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_validate_employee_order_assignment(self):
        '''
        •	Context: Each order must be handled by an employee.
        •	Exercise: Find orders in Orders with no matching EmployeeID in Employees.
        •	QA Angle: Ensure proper assignment of responsibility.
        '''

        query = """
        SELECT o.OrderID, o.EmployeeID
        FROM Orders o
        LEFT JOIN Employees e
            ON o.EmployeeID = e.EmployeeID
        WHERE e.EmployeeID IS NULL;
        """
        
        error_details = "Orders that doesn't have an employeeID:"

        self.action.common_assertion(True, query, error_details)

        
    def test_check_orders_without_products(self):
        '''
        •	Context: An order should always contain at least one product.
        •	Exercise: Query Orders that do not have entries in OrderDetails.
        •	QA Angle: Validate business rule enforcement.
        '''

        query = """
        SELECT o.OrderID FROM Orders o
        LEFT JOIN OrderDetails od
            ON o.OrderID  = od.OrderID
        WHERE od.OrderDetailID IS NULL;
        """
        
        error_details = "Orders that doesn't have an OrderDetailID:"

        self.action.common_assertion(True, query, error_details)
    
    def test_order_customer_link(self):
        """
        Context: Each order must be linked to a valid customer.
        Exercise: Find orders in Orders with no matching CustomerID in Customers.
        QA Angle: Ensure customer references are valid and prevent orphaned orders.
        """

        query = """
        Select o.OrderID 
        From Orders o
        Where Not Exists 
            (Select CustomerID From Customers c 
            Where o.CustomerID = c.CustomerID)
        """

        error = "Orders with no matching CustomerID in Customers."

        self.action.common_assertion(True, query, error)
    
    def test_orders_without_shipper(self):
        """
        Context: Each order must be shipped by a valid shipper.
        Exercise: Identify orders in Orders with no matching ShipperID in Shippers.
        QA Angle: Validate shipping consistency and ensure logistics data integrity.
        """

        query = """
        Select
            o.OrderID, 
            c.CustomerName, 
            e.FirstName + ' ' + e.LastName as FullName
        From Orders o
        Join Customers c on o.CustomerID = c.CustomerID
        Join Employees e on o.EmployeeID = e.EmployeeID
        Left Join Shippers s on o.ShipperID = s.ShipperID
        Where o.ShipperID is NULL;
        """

        error = "Orders without a matching ShipperID:"

        self.action.common_assertion(True, query, error)
    
    def test_orders_without_shipped_date(self):
        """
        Context: Every order should have a valid OrderDate date once it has been placed. Missing OrderDate values may indicate incomplete or unprocessed orders.
        Exercise: Find orders in the Orders table where the OrderDate is NULL.
        QA Angle: Ensure completeness of order fulfillment data — unshipped orders must be flagged for follow-up.
        """

        query = """
        Select
            o.OrderID, 
            c.CustomerName, 
            e.FirstName + ' ' + e.LastName as FullName
        From Orders o
        Join Customers c on o.CustomerID = c.CustomerID
        Join Employees e on o.EmployeeID = e.EmployeeID
        Where o.OrderDate is NULL;
        """

        error = "Orders without OrderDate:"

        self.action.common_assertion(True, query, error)