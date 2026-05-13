# app.py - Main Flask Application
from flask import Flask, request, jsonify, session, render_template_string
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import os
from functools import wraps

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string-change-this'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Database Models
class User(db.Model):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('inventory_officer', 'dispatch_officer', 'collection_officer', name='user_roles'), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Category(db.Model):
    __tablename__ = 'categories'
    
    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Supplier(db.Model):
    __tablename__ = 'suppliers'
    
    supplier_id = db.Column(db.Integer, primary_key=True)
    supplier_name = db.Column(db.String(100), nullable=False)
    contact_person = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Item(db.Model):
    __tablename__ = 'items'
    
    item_id = db.Column(db.Integer, primary_key=True)
    item_code = db.Column(db.String(50), unique=True, nullable=False)
    item_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'))
    unit_of_measure = db.Column(db.String(20))
    unit_price = db.Column(db.Numeric(10, 2))
    reorder_point = db.Column(db.Integer, default=0)
    current_stock = db.Column(db.Integer, default=0)
    reserved_stock = db.Column(db.Integer, default=0)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.supplier_id'))
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = db.relationship('Category', backref='items')
    supplier = db.relationship('Supplier', backref='items')
    creator = db.relationship('User', backref='created_items')

class DispatchOrder(db.Model):
    __tablename__ = 'dispatch_orders'
    
    dispatch_id = db.Column(db.Integer, primary_key=True)
    dispatch_number = db.Column(db.String(50), unique=True, nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_address = db.Column(db.Text, nullable=False)
    customer_phone = db.Column(db.String(20))
    dispatch_date = db.Column(db.Date)
    status = db.Column(db.Enum('pending', 'approved', 'dispatched', 'delivered', 'cancelled', name='dispatch_status'), default='pending')
    total_amount = db.Column(db.Numeric(10, 2))
    created_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    approved_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    dispatched_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class DispatchItem(db.Model):
    __tablename__ = 'dispatch_items'
    
    dispatch_item_id = db.Column(db.Integer, primary_key=True)
    dispatch_id = db.Column(db.Integer, db.ForeignKey('dispatch_orders.dispatch_id'))
    item_id = db.Column(db.Integer, db.ForeignKey('items.item_id'))
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2))
    total_price = db.Column(db.Numeric(10, 2))
    
    dispatch_order = db.relationship('DispatchOrder', backref='items')
    item = db.relationship('Item', backref='dispatch_items')

class CollectionOrder(db.Model):
    __tablename__ = 'collection_orders'
    
    collection_id = db.Column(db.Integer, primary_key=True)
    collection_number = db.Column(db.String(50), unique=True, nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.supplier_id'))
    collection_date = db.Column(db.Date)
    status = db.Column(db.Enum('pending', 'received', 'inspected', 'completed', name='collection_status'), default='pending')
    total_items = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text)
    received_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    inspected_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    supplier = db.relationship('Supplier', backref='collection_orders')

class CollectionItem(db.Model):
    __tablename__ = 'collection_items'
    
    collection_item_id = db.Column(db.Integer, primary_key=True)
    collection_id = db.Column(db.Integer, db.ForeignKey('collection_orders.collection_id'))
    item_id = db.Column(db.Integer, db.ForeignKey('items.item_id'))
    expected_quantity = db.Column(db.Integer, nullable=False)
    received_quantity = db.Column(db.Integer, default=0)
    quality_status = db.Column(db.Enum('pending', 'passed', 'failed', name='quality_status'), default='pending')
    notes = db.Column(db.Text)
    
    collection_order = db.relationship('CollectionOrder', backref='items')
    item = db.relationship('Item', backref='collection_items')

