# /test/test_products.py

from conftest import *

class TestProducts:

    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_check_product_category_assignment(self, base_page):
        '''
        •	Context: Every product must belong to a category.
        •	Exercise: Query products in Products with CategoryID missing or invalid.
        •	QA Angle: Validate mandatory foreign key relationships.
        '''

        query = """
        SELECT p.ProductID, p.CategoryID
        FROM Products p
        LEFT JOIN Categories c
            ON p.CategoryID = c.CategoryID
        WHERE p.CategoryID IS NULL
        OR c.CategoryID IS NULL;  
        """

        error_details = "Products without a valid CategoryID:"

        self.action.common_assertion(True, query, error_details)

    def test_validate_supplier_product_relationship(self, base_page):
            '''
            •	Context: Every product must have a supplier.
            •	Exercise: Find products in Products with missing or invalid SupplierID.
            •	QA Angle: Ensure supplier linkage is consistent.
            '''

            query = """
            SELECT p.ProductID, p.SupplierID
            FROM Products p
            LEFT JOIN Suppliers s
                ON p.SupplierID = s.SupplierID
            WHERE p.SupplierID IS NULL
            OR s.SupplierID IS NULL;  
            """

            error_details = "Products without a valid SupplierID:"

            self.action.common_assertion(True, query, error_details)

    def test_identify_products_cheaper_than_average(self):
        """
        Context: Products must have consistent pricing relative to their category. For example, luxury categories should not contain unusually cheap products.
        Exercise: Identify products in Products whose Price is significantly lower than the average price of their CategoryID.
        QA Angle: Validate business rules around category-based pricing to detect anomalies or misclassified products.
        """

        query = """
        WITH CategoryMetrics AS (
            SELECT 
                CategoryID, 
                AVG(Price) AS AvgPrice
            FROM Products
            GROUP BY CategoryID
        )
        SELECT 
            p.ProductName,
            p.ProductID, 
            p.CategoryID, 
            p.Price, 
            m.AvgPrice
        FROM Products p
        JOIN CategoryMetrics m ON p.CategoryID = m.CategoryID
        WHERE p.Price < (m.AvgPrice * 0.50);
        """

        error = "Products that are more than 50 percent cheaper than others in the same category:"

        self.action.common_assertion(True, query, error)

    def test_products_not_being_ordered(self):
        '''
        Context: Only active, relevant products should remain in the catalog; products with no demand should be flagged.
        Exercise: Find products in Products that never appear in OrderDetails (no matching ProductID), indicating they have never been ordered.
        QA Angle: Detect stale or misconfigured catalog entries and enforce product lifecycle management.
        '''

        query = """
        Select p.ProductName, p.ProductID From Products p
        Where Not Exists (Select od.ProductID From OrderDetails od Where p.ProductID = od.ProductID);
        """

        error = "Products that have no OrderDetails entry:"

        self.action.common_assertion(True, query, error)
                
    
    def test_duplicate_prod_entries(self):         
        '''
        Context: Product naming and pricing must be consistent to avoid duplicate SKUs and customer confusion.
        Exercise: Identify duplicate ProductName entries within the same SupplierID or CategoryID in Products, especially where duplicates have different Price values.
        QA Angle: Prevent data quality issues by detecting duplicate products and pricing conflicts that can break search, reporting, and order accuracy.
        '''

        query = """
        SELECT 
            ProductName, 
            ProductID,
            SupplierID, 
            CategoryID, 
            Price
        FROM (
            SELECT 
                ProductID, 
                ProductName, 
                SupplierID, 
                CategoryID, 
                Price,
                COUNT(*) OVER (PARTITION BY ProductName, SupplierID) as NameSupplierCount
            FROM Products
        ) as Sub
        WHERE NameSupplierCount > 1
        ORDER BY ProductName, SupplierID;
        """

        error = "Duplicated ProductName entries:"

        self.action.common_assertion(True, query, error)