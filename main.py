import os
import json
import logging
from datetime import datetime
from bson import ObjectId
from flask import Flask, jsonify, request, send_from_directory
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ConfigurationError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- DATABASE LAYER ---
class AppDatabase:
    def __init__(self):
        self.is_mongodb = False
        self.client = None
        self.db = None
        self.json_file = "db.json"
        
        mongo_uri = os.getenv("MONGO_URI")
        if mongo_uri:
            try:
                logging.info("Attempting to connect to MongoDB Atlas...")
                # Timeout after 5 seconds to avoid hanging if network is down
                self.client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
                # Trigger a connection check
                self.client.server_info()
                self.db = self.client.get_database("stocks_flow")
                self.is_mongodb = True
                logging.info("Successfully connected to MongoDB Atlas!")
            except (ConnectionFailure, ConfigurationError, Exception) as e:
                logging.warning(f"MongoDB connection failed: {e}. Falling back to local JSON database.")
                self._init_local_db()
        else:
            logging.info("MONGO_URI not specified in environment. Running in Local JSON Database mode.")
            self._init_local_db()

    def _init_local_db(self):
        self.is_mongodb = False
        if not os.path.exists(self.json_file):
            initial_data = {
                "products": [],
                "inventory_batches": [],
                "sales_transactions": [],
                "sales_items": [],
                "users": []
            }
            with open(self.json_file, 'w') as f:
                json.dump(initial_data, f, indent=4)
            logging.info("Created new local database db.json")

    def _read_local_data(self):
        with open(self.json_file, 'r') as f:
            return json.load(f)

    def _write_local_data(self, data):
        with open(self.json_file, 'w') as f:
            json.dump(data, f, indent=4)

    # Generic CRUD operations helper
    def find(self, collection_name, query=None):
        if query is None:
            query = {}
        
        if self.is_mongodb:
            # Convert standard query dictionary
            processed_query = {}
            for k, v in query.items():
                if k == '_id' or k.endswith('_id'):
                    if isinstance(v, str) and ObjectId.is_valid(v):
                        processed_query[k] = ObjectId(v)
                    elif isinstance(v, dict) and '$in' in v:
                        processed_query[k] = {'$in': [ObjectId(x) if ObjectId.is_valid(x) else x for x in v['$in']]}
                    else:
                        processed_query[k] = v
                else:
                    processed_query[k] = v
            
            cursor = self.db[collection_name].find(processed_query)
            results = []
            for doc in cursor:
                doc['_id'] = str(doc['_id'])
                # Convert foreign keys
                for k, val in doc.items():
                    if isinstance(val, ObjectId):
                        doc[k] = str(val)
                    elif isinstance(val, datetime):
                        doc[k] = val.isoformat()
                results.append(doc)
            return results
        else:
            data = self._read_local_data()
            collection = data.get(collection_name, [])
            results = []
            for item in collection:
                match = True
                for k, v in query.items():
                    if k == '_id' or k.endswith('_id'):
                        # String comparison is fine in JSON mode
                        item_val = str(item.get(k))
                        if isinstance(v, dict) and '$in' in v:
                            if item_val not in [str(x) for x in v['$in']]:
                                match = False
                                break
                        elif item_val != str(v):
                            match = False
                            break
                    else:
                        if item.get(k) != v:
                            match = False
                            break
                if match:
                    results.append(item.copy())
            return results

    def insert_one(self, collection_name, document):
        if self.is_mongodb:
            # Convert any input string IDs to ObjectId if applicable
            processed_doc = document.copy()
            for k, v in processed_doc.items():
                if k.endswith('_id') and isinstance(v, str) and ObjectId.is_valid(v):
                    processed_doc[k] = ObjectId(v)
                elif isinstance(v, datetime):
                    processed_doc[k] = v  # MongoDB handles datetimes natively
            
            result = self.db[collection_name].insert_one(processed_doc)
            return str(result.inserted_id)
        else:
            data = self._read_local_data()
            if collection_name not in data:
                data[collection_name] = []
            
            # Generate simple string ID
            new_id = str(ObjectId())
            document['_id'] = new_id
            
            # Convert datetimes to strings for JSON serializability
            doc_to_save = document.copy()
            for k, v in doc_to_save.items():
                if isinstance(v, datetime):
                    doc_to_save[k] = v.isoformat()
            
            data[collection_name].append(doc_to_save)
            self._write_local_data(data)
            return new_id

    def update_one(self, collection_name, query, update_data):
        if self.is_mongodb:
            processed_query = {}
            for k, v in query.items():
                if k == '_id' or k.endswith('_id'):
                    processed_query[k] = ObjectId(v) if isinstance(v, str) and ObjectId.is_valid(v) else v
                else:
                    processed_query[k] = v
            
            # Format update data
            set_data = update_data.get('$set', update_data)
            processed_update = {}
            for k, v in set_data.items():
                if k.endswith('_id') and isinstance(v, str) and ObjectId.is_valid(v):
                    processed_update[k] = ObjectId(v)
                elif isinstance(v, datetime):
                    processed_update[k] = v
                else:
                    processed_update[k] = v
            
            self.db[collection_name].update_one(processed_query, {'$set': processed_update})
            return True
        else:
            data = self._read_local_data()
            collection = data.get(collection_name, [])
            updated = False
            for item in collection:
                match = True
                for k, v in query.items():
                    item_val = str(item.get(k)) if k == '_id' or k.endswith('_id') else item.get(k)
                    v_val = str(v) if k == '_id' or k.endswith('_id') else v
                    if item_val != v_val:
                        match = False
                        break
                if match:
                    set_data = update_data.get('$set', update_data)
                    for k, v in set_data.items():
                        if isinstance(v, datetime):
                            item[k] = v.isoformat()
                        else:
                            item[k] = v
                    updated = True
                    break
            if updated:
                self._write_local_data(data)
            return updated

    def delete_all(self, collection_name):
        if self.is_mongodb:
            self.db[collection_name].delete_many({})
        else:
            data = self._read_local_data()
            data[collection_name] = []
            self._write_local_data(data)

