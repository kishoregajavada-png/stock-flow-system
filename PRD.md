# Project Requirement Document (PRD)
## Project: Stocks Flow System (Digital Inventory & Sales Tracker)
**Target Audience:** Traditional, Local Retail Store Owners (Kirana Shops)  
**Document Version:** 1.0  
**Date:** July 1, 2026  
**Status:** Ready for Review / Stakeholder Handoff  

---

## Table of Contents
1. [A. Project Overview & Scope](#a-project-overview--scope)
   - [1. Executive Summary](#1-executive-summary)
   - [2. Target Audience & User Profile](#2-target-audience--user-profile)
   - [3. Project Goals & Value Proposition](#3-project-goals--value-proposition)
2. [B. User Roles & Personas](#b-user-roles--personas)
   - [1. User Roles Matrix](#1-user-roles-matrix)
   - [2. User Personas](#2-user-personas)
3. [C. Functional Requirements (Feature Modules)](#c-functional-requirements-feature-modules)
   - [Module 1: Authentication & Setup](#module-1-authentication--setup)
   - [Module 2: Stock Inward Management](#module-2-stock-inward-management)
   - [Module 3: Real-Time Inventory Tracking](#module-3-real-time-inventory-tracking)
   - [Module 4: Sales Logging & Billing Module](#module-4-sales-logging--billing-module)
   - [Module 5: Analytics & Insights Dashboard](#module-5-analytics--insights-dashboard)
4. [D. Non-Functional Requirements](#d-non-functional-requirements)
   - [1. Simplicity & UX Design](#1-simplicity--ux-design)
   - [2. Performance & Speed](#2-performance--speed)
   - [3. Reliability, Data Persistence & Offline Mode](#3-reliability-data-persistence--offline-mode)
   - [4. Security & Access Control](#4-security--access-control)
5. [E. Technical & Architectural Blueprint](#e-technical--architectural-blueprint)
   - [1. Proposed Tech Stack](#1-proposed-tech-stack)
   - [2. Logical System Architecture](#2-logical-system-architecture)
   - [3. Entity-Relationship Diagram (ERD)](#3-entity-relationship-diagram-erd)
   - [4. Data Schema Specifications](#4-data-schema-specifications)

---

## A. Project Overview & Scope

### 1. Executive Summary
Traditional local grocery stores (commonly known as *Kirana* shops in India, or *bodegas* in other regions) serve as the backbone of local retail. Despite their high transactional volumes, they are managed primarily via manual ledger books ("Bahi Khata") or pure memory. This leads to key operational challenges: stock-outs of popular items, capital locked up in slow-moving inventory, and a lack of daily profit transparency. 

The **Stocks Flow System** is a lightweight, mobile-first, local-first web application designed to act as a digital inventory ledger and point-of-sale (POS) tracker. The system eliminates manual errors by logging stock arrivals, automatically deducting units during checkout, and delivering instantly understandable analytics on sales and profit margins.

### 2. Target Audience & User Profile
- **Primary Users:** Kirana/local grocery shop owners and their assistants.
- **Technical Literacy:** Low to moderate. They are highly comfortable using consumer mobile apps like WhatsApp, YouTube, and digital payment apps (e.g., UPI/PhonePe), but struggle with complex business ERP interfaces.
- **Primary Devices:** Mid-range Android smartphones and budget tablets.
- **Environment:** High-traffic counter spaces with frequent interruptions, fluctuating network connectivity, and dust/moisture.

### 3. Project Goals & Value Proposition
* **Real-time Inventory Ledger:** Automatically track inventory counts ($Current = Inward - Sold$) with zero manual audits.
* **Capital Optimization:** Identify slow-moving stock (dead stock) and fast-moving items, allowing owners to buy only what sells.
* **Margin Control:** Provide clear profit tracking and break down revenue vs. actual cost prices.
* **Low-Friction Operation:** Minimize keyboard input. Maximize visual feedback, barcode scanning, and touch-friendly controls.

---

## B. User Roles & Personas

### 1. User Roles Matrix

| Feature / Access Level | Admin / Shop Owner | Shop Assistant / Staff |
| :--- | :---: | :---: |
| **Log Sales / Checkout** | Yes | Yes |
| **Check Product Stock Availability** | Yes | Yes |
| **View Customer Billing History** | Yes | Yes (Today's history only) |
| **Add New Product / Log Inward Stock** | Yes | Yes (Under Owner Approval/Log) |
| **Edit Product Selling Prices** | Yes | No |
| **View Purchase Cost Prices / Suppliers**| Yes | No |
| **View Analytics, Net Profits & Margins** | Yes | No |
| **Manage Users & Staff Accounts** | Yes | No |

### 2. User Personas

#### Persona A: The Shop Owner (Admin)
* **Name:** Savita Devi  
* **Age:** 45  
* **Role:** Owner of "Savita General Store"  
* **Tech Comfort:** High in mobile messaging and digital payments; low in spreadsheet programs or traditional accounting software.  
* **Daily Frustrations:** 
  - Runs out of milk packets or cooking oil on busy mornings, sending customers to competitors.
  - Purchases bulk detergent boxes that sit on shelves for 6 months, tying up cash.
  - Spends 45 minutes every night counting cash and comparing it to vendor invoices to guess profit.
* **Goal:** A clear, dashboard view on her phone showing daily sales, estimated profit, and a list of items that need immediate reordering.

#### Persona B: The Shop Assistant (Staff)
* **Name:** Raju Kumar  
* **Age:** 19  
* **Role:** Counter Assistant  
* **Tech Comfort:** High. Fast at texting, browsing, and using smartphone shortcuts.  
* **Daily Frustrations:**
  - Struggles to recall prices of unlabelled items when the shop gets crowded.
  - Has to run back to the storeroom to check if a specific soap brand is in stock.
  - Needs to process transactions in under 15 seconds to avoid long queues.
* **Goal:** A fast search-and-tap POS interface to check prices and record customer transactions instantly.

---

## C. Functional Requirements (Feature Modules)

### Module 1: Authentication & Setup
* **Objective:** Enable secure, easy access with minimal onboarding friction.
* **User Actions:**
  1. **Quick Register/Login:** Users enter a mobile phone number and receive an OTP (One-Time Password) or use a simple, secure 4-digit PIN (highly preferred by local shop owners over complex text passwords).
  2. **Initial Store Setup:** Admin enters Store Name, Address, and selects default currency (e.g., ₹, $, EGP).
  3. **Category Pre-seeding:** The system automatically creates default categories (e.g., *Dairy, Grains & Pulses, Beverages, Snacks, Personal Care, Household*) during setup, which the user can edit or expand.
* **System Responses:**
  - Auto-generate default system roles (Owner/Staff).
  - Persist login session locally (biometric or fast PIN unlock) so users don't have to log in repeatedly throughout the day.

### Module 2: Stock Inward Management
* **Objective:** Allow fast logging of incoming stock batches with cost details.
* **User Actions:**
  1. **Scan or Search Product:** Scan a barcode via smartphone camera, or search the product by name.
  2. **Log Batch Details:**
     - **Product Name:** (Auto-filled if existing; text field if new).
     - **Category:** (Dropdown selection).
     - **Quantity Received:** (Numeric keypad).
     - **Supplier/Cost Price (CP):** Per unit price paid to distributor (Hidden from staff view).
     - **Selling Price (SP):** Per unit price charged to customer.
     - **Supplier Name:** Optional text field.
  3. **Submit Batch:** Single-click "Add Stock" button.
* **System Responses:**
  - Create or update the product record.
  - Create a new batch entry under `InventoryBatches`.
  - Recalculate total available stock for the product.
  - Provide a success animation and clear the form for the next entry (cursor automatically focusing back on the search/barcode input).

### Module 3: Real-Time Inventory Tracking
* **Objective:** Serve as a visual ledger displaying live stock counts and low-stock alerts.
* **User Actions:**
  1. **View Stock Ledger:** Browse list of all products sorted alphabetically or filtered by category.
  2. **Filter & Sort:** Toggle filters for "Out of Stock" or "Low Stock".
  3. **View Detail Page:** Tap on any product to see batch histories, suppliers, cost vs. selling price, and historical sales volumes.
* **System Responses:**
  - Maintain real-time quantity: $CurrentStock = \sum InwardBatches - \sum Sold$.
  - **Low Stock Threshold Alert:** 
    - **Red Status:** 0 units left (Out of Stock).
    - **Yellow Status:** Under 5 units left (Low Stock).
    - **Green Status:** 5+ units left (Healthy).
  - Allow the admin to customize the low-stock threshold (e.g., set to 10 for high-volume items like milk).

### Module 4: Sales Logging & Billing Module (Point of Sale)
* **Objective:** Rapidly log sales, deduct inventory, and checkout.
* **User Actions:**
  1. **Add Items to Cart:** 
     - Scan barcode or search product name.
     - Tap category icons to browse items, tapping once to add a unit to the cart.
  2. **Modify Quantity:** Use large `+` and `-` buttons next to cart items to change quantity.
  3. **Apply Round-off/Discount (Optional):** Enter a flat discount amount (e.g., rounding off a ₹102 bill to ₹100).
  4. **Select Payment Mode:** Tap "Cash", "UPI/Digital Wallet", or "Credit (Udhaar Ledger)".
  5. **Complete Checkout:** Tap "Print & Complete" or "WhatsApp Bill".
* **System Responses:**
  - Instantly deduct quantities from the oldest active inventory batches (First-In, First-Out model to preserve correct margins).
  - Record transaction and compile sale details.
  - Generate a lightweight digital receipt link (shareable via WhatsApp API query).

### Module 5: Analytics & Insights Dashboard
* **Objective:** Provide visual, simple financial metrics to the owner (Admin role only).
* **Metrics Provided:**
  - **Daily/Weekly/Monthly Sales:** Total revenue collected.
  - **Estimated Profit Margin:** Calculated using specific batch-level Cost Prices:
    $$\text{Gross Profit} = \sum (\text{Item Selling Price} - \text{Item Cost Price}) - \text{Discounts}$$
  - **Top 5 Selling Products:** Fast-moving goods (displayed as a visual bar chart with total units sold).
  - **Bottom 5 Selling Products:** Slow-moving goods (items that haven't sold in the last 30 days, alerting the owner to avoid reordering).
  - **Udhaar (Credit) Tracker:** A summary of unpaid client bills flagged under the "Credit" payment mode, showing total outstanding credit.

---

## D. Non-Functional Requirements

### 1. Simplicity & UX Design (Mobile-First)
* **Design Philosophy:** Clean, bold, high-contrast UI. Visual cues must replace text where possible.
* **Typography & UI Elements:** 
  - Sans-serif fonts optimized for mobile readability (e.g., *Outfit* or *Inter*).
  - Font sizes must not go below `14px` (minimum `16px` for buttons and inputs).
  - Minimum tap target of `48px x 48px` to support quick entries and prevent fat-finger mistakes.
* **Layout:** Bottom navigation bar for easy single-hand thumb operations on smartphones.

### 2. Performance & Speed
* **Search Latency:** The product search dropdown must respond in $<50\text{ ms}$. If typing "rice", matches (Basmati, Raw, Broken) must list instantly.
* **Offline Responsiveness:** Operations should not freeze when network connections change.

### 3. Reliability, Data Persistence & Offline Mode
* **Offline-First Storage:** Local transactions must be saved in the browser's persistent storage (IndexedDB or SQLite via WebAssembly).
* **Automatic Cloud Sync:** When internet connection is active, local database writes must sync immediately to the central cloud DB.
* **Automatic Recoverability:** If a browser is closed or refreshed mid-checkout, the checkout session must load from its last cached state.

### 4. Security & Access Control
* **Data Masking:** Cost Price (CP), supplier margins, and profit metrics must be completely stripped out of the client bundle if the logged-in user is a "Staff" role.
* **Audit Logs:** Log critical actions (e.g., editing prices, deleting sales transactions) with timestamp and user ID.

---

## E. Technical & Architectural Blueprint

### 1. Proposed Tech Stack

```mermaid
graph TD
    Client[Mobile Browser / Progressive Web App]
    ClientStyle[React / Next.js / Tailwind CSS]
    ClientStore[Dexie.js / IndexedDB - Offline Cache]
    Server[Vercel Serverless / Node.js API]
    Auth[Supabase Auth / OTP]
    Database[(Supabase PostgreSQL Database)]

    Client --> ClientStyle
    Client --> ClientStore
    Client -- Sync API --> Server
    Server --> Database
    Client -- Direct Auth --> Auth
```

* **Frontend:** **Vite + React** (or Next.js for rapid setup). Extremely lightweight, fast build and startup times, and solid PWA (Progressive Web App) support.
* **Styling:** **Vanilla CSS** with CSS Variables (or Tailwind CSS if requested) to create a custom, modern, high-contrast UI.
* **Backend & Database:** **Supabase (PostgreSQL)**. 
  - Provides instant RESTful APIs over the tables.
  - Built-in Phone OTP / Simple authentication.
  - Real-time listeners for instant syncing of stock numbers.
* **Offline Persistence:** **Dexie.js** (wrapper over browser IndexedDB) to manage local cache, sync queues, and offline logging.

---

### 2. Logical System Architecture
1. **Presentation Layer:** Responsively designed UI (Mobile, Tablet, Desktop) running as a PWA, capable of launching directly from a smartphone home screen.
2. **Synchronization Layer:** A Service Worker monitoring network status. When online, it pushes local queue records (from IndexedDB) to the database and pulls new inventory batches.
3. **Database Layer:** A relational DB modeling products, individual stock batches (to calculate changing cost prices over time), and sales receipts.

---

### 3. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    STORES ||--o{ USERS : "employs"
    STORES ||--o{ PRODUCTS : "stocks"
    PRODUCTS ||--o{ INVENTORY_BATCHES : "has"
    STORES ||--o{ SALES_TRANSACTIONS : "records"
    USERS ||--o{ SALES_TRANSACTIONS : "processes"
    SALES_TRANSACTIONS ||--|{ SALES_ITEMS : "contains"
    PRODUCTS ||--o{ SALES_ITEMS : "sold_in"
    INVENTORY_BATCHES ||--o{ SALES_ITEMS : "deducted_from"

    STORES {
        uuid id PK
        string store_name
        string currency_symbol
        timestamp created_at
    }
    USERS {
        uuid id PK
        uuid store_id FK
        string name
        string phone_number
        string role "Admin or Staff"
        string hashed_pin
    }
    PRODUCTS {
        uuid id PK
        uuid store_id FK
        string barcode UNIQUE
        string name
        string category
        integer min_stock_threshold
        integer total_current_stock
    }
    INVENTORY_BATCHES {
        uuid id PK
        uuid product_id FK
        numeric cost_price
        numeric selling_price
        integer quantity_received
        integer quantity_remaining
        string supplier_name
        timestamp inward_date
        timestamp expiry_date
    }
    SALES_TRANSACTIONS {
        uuid id PK
        uuid store_id FK
        uuid user_id FK
        timestamp transaction_date
        numeric subtotal
        numeric discount_amount
        numeric final_total
        string payment_mode "Cash, UPI, Credit, Card"
        string customer_name
        string customer_phone
    }
    SALES_ITEMS {
        uuid id PK
        uuid transaction_id FK
        uuid product_id FK
        uuid batch_id FK
        integer quantity
        numeric unit_price
        numeric unit_cost_price
    }
```

---

### 4. Data Schema Specifications

#### Table: `stores`
Stores organizational settings.
* `id` (UUID, Primary Key): Unique store identifier.
* `store_name` (VARCHAR): Name of the retail shop.
* `currency_symbol` (VARCHAR): Currency code or symbol (e.g., `₹`, `$`).
* `created_at` (TIMESTAMP): Date of setup.

#### Table: `users`
Tracks system operators (Admins & Staff).
* `id` (UUID, Primary Key): Unique operator identifier.
* `store_id` (UUID, Foreign Key): References `stores.id`.
* `name` (VARCHAR): User's full name.
* `phone_number` (VARCHAR, Unique): Used for login validation.
* `role` (VARCHAR): Either `Admin` or `Staff`.
* `hashed_pin` (VARCHAR): Hashed 4-digit entry PIN.

#### Table: `products`
The core items catalog list.
* `id` (UUID, Primary Key): Unique product identifier.
* `store_id` (UUID, Foreign Key): References `stores.id`.
* `barcode` (VARCHAR, Nullable): Barcode number for scanning.
* `name` (VARCHAR): Name of the product (e.g., "Tata Salt 1kg").
* `category` (VARCHAR): Category tags (e.g., "Grains & Pulses").
* `min_stock_threshold` (INTEGER): Default is `5`. Below this, warnings trigger.
* `total_current_stock` (INTEGER): The aggregate sum of units remaining in all active batches.

#### Table: `inventory_batches`
Tracks separate batches of stock arrivals. Essential for calculating variable costs over time (FIFO accounting).
* `id` (UUID, Primary Key): Unique batch identifier.
* `product_id` (UUID, Foreign Key): References `products.id`.
* `cost_price` (NUMERIC): Price paid per unit to the supplier.
* `selling_price` (NUMERIC): Default retail price set for this batch.
* `quantity_received` (INTEGER): Initial batch size.
* `quantity_remaining` (INTEGER): Unsold units left in this batch.
* `supplier_name` (VARCHAR, Nullable): Supplier reference.
* `inward_date` (TIMESTAMP): Date of stock entry.
* `expiry_date` (TIMESTAMP, Nullable): Date of batch expiry.

#### Table: `sales_transactions`
Captures summary billing/checkout data.
* `id` (UUID, Primary Key): Unique receipt identifier.
* `store_id` (UUID, Foreign Key): References `stores.id`.
* `user_id` (UUID, Foreign Key): References `users.id` (who processed the sale).
* `transaction_date` (TIMESTAMP): Date and time of sale.
* `subtotal` (NUMERIC): Aggregated price before discounts.
* `discount_amount` (NUMERIC): Cash deduction applied.
* `final_total` (NUMERIC): Final paid bill value.
* `payment_mode` (VARCHAR): `Cash`, `UPI`, `Credit`, or `Card`.
* `customer_name` (VARCHAR, Nullable): Helpful for billing credit accounts ("Udhaar").
* `customer_phone` (VARCHAR, Nullable): For WhatsApp invoice sharing.

#### Table: `sales_items`
Contains detailed itemizations for each sale. Stores transaction-level pricing to capture exact margins, even if store prices change later.
* `id` (UUID, Primary Key): Unique row identifier.
* `transaction_id` (UUID, Foreign Key): References `sales_transactions.id`.
* `product_id` (UUID, Foreign Key): References `products.id`.
* `batch_id` (UUID, Foreign Key): References `inventory_batches.id`.
* `quantity` (INTEGER): Number of units sold.
* `unit_price` (NUMERIC): Price per unit sold (Captured at sale time).
* `unit_cost_price` (NUMERIC): Cost price per unit (Captured from batch for accurate historical profit calculations).
