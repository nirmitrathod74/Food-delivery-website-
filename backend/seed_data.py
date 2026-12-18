import os
import django
import sys

# Setup django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import uuid

from apps.accounts.models import UserRole, Address, ServiceablePincode
from apps.restaurants.models import Restaurant, Cuisine, RestaurantCuisine, RestaurantOpeningHour
from apps.menu.models import MenuCategory, FoodItem
from apps.coupons.models import Coupon
from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.payments.models import PaymentTransaction
from apps.delivery.models import DeliveryPartnerProfile, DeliveryAssignment
from common.utils import generate_order_number

User = get_user_model()

def seed_database():
    print("🌱 Seeding BiteMint database with realistic development data...")

    # 1. Super Admin
    admin_user, created = User.objects.get_or_create(
        email='admin@bitemint.local',
        defaults={
            'first_name': 'Super',
            'last_name': 'Admin',
            'phone': '+919876543210',
            'is_staff': True,
            'is_superuser': True,
            'is_email_verified': True
        }
    )
    if created:
        admin_user.set_password('AdminPass123!')
        admin_user.save()
    UserRole.objects.get_or_create(user=admin_user, role='ADMIN')
    print("✅ Super Admin seeded: admin@bitemint.local / AdminPass123!")

    # 2. Restaurant Owners
    owners_data = [
        ('owner.spice@bitemint.local', 'Kabir', 'Mehta', '+919822011223'),
        ('owner.punjabi@bitemint.local', 'Harpreet', 'Singh', '+919822011224'),
        ('owner.green@bitemint.local', 'Ananya', 'Sharma', '+919822011225'),
    ]
    owners = []
    for email, first, last, phone in owners_data:
        u, cr = User.objects.get_or_create(
            email=email,
            defaults={'first_name': first, 'last_name': last, 'phone': phone, 'is_email_verified': True}
        )
        if cr:
            u.set_password('OwnerPass123!')
            u.save()
        UserRole.objects.get_or_create(user=u, role='RESTAURANT_OWNER')
        owners.append(u)
    print("✅ Restaurant Owners seeded.")

    # 3. Delivery Partners
    drivers_data = [
        ('driver.raj@bitemint.local', 'Rajesh', 'Kumar', '+919833011441', 'MOTORCYCLE', 'GJ-01-AB-1234'),
        ('driver.amit@bitemint.local', 'Amit', 'Patel', '+919833011442', 'SCOOTER', 'GJ-01-XY-5678'),
    ]
    delivery_profiles = []
    for email, first, last, phone, v_type, v_num in drivers_data:
        u, cr = User.objects.get_or_create(
            email=email,
            defaults={'first_name': first, 'last_name': last, 'phone': phone, 'is_email_verified': True}
        )
        if cr:
            u.set_password('DriverPass123!')
            u.save()
        UserRole.objects.get_or_create(user=u, role='DELIVERY_PARTNER')
        prof, _ = DeliveryPartnerProfile.objects.get_or_create(
            user=u,
            defaults={
                'vehicle_type': v_type,
                'vehicle_number': v_num,
                'verification_status': 'VERIFIED',
                'is_available': True,
                'current_latitude': 23.0338,
                'current_longitude': 72.5850,
                'last_location_update': timezone.now()
            }
        )
        delivery_profiles.append(prof)
    print("✅ Delivery Partners seeded.")

    # 4. Customers
    cust_data = [
        ('customer.priya@bitemint.local', 'Priya', 'Deshmukh', '+919811099881'),
        ('customer.rohit@bitemint.local', 'Rohit', 'Verma', '+919811099882'),
    ]
    customers = []
    for email, first, last, phone in cust_data:
        u, cr = User.objects.get_or_create(
            email=email,
            defaults={'first_name': first, 'last_name': last, 'phone': phone, 'is_email_verified': True}
        )
        if cr:
            u.set_password('CustomerPass123!')
            u.save()
        UserRole.objects.get_or_create(user=u, role='CUSTOMER')
        customers.append(u)
    print("✅ Customers seeded.")

    # 5. Serviceable PIN Codes (Ahmedabad, Mumbai, Bengaluru, Delhi)
    pincodes_data = [
        ('380001', 'Ahmedabad', 'Gujarat', 35.00, 149.00, 30),
        ('380015', 'Ahmedabad', 'Gujarat', 40.00, 149.00, 35),
        ('380054', 'Ahmedabad', 'Gujarat', 45.00, 199.00, 40),
        ('400001', 'Mumbai', 'Maharashtra', 50.00, 199.00, 45),
        ('560001', 'Bengaluru', 'Karnataka', 45.00, 149.00, 35),
        ('110001', 'New Delhi', 'Delhi', 40.00, 149.00, 35),
    ]
    for pin, city, state, fee, min_order, eta in pincodes_data:
        ServiceablePincode.objects.get_or_create(
            pincode=pin,
            defaults={
                'city': city,
                'state': state,
                'is_serviceable': True,
                'delivery_fee': fee,
                'minimum_order_amount': min_order,
                'estimated_delivery_time': eta
            }
        )
    print("✅ Serviceable Indian PIN codes seeded.")

    # 6. Customer Saved Addresses
    Address.objects.get_or_create(
        user=customers[0],
        postal_code='380015',
        defaults={
            'label': 'Home',
            'receiver_name': 'Priya Deshmukh',
            'receiver_phone': '+919811099881',
            'address_line': 'Flat 402, Shivam Residency, Satellite Road',
            'landmark': 'Opposite Star Bazaar',
            'city': 'Ahmedabad',
            'state': 'Gujarat',
            'latitude': 23.0285,
            'longitude': 72.5284,
            'is_default': True
        }
    )
    Address.objects.get_or_create(
        user=customers[1],
        postal_code='380001',
        defaults={
            'label': 'Work',
            'receiver_name': 'Rohit Verma',
            'receiver_phone': '+919811099882',
            'address_line': '3rd Floor, Tech Park, Ashram Road',
            'landmark': 'Near City Gold Cinema',
            'city': 'Ahmedabad',
            'state': 'Gujarat',
            'latitude': 23.0338,
            'longitude': 72.5714,
            'is_default': True
        }
    )
    print("✅ Customer Delivery Addresses seeded.")

    # 7. Cuisines
    cuisines_list = [
        'Biryani', 'North Indian', 'South Indian', 'Pizza', 
        'Burgers', 'Healthy Bowls', 'Desserts', 'Chinese'
    ]
    cuisine_objs = {}
    for c_name in cuisines_list:
        c, _ = Cuisine.objects.get_or_create(name=c_name)
        cuisine_objs[c_name] = c
    print("✅ Cuisines seeded.")

    # 8. Restaurants & Menus
    restr_configs = [
        {
            'owner': owners[0],
            'name': 'The Royal Spice Kitchen',
            'description': 'Authentic Dum Biryani, royal kebabs, and slow-cooked Awadhi curries.',
            'phone': '+919822011223',
            'email': 'royalspice@bitemint.local',
            'address': 'Ground Floor, Heritage Arcade, CG Road',
            'city': 'Ahmedabad',
            'postal_code': '380001',
            'latitude': 23.0315,
            'longitude': 72.5612,
            'estimated_delivery_time': 35,
            'minimum_order_amount': 150.00,
            'delivery_fee': 35.00,
            'approval_status': 'APPROVED',
            'rating': 4.8,
            'total_reviews': 342,
            'cuisines': ['Biryani', 'North Indian'],
            'categories': [
                ('Dum Biryani Specials', [
                    ('Hyderabadi Chicken Dum Biryani', 'Slow cooked aromatic basmati rice layered with tender marinated chicken and saffron.', 320.00, False, False, 25),
                    ('Shahi Paneer Dum Biryani', 'Rich long-grain basmati with golden paneer cubes, whole spices, and caramelized onions.', 280.00, True, False, 20),
                    ('Subz Handi Biryani', 'Farm fresh seasonal vegetables tossed with royal herbs and fragrant spices.', 240.00, True, True, 20),
                ]),
                ('Tandoori Starters', [
                    ('Murgh Malai Tikka', 'Creamy tandoori chicken chunks marinated in cashew cream and mild cardamom.', 290.00, False, False, 18),
                    ('Paneer Tikka Angara', 'Char-grilled cottage cheese skewers dusted with spicy smokey seasoning.', 260.00, True, False, 15),
                ])
            ]
        },
        {
            'owner': owners[1],
            'name': 'Punjabi Tadka Express',
            'description': 'Dhaba-style comfort curries, garlic butter naans, and rich creamy dal makhani.',
            'phone': '+919822011224',
            'email': 'punjabitadka@bitemint.local',
            'address': 'Plot 12, Prahlad Nagar Main Road',
            'city': 'Ahmedabad',
            'postal_code': '380015',
            'latitude': 23.0118,
            'longitude': 72.5085,
            'estimated_delivery_time': 30,
            'minimum_order_amount': 120.00,
            'delivery_fee': 40.00,
            'approval_status': 'APPROVED',
            'rating': 4.6,
            'total_reviews': 218,
            'cuisines': ['North Indian'],
            'categories': [
                ('Main Curries', [
                    ('Dal Makhani 24-Hour Stew', 'Black lentils slow cooked overnight with churned butter and dairy cream.', 220.00, True, False, 15),
                    ('Butter Chicken Boneless', 'Tender tandoori chicken simmered in velvety tomato makhani gravy.', 340.00, False, False, 20),
                    ('Paneer Lababdar', 'Succulent cottage cheese cubes folded into thick onion-tomato gravy with grated paneer.', 270.00, True, False, 15),
                ]),
                ('Fresh Tandoori Breads', [
                    ('Garlic Butter Naan', 'Clay-oven baked fluffy bread brushed with minced garlic and melted amul butter.', 55.00, True, False, 10),
                    ('Laccha Paratha', 'Multi-layered crispy wheat flatbread with herb crusting.', 45.00, True, False, 10),
                ])
            ]
        },
        {
            'owner': owners[2],
            'name': 'Green Garden Gourmet',
            'description': '100% Organic bowls, fresh cold-pressed smoothies, and vegan comfort food.',
            'phone': '+919822011225',
            'email': 'greengarden@bitemint.local',
            'address': '104 Boulevard Complex, Bodakdev',
            'city': 'Ahmedabad',
            'postal_code': '380054',
            'latitude': 23.0382,
            'longitude': 72.5119,
            'estimated_delivery_time': 25,
            'minimum_order_amount': 180.00,
            'delivery_fee': 45.00,
            'approval_status': 'APPROVED',
            'rating': 4.9,
            'total_reviews': 156,
            'cuisines': ['Healthy Bowls'],
            'categories': [
                ('Salad & Grain Bowls', [
                    ('Mediterranean Quinoa Power Bowl', 'Organic quinoa, Kalamata olives, cherry tomatoes, cucumbers, hummus, and lemon tahini dressing.', 295.00, True, True, 12),
                    ('Avocado Edamame Crunch Salad', 'Ripe Hass avocado, tender edamame, mixed crisp greens, sesame seeds, and ginger dressing.', 320.00, True, True, 10),
                ]),
                ('Cold Pressed Smoothies', [
                    ('Green Goddess Detox', 'Fresh spinach, green apple, cucumber, celery, and cold-pressed mint.', 160.00, True, True, 5),
                    ('Berry Blast Protein Shake', 'Blueberries, strawberries, almond milk, and plant protein.', 190.00, True, True, 5),
                ])
            ]
        }
    ]

    for cfg in restr_configs:
        r, _ = Restaurant.objects.get_or_create(
            name=cfg['name'],
            defaults={
                'owner': cfg['owner'],
                'description': cfg['description'],
                'phone': cfg['phone'],
                'email': cfg['email'],
                'address': cfg['address'],
                'city': cfg['city'],
                'postal_code': cfg['postal_code'],
                'latitude': cfg['latitude'],
                'longitude': cfg['longitude'],
                'estimated_delivery_time': cfg['estimated_delivery_time'],
                'minimum_order_amount': cfg['minimum_order_amount'],
                'delivery_fee': cfg['delivery_fee'],
                'approval_status': cfg['approval_status'],
                'rating': cfg['rating'],
                'total_reviews': cfg['total_reviews'],
                'is_open': True,
                'is_accepting_orders': True
            }
        )

        for c_name in cfg['cuisines']:
            RestaurantCuisine.objects.get_or_create(restaurant=r, cuisine=cuisine_objs[c_name])

        for day in range(7):
            RestaurantOpeningHour.objects.get_or_create(restaurant=r, weekday=day)

        for cat_name, items in cfg['categories']:
            cat, _ = MenuCategory.objects.get_or_create(restaurant=r, name=cat_name)
            for item_name, desc, price, veg, vegan, prep_time in items:
                FoodItem.objects.get_or_create(
                    restaurant=r,
                    name=item_name,
                    defaults={
                        'category': cat,
                        'description': desc,
                        'price': price,
                        'is_vegetarian': veg,
                        'is_vegan': vegan,
                        'is_available': True,
                        'preparation_time': prep_time
                    }
                )

    print("✅ Restaurants and Menu Categories & Dishes seeded.")

    # 9. Coupons
    Coupon.objects.get_or_create(
        code='WELCOME50',
        defaults={
            'discount_type': 'PERCENTAGE',
            'discount_value': 50.00,
            'max_discount': 100.00,
            'minimum_order_amount': 149.00,
            'valid_from': timezone.now() - timedelta(days=1),
            'valid_until': timezone.now() + timedelta(days=90),
            'is_active': True
        }
    )
    Coupon.objects.get_or_create(
        code='BITEMINT20',
        defaults={
            'discount_type': 'PERCENTAGE',
            'discount_value': 20.00,
            'max_discount': 150.00,
            'minimum_order_amount': 299.00,
            'valid_from': timezone.now() - timedelta(days=1),
            'valid_until': timezone.now() + timedelta(days=90),
            'is_active': True
        }
    )
    Coupon.objects.get_or_create(
        code='FREEDEL',
        defaults={
            'discount_type': 'FIXED',
            'discount_value': 35.00,
            'max_discount': 35.00,
            'minimum_order_amount': 199.00,
            'valid_from': timezone.now() - timedelta(days=1),
            'valid_until': timezone.now() + timedelta(days=90),
            'is_active': True
        }
    )
    print("✅ Platform Promo Coupons seeded.")

    # 10. Sample Orders in lifecycle states
    restr = Restaurant.objects.first()
    food = FoodItem.objects.filter(restaurant=restr).first()
    addr = Address.objects.filter(user=customers[0]).first()

    order1, _ = Order.objects.get_or_create(
        order_number='BM-20261113-1001',
        defaults={
            'customer': customers[0],
            'restaurant': restr,
            'delivery_address': addr,
            'address_snapshot': {
                'receiver_name': addr.receiver_name,
                'receiver_phone': addr.receiver_phone,
                'address_line': addr.address_line,
                'city': addr.city,
                'postal_code': addr.postal_code,
                'latitude': float(addr.latitude),
                'longitude': float(addr.longitude)
            },
            'status': 'DELIVERED',
            'subtotal': food.price * 2,
            'tax_amount': round(float(food.price * 2) * 0.05, 2),
            'delivery_fee': 35.00,
            'platform_fee': 5.00,
            'discount_amount': 0.00,
            'total_amount': round(float(food.price * 2) * 1.05 + 40.00, 2),
            'payment_method': 'MOCK_ONLINE',
            'payment_status': 'PAID'
        }
    )
    OrderItem.objects.get_or_create(
        order=order1,
        food_item=food,
        defaults={
            'item_name': food.name,
            'quantity': 2,
            'unit_price': food.price,
            'line_total': food.price * 2
        }
    )
    PaymentTransaction.objects.get_or_create(
        order=order1,
        transaction_reference='MOCK-TX-DEMO-1001',
        defaults={
            'provider': 'MOCK_PROVIDER',
            'amount': order1.total_amount,
            'currency': 'INR',
            'status': 'SUCCESS'
        }
    )
    assignment1, _ = DeliveryAssignment.objects.get_or_create(
        order=order1,
        delivery_partner=delivery_profiles[0],
        defaults={
            'status': 'DELIVERED',
            'offered_at': timezone.now() - timedelta(minutes=60),
            'accepted_at': timezone.now() - timedelta(minutes=55),
            'picked_up_at': timezone.now() - timedelta(minutes=35),
            'delivered_at': timezone.now() - timedelta(minutes=10)
        }
    )

    print("✅ Sample historical orders & delivery assignments seeded.")
    print("🚀 All development seed data ready!")

if __name__ == '__main__':
    seed_database()