# Instantiate Database Service
db_service = AppDatabase()


# --- API ROUTING ---

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "online",
        "database_type": "MongoDB Atlas" if db_service.is_mongodb else "Local JSON Fallback (db.json)",
        "timestamp": datetime.now().isoformat()
    })

# --- PRODUCTS & BATCHES ---

@app.route('/api/products', methods=['GET'])
def get_products():
    products = db_service.find("products")
    sales_items = db_service.find("sales_items")
    
    # Calculate total sold stock for each product
    sold_counts = {}
    for item in sales_items:
        pid = item.get('product_id')
        qty = int(item.get('quantity', 0))
        sold_counts[pid] = sold_counts.get(pid, 0) + qty
        
    for p in products:
        p['total_sold_stock'] = sold_counts.get(p['_id'], 0)
        
    return jsonify(products)

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    barcode = data.get('barcode', '').strip()
    name = data.get('name', '').strip()
    category = data.get('category', 'General').strip()
    min_stock = int(data.get('min_stock_threshold', 5))
    
    if not name:
        return jsonify({"error": "Product Name is required"}), 400
        
    # Check if product with barcode or name already exists
    existing = None
    if barcode:
        existing = db_service.find("products", {"barcode": barcode})
    if not existing:
        existing = db_service.find("products", {"name": name})
        
    if existing:
        return jsonify({"error": f"Product '{name}' already exists in catalog."}), 400

    new_prod = {
        "barcode": barcode,
        "name": name,
        "category": category,
        "min_stock_threshold": min_stock,
        "total_current_stock": 0
    }
    
    inserted_id = db_service.insert_one("products", new_prod)
    new_prod['_id'] = inserted_id
    return jsonify(new_prod), 201

