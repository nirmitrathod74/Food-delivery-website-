import pytest
from rest_framework.test import APIClient
from apps.accounts.models import User, UserRole, Address
from rest_framework_simplejwt.tokens import RefreshToken

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def customer_user(db):
    user = User.objects.create_user(
        email='cust.test@bitemint.local',
        password='TestPassword123!',
        first_name='Customer',
        last_name='Test',
        phone='+919876543210'
    )
    return user

@pytest.fixture
def admin_user(db):
    user = User.objects.create_superuser(
        email='admin.test@bitemint.local',
        password='AdminPassword123!',
        first_name='Admin',
        last_name='Test'
    )
    return user

@pytest.fixture
def owner_user(db):
    user = User.objects.create_user(
        email='owner.test@bitemint.local',
        password='OwnerPassword123!',
        first_name='Owner',
        last_name='Test'
    )
    UserRole.objects.create(user=user, role='RESTAURANT_OWNER')
    return user

@pytest.fixture
def driver_user(db):
    user = User.objects.create_user(
        email='driver.test@bitemint.local',
        password='DriverPassword123!',
        first_name='Driver',
        last_name='Test'
    )
    UserRole.objects.create(user=user, role='DELIVERY_PARTNER')
    return user

# Test A: Customer registration
@pytest.mark.django_db
def test_customer_registration(api_client):
    data = {
        'first_name': 'New',
        'last_name': 'Customer',
        'email': 'new.customer@bitemint.local',
        'phone': '+919812345678',
        'password': 'CustomerPass123!',
        'password_confirm': 'CustomerPass123!'
    }
    response = api_client.post('/api/v1/auth/register/', data, format='json')
    assert response.status_code == 201
    assert response.data['success'] is True
    assert 'tokens' in response.data
    assert response.data['user']['roles'] == ['CUSTOMER']

# Test B: Customer login
@pytest.mark.django_db
def test_customer_login(api_client, customer_user):
    data = {'email': customer_user.email, 'password': 'TestPassword123!'}
    response = api_client.post('/api/v1/auth/login/', data, format='json')
    assert response.status_code == 200
    assert response.data['success'] is True
    assert 'tokens' in response.data
    assert response.data['user']['email'] == customer_user.email

# Test C: Invalid password
@pytest.mark.django_db
def test_invalid_password(api_client, customer_user):
    data = {'email': customer_user.email, 'password': 'WrongPassword999!'}
    response = api_client.post('/api/v1/auth/login/', data, format='json')
    assert response.status_code == 401
    assert 'Invalid email or password' in response.data['message']

# Test D: Unknown email
@pytest.mark.django_db
def test_unknown_email(api_client):
    data = {'email': 'ghost@bitemint.local', 'password': 'AnyPassword123!'}
    response = api_client.post('/api/v1/auth/login/', data, format='json')
    assert response.status_code == 401
    assert 'Invalid email or password' in response.data['message']

# Test E: Inactive user
@pytest.mark.django_db
def test_inactive_user(api_client, customer_user):
    customer_user.is_active = False
    customer_user.save()
    data = {'email': customer_user.email, 'password': 'TestPassword123!'}
    response = api_client.post('/api/v1/auth/login/', data, format='json')
    assert response.status_code == 401
    assert 'deactivated' in response.data['message']

# Test F: Duplicate registration
@pytest.mark.django_db
def test_duplicate_registration(api_client, customer_user):
    data = {
        'first_name': 'Duplicate',
        'last_name': 'Customer',
        'email': customer_user.email,
        'password': 'CustomerPass123!',
        'password_confirm': 'CustomerPass123!'
    }
    response = api_client.post('/api/v1/auth/register/', data, format='json')
    assert response.status_code == 400
    assert 'already exists' in str(response.data)

# Test G: Email-based JWT authentication
@pytest.mark.django_db
def test_email_based_jwt_authentication(api_client, customer_user):
    response = api_client.post('/api/v1/auth/login/', {
        'email': customer_user.email,
        'password': 'TestPassword123!'
    }, format='json')
    assert response.status_code == 200
    access = response.data['tokens']['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
    me_resp = api_client.get('/api/v1/auth/me/')
    assert me_resp.status_code == 200
    assert me_resp.data['email'] == customer_user.email

# Test H: Access token authentication
@pytest.mark.django_db
def test_access_token_authentication(api_client, customer_user):
    refresh = RefreshToken.for_user(customer_user)
    access = str(refresh.access_token)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
    res = api_client.get('/api/v1/auth/me/')
    assert res.status_code == 200

# Test I: Refresh token endpoint
@pytest.mark.django_db
def test_refresh_token(api_client, customer_user):
    refresh = RefreshToken.for_user(customer_user)
    res = api_client.post('/api/v1/auth/token/refresh/', {'refresh': str(refresh)}, format='json')
    assert res.status_code == 200
    assert 'access' in res.data

# Test J: Expired or invalid refresh token
@pytest.mark.django_db
def test_invalid_refresh_token(api_client):
    res = api_client.post('/api/v1/auth/token/refresh/', {'refresh': 'invalid.token.string'}, format='json')
    assert res.status_code == 401

# Test K: Logout and token blacklisting
@pytest.mark.django_db
def test_logout_blacklisting(api_client, customer_user):
    refresh = RefreshToken.for_user(customer_user)
    access = str(refresh.access_token)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
    res = api_client.post('/api/v1/auth/logout/', {'refresh': str(refresh)}, format='json')
    assert res.status_code == 200
    # Attempt to refresh with blacklisted token
    res_bad = api_client.post('/api/v1/auth/token/refresh/', {'refresh': str(refresh)}, format='json')
    assert res_bad.status_code == 401

# Test L: Admin login
@pytest.mark.django_db
def test_admin_login(api_client, admin_user):
    res = api_client.post('/api/v1/auth/login/', {'email': admin_user.email, 'password': 'AdminPassword123!'}, format='json')
    assert res.status_code == 200
    assert 'ADMIN' in res.data['user']['roles']

# Test M: Restaurant owner login
@pytest.mark.django_db
def test_restaurant_owner_login(api_client, owner_user):
    res = api_client.post('/api/v1/auth/login/', {'email': owner_user.email, 'password': 'OwnerPassword123!'}, format='json')
    assert res.status_code == 200
    assert 'RESTAURANT_OWNER' in res.data['user']['roles']

# Test N: Delivery partner login
@pytest.mark.django_db
def test_delivery_partner_login(api_client, driver_user):
    res = api_client.post('/api/v1/auth/login/', {'email': driver_user.email, 'password': 'DriverPassword123!'}, format='json')
    assert res.status_code == 200
    assert 'DELIVERY_PARTNER' in res.data['user']['roles']

# Test P: Unauthorized admin access
@pytest.mark.django_db
def test_unauthorized_admin_access(api_client, customer_user):
    api_client.force_authenticate(user=customer_user)
    res = api_client.get('/api/v1/admin/dashboard/')
    assert res.status_code == 403

# Test Q: Customer access to another customer's protected data
@pytest.mark.django_db
def test_customer_data_isolation(api_client, customer_user):
    other_user = User.objects.create_user(
        email='other.cust@bitemint.local', password='OtherPassword123!', first_name='Other'
    )
    other_address = Address.objects.create(
        user=other_user, label='Home', receiver_name='Other', receiver_phone='+919876543219',
        address_line='Private Lane', city='Ahmedabad', state='Gujarat', postal_code='380015'
    )
    api_client.force_authenticate(user=customer_user)
    res = api_client.get(f'/api/v1/addresses/{other_address.id}/')
    assert res.status_code == 404