class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    
    movement_id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('items.item_id'), nullable=False)
    movement_type = db.Column(db.Enum('in', 'out', 'adjustment', name='movement_type'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    reference_type = db.Column(db.Enum('dispatch', 'collection', 'adjustment', name='reference_type'), nullable=False)
    reference_id = db.Column(db.Integer)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    item = db.relationship('Item', backref='stock_movements')
    creator = db.relationship('User', backref='stock_movements')

# Authentication and Authorization Decorators
def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)
            
            if not user or user.role not in allowed_roles:
                return jsonify({'message': 'Insufficient permissions'}), 403
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Utility Functions
def generate_dispatch_number():
    import random
    import string
    return 'DSP' + ''.join(random.choices(string.digits, k=6))

def generate_collection_number():
    import random
    import string
    return 'COL' + ''.join(random.choices(string.digits, k=6))

def create_stock_movement(item_id, movement_type, quantity, reference_type, reference_id=None, notes=None, created_by=None):
    movement = StockMovement(
        item_id=item_id,
        movement_type=movement_type,
        quantity=quantity,
        reference_type=reference_type,
        reference_id=reference_id,
        notes=notes,
        created_by=created_by
    )
    db.session.add(movement)
    return movement

# Authentication Routes
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400
    
    user = User.query.filter_by(username=username, is_active=True).first()
    
    if user and bcrypt.check_password_hash(user.password_hash, password):
        access_token = create_access_token(identity=user.user_id)
        return jsonify({
            'access_token': access_token,
            'user': {
                'user_id': user.user_id,
                'username': user.username,
                'role': user.role,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }), 200
    
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    return jsonify({
        'user_id': user.user_id,
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'first_name': user.first_name,
        'last_name': user.last_name
    }), 200

# Inventory Routes (Inventory Officer Only)
@app.route('/api/inventory/items', methods=['GET'])
@role_required(['inventory_officer', 'dispatch_officer', 'collection_officer'])
def get_items():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    items = Item.query.filter_by(is_active=True).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    items_data = []
    for item in items.items:
        items_data.append({
            'item_id': item.item_id,
            'item_code': item.item_code,
            'item_name': item.item_name,
            'description': item.description,
            'current_stock': item.current_stock,
            'reserved_stock': item.reserved_stock,
            'available_stock': item.current_stock - item.reserved_stock,
            'reorder_point': item.reorder_point,
            'unit_price': float(item.unit_price) if item.unit_price else 0,
            'category': item.category.category_name if item.category else None,
            'supplier': item.supplier.supplier_name if item.supplier else None
        })
    
    return jsonify({
        'items': items_data,
        'total': items.total,
        'pages': items.pages,
        'current_page': items.page
    }), 200

@app.route('/api/inventory/items', methods=['POST'])
@role_required(['inventory_officer'])
def create_item():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    # Check if item code already exists
    existing_item = Item.query.filter_by(item_code=data.get('item_code')).first()
    if existing_item:
        return jsonify({'message': 'Item code already exists'}), 400
    
    item = Item(
        item_code=data.get('item_code'),
        item_name=data.get('item_name'),
        description=data.get('description', ''),
        category_id=data.get('category_id'),
        unit_of_measure=data.get('unit_of_measure'),
        unit_price=data.get('unit_price', 0),
        reorder_point=data.get('reorder_point', 0),
        current_stock=data.get('current_stock', 0),
        supplier_id=data.get('supplier_id'),
        created_by=current_user_id
    )
    
    db.session.add(item)
    db.session.commit()
    
    # Create initial stock movement if current_stock > 0
    if item.current_stock > 0:
        create_stock_movement(
            item_id=item.item_id,
            movement_type='in',
            quantity=item.current_stock,
            reference_type='adjustment',
            notes='Initial stock entry',
            created_by=current_user_id
        )
        db.session.commit()
    
    return jsonify({'message': 'Item created successfully', 'item_id': item.item_id}), 201

@app.route('/api/inventory/items/<int:item_id>', methods=['PUT'])
@role_required(['inventory_officer'])
def update_item(item_id):
    current_user_id = get_jwt_identity()
    item = Item.query.get_or_404(item_id)
    data = request.get_json()
    
    item.item_name = data.get('item_name', item.item_name)
    item.description = data.get('description', item.description)
    item.category_id = data.get('category_id', item.category_id)
    item.unit_of_measure = data.get('unit_of_measure', item.unit_of_measure)
    item.unit_price = data.get('unit_price', item.unit_price)
    item.reorder_point = data.get('reorder_point', item.reorder_point)
    item.supplier_id = data.get('supplier_id', item.supplier_id)
    
    db.session.commit()
    
    return jsonify({'message': 'Item updated successfully'}), 200

@app.route('/api/inventory/adjustment', methods=['POST'])
@role_required(['inventory_officer'])
def stock_adjustment():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    item_id = data.get('item_id')
    adjustment_qty = data.get('quantity', 0)
    notes = data.get('notes', '')
    
    item = Item.query.get_or_404(item_id)
    
    # Update stock
    item.current_stock += adjustment_qty
    
    # Ensure stock doesn't go negative
    if item.current_stock < 0:
        return jsonify({'message': 'Insufficient stock for adjustment'}), 400
    
    # Create stock movement record
    movement_type = 'in' if adjustment_qty > 0 else 'out'
    create_stock_movement(
        item_id=item_id,
        movement_type=movement_type,
        quantity=abs(adjustment_qty),
        reference_type='adjustment',
        notes=notes,
        created_by=current_user_id
    )
    
    db.session.commit()
    
    return jsonify({'message': 'Stock adjustment completed'}), 200

@app.route('/api/inventory/low-stock', methods=['GET'])
@role_required(['inventory_officer'])
def get_low_stock_items():
    low_stock_items = Item.query.filter(
        Item.current_stock <= Item.reorder_point,
        Item.is_active == True
    ).all()
    
    items_data = []
    for item in low_stock_items:
        items_data.append({
            'item_id': item.item_id,
            'item_code': item.item_code,
            'item_name': item.item_name,
            'current_stock': item.current_stock,
            'reorder_point': item.reorder_point,
            'shortage': item.reorder_point - item.current_stock
        })
    
    return jsonify({'low_stock_items': items_data}), 200

# Dispatch Routes (Dispatch Officer)
@app.route('/api/dispatch/orders', methods=['GET'])
@role_required(['dispatch_officer', 'inventory_officer'])
def get_dispatch_orders():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status_filter = request.args.get('status')
    
    query = DispatchOrder.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    orders = query.order_by(DispatchOrder.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    orders_data = []
    for order in orders.items:
        orders_data.append({
            'dispatch_id': order.dispatch_id,
            'dispatch_number': order.dispatch_number,
            'customer_name': order.customer_name,
            'customer_address': order.customer_address,
            'dispatch_date': order.dispatch_date.isoformat() if order.dispatch_date else None,
            'status': order.status,
            'total_amount': float(order.total_amount) if order.total_amount else 0,
            'created_at': order.created_at.isoformat()
        })
    
    return jsonify({
        'orders': orders_data,
        'total': orders.total,
        'pages': orders.pages,
        'current_page': orders.page
    }), 200

@app.route('/api/dispatch/orders', methods=['POST'])
@role_required(['dispatch_officer'])
def create_dispatch_order():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    # Create dispatch order
    dispatch_order = DispatchOrder(
        dispatch_number=generate_dispatch_number(),
        customer_name=data.get('customer_name'),
        customer_address=data.get('customer_address'),
        customer_phone=data.get('customer_phone'),
        dispatch_date=datetime.strptime(data.get('dispatch_date'), '%Y-%m-%d').date() if data.get('dispatch_date') else None,
        created_by=current_user_id
    )
    
    db.session.add(dispatch_order)
    db.session.flush()  # Get the dispatch_id
    
    total_amount = 0
    items_data = data.get('items', [])
    
    for item_data in items_data:
        item_id = item_data.get('item_id')
        quantity = item_data.get('quantity')
        
        # Check stock availability
        item = Item.query.get(item_id)
        available_stock = item.current_stock - item.reserved_stock
        
        if available_stock < quantity:
            return jsonify({'message': f'Insufficient stock for item {item.item_name}'}), 400
        
        # Reserve stock
        item.reserved_stock += quantity
        
        # Create dispatch item
        unit_price = item_data.get('unit_price', item.unit_price)
        total_price = quantity * float(unit_price)
        
        dispatch_item = DispatchItem(
            dispatch_id=dispatch_order.dispatch_id,
            item_id=item_id,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price
        )
        
        db.session.add(dispatch_item)
        total_amount += total_price
    
    dispatch_order.total_amount = total_amount
    
    # Auto-approve if total amount is below threshold (e.g., 1000)
    if total_amount <= 1000:
        dispatch_order.status = 'approved'
        dispatch_order.approved_by = current_user_id
    
    db.session.commit()
    
    return jsonify({
        'message': 'Dispatch order created successfully',
        'dispatch_id': dispatch_order.dispatch_id,
        'status': dispatch_order.status
    }), 201

@app.route('/api/dispatch/orders/<int:dispatch_id>/approve', methods=['POST'])
@role_required(['dispatch_officer', 'inventory_officer'])
def approve_dispatch_order(dispatch_id):
    current_user_id = get_jwt_identity()
    dispatch_order = DispatchOrder.query.get_or_404(dispatch_id)
    
    if dispatch_order.status != 'pending':
        return jsonify({'message': 'Order cannot be approved in current status'}), 400
    
    dispatch_order.status = 'approved'
    dispatch_order.approved_by = current_user_id
    
    db.session.commit()
    
    return jsonify({'message': 'Dispatch order approved successfully'}), 200

@app.route('/api/dispatch/orders/<int:dispatch_id>/dispatch', methods=['POST'])
@role_required(['dispatch_officer'])
def dispatch_order(dispatch_id):
    current_user_id = get_jwt_identity()
    dispatch_order = DispatchOrder.query.get_or_404(dispatch_id)
    
    if dispatch_order.status != 'approved':
        return jsonify({'message': 'Order must be approved before dispatch'}), 400
    
    # Move reserved stock to actual dispatch
    for dispatch_item in dispatch_order.items:
        item = dispatch_item.item
        
        # Reduce current stock and reserved stock
        item.current_stock -= dispatch_item.quantity
        item.reserved_stock -= dispatch_item.quantity
        
        # Create stock movement
        create_stock_movement(
            item_id=item.item_id,
            movement_type='out',
            quantity=dispatch_item.quantity,
            reference_type='dispatch',
            reference_id=dispatch_id,
            created_by=current_user_id
        )
    
    dispatch_order.status = 'dispatched'
    dispatch_order.dispatched_by = current_user_id
    
    db.session.commit()
    
    return jsonify({'message': 'Order dispatched successfully'}), 200

# Collection Routes (Collection Officer)
@app.route('/api/collection/orders', methods=['GET'])
@role_required(['collection_officer', 'inventory_officer'])
def get_collection_orders():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    orders = CollectionOrder.query.order_by(CollectionOrder.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    orders_data = []
    for order in orders.items:
        orders_data.append({
            'collection_id': order.collection_id,
            'collection_number': order.collection_number,
            'supplier_name': order.supplier.supplier_name if order.supplier else None,
            'collection_date': order.collection_date.isoformat() if order.collection_date else None,
            'status': order.status,
            'total_items': order.total_items,
            'notes': order.notes,
            'created_at': order.created_at.isoformat()
        })
    
    return jsonify({
        'orders': orders_data,
        'total': orders.total,
        'pages': orders.pages,
        'current_page': orders.page
    }), 200

@app.route('/api/collection/orders', methods=['POST'])
@role_required(['collection_officer'])
def create_collection_order():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    collection_order = CollectionOrder(
        collection_number=generate_collection_number(),
        supplier_id=data.get('supplier_id'),
        collection_date=datetime.strptime(data.get('collection_date'), '%Y-%m-%d').date() if data.get('collection_date') else None,
        notes=data.get('notes', '')
    )
    
    db.session.add(collection_order)
    db.session.flush()
    
    items_data = data.get('items', [])
    total_items = 0
    
    for item_data in items_data:
        collection_item = CollectionItem(
            collection_id=collection_order.collection_id,
            item_id=item_data.get('item_id'),
            expected_quantity=item_data.get('expected_quantity')
        )
        db.session.add(collection_item)
        total_items += item_data.get('expected_quantity')
    
    collection_order.total_items = total_items
    db.session.commit()
    
    return jsonify({
        'message': 'Collection order created successfully',
        'collection_id': collection_order.collection_id
    }), 201

@app.route('/api/collection/orders/<int:collection_id>/receive', methods=['POST'])
@role_required(['collection_officer'])
def receive_collection_order(collection_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    collection_order = CollectionOrder.query.get_or_404(collection_id)
    
    if collection_order.status != 'pending':
        return jsonify({'message': 'Order cannot be received in current status'}), 400
    
    # Update received quantities
    received_items = data.get('items', [])
    for received_item in received_items:
        collection_item = CollectionItem.query.filter_by(
            collection_id=collection_id,
            item_id=received_item.get('item_id')
        ).first()
        
        if collection_item:
            collection_item.received_quantity = received_item.get('received_quantity')
            collection_item.notes = received_item.get('notes', '')
    
    collection_order.status = 'received'
    collection_order.received_by = current_user_id
    
    db.session.commit()
    
    return jsonify({'message': 'Collection order received successfully'}), 200

@app.route('/api/collection/orders/<int:collection_id>/inspect', methods=['POST'])
@role_required(['collection_officer'])
def inspect_collection_order(collection_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()
    collection_order = CollectionOrder.query.get_or_404(collection_id)
    
    if collection_order.status != 'received':
        return jsonify({'message': 'Order must be received before inspection'}), 400
    
    # Update quality status
    inspected_items = data.get('items', [])
    for inspected_item in inspected_items:
        collection_item = CollectionItem.query.filter_by(
            collection_id=collection_id,
            item_id=inspected_item.get('item_id')
        ).first()
        
        if collection_item:
            collection_item.quality_status = inspected_item.get('quality_status')
            collection_item.notes = inspected_item.get('notes', '')
    
    collection_order.status = 'inspected'
    collection_order.inspected_by = current_user_id
    
    db.session.commit()
    
    return jsonify({'message': 'Collection order inspected successfully'}), 200

@app.route('/api/collection/orders/<int:collection_id>/complete', methods=['POST'])
@role_required(['collection_officer'])
def complete_collection_order(collection_id):
    current_user_id = get_jwt_identity()
    collection_order = CollectionOrder.query.get_or_404(collection_id)
    
    if collection_order.status != 'inspected':
        return jsonify({'message': 'Order must be inspected before completion'}), 400
    
    # Update inventory for passed items
    for collection_item in collection_order.items:
        if collection_item.quality_status == 'passed':
            item = collection_item.item
            item.current_stock += collection_item.received_quantity
            
            # Create stock movement
            create_stock_movement(
                item_id=item.item_id,
                movement_type='in',
                quantity=collection_item.received_quantity,
                reference_type='