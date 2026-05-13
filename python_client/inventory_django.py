# inventory_project/settings.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-change-this-in-production'

DEBUG = True

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'inventory',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'inventory_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20
}

# JWT Configuration
from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=24),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
}

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

STATIC_URL = '/static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============================================================================
# inventory_project/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('inventory.urls')),
]

# ============================================================================
# inventory/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from decimal import Decimal

class User(AbstractUser):
    ROLE_CHOICES = [
        ('inventory_officer', 'Inventory Officer'),
        ('dispatch_officer', 'Dispatch Officer'),
        ('collection_officer', 'Collection Officer'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Item(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    unit_of_measure = models.CharField(max_length=20, default='pcs')
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reorder_point = models.IntegerField(default=10, validators=[MinValueValidator(0)])
    current_stock = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    reserved_stock = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_items')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def available_stock(self):
        return self.current_stock - self.reserved_stock

    @property
    def is_low_stock(self):
        return self.current_stock <= self.reorder_point

class DispatchOrder(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('dispatched', 'Dispatched'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    dispatch_number = models.CharField(max_length=50, unique=True)
    customer_name = models.CharField(max_length=100)
    customer_address = models.TextField()
    customer_phone = models.CharField(max_length=20, blank=True)
    dispatch_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_dispatches')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_dispatches')
    dispatched_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='dispatched_orders')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.dispatch_number} - {self.customer_name}"

    def save(self, *args, **kwargs):
        if not self.dispatch_number:
            import random
            import string
            self.dispatch_number = 'DSP' + ''.join(random.choices(string.digits, k=6))
        super().save(*args, **kwargs)

class DispatchItem(models.Model):
    dispatch_order = models.ForeignKey(DispatchOrder, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.dispatch_order.dispatch_number} - {self.item.name} x {self.quantity}"

class CollectionOrder(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('received', 'Received'),
        ('inspected', 'Inspected'),
        ('completed', 'Completed'),
    ]

    collection_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='collections')
    collection_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_items = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    
    received_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_collections')
    inspected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='inspected_collections')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.collection_number} - {self.supplier.name}"

    def save(self, *args, **kwargs):
        if not self.collection_number:
            import random
            import string
            self.collection_number = 'COL' + ''.join(random.choices(string.digits, k=6))
        super().save(*args, **kwargs)

class CollectionItem(models.Model):
    QUALITY_CHOICES = [
        ('pending', 'Pending'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
    ]

    collection_order = models.ForeignKey(CollectionOrder, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    expected_quantity = models.IntegerField(validators=[MinValueValidator(1)])
    received_quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    quality_status = models.CharField(max_length=20, choices=QUALITY_CHOICES, default='pending')
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.collection_order.collection_number} - {self.item.name}"

class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
        ('adjustment', 'Adjustment'),
    ]

    REFERENCE_TYPES = [
        ('dispatch', 'Dispatch'),
        ('collection', 'Collection'),
        ('adjustment', 'Manual Adjustment'),
    ]

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()
    reference_type = models.CharField(max_length=20, choices=REFERENCE_TYPES)
    reference_id = models.IntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.item.name} - {self.movement_type} - {self.quantity}"

# ============================================================================
# inventory/serializers.py
from rest_framework import serializers
from .models import *
from django.contrib.auth import authenticate

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_active']
        read_only_fields = ['id']

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('Account is disabled')
            data['user'] = user
        else:
            raise serializers.ValidationError('Must provide username and password')
        
        return data

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'

class ItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    available_stock = serializers.ReadOnlyField()
    is_low_stock = serializers.ReadOnlyField()

    class Meta:
        model = Item
        fields = '__all__'
        read_only_fields = ['created_by', 'created_at', 'updated_at']

class DispatchItemSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_code = serializers.CharField(source='item.code', read_only=True)

    class Meta:
        model = DispatchItem
        fields = ['id', 'item', 'item_name', 'item_code', 'quantity', 'unit_price', 'total_price']

