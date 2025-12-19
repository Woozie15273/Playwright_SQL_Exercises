# /test/test_employees.py

from conftest import *

class TestEmployees:
    
    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_employees_without_orders(self):
        '''
        Context: Ensure every employee has processed at least one order.
        Exercise: Find employees who have never been assigned to any order.
        QA Angle: Identifies unused or inactive employee records, testing completeness of employee–order linkage.
        '''

        query = """
        Select e.FirstName + ' ' + e.LastName as FullName, e.EmployeeID From Employees e
        Where Not Exists (
            Select 1 From Orders o
            Where e.EmployeeID = o.EmployeeID
        )
        """
        
        error_details = "Employees without any ongoing order:"
        
        self.action.common_assertion(True, query, error_details)
    
    def test_employee_customer_coverage(self):
        """
        Context: Employees should serve multiple customers, not just one.
        Exercise: List employees who have handled orders for only a single distinct customer.
        QA Angle: Detects potential workload imbalance or data anomalies in employee–customer assignments.
        """

        query = """
        Select
            e.FirstName + ' ' + e.LastName as FullName,
            MIN(o.CustomerID) as TheSingleCustomerID
        From Employees e
        Join Orders o on e.EmployeeID = o.EmployeeID
        Group By e.EmployeeID, e.FirstName, e.LastName
        Having Count(Distinct o.CustomerID) = 1;
        """
        
        error_details = "Employees who serve only one customer:"

        self.action.common_assertion(True, query, error_details)
     
    def test_employee_order_volume(self):
        """     
        Context: Employees should maintain a reasonable workload.
        Exercise: Identify employees who have processed fewer than 5 total orders.
        QA Angle: Detects underutilized employees or possible data gaps in order assignment.
        """

        query = """
        Select 
            e.FirstName + ' ' + e.LastName as FullName,
            e.EmployeeID,
            Count(o.OrderID) as TotalOrder
        From Employees e
        Left Join Orders o on e.EmployeeID = o.EmployeeID
        Group By e.EmployeeID, e.FirstName, e.LastName
        Having Count(o.OrderID) < 5;
        """
        
        error_details = "Employees who have processed fewer than 5 total orders:"

        self.action.common_assertion(True, query, error_details)

    def test_employee_category_diversity(self):
        """
        Context: Employees are expected to handle orders across multiple product categories.
        Exercise: Find employees who have processed orders involving products from only one category.
        QA Angle: Ensures employees are not restricted to a single category, testing diversity of sales coverage.
        """

        query = """
        Select 
            e.FirstName + ' ' + e.LastName as FullName,
            e.EmployeeID,
            Count(Distinct p.CategoryID) as ServingCategories
        From Employees e
        Left Join Orders o on e.EmployeeID = o.EmployeeID
        Left Join OrderDetails od on o.OrderID = od.OrderID
        Left Join Products p on od.ProductID = p.ProductID 
        Group By e.EmployeeID, e.FirstName, e.LastName
        Having Count(Distinct p.CategoryID) = 1;
        """
        
        error_details = "Employees who have processed orders from only one category:"

        self.action.common_assertion(True, query, error_details)
    
    def test_employee_without_recent_activity(self):
        """
        Context: Ensure employees are actively processing orders in the current business period.
        Exercise: Find employees who have not processed any orders in the last 12 months.
        QA Angle: Highlights inactive employees, testing timeliness of employee–order data and ensuring workforce activity is up to date.
        """

        query = """
        Select 
            e.FirstName + ' ' + e.LastName as FullName,
            e.EmployeeID
        From Employees e
        Where Not Exists (
            Select 1 From Orders o
            Where e.EmployeeID = o.EmployeeID
            AND o.OrderDate >= '1997-01-01' 
            AND o.OrderDate <= '1997-12-31'
        )
        """
       
        error_details = "Employees who has no order in Year 1997:"

        self.action.common_assertion(True, query, error_details)

        