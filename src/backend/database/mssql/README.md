# MiniStore Database Setup - MSSQL

This directory contains SQL scripts for setting up the MiniStore database on Microsoft SQL Server.

## Prerequisites

- Microsoft SQL Server (2017 or later recommended)
- SQL Server Management Studio (SSMS) or `sqlcmd` command-line tool
- Database `MiniStore` must be created first (see below)

## Database Connection (Development)

**Connection Details:**
- **Server**: `localhost:1433`
- **Database**: `MiniStore`
- **Username**: `sa`
- **Password**: `Admin123`

**Connection String Format (for Python/SQLAlchemy):**
```
mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server
```

⚠️ **Note**: These are development credentials. Use secure credentials in production!

## Setup Steps

### Step 1: Create Database

First, create the `MiniStore` database:

```sql
-- Connect to SQL Server as sa
CREATE DATABASE MiniStore;
GO
```

Or using `sqlcmd`:

```bash
sqlcmd -S localhost,1433 -U sa -P Admin123 -Q "CREATE DATABASE MiniStore"
```

### Step 2: Create Tables

Run the table creation script:

**Using sqlcmd:**
```bash
sqlcmd -S localhost,1433 -U sa -P Admin123 -d MiniStore -i 01_create_tables.sql
```

**Using SQL Server Management Studio (SSMS):**
1. Open SSMS and connect to your SQL Server instance
2. Open the `01_create_tables.sql` file
3. Make sure `MiniStore` database is selected
4. Execute the script (F5 or click Execute)

### Step 3: Seed Initial Data

Run the seed data script to create default store, roles, and admin user:

**Using sqlcmd:**
```bash
sqlcmd -S localhost,1433 -U sa -P Admin123 -d MiniStore -i 02_seed_data.sql
```

**Using SQL Server Management Studio (SSMS):**
1. Open the `02_seed_data.sql` file
2. Make sure `MiniStore` database is selected
3. Execute the script (F5 or click Execute)

## Scripts Overview

### `01_create_tables.sql`
Creates all required database tables for MiniStore:
- Stores and store configuration
- Users, roles, and permissions
- Products, categories, and translations
- Orders, order items, and payments
- BackOfHouse (stock) and fulfillment tracking
- Audit logs

**Tables Created**: 27 tables total

### `02_seed_data.sql`
Creates initial seed data:
- **Default Store**: "My Store" with basic settings
- **Default Roles**: Admin, Cashier, BackOfHouseStaff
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
GO

-- Check tables
SELECT COUNT(*) AS table_count FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE';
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
SELECT day_of_week, open_time, close_time, is_closed FROM store_hours ORDER BY day_of_week;
```

## Troubleshooting

### Error: Database does not exist
- Make sure you've created the `MiniStore` database first (Step 1)

### Error: Login failed
- Verify your SQL Server credentials
- Check that SQL Server is running
- Ensure TCP/IP is enabled in SQL Server Configuration Manager

### Error: Foreign key constraint fails
- Make sure you run scripts in order: `01_create_tables.sql` first, then `02_seed_data.sql`
- Check that all tables were created successfully

### Error: Duplicate key
- The seed script is idempotent, but if you see duplicate key errors, the data may already exist
- Check if data exists before re-running: `SELECT * FROM stores WHERE name = 'My Store';`

## Backend Application Connection

For your Python backend application, use this connection string:

**Environment Variable (`.env` file):**
```env
DATABASE_URL=mssql+pyodbc://sa:Admin123@localhost:1433/MiniStore?driver=ODBC+Driver+17+for+SQL+Server
```

**Or configure in your application settings:**
```python
DATABASE_CONFIG = {
    "server": "localhost:1433",
    "database": "MiniStore",
    "username": "sa",
    "password": "Admin123",
    "driver": "ODBC Driver 17 for SQL Server"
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
- Enable SQL Server authentication security best practices
- Set up database backups
- Configure connection pooling
- Use environment variables for connection strings
- Never commit production credentials to version control

## Version

- **Current Version**: 1.0 (Development)
- **Last Updated**: 2024
- **Status**: Active development - scripts are kept up-to-date with latest schema requirements

