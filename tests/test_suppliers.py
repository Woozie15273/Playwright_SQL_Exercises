# /test/test_suppliers.py

from conftest import *

class TestSuppliers:

    @pytest.fixture(autouse=True)
    def _initialize_page(self, sql_actions):
        self.action = sql_actions
    
    def test_suppliers_with_invalid_name(self):
        """
        Context: Every supplier must have a valid company name.
        Exercise: Find rows in Suppliers where SupplierName is NULL or empty.
        QA Angle: Ensure data completeness and prevent missing critical identifiers.
        """

        query = """
        Select SupplierID From Suppliers
        Where SupplierName Is NULL or Trim(SupplierName) = '';
        """

        error = "Suppliers with invalid name:"

        self.action.common_assertion(True, query, error) 

    def test_suppliers_with_invalid_phone_numbers(self):
        """
        Context: Contact information must be properly populated for suppliers.
        Exercise: Identify suppliers in Suppliers with NULL or invalid Phone values.
        QA Angle: Validate supplier contact integrity to ensure reliable communication channels.
        """

        query = """
        Select SupplierID, SupplierName, Phone From Suppliers
        Where Phone Is NULL or Trim(Phone) = '';
        """

        error = "Suppliers with invalid phone numbers:"

        self.action.common_assertion(True, query, error) 

    def test_duplicated_supplier_entries(self):
        """
        Context: Each supplier record must have a unique company name to avoid duplication.
        Exercise: Find duplicate entries in Suppliers where SupplierName is repeated across multiple SupplierIDs.
        QA Angle: Ensure data integrity by detecting duplicate supplier records that could cause confusion in procurement and reporting.
        """

        query = """
        Select
            SupplierName, 
            Count(SupplierID) As OccurrenceCount
        From Suppliers
        Group By SupplierName
        Having Count(SupplierID) > 1;
        """

        error = "Duplicate entries in Suppliers:"

        self.action.common_assertion(True, query, error)

    def test_supplier_without_listed_products(self):
        """
        Context: Suppliers should be actively contributing to the catalog.
        Exercise: Identify suppliers in Suppliers that have no products listed in Products.
        QA Angle: Detect inactive or stale supplier records to maintain a clean and relevant dataset.
        """

        query = """
        Select SupplierID, SupplierName From Suppliers S
        Where Not Exists (
            Select 1 
            From Products P 
            Where P.SupplierID = S.SupplierID
        );
        """

        error = "Suppliers that have no products listed in Products:"

        self.action.common_assertion(True, query, error)
 

    def test_suppliers_contribution(self):
        """
        Context: Supplier distribution should be balanced to avoid over-reliance on a single supplier.
        Exercise: Calculate the percentage of products provided by each supplier and flag any supplier contributing more than 60% of all products.
        QA Angle: To verify Risk Detection.
        """

        query = """
        Select 
            s.SupplierName,
            COUNT(p.SupplierID) AS Product_Count
        From Suppliers s
        Join Products p ON s.SupplierID = p.SupplierID
        Group By s.SupplierName
        Having Count(p.SupplierID) > (Select Count(*) From Products) * 0.6;
        """

        error = "Suppliers who contributed over 60 persent of products:"

        self.action.common_assertion(True, query, error) 

    