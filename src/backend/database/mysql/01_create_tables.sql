-- MiniStore Database Schema - MySQL
-- Version: 1.0 (Development)
-- Description: Initial table creation script for MiniStore Standard version
-- 
-- Database Connection (Development):
--   Server: localhost:3306 (default MySQL port)
--   Database: MiniStore
--   Username: root (or your MySQL username)
--   Password: (your MySQL password)
--   Connection String: mysql+pymysql://root:your_password@localhost:3306/MiniStore
--
-- Run this script to create all required tables for the MiniStore system.
-- Make sure you are connected to the MiniStore database before running.
--
-- Usage:
--   mysql -u root -p MiniStore < 01_create_tables.sql
--   Or use MySQL Workbench or command line to execute this script

USE MiniStore;

-- =============================================
-- 1. STORES
-- =============================================
CREATE TABLE IF NOT EXISTS `stores` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(255) NOT NULL,
    `timezone` VARCHAR(50) NOT NULL DEFAULT 'UTC',
    `currency` VARCHAR(10) NOT NULL DEFAULT 'USD',
    `tax_rate` DECIMAL(5,4) NOT NULL DEFAULT 0.0000,
    `is_open` TINYINT(1) NOT NULL DEFAULT 1,
    `default_language` VARCHAR(10) NOT NULL DEFAULT 'en',
    `supported_languages` JSON NULL, -- JSON array: ['en', 'fr', 'zh']
    `receipt_printer_width` INT NULL, -- 58, 80, or 112 (mm)
    `address` VARCHAR(500) NULL,
    `phone` VARCHAR(50) NULL,
    `email` VARCHAR(255) NULL,
    `icon_url` VARCHAR(500) NULL,
    `logo_url` VARCHAR(500) NULL,
    `background_image_url` VARCHAR(500) NULL,
    `theme_primary_color` VARCHAR(7) NULL, -- Hex color code
    `theme_secondary_color` VARCHAR(7) NULL,
    `theme_text_color` VARCHAR(7) NULL,
    `theme_font_family` VARCHAR(100) NULL,
    `theme_font_size` VARCHAR(20) NULL, -- small/medium/large
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `IX_stores_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 2. STORE HOURS
-- =============================================
CREATE TABLE IF NOT EXISTS `store_hours` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `day_of_week` INT NOT NULL, -- 0=Monday, 6=Sunday
    `open_time` TIME NULL,
    `close_time` TIME NULL,
    `is_closed` TINYINT(1) NOT NULL DEFAULT 0,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    UNIQUE KEY `UK_store_hours_store_day` (`store_id`, `day_of_week`),
    INDEX `IX_store_hours_store_id` (`store_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 3. DINING TABLES
