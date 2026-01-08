# MiniStore — Major Scenarios & Workflows

## Purpose
This document visualizes all major scenarios and workflows based on the current requirements. It provides a high-level view of how the system operates across all portals.

---

## 1. System Architecture Overview

```mermaid
graph TB
    subgraph "Frontend Portals"
        A[Admin Portal<br/>React]
        C[Cashier Portal<br/>React]
        I[Inventory Portal<br/>React]
        FUT[Customer Portal<br/>Future Phase]
    end
    
    subgraph "Backend Services"
        API[Python API<br/>FastAPI]
        DB[(Database<br/>MSSQL)]
    end
    
    A -->|REST API| API
    C -->|REST API| API
    I -->|REST API| API
    FUT -.->|Future| API
    
    API -->|SQLAlchemy| DB
    
    style FUT fill:#f9f9f9,stroke-dasharray: 5 5
```

---

## 2. Order Lifecycle - Complete Flow

```mermaid
stateDiagram-v2
    [*] --> New: Order Created
    New --> Preparing: Inventory marks as "working"
    Preparing --> Preparing: Items being prepared
    Preparing --> Pending_for_Bill: All items ready_for_pickup
    Pending_for_Bill --> Preparing: Add new items
    Pending_for_Bill --> Paid: Payment processed
    Paid --> Completed: Customer picks up
    New --> Cancelled: Cancel order
    Preparing --> Cancelled: Cancel order
    Pending_for_Bill --> Cancelled: Cancel order
    Cancelled --> [*]
    Completed --> [*]
    
    note right of Preparing
        Item Status:
        pending → start_making
        → item_done → ready_for_pickup
    end note
    
    note right of Pending_for_Bill
        Auto-update when
        ALL items reach
        ready_for_pickup
    end note
```

---

## 3. Item-Level Status Tracking

```mermaid
stateDiagram-v2
    [*] --> pending: Order item created
    pending --> start_making: Inventory starts preparing
    start_making --> item_done: Preparation complete
    item_done --> ready_for_pickup: Item ready for customer
    
    note right of ready_for_pickup
        When ALL items reach
        ready_for_pickup:
        Order status → "Pending for Bill"
    end note
```

---

## 4. Cashier Portal - Order Creation & Payment Flow

```mermaid
sequenceDiagram
    participant Customer
    participant Cashier
    participant CashierPortal
    participant Backend
    participant Inventory
    
    Customer->>Cashier: Places order at counter
    Cashier->>CashierPortal: Login
    CashierPortal->>Backend: POST /api/v1/auth/login
    Backend-->>CashierPortal: JWT Token
    
    Cashier->>CashierPortal: Search products
    CashierPortal->>Backend: GET /api/v1/products
    Backend-->>CashierPortal: Product list
    
    Cashier->>CashierPortal: Add items to order
    Cashier->>CashierPortal: Apply discounts
    Cashier->>CashierPortal: Submit order
    CashierPortal->>Backend: POST /api/v1/orders
    Backend-->>CashierPortal: Order created (status: New)
    
    Note over Backend,Inventory: Order visible in Inventory Portal
    
    Inventory->>Backend: Mark order as "working"
    Backend->>Backend: Order status → Preparing
    Inventory->>Backend: Update item statuses
    Backend->>Backend: All items ready → Pending for Bill
    
    Cashier->>CashierPortal: View order status
    CashierPortal->>Backend: GET /api/v1/orders/{id}
    Backend-->>CashierPortal: Order status: "Pending for Bill"
    
    Cashier->>CashierPortal: Process payment
    CashierPortal->>Backend: POST /api/v1/orders/{id}/payments
    Backend->>Backend: Order status → Paid
    Backend-->>CashierPortal: Payment recorded
    
    Cashier->>CashierPortal: Generate receipt
    CashierPortal->>Backend: GET /api/v1/orders/{id}/receipt?format=text
    Backend-->>CashierPortal: Plain Text Receipt
    Cashier-->>Customer: Receipt printed
```

