-- MiniStore Database Schema - MSSQL
-- Version: 1.0 (Development)
-- Description: Initial table creation script for MiniStore Standard version
-- 
-- Database Connection (Development):
--   Server: localhost:1433
--   Database: MiniStore
--   Username: sa
--   Password: Admin123
--   Connection String: mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server
--
-- Run this script to create all required tables for the MiniStore system.
-- Make sure you are connected to the MiniStore database before running.
--
-- Usage:
--   sqlcmd -S localhost,1433 -U sa -P Admin123 -d MiniStore -i 01_create_tables.sql
--   Or use SQL Server Management Studio (SSMS) to execute this script

USE MiniStore;
GO

-- =============================================
-- 1. STORES
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[stores]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[stores] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [name] NVARCHAR(255) NOT NULL,
        [timezone] NVARCHAR(50) NOT NULL DEFAULT 'UTC',
        [currency] NVARCHAR(10) NOT NULL DEFAULT 'USD',
        [tax_rate] DECIMAL(5,4) NOT NULL DEFAULT 0.0000,
        [is_open] BIT NOT NULL DEFAULT 1,
        [default_language] NVARCHAR(10) NOT NULL DEFAULT 'en',
        [supported_languages] NVARCHAR(MAX) NULL, -- JSON array: ['en', 'fr', 'zh']
        [receipt_printer_width] INT NULL, -- 58, 80, or 112 (mm)
        [address] NVARCHAR(500) NULL,
        [phone] NVARCHAR(50) NULL,
        [email] NVARCHAR(255) NULL,
        [icon_url] NVARCHAR(500) NULL,
        [logo_url] NVARCHAR(500) NULL,
        [background_image_url] NVARCHAR(500) NULL,
        [theme_primary_color] NVARCHAR(7) NULL, -- Hex color code
        [theme_secondary_color] NVARCHAR(7) NULL,
        [theme_text_color] NVARCHAR(7) NULL,
        [theme_font_family] NVARCHAR(100) NULL,
        [theme_font_size] NVARCHAR(20) NULL, -- small/medium/large
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE()
    );
    
    CREATE INDEX [IX_stores_name] ON [dbo].[stores]([name]);
END
GO

-- =============================================
-- 2. STORE HOURS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[store_hours]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[store_hours] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [day_of_week] INT NOT NULL, -- 0=Monday, 6=Sunday
        [open_time] TIME NULL,
        [close_time] TIME NULL,
        [is_closed] BIT NOT NULL DEFAULT 0,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        UNIQUE ([store_id], [day_of_week])
    );
    
    CREATE INDEX [IX_store_hours_store_id] ON [dbo].[store_hours]([store_id]);
END
GO

-- =============================================
-- 3. DINING TABLES
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[dining_tables]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[dining_tables] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [name_or_number] NVARCHAR(100) NOT NULL,
        [area] NVARCHAR(100) NULL,
        [capacity] INT NULL,
        [is_active] BIT NOT NULL DEFAULT 1,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE
    );
    
    CREATE INDEX [IX_dining_tables_store_id] ON [dbo].[dining_tables]([store_id]);
    CREATE INDEX [IX_dining_tables_is_active] ON [dbo].[dining_tables]([is_active]);
END
GO

-- =============================================
-- 4. TABLE QR CODES
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[table_qr_codes]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[table_qr_codes] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [table_id] INT NULL,
        [code] NVARCHAR(100) NOT NULL UNIQUE,
        [is_active] BIT NOT NULL DEFAULT 1,
        [rotates_at] DATETIME2 NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([table_id]) REFERENCES [dbo].[dining_tables]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_table_qr_codes_code] ON [dbo].[table_qr_codes]([code]);
    CREATE INDEX [IX_table_qr_codes_store_id] ON [dbo].[table_qr_codes]([store_id]);
END
GO

-- =============================================
-- 5. ROLES
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[roles]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[roles] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [name] NVARCHAR(50) NOT NULL, -- Admin, Cashier, BackOfHouseStaff
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        UNIQUE ([store_id], [name])
    );
    
    CREATE INDEX [IX_roles_store_id] ON [dbo].[roles]([store_id]);
END
GO