-- =============================================
CREATE TABLE IF NOT EXISTS `dining_tables` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `name_or_number` VARCHAR(100) NOT NULL,
    `area` VARCHAR(100) NULL,
    `capacity` INT NULL,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    INDEX `IX_dining_tables_store_id` (`store_id`),
    INDEX `IX_dining_tables_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 4. TABLE QR CODES
-- =============================================
CREATE TABLE IF NOT EXISTS `table_qr_codes` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `table_id` INT NULL,
    `code` VARCHAR(100) NOT NULL,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `rotates_at` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`table_id`) REFERENCES `dining_tables`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_table_qr_codes_code` (`code`),
    INDEX `IX_table_qr_codes_code` (`code`),
    INDEX `IX_table_qr_codes_store_id` (`store_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 5. ROLES
-- =============================================
CREATE TABLE IF NOT EXISTS `roles` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `name` VARCHAR(50) NOT NULL, -- Admin, Cashier, InventoryStaff
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    UNIQUE KEY `UK_roles_store_name` (`store_id`, `name`),
    INDEX `IX_roles_store_id` (`store_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 6. USERS
-- =============================================
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `email` VARCHAR(255) NOT NULL,
    `display_name` VARCHAR(255) NOT NULL,
    `password_hash` VARCHAR(255) NULL, -- For local auth
    `status` VARCHAR(20) NOT NULL DEFAULT 'active', -- active/disabled
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    UNIQUE KEY `UK_users_store_email` (`store_id`, `email`),
    INDEX `IX_users_store_id` (`store_id`),
    INDEX `IX_users_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 7. USER ROLES (Many-to-Many)
-- =============================================
CREATE TABLE IF NOT EXISTS `user_roles` (
    `user_id` INT NOT NULL,
    `role_id` INT NOT NULL,
    PRIMARY KEY (`user_id`, `role_id`),
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`role_id`) REFERENCES `roles`(`id`) ON DELETE NO ACTION,
    INDEX `IX_user_roles_user_id` (`user_id`),
    INDEX `IX_user_roles_role_id` (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 8. CATEGORIES
-- =============================================
CREATE TABLE IF NOT EXISTS `categories` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `name` VARCHAR(255) NOT NULL,
    `sort_order` INT NOT NULL DEFAULT 0,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    INDEX `IX_categories_store_id` (`store_id`),
    INDEX `IX_categories_sort_order` (`sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 9. CATEGORY TRANSLATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `category_translations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `category_id` INT NOT NULL,
    `language_code` VARCHAR(10) NOT NULL, -- en, fr, zh
    `name` VARCHAR(255) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`category_id`) REFERENCES `categories`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_category_translations_category_language` (`category_id`, `language_code`),
    INDEX `IX_category_translations_category_id` (`category_id`),
    INDEX `IX_category_translations_language` (`language_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 10. PRODUCTS
-- =============================================
CREATE TABLE IF NOT EXISTS `products` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `category_id` INT NULL,
    `sku` VARCHAR(100) NULL,
    `name` VARCHAR(255) NOT NULL,
    `description` TEXT NULL,
    `base_price` DECIMAL(10,2) NOT NULL,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `image_url` VARCHAR(500) NOT NULL, -- Required for customer-facing products
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`category_id`) REFERENCES `categories`(`id`) ON DELETE NO ACTION,
    INDEX `IX_products_store_id` (`store_id`),
    INDEX `IX_products_category_id` (`category_id`),
    INDEX `IX_products_sku` (`sku`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 11. PRODUCT TRANSLATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `product_translations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    `language_code` VARCHAR(10) NOT NULL, -- en, fr, zh
    `name` VARCHAR(255) NOT NULL,
    `description` TEXT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_product_translations_product_language` (`product_id`, `language_code`),
    INDEX `IX_product_translations_product_id` (`product_id`),
    INDEX `IX_product_translations_language` (`language_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 12. PRODUCT OPTIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `product_options` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    `name` VARCHAR(255) NOT NULL,
    `selection_type` VARCHAR(20) NOT NULL, -- single/multi
    `is_required` TINYINT(1) NOT NULL DEFAULT 0,
    `min_select` INT NOT NULL DEFAULT 0,
    `max_select` INT NULL,
    `sort_order` INT NOT NULL DEFAULT 0,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE NO ACTION,
    INDEX `IX_product_options_product_id` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 13. PRODUCT OPTION TRANSLATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `product_option_translations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `option_id` INT NOT NULL,
    `language_code` VARCHAR(10) NOT NULL, -- en, fr, zh
    `name` VARCHAR(255) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`option_id`) REFERENCES `product_options`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_product_option_translations_option_language` (`option_id`, `language_code`),
    INDEX `IX_product_option_translations_option_id` (`option_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 14. PRODUCT OPTION VALUES
-- =============================================
CREATE TABLE IF NOT EXISTS `product_option_values` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `option_id` INT NOT NULL,
    `name` VARCHAR(255) NOT NULL,
    `price_delta` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `sort_order` INT NOT NULL DEFAULT 0,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`option_id`) REFERENCES `product_options`(`id`) ON DELETE NO ACTION,
    INDEX `IX_product_option_values_option_id` (`option_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 15. PRODUCT OPTION VALUE TRANSLATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `product_option_value_translations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `value_id` INT NOT NULL,
    `language_code` VARCHAR(10) NOT NULL, -- en, fr, zh
    `name` VARCHAR(255) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`value_id`) REFERENCES `product_option_values`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_product_option_value_translations_value_language` (`value_id`, `language_code`),
    INDEX `IX_product_option_value_translations_value_id` (`value_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 16. DISCOUNTS
-- =============================================
CREATE TABLE IF NOT EXISTS `discounts` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `name` VARCHAR(255) NOT NULL,
    `type` VARCHAR(20) NOT NULL, -- percent/fixed
    `value` DECIMAL(10,2) NOT NULL,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `start_at` DATETIME NULL,
    `end_at` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    INDEX `IX_discounts_store_id` (`store_id`),
    INDEX `IX_discounts_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 17. DISCOUNT TRANSLATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `discount_translations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `discount_id` INT NOT NULL,
    `language_code` VARCHAR(10) NOT NULL, -- en, fr, zh
    `name` VARCHAR(255) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`discount_id`) REFERENCES `discounts`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_discount_translations_discount_language` (`discount_id`, `language_code`),
    INDEX `IX_discount_translations_discount_id` (`discount_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 18. DISCOUNT TARGETS
-- =============================================
CREATE TABLE IF NOT EXISTS `discount_targets` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `discount_id` INT NOT NULL,
    `target_type` VARCHAR(20) NOT NULL, -- product/category/order
    `target_id` INT NULL, -- NULL for order-wide discounts
    FOREIGN KEY (`discount_id`) REFERENCES `discounts`(`id`) ON DELETE CASCADE,
    INDEX `IX_discount_targets_discount_id` (`discount_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 19. UI LABEL TRANSLATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `ui_label_translations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `label_key` VARCHAR(255) NOT NULL, -- e.g., 'button.add_to_cart', 'label.total'
    `language_code` VARCHAR(10) NOT NULL, -- en, fr, zh
    `label_value` VARCHAR(500) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    UNIQUE KEY `UK_ui_label_translations_store_key_language` (`store_id`, `label_key`, `language_code`),
    INDEX `IX_ui_label_translations_store_language` (`store_id`, `language_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 20. ORDERS
-- =============================================
CREATE TABLE IF NOT EXISTS `orders` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `order_number` VARCHAR(50) NOT NULL,
    `source` VARCHAR(20) NOT NULL, -- customer/cashier
    `order_type` VARCHAR(20) NOT NULL, -- pickup/takeaway/dine-in/walk-in
    `status` VARCHAR(20) NOT NULL DEFAULT 'New', -- New, Preparing, Pending for Bill, Paid, Completed, Cancelled
    `table_id` INT NULL,
    `customer_name` VARCHAR(255) NULL,
    `customer_phone` VARCHAR(50) NULL,
    `customer_email` VARCHAR(255) NULL,
    `notes` TEXT NULL,
    `subtotal_amount` DECIMAL(10,2) NOT NULL,
    `discount_amount` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    `tax_amount` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    `total_amount` DECIMAL(10,2) NOT NULL,
    `promised_ready_at` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`table_id`) REFERENCES `dining_tables`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_orders_order_number` (`order_number`),
    INDEX `IX_orders_store_id` (`store_id`),
    INDEX `IX_orders_order_number` (`order_number`),
    INDEX `IX_orders_status` (`status`),
    INDEX `IX_orders_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 21. ORDER ITEMS
-- =============================================
CREATE TABLE IF NOT EXISTS `order_items` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `order_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    `product_name_snapshot` VARCHAR(255) NOT NULL,
    `unit_price` DECIMAL(10,2) NOT NULL,
    `quantity` INT NOT NULL DEFAULT 1,
    `line_subtotal` DECIMAL(10,2) NOT NULL,
    `line_discount` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    `line_tax` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    `line_total` DECIMAL(10,2) NOT NULL,
    `notes` TEXT NULL,
    `prep_station` VARCHAR(100) NULL, -- e.g., kitchen/bar
    `status` VARCHAR(20) NOT NULL DEFAULT 'pending', -- pending/start_making/item_done/ready_for_pickup
    `started_at` DATETIME NULL,
    `completed_at` DATETIME NULL,
    `ready_at` DATETIME NULL,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE NO ACTION,
    FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE NO ACTION,
    INDEX `IX_order_items_order_id` (`order_id`),
    INDEX `IX_order_items_product_id` (`product_id`),
    INDEX `IX_order_items_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 22. ORDER ITEM OPTIONS
-- =============================================
CREATE TABLE IF NOT EXISTS `order_item_options` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `order_item_id` INT NOT NULL,
    `option_name_snapshot` VARCHAR(255) NOT NULL,
    `value_name_snapshot` VARCHAR(255) NOT NULL,
    `price_delta` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    `quantity` INT NULL,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`order_item_id`) REFERENCES `order_items`(`id`) ON DELETE NO ACTION,
    INDEX `IX_order_item_options_order_item_id` (`order_item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 23. PAYMENTS
-- =============================================
CREATE TABLE IF NOT EXISTS `payments` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `order_id` INT NOT NULL,
    `status` VARCHAR(20) NOT NULL DEFAULT 'unpaid', -- unpaid/paid/voided/refunded-partial/refunded-full
    `method` VARCHAR(20) NOT NULL, -- cash/card/other
    `amount` DECIMAL(10,2) NOT NULL,
    `currency` VARCHAR(10) NOT NULL DEFAULT 'USD',
    `paid_at` DATETIME NULL,
    `reference` VARCHAR(255) NULL,
    `refund_reason` TEXT NULL,
    `refunded_by_user_id` INT NULL,
    `refunded_at` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE NO ACTION,
    FOREIGN KEY (`refunded_by_user_id`) REFERENCES `users`(`id`) ON DELETE NO ACTION,
    INDEX `IX_payments_order_id` (`order_id`),
    INDEX `IX_payments_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 24. FULFILLMENT TASKS
-- =============================================
CREATE TABLE IF NOT EXISTS `fulfillment_tasks` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `order_id` INT NOT NULL,
    `status` VARCHAR(20) NOT NULL DEFAULT 'new', -- new/preparing/ready/completed/cancelled
    `assigned_to_user_id` INT NULL,
    `started_at` DATETIME NULL,
    `ready_at` DATETIME NULL,
    `completed_at` DATETIME NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE NO ACTION,
    FOREIGN KEY (`assigned_to_user_id`) REFERENCES `users`(`id`) ON DELETE NO ACTION,
    INDEX `IX_fulfillment_tasks_order_id` (`order_id`),
    INDEX `IX_fulfillment_tasks_status` (`status`),
    INDEX `IX_fulfillment_tasks_assigned_to` (`assigned_to_user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 25. INVENTORY ITEMS
-- =============================================
CREATE TABLE IF NOT EXISTS `inventory_items` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    `on_hand_qty` INT NOT NULL DEFAULT 0,
    `reserved_qty` INT NOT NULL DEFAULT 0,
    `reorder_level` INT NULL,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE NO ACTION,
    UNIQUE KEY `UK_inventory_items_store_product` (`store_id`, `product_id`),
    INDEX `IX_inventory_items_product_id` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 26. INVENTORY MOVEMENTS
-- =============================================
CREATE TABLE IF NOT EXISTS `inventory_movements` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    `type` VARCHAR(20) NOT NULL, -- adjustment/sale/restock
    `quantity_delta` INT NOT NULL,
    `reason` VARCHAR(500) NULL,
    `order_id` INT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `created_by_user_id` INT NULL,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`product_id`) REFERENCES `products`(`id`) ON DELETE NO ACTION,
    FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE NO ACTION,
    FOREIGN KEY (`created_by_user_id`) REFERENCES `users`(`id`) ON DELETE NO ACTION,
    INDEX `IX_inventory_movements_product_id` (`product_id`),
    INDEX `IX_inventory_movements_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================
-- 27. AUDIT LOGS
-- =============================================
CREATE TABLE IF NOT EXISTS `audit_logs` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `store_id` INT NOT NULL,
    `actor_user_id` INT NULL,
    `entity_type` VARCHAR(50) NOT NULL,
    `entity_id` INT NOT NULL,
    `action` VARCHAR(50) NOT NULL, -- create/update/delete/status_change
    `before_json` JSON NULL,
    `after_json` JSON NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `ip_address` VARCHAR(45) NULL,
    FOREIGN KEY (`store_id`) REFERENCES `stores`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`actor_user_id`) REFERENCES `users`(`id`) ON DELETE NO ACTION,
    INDEX `IX_audit_logs_store_id` (`store_id`),
    INDEX `IX_audit_logs_entity` (`entity_type`, `entity_id`),
    INDEX `IX_audit_logs_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SELECT 'All tables created successfully!' AS message;

