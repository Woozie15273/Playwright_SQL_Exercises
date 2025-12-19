# Automated SQL Query Suite with Playwright

This suite ensures robust validation of SQL queries across **8 core tables** in the [W3Schools Try-SQL Editor](https://www.w3schools.com/sql/trysql.asp?filename=trysql_editor). 

It is designed to:  
- Detect anomalies (missing references, invalid data, duplicates).  
- Validate business logic (distribution, percentages, averages).  
- Provide a structured QA angle for SQL learning and testing.  

### Prerequisites
- Python **3.14.0**
- Playwright **Latest**

---

## File Structure

- **`/utils/context_manager`** → Browser setup  
- **`/pages/base_page`** → Navigation to Try-SQL Editor, query execution, and other actions  
- **`/tests`** → Error screening and validation of query outputs

---

## Usage

- In the corresponding test class, create new test case
- Write a SQL query and customizable error message
- Send in through **`self.action.common_assertion()`**. If the query expects a result of empty table, set the bool to TRUE, otherwise FALSE.
- If customized assertion is needed, functions in base_page can be called by **`self.action.base_page`**, or add new functions in QueryActions class of conftest.py
- Execute the test case and observe the result

---

## Query Exercises

- **Total Queries:** 40  
- **Coverage:** 5 queries each for 8 tables  
- **Format:** Each query is designed with *Context, Exercise, and QA Angle*  

### Categories
1. Query categories in Categories with no products in Products.  
2. Find categories that contain products with no supplier assigned.  
3. Identify categories whose products have never appeared in any order.  
4. Find categories where at least one product’s unit price is more than double the category’s average price.  
5. List categories with fewer than 3 products or more than 50 products.  

### Customers
1. Find customers in `Customers` who do not appear in `Orders`.  
2. Identify duplicate names and addresses in `Customers`.  
3. Count orders grouped by `Customers.Country`.  
4. Identify records in `Customers` where `CustomerName`, `ContactName`, or `Country` fields are `NULL` or empty.  
5. Find customers in `Customers` with no assigned representative or more than one.  

### Employees
1. Find employees in `Employees` who have never been assigned to any order.  
2. List employees in `Employees` who handled orders for only a single distinct customer.  
3. Identify employees in `Employees` who processed fewer than 5 total orders.  
4. Find employees in `Employees` who processed orders involving products from only one category.  
5. Find employees in `Employees` who have not processed any orders in the last 12 months.  

### OrderDetails
1. Find order details in `OrderDetails` that reference a `ProductID` not present in `Products`.  
2. Identify order details in `OrderDetails` with `Quantity ≤ 0`.  
3. Find orders in `OrderDetails` that contain the same `ProductID` listed multiple times.  
4. List order details in `OrderDetails` where `Quantity > 100` or `UnitPrice < 1`.  
5. Find orders in `OrderDetails` that contain only a single distinct `ProductID`.  

### Orders
1. Find orders in `Orders` with no matching `EmployeeID` in `Employees`.  
2. Identify orders in `Orders` that do not have entries in `OrderDetails`.  
3. Find orders in `Orders` with no matching `CustomerID` in `Customers`.  
4. Identify orders in `Orders` with no matching `ShipVia` in `Shippers`.  
5. Find orders in `Orders` where `ShippedDate` is `NULL`.  

### Products
1. Identify products in `Products` whose `Price` is significantly lower than the average price of their `CategoryID`.  
2. Find products in `Products` that never appear in `OrderDetails` (no matching `ProductID`).  
3. Identify duplicate `ProductName` entries within the same `SupplierID` or `CategoryID` in `Products`, especially where duplicates have different `Price` values.  
4. Find products in `Products` with missing or invalid `SupplierID`.  
5. Find products in `Products` with missing or invalid `CategoryID`.  

### Shippers
1. Find rows in `Shippers` where `ShipperName` is `NULL` or empty.  
2. Identify shippers in `Shippers` with `NULL` or invalid `Phone` values.  
3. Find duplicate entries in `Shippers` where `ShipperName` and `Phone` repeat across multiple `ShipperIDs`.  
4. Identify shippers in `Shippers` that have never been referenced in `Orders`.  
5. Calculate the percentage of orders handled by each shipper in `Shippers` and flag any handling more than 70% of all orders.  

### Suppliers
1. Find rows in `Suppliers` where `SupplierName` is `NULL` or empty.  
2. Identify suppliers in `Suppliers` with `NULL` or invalid `Phone` values.  
3. Find duplicate entries in `Suppliers` where `SupplierName` repeats across multiple `SupplierIDs`.  
4. Identify suppliers in `Suppliers` that have no products listed in `Products`.  
5. Calculate the percentage of products provided by each supplier in `Suppliers` and flag any contributing more than 60% of all products.  

---