-- =============================================
-- 6. USERS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[users]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[users] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [email] NVARCHAR(255) NOT NULL,
        [display_name] NVARCHAR(255) NOT NULL,
        [password_hash] NVARCHAR(255) NULL, -- For local auth
        [status] NVARCHAR(20) NOT NULL DEFAULT 'active', -- active/disabled
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        UNIQUE ([store_id], [email])
    );
    
    CREATE INDEX [IX_users_store_id] ON [dbo].[users]([store_id]);
    CREATE INDEX [IX_users_email] ON [dbo].[users]([email]);
END
GO

-- =============================================
-- 7. USER ROLES (Many-to-Many)
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[user_roles]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[user_roles] (
        [user_id] INT NOT NULL,
        [role_id] INT NOT NULL,
        PRIMARY KEY ([user_id], [role_id]),
        FOREIGN KEY ([user_id]) REFERENCES [dbo].[users]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([role_id]) REFERENCES [dbo].[roles]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_user_roles_user_id] ON [dbo].[user_roles]([user_id]);
    CREATE INDEX [IX_user_roles_role_id] ON [dbo].[user_roles]([role_id]);
END
GO

-- =============================================
-- 8. CATEGORIES
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[categories]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[categories] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [name] NVARCHAR(255) NOT NULL,
        [sort_order] INT NOT NULL DEFAULT 0,
        [is_active] BIT NOT NULL DEFAULT 1,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE
    );
    
    CREATE INDEX [IX_categories_store_id] ON [dbo].[categories]([store_id]);
    CREATE INDEX [IX_categories_sort_order] ON [dbo].[categories]([sort_order]);
END
GO

-- =============================================
-- 9. CATEGORY TRANSLATIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[category_translations]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[category_translations] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [category_id] INT NOT NULL,
        [language_code] NVARCHAR(10) NOT NULL, -- en, fr, zh
        [name] NVARCHAR(255) NOT NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([category_id]) REFERENCES [dbo].[categories]([id]) ON DELETE NO ACTION,
        UNIQUE ([category_id], [language_code])
    );
    
    CREATE INDEX [IX_category_translations_category_id] ON [dbo].[category_translations]([category_id]);
    CREATE INDEX [IX_category_translations_language] ON [dbo].[category_translations]([language_code]);
END
GO

-- =============================================
-- 10. PRODUCTS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[products]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[products] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [category_id] INT NULL,
        [sku] NVARCHAR(100) NULL,
        [name] NVARCHAR(255) NOT NULL,
        [description] NVARCHAR(MAX) NULL,
        [base_price] DECIMAL(10,2) NOT NULL,
        [is_active] BIT NOT NULL DEFAULT 1,
        [image_url] NVARCHAR(500) NOT NULL, -- Required for customer-facing products
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([category_id]) REFERENCES [dbo].[categories]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_products_store_id] ON [dbo].[products]([store_id]);
    CREATE INDEX [IX_products_category_id] ON [dbo].[products]([category_id]);
    CREATE INDEX [IX_products_sku] ON [dbo].[products]([sku]);
END
GO

-- =============================================
-- 11. PRODUCT TRANSLATIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[product_translations]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[product_translations] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [product_id] INT NOT NULL,
        [language_code] NVARCHAR(10) NOT NULL, -- en, fr, zh
        [name] NVARCHAR(255) NOT NULL,
        [description] NVARCHAR(MAX) NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([product_id]) REFERENCES [dbo].[products]([id]) ON DELETE NO ACTION,
        UNIQUE ([product_id], [language_code])
    );
    
    CREATE INDEX [IX_product_translations_product_id] ON [dbo].[product_translations]([product_id]);
    CREATE INDEX [IX_product_translations_language] ON [dbo].[product_translations]([language_code]);
END
GO

-- =============================================
-- 12. PRODUCT OPTIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[product_options]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[product_options] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [product_id] INT NOT NULL,
        [name] NVARCHAR(255) NOT NULL,
        [selection_type] NVARCHAR(20) NOT NULL, -- single/multi
        [is_required] BIT NOT NULL DEFAULT 0,
        [min_select] INT NOT NULL DEFAULT 0,
        [max_select] INT NULL,
        [sort_order] INT NOT NULL DEFAULT 0,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([product_id]) REFERENCES [dbo].[products]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_product_options_product_id] ON [dbo].[product_options]([product_id]);