@app.route('/api/products/inward', methods=['POST'])
def add_inward_batch():
    data = request.json
    product_id = data.get('product_id')
    cost_price = float(data.get('cost_price') or 0)
    selling_price = float(data.get('selling_price') or 0)
    quantity_received = int(data.get('quantity_received') or 0)
    supplier_name = (data.get('supplier_name') or 'General Supplier').strip()
    
    if not product_id:
        return jsonify({"error": "Product ID is required"}), 400
    if quantity_received <= 0:
        return jsonify({"error": "Quantity must be greater than 0"}), 400
        
    products = db_service.find("products", {"_id": product_id})
    if not products:
        return jsonify({"error": "Product not found"}), 404
    product = products[0]

    # Create Batch record
    new_batch = {
        "product_id": product_id,
        "cost_price": cost_price,
        "selling_price": selling_price,
        "quantity_received": quantity_received,
        "quantity_remaining": quantity_received,
        "supplier_name": supplier_name,
        "inward_date": datetime.utcnow()
    }
    
    batch_id = db_service.insert_one("inventory_batches", new_batch)
    
    # Update Product Stock
    new_total_stock = product.get('total_current_stock', 0) + quantity_received
    db_service.update_one("products", {"_id": product_id}, {"total_current_stock": new_total_stock})
    
    return jsonify({
        "message": "Stock inward logged successfully",
        "batch_id": batch_id,
        "new_total_stock": new_total_stock
    }), 201

# --- SALES & CHECKOUT (FIFO IMPLEMENTATION) ---

@app.route('/api/sales', methods=['POST'])
def log_sale():
    data = request.json
    cart_items = data.get('items', [])  # list of { product_id, quantity }
    discount_amount = float(data.get('discount_amount', 0))
    payment_mode = data.get('payment_mode', 'Cash').strip()
    customer_name = data.get('customer_name', '').strip()
    customer_phone = data.get('customer_phone', '').strip()

    if not cart_items:
        return jsonify({"error": "Cart cannot be empty"}), 400

    # 1. Validate stock levels before making any database updates
    products_cache = {}
    for item in cart_items:
        pid = item['product_id']
        qty = int(item['quantity'])
        
        products = db_service.find("products", {"_id": pid})
        if not products:
            return jsonify({"error": f"Product with ID {pid} not found"}), 404
        product = products[0]
        
        if product['total_current_stock'] < qty:
            return jsonify({"error": f"Insufficient stock for '{product['name']}'. Requested: {qty}, Available: {product['total_current_stock']}"}), 400
        
        products_cache[pid] = product

    # 2. Insert Sales Transaction header
    subtotal = 0.0
    sales_item_records = []
    
    # Calculate transaction-level details first by processing cart items (FIFO)
    for item in cart_items:
        pid = item['product_id']
        qty_to_sell = int(item['quantity'])
        product = products_cache[pid]
        
        # Get active batches for product sorted by inward date (FIFO order)
        batches = db_service.find("inventory_batches", {"product_id": pid})
        # Filter batches with remaining stock in python (for robustness in both JSON and Mongo)
        active_batches = [b for b in batches if b.get('quantity_remaining', 0) > 0]
        # Sort by inward_date string or date object
        active_batches.sort(key=lambda x: x.get('inward_date'))

        sold_quantity_remaining = qty_to_sell
        
        for batch in active_batches:
            if sold_quantity_remaining <= 0:
                break
                
            batch_rem = batch['quantity_remaining']
            sell_from_batch = min(sold_quantity_remaining, batch_rem)
            
            # Subtotal contribution
            subtotal += sell_from_batch * batch['selling_price']
            
            sales_item_records.append({
                "product_id": pid,
                "batch_id": batch['_id'],
                "quantity": sell_from_batch,
                "unit_price": batch['selling_price'],
                "unit_cost_price": batch['cost_price']
            })
            
            sold_quantity_remaining -= sell_from_batch

    final_total = max(0.0, subtotal - discount_amount)
    
    transaction_header = {
        "transaction_date": datetime.utcnow(),
        "subtotal": subtotal,
        "discount_amount": discount_amount,
        "final_total": final_total,
        "payment_mode": payment_mode,
        "customer_name": customer_name,
        "customer_phone": customer_phone
    }
    
    transaction_id = db_service.insert_one("sales_transactions", transaction_header)

    # 3. Perform deductions and save detailed sales items
    for item_record in sales_item_records:
        item_record['transaction_id'] = transaction_id
        db_service.insert_one("sales_items", item_record)
        
        # Deduct quantity from inventory batch
        batch_id = item_record['batch_id']
        batches = db_service.find("inventory_batches", {"_id": batch_id})
        if batches:
            batch = batches[0]
            new_remaining = batch['quantity_remaining'] - item_record['quantity']
            db_service.update_one("inventory_batches", {"_id": batch_id}, {"quantity_remaining": new_remaining})
            
        # Deduct quantity from overall product table
        pid = item_record['product_id']
        product = products_cache[pid]
        new_total_stock = product['total_current_stock'] - item_record['quantity']
        db_service.update_one("products", {"_id": pid}, {"total_current_stock": new_total_stock})
        products_cache[pid]['total_current_stock'] = new_total_stock  # Update cache

    return jsonify({
        "message": "Sale transaction processed successfully",
        "transaction_id": transaction_id,
        "subtotal": subtotal,
        "final_total": final_total
    }), 201

