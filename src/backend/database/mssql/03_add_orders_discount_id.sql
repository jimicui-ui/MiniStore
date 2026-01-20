-- Migration: Add discount_id to orders for pre-fill in Edit order (§10.1.3)
-- Run after 01_create_tables.sql and 02_seed_data.sql
IF NOT EXISTS (
    SELECT 1 FROM sys.columns c
    JOIN sys.tables t ON c.object_id = t.object_id
    WHERE t.name = 'orders' AND c.name = 'discount_id'
)
BEGIN
    ALTER TABLE [dbo].[orders] ADD [discount_id] INT NULL;
    IF EXISTS (SELECT 1 FROM sys.tables WHERE name = 'discounts')
        ALTER TABLE [dbo].[orders] ADD CONSTRAINT [FK_orders_discount_id]
            FOREIGN KEY ([discount_id]) REFERENCES [dbo].[discounts]([id]) ON DELETE NO ACTION;
    CREATE INDEX [IX_orders_discount_id] ON [dbo].[orders]([discount_id]);
END
GO