END
GO

-- =============================================
-- 13. PRODUCT OPTION TRANSLATIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[product_option_translations]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[product_option_translations] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [option_id] INT NOT NULL,
        [language_code] NVARCHAR(10) NOT NULL, -- en, fr, zh
        [name] NVARCHAR(255) NOT NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([option_id]) REFERENCES [dbo].[product_options]([id]) ON DELETE NO ACTION,
        UNIQUE ([option_id], [language_code])
    );
    
    CREATE INDEX [IX_product_option_translations_option_id] ON [dbo].[product_option_translations]([option_id]);
END
GO

-- =============================================
-- 14. PRODUCT OPTION VALUES
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[product_option_values]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[product_option_values] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [option_id] INT NOT NULL,
        [name] NVARCHAR(255) NOT NULL,
        [price_delta] DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        [is_active] BIT NOT NULL DEFAULT 1,
        [sort_order] INT NOT NULL DEFAULT 0,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([option_id]) REFERENCES [dbo].[product_options]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_product_option_values_option_id] ON [dbo].[product_option_values]([option_id]);
END
GO

-- =============================================
-- 15. PRODUCT OPTION VALUE TRANSLATIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[product_option_value_translations]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[product_option_value_translations] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [value_id] INT NOT NULL,
        [language_code] NVARCHAR(10) NOT NULL, -- en, fr, zh
        [name] NVARCHAR(255) NOT NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([value_id]) REFERENCES [dbo].[product_option_values]([id]) ON DELETE NO ACTION,
        UNIQUE ([value_id], [language_code])
    );
    
    CREATE INDEX [IX_product_option_value_translations_value_id] ON [dbo].[product_option_value_translations]([value_id]);
END
GO

-- =============================================
-- 16. DISCOUNTS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[discounts]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[discounts] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [name] NVARCHAR(255) NOT NULL,
        [type] NVARCHAR(20) NOT NULL, -- percent/fixed
        [value] DECIMAL(10,2) NOT NULL,
        [is_active] BIT NOT NULL DEFAULT 1,
        [start_at] DATETIME2 NULL,
        [end_at] DATETIME2 NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE
    );
    
    CREATE INDEX [IX_discounts_store_id] ON [dbo].[discounts]([store_id]);
    CREATE INDEX [IX_discounts_is_active] ON [dbo].[discounts]([is_active]);
END
GO

-- =============================================
-- 17. DISCOUNT TRANSLATIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[discount_translations]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[discount_translations] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [discount_id] INT NOT NULL,
        [language_code] NVARCHAR(10) NOT NULL, -- en, fr, zh
        [name] NVARCHAR(255) NOT NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([discount_id]) REFERENCES [dbo].[discounts]([id]) ON DELETE NO ACTION,
        UNIQUE ([discount_id], [language_code])
    );
    
    CREATE INDEX [IX_discount_translations_discount_id] ON [dbo].[discount_translations]([discount_id]);
END
GO

-- =============================================
-- 18. DISCOUNT TARGETS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[discount_targets]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[discount_targets] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [discount_id] INT NOT NULL,
        [target_type] NVARCHAR(20) NOT NULL, -- product/category/order
        [target_id] INT NULL, -- NULL for order-wide discounts
        FOREIGN KEY ([discount_id]) REFERENCES [dbo].[discounts]([id]) ON DELETE CASCADE
    );
    
    CREATE INDEX [IX_discount_targets_discount_id] ON [dbo].[discount_targets]([discount_id]);
END
GO

-- =============================================
-- 19. UI LABEL TRANSLATIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[ui_label_translations]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[ui_label_translations] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [label_key] NVARCHAR(255) NOT NULL, -- e.g., 'button.add_to_cart', 'label.total'
        [language_code] NVARCHAR(10) NOT NULL, -- en, fr, zh
        [label_value] NVARCHAR(500) NOT NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        UNIQUE ([store_id], [label_key], [language_code])
    );
    
    CREATE INDEX [IX_ui_label_translations_store_language] ON [dbo].[ui_label_translations]([store_id], [language_code]);
END
GO