class DispatchOrderSerializer(serializers.ModelSerializer):
    items = DispatchItemSerializer(many=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)

    class Meta:
        model = DispatchOrder
        fields = '__all__'
        read_only_fields = ['dispatch_number', 'created_by', 'approved_by', 'dispatched_by', 'created_at', 'updated_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        dispatch_order = DispatchOrder.objects.create(**validated_data)
        
        total_amount = 0
        for item_data in items_data:
            item = item_data['item']
            quantity = item_data['quantity']
            
            # Check stock availability
            if item.available_stock < quantity:
                raise serializers.ValidationError(f'Insufficient stock for {item.name}')
            
            # Reserve stock
            item.reserved_stock += quantity
            item.save()
            
            # Create dispatch item
            unit_price = item_data.get('unit_price', item.unit_price)
            dispatch_item = DispatchItem.objects.create(
                dispatch_order=dispatch_order,
                item=item,
                quantity=quantity,
                unit_price=unit_price,
                total_price=quantity * unit_price
            )
            total_amount += dispatch_item.total_price
        
        # Auto-approve orders below threshold
        dispatch_order.total_amount = total_amount
        if total_amount <= 1000:  # Threshold amount
            dispatch_order.status = 'approved'
            dispatch_order.approved_by = self.context['request'].user
        
        dispatch_order.save()
        return dispatch_order

class CollectionItemSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_code = serializers.CharField(source='item.code', read_only=True)

    class Meta:
        model = CollectionItem
        fields = '__all__'

class CollectionOrderSerializer(serializers.ModelSerializer):
    items = CollectionItemSerializer(many=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)

    class Meta:
        model = CollectionOrder
        fields = '__all__'
        read_only_fields = ['collection_number', 'received_by', 'inspected_by', 'created_at', 'updated_at']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        collection_order = CollectionOrder.objects.create(**validated_data)
        
        total_items = 0
        for item_data in items_data:
            CollectionItem.objects.create(
                collection_order=collection_order,
                **item_data
            )
            total_items += item_data['expected_quantity']
        
        collection_order.total_items = total_items
        collection_order.save()
        return collection_order

class StockMovementSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = StockMovement
        fields = '__all__'

class StockAdjustmentSerializer(serializers.Serializer):
    item_id = serializers.IntegerField()
    quantity = serializers.IntegerField()
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_item_id(self, value):
        try:
            Item.objects.get(id=value, is_active=True)
        except Item.DoesNotExist:
            raise serializers.ValidationError('Item not found')
        return value

# ============================================================================
# inventory/views.py
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db import transaction
from django.utils import timezone
from .models import *
from .serializers import *
from .permissions import RoleBasedPermission

class AuthViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def logout(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Successfully logged out'})
        except Exception as e:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def profile(self, request):
        if request.user.is_authenticated:
            return Response(UserSerializer(request.user).data)
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.filter(is_active=True)
    serializer_class = ItemSerializer
    permission_classes = [RoleBasedPermission]

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [RoleBasedPermission]
        else:
            permission_classes = [RoleBasedPermission]
        
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Get items with low stock levels"""
        if request.user.role not in ['inventory_officer']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        low_stock_items = Item.objects.filter(
            current_stock__lte=models.F('reorder_point'),
            is_active=True
        )
        serializer = ItemSerializer(low_stock_items, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def stock_adjustment(self, request):
        """Adjust stock levels"""
        if request.user.role != 'inventory_officer':
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = StockAdjustmentSerializer(data=request.data)
        if serializer.is_valid():
            item_id = serializer.validated_data['item_id']
            quantity = serializer.validated_data['quantity']
            notes = serializer.validated_data.get('notes', '')
            
            try:
                with transaction.atomic():
                    item = Item.objects.get(id=item_id)
                    
                    # Prevent negative stock
                    if item.current_stock + quantity < 0:
                        return Response(
                            {'error': 'Adjustment would result in negative stock'}, 
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    
                    # Update stock
                    item.current_stock += quantity
                    item.save()
                    
                    # Create stock movement record
                    movement_type = 'in' if quantity > 0 else 'out'
                    StockMovement.objects.create(
                        item=item,
                        movement_type=movement_type,
                        quantity=abs(quantity),
                        reference_type='adjustment',
                        notes=notes,
                        created_by=request.user
                    )
                    
                    return Response({'message': 'Stock adjusted successfully'})
            
            except Item.DoesNotExist:
                return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DispatchOrderViewSet(viewsets.ModelViewSet):
    queryset = DispatchOrder.objects.all()
    serializer_class = DispatchOrderSerializer
    permission_classes = [RoleBasedPermission]

    def get_queryset(self):
        if self.request.user.role == 'dispatch_officer':
            return DispatchOrder.objects.all()
        elif self.request.user.role == 'inventory_officer':
            return DispatchOrder.objects.all()
        else:
            return DispatchOrder.objects.none()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a dispatch order"""
        if request.user.role not in ['dispatch_officer', 'inventory_officer']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            dispatch_order = self.get_object()
            
            if dispatch_order.status != 'pending':
                return Response(
                    {'error': 'Order cannot be approved in current status'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            dispatch_order.status = 'approved'
            dispatch_order.approved_by = request.user
            dispatch_order.save()
            
            return Response({'message': 'Order approved successfully'})
            
        except DispatchOrder.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def dispatch(self, request, pk=None):
        """Mark order as dispatched"""
        if request.user.role != 'dispatch_officer':
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            with transaction.atomic():
                dispatch_order = self.get_object()
                
                if dispatch_order.status != 'approved':
                    return Response(
                        {'error': 'Order must be approved before dispatch'}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Process each item
                for dispatch_item in dispatch_order.items.all():
                    item = dispatch_item.item
                    
                    # Update stock levels
                    item.current_stock -= dispatch_item.quantity
                    item.reserved_stock -= dispatch_item.quantity
                    item.save()
                    
                    # Create stock movement
                    StockMovement.objects.create(
                        item=item,
                        movement_type='out',
                        quantity=dispatch_item.quantity,
                        reference_type='dispatch',
                        reference_id=dispatch_order.id,
                        created_by=request.user
                    )
                
                dispatch_order.status = 'dispatched'
                dispatch_order.dispatched_by = request.user
                dispatch_order.dispatch_date = timezone.now().date()
                dispatch_order.save()
                
                return Response({'message': 'Order dispatched successfully'})
                
        except DispatchOrder.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def pending_approvals(self, request):
        """Get orders pending approval"""
        if request.user.role not in ['dispatch_officer', 'inventory_officer']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        pending_orders = DispatchOrder.objects.filter(status='pending')
        serializer = DispatchOrderSerializer(pending_orders, many=True)
        return Response(serializer.data)

class CollectionOrderViewSet(viewsets.ModelViewSet):
    queryset = CollectionOrder.objects.all()
    serializer_class = CollectionOrderSerializer
    permission_classes = [RoleBasedPermission]

    def get_queryset(self):
        if self.request.user.role == 'collection_officer':
            return CollectionOrder.objects.all()
        elif self.request.user.role == 'inventory_officer':
            return CollectionOrder.objects.all()
        else:
            return CollectionOrder.objects.none()

    @action(detail=True, methods=['post'])
    def receive(self, request, pk=None):
        """Mark items as received"""
        if request.user.role != 'collection_officer':
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            collection_order = self.get_object()
            
            if collection_order.status != 'pending':
                return Response(
                    {'error': 'Order cannot be received in current status'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            items_data = request.data.get('items', [])
            
            for item_data in items_data:
                collection_item = CollectionItem.objects.get(
                    collection_order=collection_order,
                    item_id=item_data.get('item_id')
                )
                collection_item.received_quantity = item_data.get('received_quantity')
                collection_item.notes = item_data.get('notes', '')
                collection_item.save()
            
            collection_order.status = 'received'
            collection_order.received_by = request.user
            collection_order.save()
            
            return Response({'message': 'Items received successfully'})
            
        except (CollectionOrder.DoesNotExist, CollectionItem.DoesNotExist):
            return Response({'error': 'Order or item not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def inspect(self, request, pk=None):
        """Perform quality inspection"""
        if request.user.role != 'collection_officer':
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            collection_order = self.get_object()
            
            if collection_order.status != 'received':
                return Response(
                    {'error': 'Order must be received before inspection'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            items_data = request.data.get('items', [])
            
            for item_data in items_data:
                collection_item = CollectionItem.objects.get(
                    collection_order=collection_order,
                    item_id=item_data.get('item_id')
                )
                collection_item.quality_status = item_data.get('quality_status')
                collection_item.notes = item_data.get('notes', '')
                collection_item.save()
            
            collection_order.status = 'inspected'
            collection_order.inspected_by = request.user
            collection_order.save()
            
            return Response({'message': 'Inspection completed successfully'})
            
        except (CollectionOrder.DoesNotExist, CollectionItem.DoesNotExist):
            return Response({'error': 'Order or item not found'}, status=status.HTTP_404_NOT_FOUND)