---

## 5. Inventory Portal - Order Preparation Flow

```mermaid
sequenceDiagram
    participant Inventory
    participant InventoryPortal
    participant Backend
    participant Cashier
    
    Inventory->>InventoryPortal: Login
    InventoryPortal->>Backend: POST /api/v1/auth/login
    Backend-->>InventoryPortal: JWT Token
    
    Inventory->>InventoryPortal: View prep queue
    InventoryPortal->>Backend: GET /api/v1/fulfillment/queue
    Backend-->>InventoryPortal: Pending orders (status: New)
    
    Inventory->>InventoryPortal: Select order
    Inventory->>InventoryPortal: Mark as "working"
    InventoryPortal->>Backend: POST /api/v1/orders/{id}/fulfillment/start
    Backend->>Backend: Create fulfillment task<br/>Assign to user<br/>Status → Preparing
    Backend-->>InventoryPortal: Order assigned
    
    loop For each item
        Inventory->>InventoryPortal: Start preparing item
        InventoryPortal->>Backend: PUT /api/v1/order-items/{id}/status<br/>(start_making)
        Backend-->>InventoryPortal: Item status updated
        
        Inventory->>InventoryPortal: Item done
        InventoryPortal->>Backend: PUT /api/v1/order-items/{id}/status<br/>(item_done)
        Backend-->>InventoryPortal: Item status updated
        
        Inventory->>InventoryPortal: Mark ready for pickup
        InventoryPortal->>Backend: PUT /api/v1/order-items/{id}/status<br/>(ready_for_pickup)
        Backend-->>InventoryPortal: Item status updated
    end
    
    Backend->>Backend: Check: All items ready_for_pickup?
    Backend->>Backend: Auto-update: Order status → "Pending for Bill"
    
    Note over Backend,Cashier: Order visible to Cashier as "Pending for Bill"
    
    Cashier->>Backend: Process payment
    Backend->>Backend: Order status → Paid
    
    Inventory->>InventoryPortal: Mark order completed
    InventoryPortal->>Backend: PUT /api/v1/fulfillment/tasks/{id}/complete
    Backend->>Backend: Order status → Completed
```

---

## 6. Admin Portal - Store Setup Flow

```mermaid
flowchart TD
    Start([Admin Login]) --> Setup[Store Setup]
    
    Setup --> StoreInfo[Configure Store Info<br/>Name, Timezone, Currency, Tax]
    Setup --> StoreHours[Configure Store Hours<br/>Days of week, Open/Close times]
    Setup --> Branding[Upload Branding<br/>Icon, Logo, Background]
    Setup --> Theme[Configure Theme<br/>Colors, Fonts]
    Setup --> Languages[Configure Languages<br/>Default & Supported]
    
    Setup --> Products[Product Management]
    Products --> Categories[Create Categories]
    Products --> AddProducts[Add Products<br/>Name, Price, Image]
    Products --> Translations[Add Translations<br/>EN, FR, ZH]
    
    Setup --> Tables[Table Management]
    Tables --> CreateTables[Create Dining Tables]
    Tables --> QR[Generate QR Codes]
    
    Setup --> Users[User Management]
    Users --> CreateUsers[Create Users]
    Users --> AssignRoles[Assign Roles<br/>Admin, Cashier, Inventory]
    
    Setup --> Discounts[Discount Management]
    Discounts --> CreateDiscounts[Create Discounts]
    
    Setup --> Reports[View Reports]
    Reports --> OrderReports[Order Reports]
    Reports --> SalesReports[Sales Reports]
    
    style Start fill:#e1f5ff
    style Setup fill:#fff4e1
    style Products fill:#e8f5e9
    style Reports fill:#f3e5f5
```

---

## 7. Order Modification Scenario

