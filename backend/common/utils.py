import math
import random
import string
from datetime import datetime

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees).
    Returns distance in kilometers.
    """
    if None in (lat1, lon1, lat2, lon2):
        return 0.0

    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [float(lat1), float(lon1), float(lat2), float(lon2)])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371 # Radius of earth in kilometers
    return round(c * r, 2)

def generate_otp(length=4):
    """
    Generate a secure N-digit OTP for delivery verification.
    """
    return ''.join(random.choices(string.digits, k=length))

def generate_order_number():
    """
    Generate unique human-readable order number: BM-YYYYMMDD-XXXX
    """
    date_str = datetime.now().strftime("%Y%m%d")
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"BM-{date_str}-{random_suffix}"

