-- MiniStore Database Recreation Script - MSSQL
-- This script drops and recreates the MiniStore database
-- WARNING: This will delete all existing data!
--
-- Usage:
--   sqlcmd -S localhost,1433 -U sa -P Admin123 -i recreate_database.sql
--
-- Or execute in SQL Server Management Studio (SSMS)

-- =============================================
-- Step 1: Drop existing database if it exists
-- =============================================
USE master;
GO

IF EXISTS (SELECT name FROM sys.databases WHERE name = 'MiniStore')
BEGIN
    -- Close all connections to the database
    ALTER DATABASE MiniStore SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE MiniStore;
    PRINT 'Database MiniStore dropped successfully.';
END
ELSE
BEGIN
    PRINT 'Database MiniStore does not exist.';
END
GO

-- =============================================
-- Step 2: Create new database
-- =============================================
CREATE DATABASE MiniStore;
GO

PRINT 'Database MiniStore created successfully.';
GO