-- =============================================
-- 20. ORDERS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[orders]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[orders] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [order_number] NVARCHAR(50) NOT NULL UNIQUE,
        [source] NVARCHAR(20) NOT NULL, -- customer/cashier
        [order_type] NVARCHAR(20) NOT NULL, -- pickup/takeaway/dine-in/walk-in
        [status] NVARCHAR(20) NOT NULL DEFAULT 'New', -- New, Preparing, Pending for Bill, Paid, Completed, Cancelled
        [table_id] INT NULL,
        [customer_name] NVARCHAR(255) NULL,
        [customer_phone] NVARCHAR(50) NULL,
        [customer_email] NVARCHAR(255) NULL,
        [notes] NVARCHAR(MAX) NULL,
        [subtotal_amount] DECIMAL(10,2) NOT NULL,
        [discount_amount] DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        [tax_amount] DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        [total_amount] DECIMAL(10,2) NOT NULL,
        [promised_ready_at] DATETIME2 NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([table_id]) REFERENCES [dbo].[dining_tables]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_orders_store_id] ON [dbo].[orders]([store_id]);
    CREATE INDEX [IX_orders_order_number] ON [dbo].[orders]([order_number]);
    CREATE INDEX [IX_orders_status] ON [dbo].[orders]([status]);
    CREATE INDEX [IX_orders_created_at] ON [dbo].[orders]([created_at]);
END
GO

-- =============================================
-- 21. ORDER ITEMS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[order_items]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[order_items] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [order_id] INT NOT NULL,
        [product_id] INT NOT NULL,
        [product_name_snapshot] NVARCHAR(255) NOT NULL,
        [product_description_snapshot] NVARCHAR(MAX) NULL,
        [unit_price] DECIMAL(10,2) NOT NULL,
        [quantity] INT NOT NULL DEFAULT 1,
        [line_subtotal] DECIMAL(10,2) NOT NULL,
        [line_discount] DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        [line_tax] DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        [line_total] DECIMAL(10,2) NOT NULL,
        [notes] NVARCHAR(MAX) NULL,
        [prep_station] NVARCHAR(100) NULL, -- e.g., kitchen/bar
        [status] NVARCHAR(20) NOT NULL DEFAULT 'pending', -- pending/start_making/item_done/ready_for_pickup
        [started_at] DATETIME2 NULL,
        [completed_at] DATETIME2 NULL,
        [ready_at] DATETIME2 NULL,
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([order_id]) REFERENCES [dbo].[orders]([id]) ON DELETE NO ACTION,
        FOREIGN KEY ([product_id]) REFERENCES [dbo].[products]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_order_items_order_id] ON [dbo].[order_items]([order_id]);
    CREATE INDEX [IX_order_items_product_id] ON [dbo].[order_items]([product_id]);
    CREATE INDEX [IX_order_items_status] ON [dbo].[order_items]([status]);
END
GO

-- =============================================
-- 22. ORDER ITEM OPTIONS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[order_item_options]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[order_item_options] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [order_item_id] INT NOT NULL,
        [option_name_snapshot] NVARCHAR(255) NOT NULL,
        [value_name_snapshot] NVARCHAR(255) NOT NULL,
        [price_delta] DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        [quantity] INT NULL,
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([order_item_id]) REFERENCES [dbo].[order_items]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_order_item_options_order_item_id] ON [dbo].[order_item_options]([order_item_id]);
END
GO

-- =============================================
-- 23. PAYMENTS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[payments]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[payments] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [order_id] INT NOT NULL,
        [status] NVARCHAR(20) NOT NULL DEFAULT 'unpaid', -- unpaid/paid/voided/refunded-partial/refunded-full
        [method] NVARCHAR(20) NOT NULL, -- cash/card/other
        [amount] DECIMAL(10,2) NOT NULL,
        [currency] NVARCHAR(10) NOT NULL DEFAULT 'USD',
        [paid_at] DATETIME2 NULL,
        [reference] NVARCHAR(255) NULL,
        [refund_reason] NVARCHAR(MAX) NULL,
        [refunded_by_user_id] INT NULL,
        [refunded_at] DATETIME2 NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([order_id]) REFERENCES [dbo].[orders]([id]) ON DELETE NO ACTION,
        FOREIGN KEY ([refunded_by_user_id]) REFERENCES [dbo].[users]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_payments_order_id] ON [dbo].[payments]([order_id]);
    CREATE INDEX [IX_payments_status] ON [dbo].[payments]([status]);