# --- REPORTING & ANALYTICS ---

@app.route('/api/reports/dashboard', methods=['GET'])
def get_dashboard_data():
    transactions = db_service.find("sales_transactions")
    sales_items = db_service.find("sales_items")
    products = db_service.find("products")
    
    # Financial metrics
    total_revenue = sum(t.get('final_total', 0) for t in transactions)
    total_discounts = sum(t.get('discount_amount', 0) for t in transactions)
    
    # Calculate profit from individual sale items
    total_cost = sum(item.get('quantity', 0) * item.get('unit_cost_price', 0) for item in sales_items)
    # Estimated Gross Profit = (selling_price * qty) - (cost_price * qty) - discounts
    # Note: subtotal represents raw selling_price * qty, so gross profit = subtotal - cost - discounts
    subtotal_sum = sum(t.get('subtotal', 0) for t in transactions)
    estimated_profit = max(0.0, subtotal_sum - total_cost - total_discounts)
    
    # Sales volume tracking by product
    product_sales_volume = {}
    for item in sales_items:
        pid = item['product_id']
        qty = item['quantity']
        product_sales_volume[pid] = product_sales_volume.get(pid, 0) + qty

    # Create mapping of product ID -> Product Name
    prod_map = {p['_id']: p['name'] for p in products}
    
    # Rank Products
    ranked_products = []
    for pid, volume in product_sales_volume.items():
        name = prod_map.get(pid, "Deleted Product")
        ranked_products.append({"product_id": pid, "name": name, "volume": volume})
        
    # Sort descending for top-selling, ascending for bottom-selling
    ranked_products.sort(key=lambda x: x['volume'], reverse=True)
    top_selling = ranked_products[:5]
    
    # Find slow-moving/bottom products (include products with 0 sales)
    all_product_ids_sold = set(product_sales_volume.keys())
    slow_moving = []
    for p in products:
        if p['_id'] not in all_product_ids_sold:
            slow_moving.append({"product_id": p['_id'], "name": p['name'], "volume": 0})
            
    # If we need more bottom sellers, add the ones with lowest volume
    if len(slow_moving) < 5:
        bottom_sellers = list(reversed(ranked_products))
        for b in bottom_sellers:
            if b['product_id'] not in [x['product_id'] for x in slow_moving]:
                slow_moving.append(b)
                if len(slow_moving) >= 5:
                    break
                    
    # Low stock alerts list
    low_stock_alerts = []
    for p in products:
        threshold = p.get('min_stock_threshold', 5)
        stock = p.get('total_current_stock', 0)
        if stock <= threshold:
            low_stock_alerts.append({
                "product_id": p['_id'],
                "name": p['name'],
                "stock": stock,
                "threshold": threshold,
                "status": "Out of Stock" if stock == 0 else "Low Stock"
            })

    return jsonify({
        "revenue": total_revenue,
        "profit": estimated_profit,
        "discounts": total_discounts,
        "transactions_count": len(transactions),
        "top_selling": top_selling,
        "bottom_selling": slow_moving[:5],
        "low_stock_alerts": low_stock_alerts
    })