```mermaid
sequenceDiagram
    participant Cashier
    participant CashierPortal
    participant Backend
    participant Inventory
    
    Note over Backend: Order Status: "Pending for Bill"<br/>All items ready_for_pickup
    
    Cashier->>CashierPortal: View order
    CashierPortal->>Backend: GET /api/v1/orders/{id}
    Backend-->>CashierPortal: Order details (Pending for Bill)
    
    Cashier->>CashierPortal: Customer wants to add items
    Cashier->>CashierPortal: Add new items
    CashierPortal->>Backend: POST /api/v1/orders/{id}/items
    Backend->>Backend: Validate: Status allows modification?
    Backend->>Backend: Add items (status: pending)
    Backend->>Backend: Order status → Preparing
    Backend-->>CashierPortal: Items added
    
    Note over Backend,Inventory: Order visible in Inventory Portal<br/>New items need preparation
    
    Inventory->>Backend: Prepare new items
    Backend->>Backend: Update item statuses
    Backend->>Backend: All items ready → Pending for Bill
    
    Cashier->>CashierPortal: Process payment
    CashierPortal->>Backend: POST /api/v1/orders/{id}/payments
    Backend-->>CashierPortal: Payment processed
```

---

## 8. Payment & Refund Flow

```mermaid
stateDiagram-v2
    [*] --> Unpaid: Order created
    Unpaid --> Paid: Payment recorded
    Paid --> Refunded_Partial: Partial refund
    Paid --> Refunded_Full: Full refund
    Unpaid --> Voided: Void payment
    Refunded_Partial --> [*]
    Refunded_Full --> [*]
    Voided --> [*]
    Paid --> [*]
    
    note right of Paid
        Payment Methods:
        - Cash
        - Card
        - Other
    end note
    
    note right of Refunded_Partial
        Requires:
        - Reason
        - Amount
        - User ID
    end note
```

---

## 9. Multi-Language Support Flow

```mermaid
flowchart LR
    Admin[Admin Portal] -->|Configure| Translations[Translation DB]
    
    Translations -->|Store| ProductTrans[Product Translations<br/>EN, FR, ZH]
    Translations -->|Store| CategoryTrans[Category Translations<br/>EN, FR, ZH]
    Translations -->|Store| UILabels[UI Label Translations<br/>EN, FR, ZH]
    
    Cashier[Cashier Portal] -->|Request| API1[GET /api/v1/products?language=fr]
    Inventory[Inventory Portal] -->|Request| API2[GET /api/v1/products?language=zh]
    Admin -->|Request| API3[GET /api/v1/stores/{id}/ui-labels?language=en]
    
    API1 --> Translations
    API2 --> Translations
    API3 --> Translations
    
    Translations -->|Return| Cashier
    Translations -->|Return| Inventory
    Translations -->|Return| Admin
    
    style Translations fill:#e8f5e9
    style Admin fill:#fff4e1
    style Cashier fill:#e1f5ff
    style Inventory fill:#f3e5f5
```

---

## 10. Store Hours Validation Flow

```mermaid
flowchart TD
    Start([Order Creation Request]) --> CheckHours{Check Store Hours}
    
    CheckHours -->|Store Closed| Validate{Admin/Cashier<br/>Override?}
    Validate -->|Yes, ignore_store_hours=true| Allow[Allow Order]
    Validate -->|No| Reject[Reject Order<br/>Error: Store Closed]
    
    CheckHours -->|Store Open| CheckFlag{is_open Flag?}
    CheckFlag -->|is_open=false| Validate
    CheckFlag -->|is_open=true| Allow
    
    Allow --> Create[Create Order]
    Reject --> End([End])
    Create --> End
    
    style Reject fill:#ffebee
    style Allow fill:#e8f5e9
    style Create fill:#e8f5e9
```

---

## 11. Receipt Generation Flow

