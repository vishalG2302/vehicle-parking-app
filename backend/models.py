from flask_sqlalchemy import SQLAlchemy
from app import app
from datetime import datetime
db =SQLAlchemy(app)

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    fullname = db.Column(db.String(120), nullable=False)    
    address = db.Column(db.String(120), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)


class Parkinglot(db.Model):
    __tablename__ = 'parkinglot'
    id = db.Column(db.Integer, primary_key=True)
    loc_name = db.Column(db.String(80), nullable=False)
    address = db.Column(db.String(120), nullable=False)
    no_spots = db.Column(db.Integer, nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    price_per_hour = db.Column(db.Float, nullable=False)
    parkingspots = db.relationship('Parkingspot', backref='lot', lazy=True)
    reservations = db.relationship('Reservation', backref='lot', lazy=True)
    
    records = db.relationship('Record', backref='lot', lazy=True, )

class Parkingspot(db.Model):
    __tablename__ = 'parkingspot'
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parkinglot.id'))
    is_occupied = db.Column(db.Boolean, default=False)

class Reservation(db.Model):
    __tablename__ = 'reservation'
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parkinglot.id'))
    spot_id = db.Column(db.Integer, db.ForeignKey('parkingspot.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    vehicle_no = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.DateTime, nullable=True)
    end_time = db.Column(db.DateTime, nullable=True)
    charges = db.Column(db.Float, nullable=False)
    is_parked = db.Column(db.Boolean, default=False)

class Record(db.Model):
    __tablename__ = 'record'
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parkinglot.id'))
    spot_id = db.Column(db.Integer, db.ForeignKey('parkingspot.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    vehicle_no = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    duration = db.Column(db.Float, nullable=False)
    rate = db.Column(db.Float, nullable=False)
    charges = db.Column(db.Float, nullable=False)
    parkinglot = db.relationship('Parkinglot')

with app.app_context():
    db.create_all()

    admin = User.query.filter_by(email='vishalgaikwad8990@gmail.com').first()
    if not admin:
        admin = User(email='vishalgaikwad8990@gmail.com', password='password', fullname='Admin', address='Admin Address', pincode='123456', phone='1234567890', is_admin=True)
        db.session.add(admin)
        db.session.commit()