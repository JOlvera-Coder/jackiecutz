from app import db
from datetime import datetime
from flask_login import UserMixin


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=True, index=True)
    first_name = db.Column(db.String(64), nullable=True)
    last_name = db.Column(db.String(64), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), index=True)
    zip_code = db.Column(db.String(10), default='77073')
    city = db.Column(db.String(50), default='Houston')
    gender = db.Column(db.String(30), nullable=True)
    birthdate = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(128))
    source_channel = db.Column(db.String(50), default='App')
    
    # ROLE & VERIFICATION FIELDS
    is_stylist = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    invite_code = db.Column(db.String(6), nullable=True)
    code_expires_at = db.Column(db.DateTime, nullable=True)
    
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=True)
    location_id = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    bookings = db.relationship('Booking', backref='client', lazy=True)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    stylist_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=True)
    service_name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False, default=0.0)
    retail_add_on = db.Column(db.Float, default=0.0)
    tip = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(30), default='completed')
    source_channel = db.Column(db.String(50), default='App')
    payment_method = db.Column(db.String(50), default='Card')
    rebooked_on_checkout = db.Column(db.Boolean, default=False)
    duration_minutes = db.Column(db.Integer, default=45)
    service_notes = db.Column(db.String(255), default='')
    location_id = db.Column(db.Integer, default=1)
    completed_at = db.Column(db.DateTime, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class Staff(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    role = db.Column(db.String(50), default='Stylist')
    specialties = db.Column(db.String(255), default='General')
    pay_type = db.Column(db.String(50), default='Commission')
    pay_rate = db.Column(db.Float, default=70.0)
    booth_rent = db.Column(db.Float, default=0.0)
    cashout_frequency = db.Column(db.String(30), default='Weekly')
    last_payout_date = db.Column(db.DateTime, default=datetime.utcnow)
    location_id = db.Column(db.Integer, default=1)
    
    bookings = db.relationship('Booking', backref='assigned_staff', lazy=True)


class BankAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bank_name = db.Column(db.String(100), default='Not Connected')
    account_holder = db.Column(db.String(100), default='Unlinked Account')
    routing_number = db.Column(db.String(50), default='*****')
    account_number = db.Column(db.String(50), default='*****')
    account_type = db.Column(db.String(50), default='Checking')
    status = db.Column(db.String(50), default='Action Required: Unlinked ⚠️')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)


class ServiceCatalog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    price_min = db.Column(db.Float, nullable=False)
    price_max = db.Column(db.Float, nullable=True)
    required_role = db.Column(db.String(50), default='Any')


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(100), nullable=False)
    cost = db.Column(db.Float, default=0.0)
    price = db.Column(db.Float, nullable=False, default=0.0)
    stock = db.Column(db.Integer, default=0)
    location_id = db.Column(db.Integer, default=1)


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    amount = db.Column(db.Float, nullable=False, default=0.0)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    location_id = db.Column(db.Integer, default=1)


class SiteSettings(db.Model):
    __tablename__ = 'site_settings'
    id = db.Column(db.Integer, primary_key=True)
    logo_url = db.Column(db.String(255), default='img/card_bg.jpg')
    header_subtitle = db.Column(db.String(255), default='Ivonne Gonzalez • Divine Salon Suite 105')

    # 7-Day Individual Hours of Operation & Notes
    sun_days = db.Column(db.String(100), default='SUNDAY')
    sun_time = db.Column(db.String(100), default='CLOSED')
    sun_note = db.Column(db.String(100), default='')

    mon_days = db.Column(db.String(100), default='MONDAY')
    mon_time = db.Column(db.String(100), default='CLOSED')
    mon_note = db.Column(db.String(100), default='')

    tue_days = db.Column(db.String(100), default='TUESDAY')
    tue_time = db.Column(db.String(100), default='10:00 AM – 6:00 PM')
    tue_note = db.Column(db.String(100), default='(BY APPOINTMENT)')

    wed_days = db.Column(db.String(100), default='WEDNESDAY')
    wed_time = db.Column(db.String(100), default='10:00 AM – 6:00 PM')
    wed_note = db.Column(db.String(100), default='')

    thu_days = db.Column(db.String(100), default='THURSDAY')
    thu_time = db.Column(db.String(100), default='10:00 AM – 6:00 PM')
    thu_note = db.Column(db.String(100), default='')

    fri_days = db.Column(db.String(100), default='FRIDAY')
    fri_time = db.Column(db.String(100), default='10:00 AM – 7:00 PM')
    fri_note = db.Column(db.String(100), default='')

    sat_days = db.Column(db.String(100), default='SATURDAY')
    sat_time = db.Column(db.String(100), default='10:00 AM – 7:00 PM')
    sat_note = db.Column(db.String(100), default='')

    # Campaign & Bulletin
    campaign_badge = db.Column(db.String(100), nullable=True)
    campaign_title = db.Column(db.String(200), nullable=True)
    campaign_desc = db.Column(db.Text, nullable=True)
    bulletin_1 = db.Column(db.String(255), nullable=True)
    bulletin_2 = db.Column(db.String(255), nullable=True)
    campaign_banner_url = db.Column(db.String(255), nullable=True)