@app.route('/api/reports/udhaar', methods=['GET'])
def get_udhaar_ledger():
    # Filter sales_transactions where payment_mode is 'Credit' or 'Udhaar'
    all_txs = db_service.find("sales_transactions")
    udhaar_txs = [t for t in all_txs if t.get('payment_mode') in ['Credit', 'Udhaar']]
    # Sort by transaction date descending
    udhaar_txs.sort(key=lambda x: x.get('transaction_date', ''), reverse=True)
    return jsonify(udhaar_txs)

# --- DEMO SEEDING ROUTE ---

@app.route('/api/seed', methods=['POST'])
def seed_database():
    # Clean databases
    db_service.delete_all("products")
    db_service.delete_all("inventory_batches")
    db_service.delete_all("sales_transactions")
    db_service.delete_all("sales_items")
    db_service.delete_all("users")
    
    # 1. Seed Users
    owner_user = {
        "name": "Savita Devi",
        "phone_number": "9999988888",
        "role": "Admin",
        "hashed_pin": "1234"  # simple for demo
    }
    staff_user = {
        "name": "Raju Kumar",
        "phone_number": "7777766666",
        "role": "Staff",
        "hashed_pin": "5678"
    }
    db_service.insert_one("users", owner_user)
    db_service.insert_one("users", staff_user)
    
    # 2. Seed Products
    products_to_seed = [
        {"name": "Tata Salt 1kg", "category": "Grains & Pulses", "min_stock_threshold": 10, "barcode": "8901058002315"},
        {"name": "Fortune Sunflower Oil 1L", "category": "Dairy, Oils & Eggs", "min_stock_threshold": 8, "barcode": "8906007281314"},
        {"name": "Aashirvaad Atta 5kg", "category": "Grains & Pulses", "min_stock_threshold": 5, "barcode": "8901725181224"},
        {"name": "Amul Butter 100g", "category": "Dairy, Oils & Eggs", "min_stock_threshold": 6, "barcode": "8901262010041"},
        {"name": "Maggi Noodles 2-Min 70g", "category": "Snacks & Packaged", "min_stock_threshold": 15, "barcode": "8901058895627"},
        {"name": "Colgate Strong Teeth 150g", "category": "Personal Care", "min_stock_threshold": 5, "barcode": "8901147035651"},
        {"name": "Vim Dishwash Bar 155g", "category": "Household", "min_stock_threshold": 10, "barcode": "8901030753006"},
        {"name": "Britannia Marie Gold 250g", "category": "Snacks & Packaged", "min_stock_threshold": 12, "barcode": "8901063142273"},
        {"name": "Brooke Bond Red Label Tea 250g", "category": "Beverages", "min_stock_threshold": 5, "barcode": "8901030784963"}
    ]
    
    inserted_products = []
    for p in products_to_seed:
        p['total_current_stock'] = 0
        pid = db_service.insert_one("products", p)
        p['_id'] = pid
        inserted_products.append(p)
        
    # 3. Seed Batches (Inward stock)
    # We will seed some active stock, and some partially depleted stock
    batches_data = [
        # Tata Salt: 2 batches (one older, one newer)
        {"prod_idx": 0, "cp": 18.0, "sp": 22.0, "qty": 30, "rem": 10, "days_ago": 10},
        {"prod_idx": 0, "cp": 19.0, "sp": 24.0, "qty": 50, "rem": 50, "days_ago": 2},
        # Fortune Sunflower Oil: 1 batch
        {"prod_idx": 1, "cp": 110.0, "sp": 135.0, "qty": 20, "rem": 15, "days_ago": 8},
        # Aashirvaad Atta: 1 batch (very low remaining stock -> triggers alert)
        {"prod_idx": 2, "cp": 210.0, "sp": 250.0, "qty": 15, "rem": 3, "days_ago": 15},
        # Amul Butter: 1 batch
        {"prod_idx": 3, "cp": 42.0, "sp": 50.0, "qty": 30, "rem": 25, "days_ago": 5},
        # Maggi Noodles: 2 batches
        {"prod_idx": 4, "cp": 11.5, "sp": 14.0, "qty": 100, "rem": 12, "days_ago": 12},  # Triggers alert
        {"prod_idx": 4, "cp": 12.0, "sp": 14.0, "qty": 100, "rem": 100, "days_ago": 1},
        # Colgate: 1 batch
        {"prod_idx": 5, "cp": 50.0, "sp": 65.0, "qty": 25, "rem": 20, "days_ago": 6},
        # Vim Bar: 1 batch (Out of stock -> triggers alert)
        {"prod_idx": 6, "cp": 8.0, "sp": 10.0, "qty": 50, "rem": 0, "days_ago": 20},
        # Marie Gold: 1 batch
        {"prod_idx": 7, "cp": 22.0, "sp": 30.0, "qty": 40, "rem": 30, "days_ago": 4},
        # Red Label Tea: 1 batch
        {"prod_idx": 8, "cp": 70.0, "sp": 90.0, "qty": 20, "rem": 18, "days_ago": 7}
    ]
    
    # Keep track of active batches to deduct from in sales simulation
    batch_map = {} # prod_id -> list of batches
    
    for b in batches_data:
        p = inserted_products[b['prod_idx']]
        pid = p['_id']
        inward_dt = datetime.utcnow()
        # Calculate date offset using a simple hack or just saving datetime object
        
        batch_record = {
            "product_id": pid,
            "cost_price": b['cp'],
            "selling_price": b['sp'],
            "quantity_received": b['qty'],
            "quantity_remaining": b['rem'],
            "supplier_name": "Standard Wholesalers",
            "inward_date": inward_dt
        }
        bid = db_service.insert_one("inventory_batches", batch_record)
        batch_record['_id'] = bid
        
        if pid not in batch_map:
            batch_map[pid] = []
        batch_map[pid].append(batch_record)
        
        # Increment product stock
        p['total_current_stock'] += b['rem']
        db_service.update_one("products", {"_id": pid}, {"total_current_stock": p['total_current_stock']})

    # 4. Seed Sales Transactions (Simulate previous sales history)
    # We will simulate 3 days of sales history
    sales_simulations = [
        {
            "days_ago": 3,
            "items": [{"prod_idx": 0, "qty": 5}, {"prod_idx": 1, "qty": 2}, {"prod_idx": 4, "qty": 10}],
            "discount": 5.0, "pay_mode": "Cash", "cust": "Karan Johar", "phone": "9898989898"
        },
        {
            "days_ago": 2,
            "items": [{"prod_idx": 2, "qty": 4}, {"prod_idx": 3, "qty": 3}, {"prod_idx": 7, "qty": 5}],
            "discount": 10.0, "pay_mode": "UPI", "cust": "Alia Bhatt", "phone": "9797979797"
        },
        {
            "days_ago": 1,
            "items": [{"prod_idx": 0, "qty": 15}, {"prod_idx": 4, "qty": 20}, {"prod_idx": 6, "qty": 10}],
            "discount": 0.0, "pay_mode": "Credit", "cust": "Shyam Sundar", "phone": "9123456789" # Udhaar
        }
    ]
    
    for sale in sales_simulations:
        tx_subtotal = 0.0
        tx_items = []
        
        for sale_item in sale['items']:
            p = inserted_products[sale_item['prod_idx']]
            pid = p['_id']
            qty = sale_item['qty']
            
            # Simple simulation: just pick the first batch for this product
            b = batch_map[pid][0]
            tx_subtotal += qty * b['selling_price']
            
            tx_items.append({
                "product_id": pid,
                "batch_id": b['_id'],
                "quantity": qty,
                "unit_price": b['selling_price'],
                "unit_cost_price": b['cost_price']
            })
            
        final_tot = max(0.0, tx_subtotal - sale['discount'])
        
        tx_header = {
            "transaction_date": datetime.utcnow(),
            "subtotal": tx_subtotal,
            "discount_amount": sale['discount'],
            "final_total": final_tot,
            "payment_mode": sale['pay_mode'],
            "customer_name": sale['cust'],
            "customer_phone": sale['phone']
        }
        
        tid = db_service.insert_one("sales_transactions", tx_header)
        for ti in tx_items:
            ti['transaction_id'] = tid
            db_service.insert_one("sales_items", ti)

    return jsonify({"message": "Database seeded with default products, stock, and transaction logs!"})


if __name__ == '__main__':
    # Server runs on port 5000 by default
    app.run(host='0.0.0.0', port=5000, debug=True)
