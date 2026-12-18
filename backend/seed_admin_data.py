import os
import sys
from datetime import date, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

import django
django.setup()

from django.utils import timezone
from apps.accounts.models import User, UserRole
from apps.restaurants.models import Restaurant
from apps.delivery.models import DeliveryPartnerProfile
from apps.orders.models import Order
from apps.payments.models import PartnerSettlement
from apps.support.models import SupportTicket
from apps.notifications.models import Notification
from apps.core.models import AuditLog


def run():
    print("--- Seeding Admin Operational Data ---")
    today = date.today()
    week_start = today - timedelta(days=7)
    two_weeks_ago = today - timedelta(days=14)

    # 1. Staff Users
    staff_specs = [
        ('ops@bitemint.local', 'Aditya', 'Sharma', 'OPERATIONS_ADMIN'),
        ('finance@bitemint.local', 'Neha', 'Deshmukh', 'FINANCE_ADMIN'),
        ('support@bitemint.local', 'Kavita', 'Rao', 'SUPPORT_ADMIN'),
    ]
    for email, first, last, role in staff_specs:
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first,
                'last_name': last,
                'is_staff': True,
                'is_active': True,
            }
        )
        if created:
            user.set_password('AdminPass123!')
            user.save()
            print(f"Created staff user: {email}")
        UserRole.objects.get_or_create(user=user, role=role)

    # 2. Kitchen Settlements
    dessert_lab = Restaurant.objects.filter(name__icontains="Dessert Lab").first()
    green_garden = Restaurant.objects.filter(name__icontains="Green Garden").first()
    sweet_theory = Restaurant.objects.filter(name__icontains="Sweet Theory").first()

    settlement_samples = [
        {
            'ref': 'SET-KIT-202611-001',
            'type': 'RESTAURANT',
            'restaurant': dessert_lab,
            'driver': None,
            'start': two_weeks_ago,
            'end': week_start,
            'gross': Decimal('2450.00'),
            'commission': Decimal('367.50'),
            'tax': Decimal('122.50'),
            'cod': Decimal('0.00'),
            'refund': Decimal('0.00'),
            'net': Decimal('1960.00'),
            'status': 'COMPLETED',
            'orders_count': 6,
            'utr': 'HDFC202611100984321',
            'account_mask': 'HDFC Bank ending in **8921',
            'notes': 'Weekly cycle settlement paid via direct RTGS batch.'
        },
        {
            'ref': 'SET-KIT-202611-002',
            'type': 'RESTAURANT',
            'restaurant': green_garden,
            'driver': None,
            'start': week_start,
            'end': today,
            'gross': Decimal('4890.00'),
            'commission': Decimal('733.50'),
            'tax': Decimal('244.50'),
            'cod': Decimal('0.00'),
            'refund': Decimal('150.00'),
            'net': Decimal('3762.00'),
            'status': 'PENDING',
            'orders_count': 9,
            'utr': None,
            'account_mask': 'ICICI Bank ending in **4410',
            'notes': 'Pending review for customer refund reconciliation on order BM-20261116-H8BE.'
        },
        {
            'ref': 'SET-KIT-202611-003',
            'type': 'RESTAURANT',
            'restaurant': sweet_theory,
            'driver': None,
            'start': week_start,
            'end': today,
            'gross': Decimal('1840.00'),
            'commission': Decimal('276.00'),
            'tax': Decimal('92.00'),
            'cod': Decimal('0.00'),
            'refund': Decimal('0.00'),
            'net': Decimal('1472.00'),
            'status': 'PROCESSING',
            'orders_count': 4,
            'utr': 'AXIS20261115771234',
            'account_mask': 'Axis Bank ending in **6630',
            'notes': 'Dispatched to gateway payout queue.'
        }
    ]

    # Driver Settlements
    drivers = list(DeliveryPartnerProfile.objects.select_related('user').all())
    if len(drivers) >= 2:
        settlement_samples.extend([
            {
                'ref': 'SET-DRV-202611-001',
                'type': 'DELIVERY_PARTNER',
                'restaurant': None,
                'driver': drivers[0],
                'start': two_weeks_ago,
                'end': week_start,
                'gross': Decimal('1250.00'),
                'commission': Decimal('0.00'),
                'tax': Decimal('0.00'),
                'cod': Decimal('350.00'),
                'refund': Decimal('0.00'),
                'net': Decimal('900.00'),
                'status': 'COMPLETED',
                'orders_count': 14,
                'utr': 'SBI202611119023412',
                'account_mask': 'SBI UPI ID: rahul@okhdfc',
                'notes': 'Net payable minus COD collections reconciled.'
            },
            {
                'ref': 'SET-DRV-202611-002',
                'type': 'DELIVERY_PARTNER',
                'restaurant': None,
                'driver': drivers[1],
                'start': week_start,
                'end': today,
                'gross': Decimal('1540.00'),
                'commission': Decimal('0.00'),
                'tax': Decimal('0.00'),
                'cod': Decimal('490.00'),
                'refund': Decimal('0.00'),
                'net': Decimal('1050.00'),
                'status': 'PENDING',
                'orders_count': 18,
                'utr': None,
                'account_mask': 'Paytm Payments Bank ending in **5512',
                'notes': 'End-of-week payout verification underway.'
            }
        ])

    for s in settlement_samples:
        if s['restaurant'] or s['driver']:
            obj, created = PartnerSettlement.objects.get_or_create(
                settlement_reference=s['ref'],
                defaults={
                    'settlement_type': s['type'],
                    'restaurant': s['restaurant'],
                    'delivery_partner': s['driver'],
                    'period_start': s['start'],
                    'period_end': s['end'],
                    'gross_amount': s['gross'],
                    'commission_deductions': s['commission'],
                    'tax_deductions': s['tax'],
                    'cod_collected': s['cod'],
                    'refund_deductions': s['refund'],
                    'net_payable': s['net'],
                    'status': s['status'],
                    'orders_count': s['orders_count'],
                    'utr_number': s['utr'],
                    'payout_account_mask': s['account_mask'],
                    'notes': s['notes'],
                    'processed_at': timezone.now() if s['status'] == 'COMPLETED' else None
                }
            )
            if created:
                print(f"Created settlement: {s['ref']}")

    # 3. Support Tickets
    priya = User.objects.filter(email='priya@bitemint.local').first()
    first_order = Order.objects.first()
    admin_user = User.objects.filter(email='admin@bitemint.local').first()

    ticket_samples = [
        {
            'customer': priya or admin_user,
            'order': first_order,
            'subject': 'Order delivery delay inquiry',
            'desc': 'Driver arrived 15 minutes past the estimated delivery window. Package was hot and intact, but request clarification on status tracking lag.',
            'status': 'RESOLVED',
            'admin': admin_user
        },
        {
            'customer': priya or admin_user,
            'order': None,
            'subject': 'Serviceability question for Gandhinagar extension',
            'desc': 'Would like to know when the platform will expand cloud kitchen coverage to Infocity PIN 382007.',
            'status': 'OPEN',
            'admin': None
        },
        {
            'customer': priya or admin_user,
            'order': first_order,
            'subject': 'Incorrect sauce packet in salad order',
            'desc': 'Received balsamic dressing instead of avocado cilantro dip as requested in dish customization notes.',
            'status': 'IN_PROGRESS',
            'admin': admin_user
        }
    ]

    for t in ticket_samples:
        if t['customer']:
            st, created = SupportTicket.objects.get_or_create(
                subject=t['subject'],
                customer=t['customer'],
                defaults={
                    'order': t['order'],
                    'description': t['desc'],
                    'status': t['status'],
                    'assigned_admin': t['admin']
                }
            )
            if created:
                print(f"Created ticket: {t['subject']}")

    # 4. System Notifications
    if admin_user:
        noti_samples = [
            ("Platform Fee Revision Broadcast", "Global platform transaction commission adjusted to 5.0% GST standard.", "SYSTEM"),
            ("New Kitchen Application Received", "Sayaji Flavours submitted FSSAI license documentation for verification.", "ORDER_STATUS"),
            ("Scheduled Sunday Maintenance Window", "Backend database indexing scheduled for 02:00 AM IST Sunday.", "SYSTEM")
        ]
        for title, msg, n_type in noti_samples:
            n, created = Notification.objects.get_or_create(
                user=admin_user,
                title=title,
                defaults={
                    'message': msg,
                    'notification_type': n_type
                }
            )
            if created:
                print(f"Created notification: {title}")

    print("--- Admin Operational Data Seeding Finished Successfully ---")


if __name__ == '__main__':
    run()
