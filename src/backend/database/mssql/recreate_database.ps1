# MiniStore Database Recreation Script - PowerShell
# This script recreates the MiniStore database from scratch
# WARNING: This will delete all existing data!

param(
    [string]$Server = "localhost,1433",
    [string]$Username = "sa",
    [string]$Password = "Admin123",
    [string]$Database = "MiniStore"
)

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "MiniStore Database Recreation" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RecreateScript = Join-Path $ScriptDir "recreate_database.sql"
$CreateTablesScript = Join-Path $ScriptDir "01_create_tables.sql"
$SeedDataScript = Join-Path $ScriptDir "02_seed_data.sql"

# Check if sqlcmd is available
$sqlcmdPath = Get-Command sqlcmd -ErrorAction SilentlyContinue
if (-not $sqlcmdPath) {
    Write-Host "ERROR: sqlcmd is not found in PATH." -ForegroundColor Red
    Write-Host "Please install SQL Server Command Line Utilities or use SQL Server Management Studio." -ForegroundColor Yellow
    exit 1
}

Write-Host "Step 1: Dropping existing database (if exists)..." -ForegroundColor Yellow
try {
    sqlcmd -S $Server -U $Username -P $Password -i $RecreateScript -b
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to drop/create database"
    }
    Write-Host "Database recreated successfully" -ForegroundColor Green
} catch {
    Write-Host "Error recreating database: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Step 2: Creating tables..." -ForegroundColor Yellow
try {
    sqlcmd -S $Server -U $Username -P $Password -d $Database -i $CreateTablesScript -b
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create tables"
    }
    Write-Host "Tables created successfully" -ForegroundColor Green
} catch {
    Write-Host "Error creating tables: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Step 3: Seeding initial data..." -ForegroundColor Yellow
try {
    sqlcmd -S $Server -U $Username -P $Password -d $Database -i $SeedDataScript -b
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to seed data"
    }
    Write-Host "Seed data created successfully" -ForegroundColor Green
} catch {
    Write-Host "Error seeding data: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Database recreation completed!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Default Admin User:" -ForegroundColor Yellow
Write-Host "  Email: admin@ministore.local" -ForegroundColor White
Write-Host "  Password: admin123" -ForegroundColor White
Write-Host ""
Write-Host "WARNING: Change the admin password immediately!" -ForegroundColor Red