```mermaid
sequenceDiagram
    participant Cashier
    participant CashierPortal
    participant Backend
    participant ReceiptService
    
    Cashier->>CashierPortal: Request receipt
    CashierPortal->>Backend: GET /api/v1/orders/{id}/receipt?language=en
    
    Backend->>Backend: Get order details
    Backend->>Backend: Get store info
    Backend->>Backend: Get translations (if language specified)
    
    Backend->>ReceiptService: Generate text receipt
    ReceiptService->>ReceiptService: Format for receipt printer width
    ReceiptService->>ReceiptService: Format order items
    ReceiptService->>ReceiptService: Calculate totals
    ReceiptService-->>Backend: Plain text receipt
    
    Backend-->>CashierPortal: Plain text receipt
    
    Cashier->>CashierPortal: Request text receipt
    CashierPortal->>Backend: GET /api/v1/orders/{id}/receipt?format=text&language=en
    Backend->>ReceiptService: Generate plain text receipt
    ReceiptService->>ReceiptService: Format for receipt printer width
    ReceiptService-->>Backend: Plain text receipt
    Backend-->>CashierPortal: Plain text receipt
    
    Cashier-->>Cashier: Print receipt on receipt printer
```

---

## 12. Complete Order-to-Completion Journey

```mermaid
journey
    title Complete Order Journey
    section Order Creation
      Cashier creates order: 5: Cashier
      Order status: New: 5: System
      Order visible in Inventory: 5: Inventory
    section Preparation
      Inventory marks as working: 4: Inventory
      Order status: Preparing: 4: System
      Items prepared one by one: 4: Inventory
      All items ready: 5: System
      Order status: Pending for Bill: 5: System
    section Payment
      Cashier sees ready order: 5: Cashier
      Customer pays: 5: Customer
      Payment recorded: 5: Cashier
      Order status: Paid: 5: System
      Receipt generated: 5: Cashier
    section Completion
      Customer picks up: 5: Customer
      Order marked completed: 5: Inventory
      Order status: Completed: 5: System
```

---

## 13. User Roles & Access Matrix

```mermaid
graph TB
    subgraph "Admin Role"
        A1[Store Configuration]
        A2[Product Management]
        A3[User Management]
        A4[Order Management]
        A5[Payment/Refund]
        A6[Reports]
        A7[Table Management]
        A8[Discount Management]
    end
    
    subgraph "Cashier Role"
        C1[Create Orders]
        C2[View Orders]
        C3[Process Payments]
        C4[Refunds/Voids]
        C5[Generate Receipts]
        C6[Order Lookup]
    end
    
    subgraph "Inventory Role"
        I1[View Prep Queue]
        I2[Mark Order Working]
        I3[Update Item Status]
        I4[Complete Orders]
    end
    
    Admin[Admin User] --> A1
    Admin --> A2
    Admin --> A3
    Admin --> A4
    Admin --> A5
    Admin --> A6
    Admin --> A7
    Admin --> A8
    
    Cashier[Cashier User] --> C1
    Cashier --> C2
    Cashier --> C3
    Cashier --> C4
    Cashier --> C5
    Cashier --> C6
    
    Inventory[Inventory User] --> I1
    Inventory --> I2
    Inventory --> I3
    Inventory --> I4
    
    style Admin fill:#fff4e1
    style Cashier fill:#e1f5ff
    style Inventory fill:#f3e5f5
```

---

## 14. Data Flow - Order Creation to Receipt

```mermaid
flowchart LR
    subgraph "Order Creation"
        O1[Cashier Portal] -->|POST /api/v1/orders| O2[Backend API]
        O2 -->|Validate| O3[Business Rules]
        O3 -->|Create| O4[(Database)]
    end
    
    subgraph "Preparation"
        P1[Inventory Portal] -->|GET /api/v1/fulfillment/queue| P2[Backend API]
        P2 -->|Query| O4
        P1 -->|PUT /api/v1/order-items/{id}/status| P2
        P2 -->|Update| O4
    end
    
    subgraph "Payment"
        PAY1[Cashier Portal] -->|POST /api/v1/orders/{id}/payments| PAY2[Backend API]
        PAY2 -->|Create Payment| O4
        PAY2 -->|Update Order Status| O4
    end
    
    subgraph "Receipt"
        R1[Cashier Portal] -->|GET /api/v1/orders/{id}/receipt?format=text| R2[Backend API]
        R2 -->|Query Order| O4
        R2 -->|Generate text receipt| R3[Receipt Service]
        R3 -->|Return plain text| R1
    end
    
    O4 -.->|Data Flow| P2
    O4 -.->|Data Flow| PAY2
    O4 -.->|Data Flow| R2
    
    style O4 fill:#e8f5e9
    style O2 fill:#fff4e1
    style P2 fill:#e1f5ff
    style PAY2 fill:#f3e5f5
    style R2 fill:#fff4e1
```

