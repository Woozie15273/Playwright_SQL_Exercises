# /test/test_categories.py

from conftest import *

class TestCategories:
    
    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_validate_category_coverage(self):
        '''
        •	Context: Ensure all categories have at least one product.
        •	Exercise: Query categories in Categories with no products in Products.
        •	QA Angle: Detect unused categories and test completeness.
        '''

        query = """
        SELECT CategoryID FROM Categories c
        WHERE NOT EXISTS (SELECT CategoryID FROM Products p WHERE c.CategoryID = p.CategoryID);
        """

        error_details = "Category that doesn't have any product in Products:"

        self.action.common_assertion(True, query, error_details)
    
    def test_validate_category_product_supplier_relationship(self):
        '''
        •	Context: Every product in a category should have a valid supplier.
        •	Exercise: Find categories that contain products with no supplier assigned.
        •	QA Angle: Ensures relational integrity between Categories → Products → Suppliers.
        '''

        query = """
        SELECT DISTINCT 
            c.CategoryName,
            c.CategoryID 
        FROM Categories c
        JOIN Products p ON c.CategoryID = p.CategoryID
        WHERE p.SupplierID IS NULL;
        """

        error_details = "Categories that contain products with no supplier assigned:"

        self.action.common_assertion(True, query, error_details)

        
    def test_check_category_coverage_in_orders(self):
        '''
        •   Context: Verify that categories are represented in customer orders.
        •   Exercise: Identify categories whose products have never appeared in any order.
        •   QA Angle: Detects categories that exist but are not commercially relevant, testing business usage completeness.
        '''

        query = """
        SELECT 
            c.CategoryName,
            c.CategoryID
        FROM Categories c
        WHERE NOT EXISTS (
            SELECT 1 
            FROM Products p
            JOIN OrderDetails od ON p.ProductID = od.ProductID
            WHERE p.CategoryID = c.CategoryID
        );
        """

        error_details = "The categories that do not represent in any order:"

        self.action.common_assertion(True, query, error_details)

    
    def test_detect_category_price_outliners(self):
        '''
        •   Context: Ensure category pricing is consistent and within expected ranges.
        •   Exercise: Find categories where at least one product’s unit price is more than double the category’s average price.
        •   QA Angle: Identifies potential data quality issues or anomalies in product pricing within categories.
        '''

        query = """
        SELECT DISTINCT
            CategoryName,
            CategoryAvgPrice
        FROM (
            SELECT 
                c.CategoryName,
                p.Price,
                AVG(p.Price) OVER(PARTITION BY p.CategoryID) AS CategoryAvgPrice
            FROM Categories c
            JOIN Products p ON c.CategoryID = p.CategoryID
        ) PriceAnalysis
        WHERE Price > (2 * CategoryAvgPrice);
        """

        error_details = "The categories that have products out of expected price ranges:"

        self.action.common_assertion(True, query, error_details)
        
    def test_validate_category_product_count_distribution(self):
        '''
        •   Context: Ensure categories are balanced and not overloaded or underrepresented.
        •   Exercise: List categories with fewer than 3 products or more than 50 products.
        •   QA Angle: Detects underpopulated categories (possible data gaps) and overpopulated ones (potential misclassification or imbalance).
        '''

        query = """
        SELECT 
            c.CategoryName, 
            COUNT(p.ProductID) AS ProductCount
        FROM Categories c
        LEFT JOIN Products p ON c.CategoryID = p.CategoryID
        GROUP BY c.CategoryID, c.CategoryName
        HAVING COUNT(p.ProductID) < 3 OR COUNT(p.ProductID) > 50;
        """

        error_details = "The categories that have less than 3 products or more than 50 products:"

        self.action.common_assertion(True, query, error_details)

    