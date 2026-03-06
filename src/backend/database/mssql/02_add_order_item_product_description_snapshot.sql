-- Migration: Add product_description_snapshot to order_items
-- Run this on existing databases to support product description on BOH/Cashier order lines.
-- New installs: ensure 01_create_tables.sql includes this column or run this after.

USE MiniStore;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.columns
    WHERE object_id = OBJECT_ID(N'[dbo].[order_items]')
    AND name = 'product_description_snapshot'
)
BEGIN
    ALTER TABLE [dbo].[order_items]
    ADD [product_description_snapshot] NVARCHAR(MAX) NULL;
END
GO
