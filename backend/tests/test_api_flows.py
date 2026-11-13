import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.accounts.models import UserRole, Address, ServiceablePincode
from apps.restaurants.models import Restaurant, Cuisine, RestaurantCuisine
from apps.menu.models import MenuCategory, FoodItem
from apps.cart.models import Cart, CartItem
from apps.orders.models import Order, OrderItem
from apps.payments.models import PaymentTransaction, Refund
from apps.delivery.models import DeliveryPartnerProfile, DeliveryAssignment

User = get_user_model()

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def customer_user(db):
    user = User.objects.create_user(
        email='test.customer@bitemint.local',
        password='Password123!',
        first_name='Test',
        last_name='Customer',
        phone='+919876500001'
    )
    return user

@pytest.fixture
def auth_customer_client(api_client, customer_user):
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(customer_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}')
    return api_client

@pytest.fixture
def sample_restaurant(db, customer_user):
    owner = User.objects.create_user(
        email='test.owner@bitemint.local',
        password='Password123!',
        first_name='Owner',
        phone='+919876500002'
    )
    UserRole.objects.get_or_create(user=owner, role='RESTAURANT_OWNER')
    restaurant = Restaurant.objects.create(
        owner=owner,
        name='Test Royal Palace',
        city='Ahmedabad',
        postal_code='380001',
        approval_status='APPROVED',
        is_open=True,
        is_accepting_orders=True,
        minimum_order_amount=100.00,
        delivery_fee=35.00
    )
    cat = MenuCategory.objects.create(restaurant=restaurant, name='Starters')
    FoodItem.objects.create(
        restaurant=restaurant,
        category=cat,
        name='Paneer Tikka',
        price=250.00,
        is_vegetarian=True,
        is_available=True
    )
    return restaurant

# Flow A: Registration and Authentication
@pytest.mark.django_db
def test_flow_a_customer_registration_and_login(api_client):
    # 1. Register customer
    reg_payload = {
        'email': 'new.user@bitemint.local',
        'first_name': 'New',
        'last_name': 'User',
        'phone': '+919876543299',
        'password': 'StrongPassword123!',
        'password_confirm': 'StrongPassword123!'
    }
    res = api_client.post('/api/v1/auth/register/', reg_payload)
    assert res.status_code == 201
    assert res.data['success'] is True
    assert 'tokens' in res.data
    assert res.data['user']['email'] == 'new.user@bitemint.local'

    # 2. Login
    login_res = api_client.post('/api/v1/auth/login/', {
        'email': 'new.user@bitemint.local',
        'password': 'StrongPassword123!'
    })
    assert login_res.status_code == 200
    assert 'access' in login_res.data['tokens']

    # 3. Wrong password
    bad_login = api_client.post('/api/v1/auth/login/', {
        'email': 'new.user@bitemint.local',
        'password': 'WrongPassword123!'
    })
    assert bad_login.status_code == 400

# Flow B: Restaurant Discovery
@pytest.mark.django_db
def test_flow_b_restaurant_discovery(api_client, sample_restaurant):
    res = api_client.get('/api/v1/restaurants/')
    assert res.status_code == 200
    assert res.data['count'] >= 1
    assert any(r['name'] == 'Test Royal Palace' for r in res.data['results'])

# Flow C: Single Restaurant Cart Invariant
@pytest.mark.django_db
def test_flow_c_single_restaurant_cart_rule(auth_customer_client, sample_restaurant):
    item1 = sample_restaurant.food_items.first()
    
    # Add item from Restaurant 1
    add_res = auth_customer_client.post('/api/v1/cart/items/', {
        'food_item_id': str(item1.id),
        'quantity': 2
    })
    assert add_res.status_code == 200
    assert add_res.data['success'] is True

    # Create Restaurant 2
    owner2 = User.objects.create_user(email='owner2@bitemint.local', password='Password123!', first_name='O2')
    restr2 = Restaurant.objects.create(
        owner=owner2,
        name='Second Restaurant',
        city='Ahmedabad',
        postal_code='380001',
        approval_status='APPROVED'
    )
    cat2 = MenuCategory.objects.create(restaurant=restr2, name='Mains')
    item2 = FoodItem.objects.create(restaurant=restr2, category=cat2, name='Burger', price=150.00)

    # Adding item from Restaurant 2 should yield 409 Conflict
    conflict_res = auth_customer_client.post('/api/v1/cart/items/', {
        'food_item_id': str(item2.id),
        'quantity': 1
    })
    assert conflict_res.status_code == 409
    assert conflict_res.data['conflict'] is True

    # Force replace clears previous cart
    force_res = auth_customer_client.post('/api/v1/cart/items/force/', {
        'food_item_id': str(item2.id),
        'quantity': 1
    })
    assert force_res.status_code == 200
    assert force_res.data['cart']['restaurant_name'] == 'Second Restaurant'

