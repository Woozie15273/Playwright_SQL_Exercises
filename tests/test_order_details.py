# /test/test_order_details.py

from conftest import *

class TestOrderDetails:
    
    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_product_order_linkage(self):
        """
        Context: Every OrderDetails record should reference a valid product.
        Exercise: Find order details that reference a ProductID not present in the Products table.
        QA Angle: Ensures referential integrity between OrderDetails and Products.
        
        OrderDetails -> OrderDetailID, OrderID, ProductID
        Products -> ProductID
        """

        query = """
        Select od.OrderDetailID, od.OrderID From OrderDetails od
        Left Join Products p on od.ProductID = p.ProductID
        Where p.ProductID is Null;
        """

        error = "OrderDetails that do not have a corresponding ProductID in the Products table:"

        self.action.common_assertion(True, query, error)

    def test_flaw_quantites(self):
        '''
        Context: OrderDetails should always have positive quantities.
        Exercise: Identify order details with Quantity ≤ 0.
        QA Angle: Catches invalid or corrupted transactional data.
        '''

        query = """
        Select 
            OrderDetailID, 
            OrderID, 
            Quantity
        From OrderDetails
        Where Quantity <= 0;
        """

        error = "order details with Quantity ≤ 0:"

        self.action.common_assertion(True, query, error)
    
    def test_duplicate_prod_entries_per_order(self):
        """
        Context: Each product should appear only once per order in OrderDetails.
        Exercise: Find orders that contain the same ProductID listed multiple times in OrderDetails.
        QA Angle: Identifies duplicate line items, ensuring uniqueness and preventing inflated totals.
        """

        query = """
        Select 
            OrderID,
            ProductID,
            Count(*) as Occurrences
        From OrderDetails
        Group by OrderID, ProductID
        Having Count(*) > 1;
        """

        error = "Orders that contain the same ProductID listed multiple times in OrderDetails:"

        self.action.common_assertion(True, query, error)
    
    def test_quantity_unitprice_consistency(self):
        """
        Context: OrderDetails should not contain unusually high or low values that break business rules.
        Exercise: List order details where Quantity is excessively high (e.g., > 100) or UnitPrice is unreasonably low (e.g., < 1).
        QA Angle: Detects potential data entry errors or unrealistic values in transactional records.
        """

        query = """
        Select 
            od.OrderDetailID,
            od.OrderID,
            od.ProductID,
            od.Quantity,
            p.Price
        From OrderDetails od
        Join Products p on od.ProductID = p.ProductID
        Where od.Quantity > 100 OR p.Price < 1; 
        """

        error = "OrderDetails that include abnormal values:"

        self.action.common_assertion(True, query, error)

    def test_orders_without_product_variety(self):
        """
        Context: Orders should typically contain more than one type of product.
        Exercise: Find orders in OrderDetails that contain only a single distinct ProductID.
        QA Angle: Identifies orders lacking product variety, testing completeness of order composition and catching potential anomalies.

        OrderDetails -> OrderDetailID, OrderID, ProductID
        Products -> ProductID, CategoryID
        """

        query = """
        Select 
            OrderID, 
            Count(Distinct ProductID) as DistinctProductCount 
        From OrderDetails
        Group by OrderID
        Having Count(Distinct ProductID) = 1;
        """

        error = "Orders that contain only a single distinct ProductID:"

        self.action.common_assertion(True, query, error)
