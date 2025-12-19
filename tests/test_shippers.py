# /test/test_shippers.py

from conftest import *

class TestShippers:

    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions

    def test_shipper_with_invalid_name(self):
        """
        Context: Every shipper record must have a valid company name.
        Exercise: Find rows in Shippers where ShipperName is NULL or empty.
        QA Angle: Ensure data completeness and prevent missing critical identifiers.
        """

        query = """
        Select ShipperID From Shippers
        Where ShipperName Is NULL or Trim(ShipperName) = '';
        """

        error = "Shippers with invalid name:"

        self.action.common_assertion(True, query, error) 

    def test_shippers_with_invalid_phone_numbers(self):
        """
        Context: Phone numbers must be properly populated for all shippers.
        Exercise: Identify shippers in Shippers with NULL or invalid Phone values (e.g., empty strings).
        QA Angle: Validate contact information integrity to ensure operational readiness.
        """

        query = """
        Select ShipperID, ShipperName, Phone From Shippers
        Where Phone Is NULL or Trim(Phone) = '';
        """

        error = "Shippers with invalid phone numbers:"

        self.action.common_assertion(True, query, error) 

    def test_duplicated_shipper_entries(self):
        """
        Context: Each shipper record must have a unique identifier to avoid duplication.
        Exercise: Find duplicate entries in Shippers where ShipperName and Phone are repeated across multiple ShipperIDs.
        QA Angle: Ensure data integrity by detecting duplicate shipper records that could cause confusion in logistics and reporting.
        """

        query = """
        Select
            ShipperName, 
            Phone, 
            Count(*) as DuplicateCount
        From Shippers
        Group By ShipperName, Phone
        Having Count(*) > 1;
        """

        error = "Duplicated shippper entries:"

        self.action.common_assertion(True, query, error) 

    def test_shippers_contribution(self):
        """
        Context: Distribution of orders among shippers should be balanced to avoid over-reliance on a single provider.
        Exercise: Calculate the percentage of orders handled by each shipper and flag any shipper handling more than 70% of all orders.
        QA Angle: Validate business rules around logistics diversity and risk management.
        """

        query = """
        With ShipperStats As (
            SELECT 
                ShipperName,
                (SELECT COUNT(*) FROM Orders o WHERE o.ShipperID = s.ShipperID) * 100.0 / 
                (SELECT COUNT(*) FROM Orders) AS Percentage
            FROM Shippers s
        )
        Select * From ShipperStats Where Percentage > 70
        """

        error = "Shipppers who handled over 70 persent of products:"

        self.action.common_assertion(True, query, error) 

    def test_identify_unactive_shippers(self):
        """
        Context: Shippers should be actively used in the system.
        Exercise: Identify shippers in Shippers that have never been referenced in Orders.
        QA Angle: Detect unused or stale shipper records to maintain a clean and relevant dataset.
        """

        query = """
        Select ShipperName, ShipperID From Shippers s
        Where Not Exists (Select * From Orders o Where o.ShipperID = s.ShipperID)
        """

        error = "Shipppers that have no ongoing orders:"

        self.action.common_assertion(True, query, error)
        