# Flow D & E: Order Checkout & Mock Payment Simulation
@pytest.mark.django_db
def test_flow_d_and_e_checkout_and_mock_payment(auth_customer_client, customer_user, sample_restaurant):
    item = sample_restaurant.food_items.first()
    auth_customer_client.post('/api/v1/cart/items/force/', {'food_item_id': str(item.id), 'quantity': 1})
    
    # Create serviceable PIN code and customer address
    ServiceablePincode.objects.get_or_create(pincode='380001', city='Ahmedabad', is_serviceable=True, delivery_fee=35.00)
    addr = Address.objects.create(
        user=customer_user,
        receiver_name='Test Cust',
        receiver_phone='+919876500001',
        address_line='A-101 Green Valley',
        city='Ahmedabad',
        state='Gujarat',
        postal_code='380001'
    )

    # Place order with MOCK_ONLINE
    order_res = auth_customer_client.post('/api/v1/orders/create/', {
        'address_id': str(addr.id),
        'payment_method': 'MOCK_ONLINE'
    })
    assert order_res.status_code == 201
    order_id = order_res.data['order']['id']
    tx_ref = order_res.data['payment']['transaction_reference']
    assert tx_ref is not None

    # Complete payment simulation with SUCCESS
    sim_res = auth_customer_client.post('/api/v1/payments/mock/complete/', {
        'transaction_reference': tx_ref,
        'outcome': 'SUCCESS'
    })
    assert sim_res.status_code == 200
    assert sim_res.data['status'] == 'SUCCESS'

    # Verify order transitioned to PLACED and PAID
    order = Order.objects.get(id=order_id)
    assert order.status == 'PLACED'
    assert order.payment_status == 'PAID'

# Flow F: Delivery Partner Assignment & OTP Completion
@pytest.mark.django_db
def test_flow_f_delivery_partner_workflow(sample_restaurant, customer_user):
    # Create driver
    driver_user = User.objects.create_user(email='driver.test@bitemint.local', password='Password123!', first_name='Driver')
    UserRole.objects.get_or_create(user=driver_user, role='DELIVERY_PARTNER')
    driver_prof = DeliveryPartnerProfile.objects.create(
        user=driver_user,
        vehicle_type='MOTORCYCLE',
        vehicle_number='GJ-01-9999',
        verification_status='VERIFIED',
        is_available=True
    )
    
    # Create order
    order = Order.objects.create(
        order_number='BM-TEST-DELIV-01',
        customer=customer_user,
        restaurant=sample_restaurant,
        address_snapshot={'receiver_name': 'Test', 'address_line': 'Line 1', 'postal_code': '380001'},
        status='READY_FOR_PICKUP',
        subtotal=250.00,
        tax_amount=12.50,
        delivery_fee=35.00,
        platform_fee=5.00,
        total_amount=302.50,
        payment_method='COD',
        payment_status='PENDING'
    )
    
    assignment = DeliveryAssignment.objects.create(
        order=order,
        delivery_partner=driver_prof,
        status='OFFERED'
    )
    
    # Driver accepts
    client = APIClient()
    from rest_framework_simplejwt.tokens import RefreshToken
    token = str(RefreshToken.for_user(driver_user).access_token)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    accept_res = client.post(f'/api/v1/delivery/assignments/{assignment.id}/accept/')
    assert accept_res.status_code == 200
    assignment.refresh_from_db()
    assert assignment.status == 'ACCEPTED'

    # Driver confirms pickup
    pickup_res = client.post(f'/api/v1/delivery/assignments/{assignment.id}/pickup/')
    assert pickup_res.status_code == 200
    assignment.refresh_from_db()
    order.refresh_from_db()
    assert assignment.status == 'PICKED_UP'
    assert order.status == 'OUT_FOR_DELIVERY'

    # Driver completes with dev simulation OTP '0000'
    deliver_res = client.post(f'/api/v1/delivery/assignments/{assignment.id}/deliver/', {'otp': '0000'})
    assert deliver_res.status_code == 200
    order.refresh_from_db()
    assert order.status == 'DELIVERED'
    assert order.payment_status == 'PAID' # COD marked paid upon delivery!

# Flow I: Super Admin Operations
@pytest.mark.django_db
def test_flow_i_super_admin_dashboard(api_client):
    admin_user = User.objects.create_superuser(email='admin.test@bitemint.local', password='AdminPassword123!', first_name='Admin')
    from rest_framework_simplejwt.tokens import RefreshToken
    token = str(RefreshToken.for_user(admin_user).access_token)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    res = api_client.get('/api/v1/admin/dashboard/')
    assert res.status_code == 200
    assert 'customers' in res.data
    assert 'restaurants' in res.data
    assert 'financials' in res.data
