CREATE DATABASE DW_AdventureWorks;

USE DW_AdventureWorks;

CREATE TABLE Categories (
    CategoryID INT PRIMARY KEY,
    CategoryName NVARCHAR(50) NOT NULL,
);

CREATE TABLE CountryRegions (
    CountryRegionCode NVARCHAR(3) PRIMARY KEY,
    CountryName NVARCHAR(50) NOT NULL,
);

CREATE TABLE Products (
    ProductID INT PRIMARY KEY,
    NombreProducto NVARCHAR(200) NOT NULL,
    CategoryID INT,
	ModelID INT,
	FOREIGN KEY (CategoryID) REFERENCES Categories(CategoryID)
);

CREATE TABLE Employees (
    EmployeeID INT PRIMARY KEY,
    EmployeeFullName NVARCHAR(152) NOT NULL,
    HireDate NVARCHAR(100),
    JobTitle NVARCHAR(100)
);

CREATE TABLE Customers (
    CustomerID INT PRIMARY KEY,
    CustomerFullName NVARCHAR(200) NOT NULL,
    AccountNumber VARCHAR(10),
    City NVARCHAR(30)
);

CREATE TABLE Territories (
    TerritoryID INT PRIMARY KEY,
    TerritoryName NVARCHAR(50) NOT NULL,
    CountryRegionCode NVARCHAR(3) NOT NULL,
	FOREIGN KEY (CountryRegionCode) REFERENCES CountryRegions(CountryRegionCode)
);

CREATE TABLE Dates (
    DateID INT PRIMARY KEY,
    DateOrder DATE,
    YearOrder INT,
    MonthOrder INT,
    MonthNameOrder NVARCHAR(25),
    QuarterOrder INT
);

CREATE TABLE OrderTypes (
    OrderTypeID INT IDENTITY(1,1) PRIMARY KEY,
    OrderType NVARCHAR(50)
);

CREATE TABLE FactSales (
    SaleDetailID INT PRIMARY KEY,
    SalesOrderID INT,
    ProductID INT,
    EmployeeID INT,
    CustomerID INT,
    TerritoryID INT,
    DateID INT,
    OrderTypeID INT,
    Quantity INT,
    UnitPrice DECIMAL(18,2),
    Total DECIMAL(18,4),

    FOREIGN KEY (ProductID) REFERENCES Products(ProductID),
    FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID),
    FOREIGN KEY (CustomerID) REFERENCES Customers(CustomerID),
    FOREIGN KEY (TerritoryID) REFERENCES Territories(TerritoryID),
    FOREIGN KEY (DateID) REFERENCES Dates(DateID),
    FOREIGN KEY (OrderTypeID) REFERENCES OrderTypes(OrderTypeID)
);