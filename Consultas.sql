--Consultas

-- Para Customers
SELECT A.CustomerID, B.FirstName, B.LastName, A.AccountNumber, D.City
                    FROM AdventureWorks2022.Sales.Customer A
                    LEFT JOIN AdventureWorks2022.Person.Person B
                        ON A.CustomerID = B.BusinessEntityID
                    LEFT JOIN AdventureWorks2022.Person.BusinessEntityAddress C
                        ON A.CustomerID = C.BusinessEntityID
                    LEFT JOIN AdventureWorks2022.Person.Address D
                        ON C.AddressID = D.AddressID


-- Para Territories
SELECT A.TerritoryID, A.Name, B.CountryRegionCode FROM Sales.SalesTerritory A
LEFT JOIN Person.CountryRegion B
ON A.CountryRegionCode = B.CountryRegionCode	

-- Para Employees
SELECT A.BusinessEntityID, C.FirstName, C.LastName, B.HireDate, B.JobTitle
FROM Person.BusinessEntity A
LEFT JOIN HumanResources.Employee B
ON A.BusinessEntityID = B.BusinessEntityID
LEFT JOIN Person.Person C
ON B.BusinessEntityID = C.BusinessEntityID
WHERE C.PersonType = 'SP'

-- Para Products
SELECT A.ProductID, A.Name, C.ProductCategoryID, D.ProductModelID FROM Production.Product A
LEFT JOIN Production.ProductSubcategory B
ON A.ProductSubcategoryID = B.ProductSubcategoryID
LEFT JOIN Production.ProductCategory C
ON B.ProductCategoryID = C.ProductCategoryID
LEFT JOIN Production.ProductModel D
ON D.ProductModelID = A.ProductModelID

-- Para Dates
WITH FECHAS_UNICAS AS (
    SELECT DISTINCT OrderDate
    FROM Sales.SalesOrderHeader
)
SELECT ROW_NUMBER() OVER (ORDER BY OrderDate) AS DATE_ID, OrderDate, DATEPART(QUARTER, OrderDate) as Trimestre,
DATENAME(Month, OrderDate) as Nombre_Mes FROM FECHAS_UNICAS
ORDER BY OrderDate

-- Para OrderTypes
SELECT 
    DISTINCT CASE 
        WHEN OnlineOrderFlag = 0 THEN 'EN TIENDA'
        WHEN OnlineOrderFlag = 1 THEN 'EN LINEA'
    END AS TipoVenta
FROM Sales.SalesOrderHeader

-- REINICIAR IDENTITY SI BORRAS DATOS DE ORDERTYPES

DBCC CHECKIDENT ('dbo.OrderTypes', RESEED, 0)

-- Para FactSales
SSELECT
    A.SalesOrderDetailID AS SalesDetailID,
    B.SalesOrderID,
    A.ProductID,
    B.SalesPersonID AS EmployeeID,
    B.CustomerID,
    B.TerritoryID,
    D.DateID,
    B.OnlineOrderFlag + 1 AS OrderTypeID,
    A.OrderQty AS Quantity,
    A.UnitPrice,
    A.LineTotal AS Total
FROM
    AdventureWorks2022.Sales.SalesOrderDetail A
INNER JOIN
    AdventureWorks2022.Sales.SalesOrderHeader B
    ON A.SalesOrderID = B.SalesOrderID INNER JOIN (
        SELECT
            ROW_NUMBER() OVER(ORDER BY OrderDate) AS DateID,
            OrderDate
        FROM
            (SELECT DISTINCT OrderDate
             FROM AdventureWorks2022.Sales.SalesOrderHeader) AS X
    ) AS D
    ON B.OrderDate = D.OrderDate
ORDER BY
    SalesOrderID