---

## 15. Key Scenarios Summary

### Scenario 1: New Order Flow
1. **Cashier** creates order → Status: **New**
2. **Inventory** sees order in prep queue
3. **Inventory** marks order as "working" → Status: **Preparing**
4. **Inventory** prepares items (start_making → item_done → ready_for_pickup)
5. When ALL items ready → Status: **Pending for Bill**
6. **Cashier** processes payment → Status: **Paid**
7. **Inventory** marks completed → Status: **Completed**

### Scenario 2: Order Modification
1. Order in **Pending for Bill** status (all items ready)
2. Customer wants to add items
3. **Cashier** adds new items → Status: **Preparing** (auto-update)
4. **Inventory** prepares new items
5. When all items ready → Status: **Pending for Bill** (again)
6. **Cashier** processes payment

### Scenario 3: Refund Flow
1. Order is **Paid**
2. Customer requests refund
3. **Cashier/Admin** processes refund (full or partial)
4. System records refund reason and amount
5. Payment status: **refunded-full** or **refunded-partial**

### Scenario 4: Multi-Language
1. **Admin** configures translations (EN, FR, ZH)
2. **Cashier/Inventory** switches language in portal
3. Portal requests data with `language` parameter
4. Backend returns translated content
5. UI displays in selected language

### Scenario 5: Store Hours Validation
1. Order creation request
2. System checks store hours
3. If closed → Check for override (`ignore_store_hours`)
4. If override allowed (Admin/Cashier) → Allow order
5. If no override → Reject order

---

## 16. System Capabilities Summary

### ✅ What You Will Get (Phase 1)

**Admin Portal:**
- Complete store configuration (hours, tax, branding, theme)
- Product catalog management with images and translations
- User and role management
- Table and QR code management
- Order oversight and management
- Discount management
- Inventory tracking
- Payment/refund processing
- Reporting (orders, sales)
- Receipt generation

**Cashier Portal:**
- Fast order creation for walk-in customers
- Product search and selection
- Order modification (add items even when ready)
- Payment processing (cash, card, other)
- Receipt generation (plain text/HTML)
- Refund and void processing
- Order lookup and status viewing
- Multi-language support

**Inventory Portal:**
- View pending orders (status: New)
- Mark orders as "working" (auto-assign to user)
- Item-level status tracking (pending → start_making → item_done → ready_for_pickup)
- Real-time prep queue
- Filter by status, assigned user, prep station
- Complete orders after pickup
- Multi-language support

**Backend:**
- 116 REST API endpoints
- Multi-store ready architecture
- Multi-language support (EN, FR, ZH)
- Item-level status tracking
- Automatic order status updates
- Store hours validation
- Receipt generation (plain text/HTML)
- Comprehensive testing (100% API, >95% unit coverage)

**Database:**
- Complete data model (stores, products, orders, payments, fulfillment, inventory)
- Multi-language translation tables
- Audit trail support
- MSSQL database support

---

## Notes

- All diagrams use **Mermaid** syntax (supported by GitHub, GitLab, and many markdown viewers)
- Workflows are based on current requirements as of Phase 1
- Customer Portal is deferred to Phase 2 (shown as dashed/future in diagrams)
- All status transitions are validated server-side
- Multi-language support is available across all portals
- Order modification is allowed until order is Paid/Completed/Cancelled