END
GO

-- =============================================
-- 24. FULFILLMENT TASKS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[fulfillment_tasks]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[fulfillment_tasks] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [order_id] INT NOT NULL,
        [status] NVARCHAR(20) NOT NULL DEFAULT 'new', -- new/preparing/ready/completed/cancelled
        [assigned_to_user_id] INT NULL,
        [started_at] DATETIME2 NULL,
        [ready_at] DATETIME2 NULL,
        [completed_at] DATETIME2 NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [updated_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([order_id]) REFERENCES [dbo].[orders]([id]) ON DELETE NO ACTION,
        FOREIGN KEY ([assigned_to_user_id]) REFERENCES [dbo].[users]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_fulfillment_tasks_order_id] ON [dbo].[fulfillment_tasks]([order_id]);
    CREATE INDEX [IX_fulfillment_tasks_status] ON [dbo].[fulfillment_tasks]([status]);
    CREATE INDEX [IX_fulfillment_tasks_assigned_to] ON [dbo].[fulfillment_tasks]([assigned_to_user_id]);
END
GO

-- =============================================
-- 25. BOH ITEMS (stock)
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[boh_items]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[boh_items] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [product_id] INT NOT NULL,
        [on_hand_qty] INT NOT NULL DEFAULT 0,
        [reserved_qty] INT NOT NULL DEFAULT 0,
        [reorder_level] INT NULL,
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([product_id]) REFERENCES [dbo].[products]([id]) ON DELETE NO ACTION,
        UNIQUE ([store_id], [product_id])
    );
    
    CREATE INDEX [IX_boh_items_product_id] ON [dbo].[boh_items]([product_id]);
END
GO

-- =============================================
-- 26. BOH MOVEMENTS (stock movements)
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[boh_movements]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[boh_movements] (
        [id] INT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [product_id] INT NOT NULL,
        [type] NVARCHAR(20) NOT NULL, -- adjustment/sale/restock
        [quantity_delta] INT NOT NULL,
        [reason] NVARCHAR(500) NULL,
        [order_id] INT NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [created_by_user_id] INT NULL,
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([product_id]) REFERENCES [dbo].[products]([id]) ON DELETE NO ACTION,
        FOREIGN KEY ([order_id]) REFERENCES [dbo].[orders]([id]) ON DELETE NO ACTION,
        FOREIGN KEY ([created_by_user_id]) REFERENCES [dbo].[users]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_boh_movements_product_id] ON [dbo].[boh_movements]([product_id]);
    CREATE INDEX [IX_boh_movements_created_at] ON [dbo].[boh_movements]([created_at]);
END
GO

-- =============================================
-- 27. AUDIT LOGS
-- =============================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[audit_logs]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[audit_logs] (
        [id] BIGINT IDENTITY(1,1) PRIMARY KEY,
        [store_id] INT NOT NULL,
        [actor_user_id] INT NULL,
        [entity_type] NVARCHAR(50) NOT NULL,
        [entity_id] INT NOT NULL,
        [action] NVARCHAR(50) NOT NULL, -- create/update/delete/status_change
        [before_json] NVARCHAR(MAX) NULL,
        [after_json] NVARCHAR(MAX) NULL,
        [created_at] DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
        [ip_address] NVARCHAR(45) NULL,
        FOREIGN KEY ([store_id]) REFERENCES [dbo].[stores]([id]) ON DELETE CASCADE,
        FOREIGN KEY ([actor_user_id]) REFERENCES [dbo].[users]([id]) ON DELETE NO ACTION
    );
    
    CREATE INDEX [IX_audit_logs_store_id] ON [dbo].[audit_logs]([store_id]);
    CREATE INDEX [IX_audit_logs_entity] ON [dbo].[audit_logs]([entity_type], [entity_id]);
    CREATE INDEX [IX_audit_logs_created_at] ON [dbo].[audit_logs]([created_at]);
END
GO

PRINT 'All tables created successfully!';
GO

