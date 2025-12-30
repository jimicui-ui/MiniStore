# MiniStore Database Setup - MySQL

This directory contains SQL scripts for setting up the MiniStore database on MySQL.

## Prerequisites

- MySQL 8.0 or later (recommended)
- MySQL Workbench or `mysql` command-line tool
- Database `MiniStore` must be created first (see below)

## Database Connection (Development)

- **Server**: `localhost:3306` (default MySQL port)
- **Database**: `MiniStore`
- **Username**: `root` (or your MySQL username)
- **Password**: (your MySQL password)

⚠️ **Note**: Use secure credentials in production!

## Setup Steps

### Step 1: Create Database

First, create the `MiniStore` database:

```sql
CREATE DATABASE MiniStore CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Or using command line:

```bash
mysql -u root -p -e "CREATE DATABASE MiniStore CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### Step 2: Create Tables

Run the table creation script:

**Using mysql command line:**
```bash
mysql -u root -p MiniStore < 01_create_tables.sql
```

**Using MySQL Workbench:**
1. Open MySQL Workbench and connect to your MySQL server
2. Select the `MiniStore` database
3. File → Open SQL Script → Select `01_create_tables.sql`
4. Execute the script (click Execute or press Ctrl+Shift+Enter)

**Using mysql command line (interactive):**
```bash
mysql -u root -p MiniStore
mysql> source 01_create_tables.sql;
```

### Step 3: Seed Initial Data

Run the seed data script to create default store, roles, and admin user:

**Using mysql command line:**
```bash
mysql -u root -p MiniStore < 02_seed_data.sql
```

**Using MySQL Workbench:**
1. File → Open SQL Script → Select `02_seed_data.sql`
2. Make sure `MiniStore` database is selected
3. Execute the script (click Execute or press Ctrl+Shift+Enter)

## Scripts Overview

### `01_create_tables.sql`
Creates all required database tables for MiniStore:
- Stores and store configuration
- Users, roles, and permissions
- Products, categories, and translations
- Orders, order items, and payments
- Inventory and fulfillment tracking
- Audit logs

**Tables Created**: 27 tables total

**Features:**
- Uses `utf8mb4` character set for full Unicode support
- Uses `InnoDB` engine for foreign key support
- Includes indexes for performance
- Foreign key constraints for data integrity

### `02_seed_data.sql`
Creates initial seed data:
- **Default Store**: "My Store" with basic settings
- **Default Roles**: Admin, Cashier, InventoryStaff
- **Default Admin User**: 
  - Email: `admin@ministore.local`
  - Password: `admin123`
  - ⚠️ **Change password immediately after first login!**
- **Default Store Hours**: 
  - Monday-Friday: 9:00-17:00
  - Saturday: 10:00-16:00
  - Sunday: Closed

**Important Notes:**
- The seed script is **idempotent** - safe to run multiple times
- The admin password hash is a placeholder - replace with actual bcrypt hash from your application
- Update store contact information (address, phone, email) as needed
- Adjust store hours and timezone as needed

## Verification

After running both scripts, verify the setup:

```sql
USE MiniStore;

-- Check tables
SELECT COUNT(*) AS table_count 
FROM information_schema.tables 
WHERE table_schema = 'MiniStore' AND table_type = 'BASE TABLE';
-- Should return 27

-- Check store
SELECT * FROM stores WHERE name = 'My Store';

-- Check roles
SELECT * FROM roles;

-- Check admin user
SELECT u.email, u.display_name, r.name AS role_name
FROM users u
JOIN user_roles ur ON u.id = ur.user_id
JOIN roles r ON ur.role_id = r.id
WHERE u.email = 'admin@ministore.local';

-- Check store hours
SELECT day_of_week, open_time, close_time, is_closed 
FROM store_hours 
ORDER BY day_of_week;
```

## Troubleshooting

### Error: Unknown database 'MiniStore'
- Make sure you've created the `MiniStore` database first (Step 1)
- Verify you're connected to the correct MySQL server

### Error: Access denied
- Verify your MySQL username and password
- Check that your user has CREATE and INSERT privileges
- Grant privileges if needed: `GRANT ALL PRIVILEGES ON MiniStore.* TO 'your_user'@'localhost';`

### Error: Foreign key constraint fails
- Make sure you run scripts in order: `01_create_tables.sql` first, then `02_seed_data.sql`
- Check that all tables were created successfully
- Verify that InnoDB engine is being used (required for foreign keys)

### Error: Duplicate entry
- The seed script is idempotent, but if you see duplicate entry errors, the data may already exist
- Check if data exists before re-running: `SELECT * FROM stores WHERE name = 'My Store';`

### Error: Invalid JSON
- MySQL 5.7+ is required for JSON data type support
- If using older MySQL version, you may need to change `JSON` columns to `TEXT` or `VARCHAR`

## Backend Application Connection

For your Python backend application, use this connection string format:

**Environment Variable (`.env` file):**
```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/MiniStore
```

**Or configure in your application settings:**
```python
DATABASE_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "database": "MiniStore",
    "username": "root",
    "password": "your_password"
}
```

## Next Steps

After database setup:
1. Update the admin password hash in `02_seed_data.sql` with actual bcrypt hash from your application
2. Configure your backend application's database connection string (see above)
3. Start the backend application and test login with admin credentials
4. Change the admin password through the application UI

## Production Considerations

For production deployments:
- Use strong, unique database credentials
- Enable MySQL authentication security best practices
- Set up database backups (mysqldump or automated backups)
- Configure connection pooling
- Use environment variables for connection strings
- Never commit production credentials to version control
- Consider using MySQL replication for high availability

## Character Set Notes

The database uses `utf8mb4` character set to support:
- Full Unicode support (including emojis)
- Multi-language support (English, French, Chinese)
- Proper storage of international characters

## Version

- **Current Version**: 1.0 (Development)
- **Last Updated**: 2024
- **Status**: Active development - scripts are kept up-to-date with latest schema requirements

