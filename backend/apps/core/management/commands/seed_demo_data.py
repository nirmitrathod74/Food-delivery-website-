import uuid
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import User, UserRole, Address, ServiceablePincode
from apps.restaurants.models import (
    Restaurant, Cuisine, RestaurantCuisine, RestaurantOpeningHour, RestaurantMembership
)
from apps.menu.models import MenuCategory, FoodItem
from apps.coupons.models import Coupon, CouponRedemption
from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.payments.models import PaymentTransaction, Refund
from apps.delivery.models import DeliveryPartnerProfile, DeliveryAssignment, DeliveryLocation
from apps.reviews.models import Review
from apps.notifications.models import Notification
from apps.support.models import ContactEnquiry, SupportTicket
from apps.core.models import AuditLog, CookieConsent


class Command(BaseCommand):
    help = "Populate BiteMint platform with comprehensive, realistic demo seed data."

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset-demo-data',
            action='store_true',
            help='Removes previously seeded demo records before populating fresh data.',
        )

    def handle(self, *args, **options):
        reset = options.get('reset_demo_data', False)
        self.stdout.write(self.style.NOTICE("Initializing BiteMint Demo Data Population..."))

        with transaction.atomic():
            if reset:
                self.stdout.write(self.style.WARNING("Resetting existing demo records..."))
                # Clean up demo orders, reviews, items, categories, restaurants
                Order.objects.filter(customer__email__endswith='@bitemint.local').delete()
                Review.objects.all().delete()
                DeliveryAssignment.objects.all().delete()
                DeliveryLocation.objects.all().delete()
                FoodItem.objects.all().delete()
                MenuCategory.objects.all().delete()
                Restaurant.objects.all().delete()
                Coupon.objects.all().delete()

            # 1. Accounts
            counts = {}
            admin = self.seed_admin()
            customers = self.seed_customers()
            owners = self.seed_owners()
            drivers = self.seed_drivers()
            counts['Users'] = User.objects.count()

            # 2. Serviceable PIN Codes
            pincodes = self.seed_pincodes()
            counts['Serviceable PIN Codes'] = len(pincodes)

            # 3. Customer Addresses
            addresses = self.seed_addresses(customers)
            counts['Customer Addresses'] = len(addresses)

            # 4. Cuisines
            cuisines = self.seed_cuisines()
            counts['Cuisines'] = len(cuisines)

            # 5. Restaurants
            restaurants = self.seed_restaurants(owners, cuisines)
            counts['Restaurants'] = len(restaurants)

            # 6. Menu Categories and Food Items
            categories_count, items_count = self.seed_menu(restaurants)
            counts['Menu Categories'] = categories_count
            counts['Food Items'] = items_count

            # 7. Coupons
            coupons = self.seed_coupons(restaurants)
            counts['Coupons'] = len(coupons)

            # 8. Sample Orders & Payments
            orders = self.seed_orders(customers, restaurants, addresses, coupons)
            counts['Orders'] = len(orders)

            # 9. Delivery Assignments & Breadcrumbs
            assignments = self.seed_delivery_assignments(orders, drivers)
            counts['Delivery Assignments'] = len(assignments)

            # 10. Reviews & Ratings
            reviews = self.seed_reviews(orders)
            counts['Reviews'] = len(reviews)

            # 11. Notifications
            notifications = self.seed_notifications(customers, owners, drivers, admin)
            counts['Notifications'] = len(notifications)

            # 12. Support & Enquiries
            support_count = self.seed_support(customers, orders, admin)
            counts['Support Tickets & Enquiries'] = support_count

            # 13. Audit Logs & Cookie Consents
            core_count = self.seed_core(admin, customers)
            counts['Audit Logs & Consents'] = core_count

        self.stdout.write(self.style.SUCCESS("\n======================================================="))
        self.stdout.write(self.style.SUCCESS("✓ BITEMINT DEMO DATA POPULATION SUCCESSFULLY COMPLETED!"))
        self.stdout.write(self.style.SUCCESS("======================================================="))
        for entity, num in counts.items():
            self.stdout.write(f"  • {entity}: {num}")
        self.stdout.write(self.style.SUCCESS("=======================================================\n"))

    def seed_admin(self):
        user, _ = User.objects.get_or_create(
            email='admin@bitemint.local',
            defaults={
                'first_name': 'Super',
                'last_name': 'Admin',
                'phone': '+919800000001',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
                'is_email_verified': True,
            }
        )
        user.set_password('AdminPass123!')
        user.is_staff = True
        user.is_superuser = True
        user.save()
        UserRole.objects.get_or_create(user=user, role='ADMIN')
        return user

    def seed_customers(self):
        customer_data = [
            ('customer.priya@bitemint.local', 'Priya', 'Deshmukh', '+919811099881', 'CustomerPass123!'),
            ('customer.rahul@bitemint.local', 'Rahul', 'Verma', '+919811099882', 'CustomerPass123!'),
            ('customer.anjali@bitemint.local', 'Anjali', 'Mehta', '+919811099883', 'AnjaliPass123!'),
            ('customer.rohit@bitemint.local', 'Rohit', 'Patel', '+919811099884', 'CustomerPass123!'),
        ]
        users = []
        for email, fn, ln, phone, pwd in customer_data:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': fn,
                    'last_name': ln,
                    'phone': phone,
                    'is_active': True,
                    'is_email_verified': True,
                }
            )
            u.set_password(pwd)
            u.first_name = fn
            u.last_name = ln
            u.save()
            UserRole.objects.get_or_create(user=u, role='CUSTOMER')
            users.append(u)
        return users

    def seed_owners(self):
        owner_data = [
            ('owner.spice@bitemint.local', 'Vikram', 'Malhotra', '+919822000001', 'OwnerPass123!'),
            ('owner.burger@bitemint.local', 'Kabir', 'Oberoi', '+919822000002', 'OwnerBurger123!'),
            ('owner.pizza@bitemint.local', 'Marco', 'Rossi', '+919822000003', 'OwnerPizza123!'),
        ]
        owners = []
        for email, fn, ln, phone, pwd in owner_data:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': fn,
                    'last_name': ln,
                    'phone': phone,
                    'is_active': True,
                    'is_email_verified': True,
                }
            )
            u.set_password(pwd)
            u.save()
            UserRole.objects.get_or_create(user=u, role='RESTAURANT_OWNER')
            owners.append(u)
        return owners

    def seed_drivers(self):
        driver_data = [
            ('driver.raj@bitemint.local', 'Rajesh', 'Kumar', '+919833000001', 'DriverPass123!', 'MOTORCYCLE', 'GJ-01-AB-1234'),
            ('driver.amit@bitemint.local', 'Amit', 'Sharma', '+919833000002', 'DriverAmit123!', 'SCOOTER', 'GJ-01-CD-5678'),
            ('driver.rahul@bitemint.local', 'Rahul', 'Yadav', '+919833000003', 'DriverRahul123!', 'MOTORCYCLE', 'GJ-01-EF-9012'),
        ]
        drivers = []
        for email, fn, ln, phone, pwd, v_type, v_no in driver_data:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': fn,
                    'last_name': ln,
                    'phone': phone,
                    'is_active': True,
                    'is_email_verified': True,
                }
            )
            u.set_password(pwd)
            u.save()
            UserRole.objects.get_or_create(user=u, role='DELIVERY_PARTNER')

            profile, _ = DeliveryPartnerProfile.objects.update_or_create(
                user=u,
                defaults={
                    'vehicle_type': v_type,
                    'vehicle_number': v_no,
                    'verification_status': 'VERIFIED',
                    'is_available': True,
                    'current_latitude': Decimal('23.022500'),
                    'current_longitude': Decimal('72.571400'),
                    'last_location_update': timezone.now(),
                    'rating': Decimal('4.85'),
                }
            )
            drivers.append(profile)
        return drivers

    def seed_pincodes(self):
        pincodes = [
            # Ahmedabad zones
            ('380001', 'Ahmedabad', 'Gujarat', 30.00, 149.00, 30),
            ('380002', 'Ahmedabad', 'Gujarat', 35.00, 149.00, 35),
            ('380006', 'Ahmedabad', 'Gujarat', 30.00, 199.00, 30),
            ('380009', 'Ahmedabad', 'Gujarat', 35.00, 199.00, 35),
            ('380015', 'Ahmedabad', 'Gujarat', 40.00, 199.00, 40),
            ('380052', 'Ahmedabad', 'Gujarat', 40.00, 199.00, 40),
            ('380054', 'Ahmedabad', 'Gujarat', 45.00, 249.00, 45),
            # Vadodara zones
            ('390001', 'Vadodara', 'Gujarat', 30.00, 149.00, 30),
            ('390002', 'Vadodara', 'Gujarat', 35.00, 149.00, 35),
            ('390007', 'Vadodara', 'Gujarat', 40.00, 199.00, 40),
            ('390011', 'Vadodara', 'Gujarat', 40.00, 199.00, 40),
            ('390020', 'Vadodara', 'Gujarat', 45.00, 249.00, 45),
        ]
        created = []
        for pin, city, state, fee, min_order, eta in pincodes:
            obj, _ = ServiceablePincode.objects.update_or_create(
                pincode=pin,
                defaults={
                    'city': city,
                    'state': state,
                    'delivery_fee': Decimal(str(fee)),
                    'minimum_order_amount': Decimal(str(min_order)),
                    'estimated_delivery_time': eta,
                    'is_serviceable': True,
                }
            )
            created.append(obj)
        return created

    def seed_addresses(self, customers):
        addrs = []
        priya = customers[0]
        a1, _ = Address.objects.get_or_create(
            user=priya,
            address_line="Flat 402, Shivalik Heights, CG Road, Navrangpura",
            defaults={
                'label': 'Home',
                'receiver_name': 'Priya Deshmukh',
                'receiver_phone': '+919811099881',
                'landmark': 'Opposite Municipal Market',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'postal_code': '380001',
                'latitude': Decimal('23.026400'),
                'longitude': Decimal('72.560100'),
                'is_default': True,
            }
        )
        addrs.append(a1)

        a2, _ = Address.objects.get_or_create(
            user=priya,
            address_line="Tech Hub Level 4, SG Highway, Bodakdev",
            defaults={
                'label': 'Work',
                'receiver_name': 'Priya Deshmukh (Work)',
                'receiver_phone': '+919811099881',
                'landmark': 'Near Pakwan Cross Roads',
                'city': 'Ahmedabad',
                'state': 'Gujarat',
                'postal_code': '380054',
                'latitude': Decimal('23.036000'),
                'longitude': Decimal('72.512000'),
                'is_default': False,
            }
        )
        addrs.append(a2)

        rahul = customers[1]
        a3, _ = Address.objects.get_or_create(
            user=rahul,
            address_line="B-12, Alkapuri Greens, RC Dutt Road",
            defaults={
                'label': 'Home',
                'receiver_name': 'Rahul Verma',
                'receiver_phone': '+919811099882',
                'landmark': 'Near Circuit House',
                'city': 'Vadodara',
                'state': 'Gujarat',
                'postal_code': '390007',
                'latitude': Decimal('22.310000'),
                'longitude': Decimal('73.180000'),
                'is_default': True,
            }
        )
        addrs.append(a3)
        return addrs

    def seed_cuisines(self):
        cuisine_list = [
            ('Pizza', 'pizza'),
            ('Biryani', 'biryani'),
            ('Burgers', 'burgers'),
            ('Chinese', 'chinese'),
            ('Desserts', 'desserts'),
            ('Healthy Bowls', 'healthy-bowls'),
            ('North Indian', 'north-indian'),
            ('South Indian', 'south-indian'),
            ('Gujarati', 'gujarati'),
            ('Italian', 'italian'),
            ('Fast Food', 'fast-food'),
            ('Beverages', 'beverages'),
            ('Bakery', 'bakery'),
            ('Street Food', 'street-food'),
            ('Wraps and Rolls', 'wraps-and-rolls'),
        ]
        created = {}
        for name, slug in cuisine_list:
            obj, _ = Cuisine.objects.update_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'image': f'cuisines/{slug}.jpg',
                }
            )
            created[slug] = obj
        return created

    def seed_restaurants(self, owners, cuisines):
        owner_pizza = owners[2]
        owner_burger = owners[1]
        owner_spice = owners[0]

        rest_defs = [
            # 1. Crust & Co.
            {
                'name': 'Crust & Co.',
                'slug': 'crust-co',
                'owner': owner_pizza,
                'description': 'Wood-fired gourmet pizzas, hand-kneaded Neapolitan crusts, and artisanal Italian sides.',
                'phone': '+917926401111',
                'email': 'hello@crustco.local',
                'address': 'Shop 101, Titanium Square, CG Road',
                'city': 'Ahmedabad',
                'postal_code': '380001',
                'latitude': Decimal('23.025500'),
                'longitude': Decimal('72.562000'),
                'delivery_time': 30,
                'min_order': Decimal('199.00'),
                'delivery_fee': Decimal('30.00'),
                'rating': Decimal('4.85'),
                'cuisines': ['pizza', 'italian', 'fast-food', 'beverages'],
            },
            # 2. The Burger Theory
            {
                'name': 'The Burger Theory',
                'slug': 'the-burger-theory',
                'owner': owner_burger,
                'description': 'Smash burgers, brioche buns, melted smoked cheddar, and crunchy seasoned peri-peri sides.',
                'phone': '+917926402222',
                'email': 'orders@burgertheory.local',
                'address': 'Ground Floor, Dev Complex, Navrangpura',
                'city': 'Ahmedabad',
                'postal_code': '380001',
                'latitude': Decimal('23.030000'),
                'longitude': Decimal('72.558000'),
                'delivery_time': 25,
                'min_order': Decimal('149.00'),
                'delivery_fee': Decimal('25.00'),
                'rating': Decimal('4.70'),
                'cuisines': ['burgers', 'fast-food', 'beverages'],
            },
            # 3. Biryani Atelier
            {
                'name': 'Biryani Atelier',
                'slug': 'biryani-atelier',
                'owner': owner_spice,
                'description': 'Authentic slow-dum cooked fragrant basmati biryanis with aromatic spices and saffron.',
                'phone': '+917926403333',
                'email': 'feast@biryaniatelier.local',
                'address': 'Heritage Boulevard, Ellisbridge',
                'city': 'Ahmedabad',
                'postal_code': '380006',
                'latitude': Decimal('23.020000'),
                'longitude': Decimal('72.570000'),
                'delivery_time': 35,
                'min_order': Decimal('249.00'),
                'delivery_fee': Decimal('35.00'),
                'rating': Decimal('4.90'),
                'cuisines': ['biryani', 'north-indian', 'beverages'],
            },
            # 4. Tandoori Junction
            {
                'name': 'Tandoori Junction',
                'slug': 'tandoori-junction',
                'owner': owner_spice,
                'description': 'Smoky clay-oven tandoori platters, creamy butter gravies, and garlic butter naans.',
                'phone': '+917926404444',
                'email': 'kitchen@tandoorijunction.local',
                'address': 'Near Law Garden, Ellisbridge',
                'city': 'Ahmedabad',
                'postal_code': '380006',
                'latitude': Decimal('23.022000'),
                'longitude': Decimal('72.555000'),
                'delivery_time': 35,
                'min_order': Decimal('200.00'),
                'delivery_fee': Decimal('30.00'),
                'rating': Decimal('4.65'),
                'cuisines': ['north-indian', 'street-food'],
            },
            # 5. Wok & Roll
            {
                'name': 'Wok & Roll',
                'slug': 'wok-roll',
                'owner': owner_burger,
                'description': 'Fiery wok-tossed Hakka noodles, crunchy manchurian bowls, and steamed dim sums.',
                'phone': '+917926405555',
                'email': 'taste@wokroll.local',
                'address': 'Prahlad Nagar Corporate Road',
                'city': 'Ahmedabad',
                'postal_code': '380015',
                'latitude': Decimal('23.011000'),
                'longitude': Decimal('72.510000'),
                'delivery_time': 40,
                'min_order': Decimal('199.00'),
                'delivery_fee': Decimal('40.00'),
                'rating': Decimal('4.60'),
                'cuisines': ['chinese', 'fast-food'],
            },
            # 6. Dosa District
            {
                'name': 'Dosa District',
                'slug': 'dosa-district',
                'owner': owner_spice,
                'description': 'Crispy ghee podi dosas, fluffy steamed idlis, and slow-brewed Mysore filter coffee.',
                'phone': '+917926406666',
                'email': 'vanakkam@dosadistrict.local',
                'address': 'University Road, Gulbai Tekra',
                'city': 'Ahmedabad',
                'postal_code': '380009',
                'latitude': Decimal('23.033000'),
                'longitude': Decimal('72.545000'),
                'delivery_time': 25,
                'min_order': Decimal('129.00'),
                'delivery_fee': Decimal('25.00'),
                'rating': Decimal('4.80'),
                'cuisines': ['south-indian', 'beverages'],
            },
            # 7. Green Bowl Kitchen
            {
                'name': 'Green Bowl Kitchen',
                'slug': 'green-bowl-kitchen',
                'owner': owner_burger,
                'description': 'Nutrient-rich protein macro bowls, fresh organic farm greens, and avocado vitality salads.',
                'phone': '+917926407777',
                'email': 'fit@greenbowl.local',
                'address': 'Sindhu Bhavan Road, Bodakdev',
                'city': 'Ahmedabad',
                'postal_code': '380054',
                'latitude': Decimal('23.042000'),
                'longitude': Decimal('72.505000'),
                'delivery_time': 35,
                'min_order': Decimal('249.00'),
                'delivery_fee': Decimal('35.00'),
                'rating': Decimal('4.75'),
                'cuisines': ['healthy-bowls', 'beverages'],
            },
            # 8. Sweet Theory
            {
                'name': 'Sweet Theory',
                'slug': 'sweet-theory',
                'owner': owner_pizza,
                'description': 'Decadent French entremets, Belgian chocolate gateaux, and artisanal macarons.',
                'phone': '+917926408888',
                'email': 'bake@sweettheory.local',
                'address': 'Ambawadi Circle',
                'city': 'Ahmedabad',
                'postal_code': '380006',
                'latitude': Decimal('23.018000'),
                'longitude': Decimal('72.548000'),
                'delivery_time': 20,
                'min_order': Decimal('149.00'),
                'delivery_fee': Decimal('20.00'),
                'rating': Decimal('4.90'),
                'cuisines': ['desserts', 'bakery'],
            },
            # 9. Spice Route Thali
            {
                'name': 'Spice Route Thali',
                'slug': 'spice-route-thali',
                'owner': owner_spice,
                'description': 'Sumptuous authentic Gujarati royal thalis with farsan, sweet dal, rotlis, and rabdi.',
                'phone': '+917926409999',
                'email': 'thali@spiceroute.local',
                'address': 'Relief Road, Old City',
                'city': 'Ahmedabad',
                'postal_code': '380001',
                'latitude': Decimal('23.029000'),
                'longitude': Decimal('72.585000'),
                'delivery_time': 30,
                'min_order': Decimal('220.00'),
                'delivery_fee': Decimal('25.00'),
                'rating': Decimal('4.78'),
                'cuisines': ['gujarati', 'north-indian'],
            },
            # 10. Wrap Republic
            {
                'name': 'Wrap Republic',
                'slug': 'wrap-republic',
                'owner': owner_burger,
                'description': 'Flaky paratha kathi rolls filled with spiced paneer, roasted corn, and tangy chutneys.',
                'phone': '+917926410000',
                'email': 'roll@wraprepublic.local',
                'address': 'Commerce Six Road',
                'city': 'Ahmedabad',
                'postal_code': '380009',
                'latitude': Decimal('23.038000'),
                'longitude': Decimal('72.552000'),
                'delivery_time': 20,
                'min_order': Decimal('119.00'),
                'delivery_fee': Decimal('20.00'),
                'rating': Decimal('4.65'),
                'cuisines': ['wraps-and-rolls', 'street-food', 'fast-food'],
            },
            # 11. Pasta Palette
            {
                'name': 'Pasta Palette',
                'slug': 'pasta-palette',
                'owner': owner_pizza,
                'description': 'Handcrafted al-dente pastas with rich sun-dried tomato pesto and alfredo sauces.',
                'phone': '+917926411111',
                'email': 'buono@pastapalette.local',
                'address': 'Vastrapur Lake Road',
                'city': 'Ahmedabad',
                'postal_code': '380015',
                'latitude': Decimal('23.035000'),
                'longitude': Decimal('72.528000'),
                'delivery_time': 35,
                'min_order': Decimal('249.00'),
                'delivery_fee': Decimal('35.00'),
                'rating': Decimal('4.70'),
                'cuisines': ['italian', 'pizza'],
            },
            # 12. Paneer & Pepper
            {
                'name': 'Paneer & Pepper',
                'slug': 'paneer-pepper',
                'owner': owner_spice,
                'description': '100% pure vegetarian North Indian dining with royal shahi gravies and fresh breads.',
                'phone': '+917926412222',
                'email': 'pure@paneerpepper.local',
                'address': 'Maninagar East',
                'city': 'Ahmedabad',
                'postal_code': '380001',
                'latitude': Decimal('23.005000'),
                'longitude': Decimal('72.602000'),
                'delivery_time': 30,
                'min_order': Decimal('180.00'),
                'delivery_fee': Decimal('25.00'),
                'rating': Decimal('4.82'),
                'cuisines': ['north-indian'],
            },
            # 13. Urban Sandwich Co.
            {
                'name': 'Urban Sandwich Co.',
                'slug': 'urban-sandwich-co',
                'owner': owner_burger,
                'description': 'Artisanal toasted sourdough paninis, triple-layer club sandwiches, and loaded fries.',
                'phone': '+917926413333',
                'email': 'toast@urbansandwich.local',
                'address': 'Drive-In Road, Memnagar',
                'city': 'Ahmedabad',
                'postal_code': '380052',
                'latitude': Decimal('23.048000'),
                'longitude': Decimal('72.532000'),
                'delivery_time': 25,
                'min_order': Decimal('129.00'),
                'delivery_fee': Decimal('25.00'),
                'rating': Decimal('4.68'),
                'cuisines': ['fast-food', 'beverages'],
            },
            # 14. The Chai Room
            {
                'name': 'The Chai Room',
                'slug': 'the-chai-room',
                'owner': owner_spice,
                'description': 'Kulhad ginger adrak chai, bun maska, warm maska pav, and spicy evening samosas.',
                'phone': '+917926414444',
                'email': 'sip@chairoom.local',
                'address': 'HL College Road, Navrangpura',
                'city': 'Ahmedabad',
                'postal_code': '380009',
                'latitude': Decimal('23.036000'),
                'longitude': Decimal('72.556000'),
                'delivery_time': 15,
                'min_order': Decimal('99.00'),
                'delivery_fee': Decimal('15.00'),
                'rating': Decimal('4.75'),
                'cuisines': ['beverages', 'street-food'],
            },
            # 15. The Dessert Lab
            {
                'name': 'The Dessert Lab',
                'slug': 'the-dessert-lab',
                'owner': owner_pizza,
                'description': 'Warm molten lava brownies, artisanal gelato scoops, and Belgian waffle sundaes.',
                'phone': '+917926415555',
                'email': 'lab@dessertlab.local',
                'address': 'Mithakhali Six Roads',
                'city': 'Ahmedabad',
                'postal_code': '380006',
                'latitude': Decimal('23.024000'),
                'longitude': Decimal('72.565000'),
                'delivery_time': 20,
                'min_order': Decimal('149.00'),
                'delivery_fee': Decimal('20.00'),
                'rating': Decimal('4.88'),
                'cuisines': ['desserts', 'bakery'],
            },
            # 16. Vadodara Restaurant: Sayaji Flavours
            {
                'name': 'Sayaji Flavours',
                'slug': 'sayaji-flavours',
                'owner': owner_spice,
                'description': 'Traditional royal Mughlai and Gujarati delicacies located in the heart of Vadodara.',
                'phone': '+912652701111',
                'email': 'sayaji@flavours.local',
                'address': 'Sayajigunj, Near Railway Station',
                'city': 'Vadodara',
                'postal_code': '390001',
                'latitude': Decimal('22.311000'),
                'longitude': Decimal('73.189000'),
                'delivery_time': 30,
                'min_order': Decimal('199.00'),
                'delivery_fee': Decimal('30.00'),
                'rating': Decimal('4.72'),
                'cuisines': ['north-indian', 'biryani'],
            },
            # 17. Vadodara Restaurant: Alkapuri Diner
            {
                'name': 'Alkapuri Diner',
                'slug': 'alkapuri-diner',
                'owner': owner_burger,
                'description': 'Wood-fired pizzas, gourmet burgers, and shakes in Vadodara upscale district.',
                'phone': '+912652702222',
                'email': 'dine@alkapuridiner.local',
                'address': 'Alkapuri Main Arcade',
                'city': 'Vadodara',
                'postal_code': '390007',
                'latitude': Decimal('22.315000'),
                'longitude': Decimal('73.175000'),
                'delivery_time': 25,
                'min_order': Decimal('179.00'),
                'delivery_fee': Decimal('25.00'),
                'rating': Decimal('4.80'),
                'cuisines': ['pizza', 'burgers', 'fast-food'],
            },
        ]

        restaurants = []
        for d in rest_defs:
            r, _ = Restaurant.objects.update_or_create(
                slug=d['slug'],
                defaults={
                    'name': d['name'],
                    'owner': d['owner'],
                    'description': d['description'],
                    'phone': d['phone'],
                    'email': d['email'],
                    'address': d['address'],
                    'city': d['city'],
                    'postal_code': d['postal_code'],
                    'latitude': d['latitude'],
                    'longitude': d['longitude'],
                    'estimated_delivery_time': d['delivery_time'],
                    'minimum_order_amount': d['min_order'],
                    'delivery_fee': d['delivery_fee'],
                    'rating': d['rating'],
                    'approval_status': 'APPROVED',
                    'is_open': True,
                    'is_accepting_orders': True,
                    'logo': f"restaurants/logos/{d['slug']}.jpg",
                    'cover_image': f"restaurants/covers/{d['slug']}.jpg",
                }
            )

            # Associate cuisines
            for c_slug in d['cuisines']:
                if c_slug in cuisines:
                    RestaurantCuisine.objects.get_or_create(restaurant=r, cuisine=cuisines[c_slug])

            # Opening hours
            for day in range(7):
                RestaurantOpeningHour.objects.get_or_create(
                    restaurant=r,
                    weekday=day,
                    defaults={'opening_time': '09:00:00', 'closing_time': '23:30:00', 'is_closed': False}
                )

            # Membership
            RestaurantMembership.objects.get_or_create(
                restaurant=r,
                user=d['owner'],
                defaults={'role': 'MANAGER', 'is_active': True}
            )
            restaurants.append(r)

        return restaurants

    def seed_menu(self, restaurants):
        categories_count = 0
        items_count = 0

        # Detailed menu templates for each restaurant
        menu_templates = {
            'crust-co': [
                ('Classic Pizzas', [
                    ('Margherita Pizza', 'Classic crushed San Marzano tomato sauce with fresh mozzarella and basil leaves.', 199.00, True, False, True, 'pizza'),
                    ('Farmhouse Pizza', 'Loaded with crisp capsicum, ripe tomatoes, red onions, and button mushrooms.', 299.00, True, False, True, 'pizza'),
                    ('Cheese Burst Pizza', 'Decadent double crust stuffed with molten mozzarella and cheddar.', 379.00, True, False, True, 'pizza'),
                ]),
                ('Signature Gourmet Pizzas', [
                    ('Paneer Tikka Pizza', 'Tandoori marinated spicy paneer cubes with red paprika and sliced onions.', 329.00, True, False, True, 'pizza'),
                    ('Mexican Green Wave', 'Spicy jalapenos, juicy golden corn, black olives, and Mexican herb drizzle.', 319.00, True, True, True, 'pizza'),
                    ('Four Cheese Feast', 'Quattro formaggi with gorgonzola, parmesan, fresh mozzarella, and ricotta.', 399.00, True, False, True, 'pizza'),
                    ('Peri Peri Veggie Pizza', 'Spicy birds-eye peri-peri sauce topped with grilled bell peppers and sweet corn.', 349.00, True, False, False, 'pizza'), # Out of stock demo
                ]),
                ('Garlic Breads & Sides', [
                    ('Cheesy Stuffed Garlic Bread', 'Golden toasted herb bread filled with melted mozzarella and sweet corn.', 149.00, True, False, True, 'fast-food'),
                    ('Classic Garlic Bread Sticks', 'Crispy oven-baked bread sticks brushed with fragrant garlic butter.', 109.00, True, True, True, 'fast-food'),
                ]),
                ('Italian Pastas', [
                    ('White Sauce Penne Pasta', 'Penne tossed in creamy garlic alfredo sauce with sauteed broccoli and corn.', 219.00, True, False, True, 'italian'),
                    ('Arrabbiata Red Sauce Pasta', 'Spicy pomodoro tomato herb sauce with basil and black olives.', 209.00, True, True, True, 'italian'),
                ]),
                ('Beverages', [
                    ('Cold Coffee with Ice Cream', 'Chilled espresso blended with velvety vanilla cream.', 119.00, True, False, True, 'beverages'),
                    ('Lemon Mint Iced Tea', 'Refreshing brewed Ceylon black tea with fresh mint and citrus.', 89.00, True, True, True, 'beverages'),
                ]),
            ],
            'the-burger-theory': [
                ('Classic Burgers', [
                    ('Classic Veggie Burger', 'Golden crispy potato pea patty with lettuce, tomato, and tangy mayo.', 99.00, True, False, True, 'burgers'),
                    ('Crispy Paneer Supreme', 'Thick breaded paneer block glazed with hot chipotle sauce in a brioche bun.', 169.00, True, False, True, 'burgers'),
                ]),
                ('Signature Gourmet Burgers', [
                    ('Double Cheese Melt Burger', 'Double grilled vegetable patty layered with dual melted cheddar slices.', 189.00, True, False, True, 'burgers'),
                    ('Peri Peri Fiery Burger', 'Spicy jalapeño infused patty with spicy smoked peri-peri mayo.', 179.00, True, False, True, 'burgers'),
                    ('Mushroom Truffle Veg Burger', 'Herb-roasted portobello mushrooms with creamy vegan truffle mayo.', 219.00, True, True, True, 'burgers'),
                ]),
                ('Fries & Appetizers', [
                    ('Loaded Cheese Fries', 'French fries topped with warm liquid cheese sauce and jalapeño bits.', 139.00, True, False, True, 'fast-food'),
                    ('Peri Peri French Fries', 'Crisp crinkle cut fries dusted in spicy African peri-peri seasoning.', 119.00, True, True, True, 'fast-food'),
                ]),
                ('Shakes & Coolers', [
                    ('Belgian Chocolate Milkshake', 'Rich dark chocolate ganache blended with creamy whole milk.', 139.00, True, False, True, 'beverages'),
                    ('Oreo Crumble Thick Shake', 'Crushed Oreo cookies blended with vanilla gelato.', 149.00, True, False, True, 'beverages'),
                ]),
            ],
            'biryani-atelier': [
                ('Dum Biryanis', [
                    ('Veg Dum Biryani (Handi)', 'Layered long-grain basmati with seasonal vegetables and caramelized onions.', 189.00, True, False, True, 'biryani'),
                    ('Hyderabadi Shahi Biryani', 'Spiced slow-cooked biryani topped with fried cashews and saffron milk.', 219.00, True, False, True, 'biryani'),
                    ('Paneer Tikka Biryani', 'Char-grilled cottage cheese cubes layered over aromatic basmati rice.', 239.00, True, False, True, 'biryani'),
                    ('Special Family Biryani Feast', 'Jumbo clay pot biryani serving 3-4 persons with salan and raita.', 449.00, True, False, True, 'biryani'),
                ]),
                ('Accompaniments & Starters', [
                    ('Veg Galouti Kebab (4 Pcs)', 'Melt-in-mouth smoked vegetable patties served with mint chutney.', 179.00, True, False, True, 'north-indian'),
                    ('Boondi Raita', 'Whipped creamy curd with roasted cumin and crunchy boondi.', 49.00, True, False, True, 'north-indian'),
                    ('Mirchi Ka Salan', 'Traditional Hyderabadi peanut sesame gravy with mild green peppers.', 69.00, True, True, True, 'north-indian'),
                ]),
                ('Beverages', [
                    ('Masala Buttermilk (Chaach)', 'Spiced salted churned curd with ginger, green chillies, and coriander.', 40.00, True, False, True, 'beverages'),
                    ('Gulab Lassi', 'Sweet thick Punjabi curd beverage scented with pure Damascus rose water.', 79.00, True, False, True, 'beverages'),
                ]),
            ],
        }

        # Default fallback template for other restaurants based on primary cuisine
        default_templates = [
            ('Chef Specials', [
                ('Special House Platter', 'A signature assortment of freshly prepared house delicacies.', 249.00, True, False, True),
                ('Deluxe Combo Box', 'Complete balanced meal with sides and complementary dip.', 299.00, True, False, True),
                ('Signature Specialty Dish', 'Prepared using proprietary chef spices and farm-fresh ingredients.', 199.00, True, True, True),
            ]),
            ('Popular Mains', [
                ('Crispy Delite Dish', 'Golden fried to crunchy perfection, served hot with artisanal dip.', 159.00, True, False, True),
                ('Sizzling Tandoor/Pan Platter', 'Slow cooked with herbs and finished with aromatic tempering.', 189.00, True, False, True),
                ('Royal Premium Gravy / Prep', 'Rich creamy preparation with delicate balance of sweet and spice.', 219.00, True, False, True),
            ]),
            ('Sides & Starters', [
                ('Herbed Crunchy Bites', 'Snack portion of spiced crunchy nibbles.', 119.00, True, True, True),
                ('House Salad & Dips', 'Fresh seasonal garden vegetables with olive oil vinaigrette.', 99.00, True, True, True),
            ]),
            ('Beverages & Desserts', [
                ('Chilled Signature Cooler', 'Iced refreshing drink with fruit extracts and soda.', 89.00, True, True, True),
                ('Sweet Sensation Cup', 'Warm sweet treat to conclude your culinary journey.', 129.00, True, False, True),
            ]),
        ]

        for r in restaurants:
            cat_list = menu_templates.get(r.slug, None)
            if not cat_list:
                # Use default templates tailored with restaurant name
                cat_list = []
                for cat_title, items in default_templates:
                    custom_items = []
                    for iname, idesc, iprice, iveg, ivegan, iavail in items:
                        custom_items.append((
                            f"{r.name.split()[0]} {iname}",
                            f"{idesc} Specially curated at {r.name}.",
                            iprice, iveg, ivegan, iavail,
                            r.cuisines.first().cuisine.slug if r.cuisines.exists() else 'fast-food'
                        ))
                    cat_list.append((cat_title, custom_items))

            for order_idx, (cat_name, items) in enumerate(cat_list):
                cat, _ = MenuCategory.objects.update_or_create(
                    restaurant=r,
                    name=cat_name,
                    defaults={
                        'description': f"Finest {cat_name} at {r.name}",
                        'display_order': order_idx,
                        'is_active': True,
                    }
                )
                categories_count += 1

                for item_tuple in items:
                    iname = item_tuple[0]
                    idesc = item_tuple[1]
                    iprice = item_tuple[2]
                    iveg = item_tuple[3]
                    ivegan = item_tuple[4]
                    iavail = item_tuple[5]
                    img_slug = item_tuple[6] if len(item_tuple) > 6 else 'fast-food'

                    item_slug = slugify(f"{r.slug}-{iname}")
                    FoodItem.objects.update_or_create(
                        restaurant=r,
                        slug=item_slug,
                        defaults={
                            'category': cat,
                            'name': iname,
                            'description': idesc,
                            'price': Decimal(str(iprice)),
                            'is_vegetarian': iveg,
                            'is_vegan': ivegan,
                            'is_available': iavail,
                            'preparation_time': 20,
                            'image': f"food_items/{img_slug}.jpg",
                        }
                    )
                    items_count += 1

        return categories_count, items_count

    def seed_coupons(self, restaurants):
        now = timezone.now()
        coupons = [
            ('WELCOME50', 'PERCENTAGE', 50.00, 100.00, 199.00, None, True),
            ('BITEMINT20', 'PERCENTAGE', 20.00, 80.00, 249.00, None, True),
            ('FREEDEL', 'FIXED', 30.00, 30.00, 149.00, None, True),
            ('PIZZA100', 'FIXED', 100.00, 100.00, 399.00, restaurants[0], True), # Crust & Co.
            ('SUMMER10', 'PERCENTAGE', 10.00, 50.00, 99.00, None, False), # Inactive demo
        ]
        created = []
        for code, c_type, val, max_d, min_o, rest, active in coupons:
            c, _ = Coupon.objects.update_or_create(
                code=code,
                defaults={
                    'discount_type': c_type,
                    'discount_value': Decimal(str(val)),
                    'max_discount': Decimal(str(max_d)),
                    'minimum_order_amount': Decimal(str(min_o)),
                    'restaurant': rest,
                    'is_active': active,
                    'valid_from': now - timezone.timedelta(days=10),
                    'valid_until': now + timezone.timedelta(days=60),
                }
            )
            created.append(c)
        return created

    def seed_orders(self, customers, restaurants, addresses, coupons):
        priya = customers[0]
        rahul = customers[1]
        crust_co = restaurants[0]
        burger_co = restaurants[1]
        biryani_co = restaurants[2]
        addr_priya = addresses[0]

        order_defs = [
            # 1. DELIVERED order
            {
                'num': 'BM-ORD-1001',
                'customer': priya,
                'restaurant': crust_co,
                'status': 'DELIVERED',
                'pay_status': 'PAID',
                'pay_method': 'MOCK_ONLINE',
                'items': [
                    ('Margherita Pizza', 1, Decimal('199.00')),
                    ('Cheesy Stuffed Garlic Bread', 1, Decimal('149.00')),
                ],
                'delivery_fee': Decimal('30.00'),
                'discount': Decimal('50.00'),
                'days_ago': 3,
            },
            # 2. DELIVERED order
            {
                'num': 'BM-ORD-1002',
                'customer': priya,
                'restaurant': burger_co,
                'status': 'DELIVERED',
                'pay_status': 'PAID',
                'pay_method': 'COD',
                'items': [
                    ('Classic Veggie Burger', 2, Decimal('99.00')),
                    ('Loaded Cheese Fries', 1, Decimal('139.00')),
                ],
                'delivery_fee': Decimal('25.00'),
                'discount': Decimal('0.00'),
                'days_ago': 2,
            },
            # 3. OUT_FOR_DELIVERY active order
            {
                'num': 'BM-ORD-1003',
                'customer': priya,
                'restaurant': crust_co,
                'status': 'OUT_FOR_DELIVERY',
                'pay_status': 'PAID',
                'pay_method': 'MOCK_ONLINE',
                'items': [
                    ('Farmhouse Pizza', 1, Decimal('299.00')),
                    ('Cold Coffee with Ice Cream', 1, Decimal('119.00')),
                ],
                'delivery_fee': Decimal('30.00'),
                'discount': Decimal('0.00'),
                'days_ago': 0,
            },
            # 4. PREPARING kitchen order
            {
                'num': 'BM-ORD-1004',
                'customer': rahul,
                'restaurant': biryani_co,
                'status': 'PREPARING',
                'pay_status': 'PAID',
                'pay_method': 'MOCK_ONLINE',
                'items': [
                    ('Veg Dum Biryani (Handi)', 2, Decimal('189.00')),
                    ('Gulab Lassi', 2, Decimal('79.00')),
                ],
                'delivery_fee': Decimal('35.00'),
                'discount': Decimal('50.00'),
                'days_ago': 0,
            },
            # 5. CANCELLED order
            {
                'num': 'BM-ORD-1005',
                'customer': priya,
                'restaurant': burger_co,
                'status': 'CANCELLED',
                'pay_status': 'REFUNDED',
                'pay_method': 'MOCK_ONLINE',
                'items': [
                    ('Double Cheese Melt Burger', 1, Decimal('189.00')),
                ],
                'delivery_fee': Decimal('25.00'),
                'discount': Decimal('0.00'),
                'days_ago': 5,
            },
        ]

        orders = []
        for odef in order_defs:
            subtotal = sum(q * p for _, q, p in odef['items'])
            tax = (subtotal * Decimal('0.05')).quantize(Decimal('0.01'))
            platform_fee = Decimal('5.00')
            total = subtotal + tax + odef['delivery_fee'] + platform_fee - odef['discount']

            order, _ = Order.objects.update_or_create(
                order_number=odef['num'],
                defaults={
                    'customer': odef['customer'],
                    'restaurant': odef['restaurant'],
                    'delivery_address': addr_priya,
                    'address_snapshot': {
                        'address_line': addr_priya.address_line,
                        'city': addr_priya.city,
                        'postal_code': addr_priya.postal_code,
                        'latitude': float(addr_priya.latitude),
                        'longitude': float(addr_priya.longitude),
                        'receiver_name': addr_priya.receiver_name,
                        'receiver_phone': addr_priya.receiver_phone,
                    },
                    'status': odef['status'],
                    'subtotal': subtotal,
                    'tax_amount': tax,
                    'delivery_fee': odef['delivery_fee'],
                    'platform_fee': platform_fee,
                    'discount_amount': odef['discount'],
                    'total_amount': total,
                    'payment_method': odef['pay_method'],
                    'payment_status': odef['pay_status'],
                }
            )

            # Order items
            OrderItem.objects.filter(order=order).delete()
            for iname, q, p in odef['items']:
                food_match = FoodItem.objects.filter(restaurant=odef['restaurant'], name__icontains=iname).first()
                OrderItem.objects.create(
                    order=order,
                    food_item=food_match,
                    item_name=iname,
                    quantity=q,
                    unit_price=p,
                    line_total=q * p,
                )

            # Payment record
            PaymentTransaction.objects.update_or_create(
                order=order,
                defaults={
                    'provider': 'MOCK_GATEWAY',
                    'transaction_reference': f"TXN-{order.order_number}",
                    'amount': total,
                    'currency': 'INR',
                    'status': 'SUCCESS' if odef['pay_status'] in ['PAID', 'REFUNDED'] else 'INITIATED',
                }
            )

            # Order Status History
            OrderStatusHistory.objects.get_or_create(
                order=order,
                from_status='PLACED',
                to_status=odef['status'],
                defaults={'notes': f"System transition to {odef['status']}"}
            )
            orders.append(order)

        return orders

    def seed_delivery_assignments(self, orders, drivers):
        raj = drivers[0]
        amit = drivers[1]

        assignments = []
        # Assign order 1 (Delivered by Raj)
        o1 = orders[0]
        a1, _ = DeliveryAssignment.objects.update_or_create(
            order=o1,
            defaults={
                'delivery_partner': raj,
                'status': 'DELIVERED',
                'delivery_otp': '1234',
                'delivered_at': timezone.now() - timezone.timedelta(days=3),
            }
        )
        a1.set_otp('1234')
        a1.save()
        assignments.append(a1)

        # Assign order 3 (In-Flight out for delivery by Raj)
        o3 = orders[2]
        a3, _ = DeliveryAssignment.objects.update_or_create(
            order=o3,
            defaults={
                'delivery_partner': raj,
                'status': 'PICKED_UP',
                'delivery_otp': '4821',
                'accepted_at': timezone.now() - timezone.timedelta(minutes=20),
                'picked_up_at': timezone.now() - timezone.timedelta(minutes=10),
            }
        )
        a3.set_otp('4821')
        a3.save()
        assignments.append(a3)

        # Breadcrumbs for active run
        DeliveryLocation.objects.get_or_create(
            assignment=a3,
            latitude=Decimal('23.025600'),
            longitude=Decimal('72.562100'),
        )
        DeliveryLocation.objects.get_or_create(
            assignment=a3,
            latitude=Decimal('23.026000'),
            longitude=Decimal('72.561000'),
        )

        return assignments

    def seed_reviews(self, orders):
        delivered_orders = [o for o in orders if o.status == 'DELIVERED']
        reviews = []
        comments = [
            (5, "Absolutely heavenly pizza! The crust was crisp, cheese melted to perfection, and delivered piping hot!"),
            (4, "Crispy veggie burgers with generous sauce and fast packaging. Loved the seasoned fries!"),
        ]
        for idx, o in enumerate(delivered_orders):
            rating, comment = comments[idx % len(comments)]
            rev, _ = Review.objects.update_or_create(
                order=o,
                customer=o.customer,
                restaurant=o.restaurant,
                defaults={
                    'rating': rating,
                    'comment': comment,
                }
            )
            reviews.append(rev)
        return reviews

    def seed_notifications(self, customers, owners, drivers, admin):
        notifs = []
        priya = customers[0]
        n1, _ = Notification.objects.get_or_create(
            user=priya,
            title="Order Out for Delivery! 🛵",
            defaults={
                'message': "Driver Rajesh is on the way with your Crust & Co. order. Share OTP 4821 upon arrival.",
                'notification_type': 'ORDER_STATUS',
            }
        )
        notifs.append(n1)

        owner_pizza = owners[2]
        n2, _ = Notification.objects.get_or_create(
            user=owner_pizza,
            title="New Kitchen Order Received",
            defaults={
                'message': "Order #BM-ORD-1003 has been placed and confirmed. Please prepare items.",
                'notification_type': 'ORDER_STATUS',
            }
        )
        notifs.append(n2)

        driver_raj = drivers[0].user
        n3, _ = Notification.objects.get_or_create(
            user=driver_raj,
            title="Pickup Offer Accepted",
            defaults={
                'message': "Trip assigned for Crust & Co. Navigate to pickup location.",
                'notification_type': 'DELIVERY_ASSIGNMENT',
            }
        )
        notifs.append(n3)

        n4, _ = Notification.objects.get_or_create(
            user=admin,
            title="Platform Settlement Notice",
            defaults={
                'message': "Daily gross transaction volume exceeded ₹25,000.",
                'notification_type': 'SYSTEM',
            }
        )
        notifs.append(n4)
        return notifs

    def seed_support(self, customers, orders, admin):
        priya = customers[0]
        # Contact Enquiry
        c, _ = ContactEnquiry.objects.get_or_create(
            email='enquiry@foodiecorporate.com',
            defaults={
                'name': 'Corporate Events Team',
                'subject': 'Bulk Catering for Corporate Summit in Ahmedabad',
                'message': 'We would like to partner with 5 restaurants for our 500-attendee annual tech summit.',
                'status': 'IN_REVIEW',
            }
        )

        # Support Ticket
        t, _ = SupportTicket.objects.get_or_create(
            customer=priya,
            subject="Delayed delivery dispute for order BM-ORD-1005",
            defaults={
                'order': orders[4], # Cancelled/Refunded
                'description': 'Order was delayed by heavy rain and cancelled by customer.',
                'status': 'RESOLVED',
                'assigned_admin': admin,
            }
        )
        return 2

    def seed_core(self, admin, customers):
        priya = customers[0]
        # Audit Log
        a, _ = AuditLog.objects.get_or_create(
            action='RESTAURANT_APPROVAL',
            resource_type='Restaurant',
            resource_id='crust-co',
            defaults={
                'actor': admin,
                'metadata': {'status': 'APPROVED', 'approved_by': 'admin@bitemint.local'},
                'ip_address': '127.0.0.1',
            }
        )

        # Cookie Consent
        c, _ = CookieConsent.objects.get_or_create(
            user=priya,
            defaults={
                'necessary': True,
                'functional': True,
                'analytics': True,
                'marketing': False,
            }
        )
        return 2
