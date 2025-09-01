from flask import request, jsonify, session
from functools import wraps
from app import app
from models import db, User,Parkinglot,Parkingspot,Reservation,Record
from datetime import datetime
from app import cache

#########################################################################
# Decorator functions
#########################################################################

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'status': 'unauthenticated'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'status': 'unauthenticated'}), 401
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin:
            return jsonify({'message': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

#########################################################################
# Login API
#########################################################################

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json() 
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'message': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email, password=password).first()

    if user:
        session['user_id'] = user.id

        status = 'admin' if user.is_admin else 'user'
        return jsonify({'message': 'Login successful', 'status': status}), 200


    return jsonify({'message': 'Invalid email or password'}), 401

#########################################################################
# Registration API
#########################################################################

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    fullname = data.get('fullname')
    address = data.get('address')
    pincode = data.get('pincode')
    phone = data.get('phone')

    if not all([email, password, fullname, address, pincode, phone]):
        return jsonify({'message': 'All fields are required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'User with this email already exists'}), 409

    user = User(email=email, password=password, fullname=fullname,
                address=address, pincode=pincode, phone=phone)
    db.session.add(user)
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Registration successful'}), 201


#########################################################################
# Home Route (checks login and redirects)
#########################################################################

@app.route('/')
@login_required
def index():
    user_id = session.get('user_id')
    user = User.query.get(user_id)

    if not user:
        return jsonify({'status': 'unauthenticated'}), 401
    
    if user.is_admin:
        return jsonify({'status': 'admin'}), 200
    else:
        return jsonify({'status': 'user', 'user_id': session['user_id']}), 200
        

#########################################################################
# Logout API
#########################################################################

@app.route('/logout', methods=['GET'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logged out successfully'}), 200


#########################################################################
# Admin routes
#########################################################################

# -------admin dashbord --------

@app.route('/adminparkinglots')
@admin_required
@cache.cached(timeout=60)
def adminparkinglots():
    lots = Parkinglot.query.all()
    parkinglots = []
    for lot in lots:
        parkinglots.append({
            'id': lot.id,
            'loc_name': lot.loc_name,
            'address': lot.address,
            'no_spots': lot.no_spots,
            'pincode': lot.pincode,
            'price_per_hour': lot.price_per_hour,
            'parkingspots': [
                {'id': spot.id, 'is_occupied': spot.is_occupied}
                for spot in lot.parkingspots
            ]
        })
    
    return jsonify({'parkinglots': parkinglots})


# ---------- ADD parkinglot ---------------


@app.route('/addparkinglot', methods=['POST'])
def add_parking_lot():
    data = request.get_json()
    loc_name = data.get('loc_name')
    address = data.get('address')
    no_spots = data.get('no_spots')
    pincode = data.get('pincode')
    price_per_hour = data.get('price_per_hour')

    if not all([loc_name, address, no_spots, pincode, price_per_hour]):
        return jsonify({'message': 'All fields are required'}), 400

    parkinglot = Parkinglot(loc_name=loc_name, address=address, no_spots=no_spots, pincode=pincode, price_per_hour=price_per_hour)
    db.session.add(parkinglot)
    db.session.commit()

    no_spots = int(no_spots)
    for i in range(1, no_spots + 1):
        spot = Parkingspot(lot_id=parkinglot.id)
        db.session.add(spot)

    db.session.commit()

    cache.clear()
    return jsonify({'message': 'Parking lot added successfully'}), 201

# ------ Delete parking lot ----------

@app.route('/deleteparkinglot/<int:id>', methods=['POST'])
@admin_required
def delete_parkinglot(id):
    parkinglot = Parkinglot.query.get(id)
    if not parkinglot:
        return jsonify({'message': 'Parking lot not found'}), 404

    occupied_spots = Parkingspot.query.filter_by(lot_id=id, is_occupied=True).count()
    if occupied_spots > 0:
        return jsonify({'message': 'Cannot delete parking lot with occupied spots'}), 400

    
    Reservation.query.filter_by(lot_id=id).delete()
    Parkingspot.query.filter_by(lot_id=id).delete()

    
    db.session.delete(parkinglot)
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Parking lot deleted successfully'}), 200

# ----------------Get parking lot details by ID ----------

@app.route('/parkinglot/<int:id>', methods=['GET'])
@admin_required
def get_parkinglot(id):
    parkinglot = Parkinglot.query.get(id)
    if not parkinglot:
        return jsonify({'message': 'Parking lot not found'}), 404

    return jsonify({
        'id': parkinglot.id,
        'loc_name': parkinglot.loc_name,
        'address': parkinglot.address,
        'no_spots': parkinglot.no_spots,
        'pincode': parkinglot.pincode,
        'price_per_hour': parkinglot.price_per_hour
    }), 200

# ----------- Edit parkinglots --------------

@app.route('/editparkinglot/<int:id>', methods=['POST'])
@admin_required
def update_parkinglot(id):
    data = request.get_json()

    loc_name = data.get('loc_name')
    address = data.get('address')
    no_spots = int(data.get('no_spots'))
    pincode = data.get('pincode')
    price_per_hour = data.get('price_per_hour')

    parkinglot = Parkinglot.query.get(id)
    if not parkinglot:
        return jsonify({'message': 'Parking lot not found'}), 404

    parkinglot.loc_name = loc_name
    parkinglot.address = address
    parkinglot.pincode = pincode
    parkinglot.price_per_hour = price_per_hour
    

    # Update parking spots if count changed
    existing_spots = Parkingspot.query.filter_by(lot_id=id).all()
    existing_count = len(existing_spots)
    occupied_spots = Parkingspot.query.filter_by(lot_id=id, is_occupied=True).count()

    if no_spots < occupied_spots:
        return jsonify({'message': f'Cannot reduce parking spots below currently occupied ({occupied_spots})'}), 400


    if no_spots > existing_count:
        for _ in range(existing_count + 1, no_spots + 1):
            new_spot = Parkingspot(lot_id=id)
            db.session.add(new_spot)
        db.session.commit()

    elif no_spots < existing_count:
        spots_to_delete = Parkingspot.query.filter_by(lot_id=id)\
                        .order_by(Parkingspot.id.desc())\
                        .limit(existing_count - no_spots).all()
        if len(spots_to_delete) < (existing_count - no_spots):
            return jsonify({'message': 'Cannot delete more spots than available'}), 400
        
        for spot in spots_to_delete:
            db.session.delete(spot)
        db.session.commit()

    parkinglot.no_spots = no_spots    
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Parking lot updated successfully'}), 200

# -------------------- View Parkingspot -----------------

@app.route('/parkingspot/<int:spot_id>')
@admin_required
def viewspotdetails(spot_id):
    parkingspot = Parkingspot.query.get(spot_id)
    if not parkingspot:
        return jsonify({'message': 'Parking spot not found'}), 404

    data = {
        'lot_id': parkingspot.lot_id,
        'spot_id': parkingspot.id,
        'is_occupied': parkingspot.is_occupied
    }

    if parkingspot.is_occupied:
        reservation = Reservation.query.filter_by(spot_id=spot_id).first()
        if reservation:
            data.update({
                'user_id': reservation.user_id,
                'vehicle_no': reservation.vehicle_no
            })

    return jsonify(data)

# ------------------- Delete Parkingspot ----------------

@app.route('/deletespot/<int:spot_id>', methods=['POST'])
@admin_required
def deletespot(spot_id):
    parkingspot = Parkingspot.query.get(spot_id)
    if not parkingspot:
        return jsonify({'message': 'Parking spot not found'}), 404

    lot_id = parkingspot.lot_id

    db.session.delete(parkingspot)
    db.session.commit()

    new_count = Parkingspot.query.filter_by(lot_id=lot_id).count()

    parkinglot = Parkinglot.query.get(lot_id)
    if parkinglot:
        parkinglot.no_spots = new_count
        db.session.commit()

    cache.clear()
    return jsonify({'message': 'Parking spot deleted and lot updated successfully'})

#-------------ADMIN Users ---------------------

@app.route('/adminusers')
@admin_required
@cache.cached(timeout=60)
def admin_users():
    users = User.query.filter_by(is_admin=False).all()
    data = []
    for user in users:
        data.append({
            'id': user.id,
            'email': user.email,
            'fullname': user.fullname,
            'address': user.address,
            'pincode': user.pincode,
            'phone': user.phone
        })
    return jsonify({'users': data})

# ------------------ Admin Reservations -----------------

@app.route('/adminreservations')
@admin_required
@cache.cached(timeout=60)
def admin_reservations():
    user_id = session.get('user_id')
    reservations = Reservation.query.all()
    data = []
    for r in reservations:
        data.append({
            'id': r.id,
            'lot_id': r.lot_id,
            'spot_id': r.spot_id,
            'user_id': r.user_id,
            'vehicle_no': r.vehicle_no,
            'start_time': r.start_time.isoformat(),
            'end_time': r.end_time.isoformat(),
            'charges': r.charges,
            'is_parked': r.is_parked
        })
    
    return jsonify({'reservations': data})


# ------------------ Admin Records -----------------

@app.route('/adminrecords')
@admin_required
@cache.cached(timeout=60)
def admin_records():
    records = Record.query.all()
    
    return jsonify([{
        'id': r.id,
        'lot_id': r.lot_id,
        'spot_id': r.spot_id,
        'user_id': r.user_id,
        'vehicle_no': r.vehicle_no,
        'start_time': r.start_time.isoformat(),
        'end_time': r.end_time.isoformat(),
        'duration': r.duration,
        'charges': r.charges
    } for r in records])

#########################################################################
# ------------------------- USER ROUTES -------------------------
#########################################################################

#------------------ Reservation for User -----------------

@app.route('/userreservations')
@login_required
def user_reservations():
    user_id = session.get('user_id')
    reservations = Reservation.query.filter_by(user_id=user_id).all()
    data = []
    for r in reservations:
        data.append({
            'id': r.id,
            'lot_id': r.lot_id,
            'spot_id': r.spot_id,
            'vehicle_no': r.vehicle_no,
            'start_time': r.start_time.isoformat(),
            'end_time': r.end_time.isoformat(),
            'charges': r.charges,
            'is_parked': r.is_parked
        })
    return jsonify({'reservations': data})

#------------------ parkinglots for User -----------------

@app.route('/userparkinglots')
@login_required
def userparkinglots():
    lots = Parkinglot.query.all()
    parkinglots = []
    for lot in lots:
        parkinglots.append({
            'id': lot.id,
            'loc_name': lot.loc_name,
            'address': lot.address,
            'no_spots': lot.no_spots,
            'pincode': lot.pincode,
            'price_per_hour': lot.price_per_hour,
            'parkingspots': [
                {'id': spot.id, 'is_occupied': spot.is_occupied}
                for spot in lot.parkingspots
            ]
        })
    return jsonify({'parkinglots': parkinglots})


#------------------ Parkout for User -----------------

@app.route('/parkout/<int:reservation_id>', methods=['POST'])
@login_required
def parked_out(reservation_id):
    reservation = Reservation.query.get(reservation_id)
    if not reservation:
        return jsonify({'message': 'Reservation not found'}), 404

    reservation.start_time = datetime.now()
    reservation.is_parked = True
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Vehicle parked. Start time recorded.'}), 200


#------------------ Bookingspot for User -----------------

@app.route('/bookingspot', methods=['POST'])
def book_spot():
    if 'user_id' not in session:
        return jsonify({'message': 'Unauthorized. Please log in.'}), 401

    data = request.get_json()
    lot_id = data.get('lot_id')
    spot_id = data.get('spot_id')
    user_id = session.get('user_id')  
    vehicle_no = data.get('vehicle_no')
    start_time = datetime.now()
    end_time = datetime.now()

   

    reservation = Reservation(lot_id=lot_id,spot_id=spot_id,user_id=user_id,vehicle_no=vehicle_no,start_time=start_time,end_time=end_time,charges=0.0)
    db.session.add(reservation)
    db.session.commit()

    spot = Parkingspot.query.get(spot_id)
    spot.is_occupied = True
    db.session.commit()
    cache.clear()
    return jsonify({'message': 'Parking spot booked successfully!'}), 200


# ------------------ Release booking for User -----------------

@app.route('/releasebooking/<int:reservation_id>')
@login_required
def release_booking(reservation_id):
    reservation = Reservation.query.get(reservation_id)
    if not reservation:
        return jsonify({'message': 'Reservation not found'}), 404

    user = User.query.get(session['user_id'])
    reservation.end_time = datetime.now()
    end_time = reservation.end_time
    db.session.commit()
    duration_hours = (reservation.end_time - reservation.start_time).total_seconds() / 3600
    duration_min = duration_hours * 60
    rate = float(reservation.lot.price_per_hour)
    charges = round(duration_hours * rate, 2)

    reservation.charges = charges
    
    return jsonify({
        'reservation_id': reservation.id,
        'lot_id': reservation.lot_id,
        'spot_id': reservation.spot_id,
        'user_id': user.id,
        'vehicle_no': reservation.vehicle_no,
        'start_time': reservation.start_time.isoformat(),
        'end_time': end_time.isoformat(),
        'duration_min': round(duration_min, 2),
        'rate': rate,
        'charges': charges
    }), 200





@app.route('/releasebooking/<int:reservation_id>', methods=['POST'])
@login_required
def release_booking_post(reservation_id):
    reservation = Reservation.query.get(reservation_id)
    if not reservation:
        return jsonify({'message': 'Reservation not found'}), 404

    data = request.get_json()

    lot_id = data.get('lot_id')
    spot_id = data.get('spot_id')
    user_id = data.get('user_id')
    vehicle_no = data.get('vehicle_no')
    start_time = reservation.start_time
    end_time = reservation.end_time
    duration_hours = (end_time - start_time).total_seconds() / 3600
    duration_min = duration_hours * 60
    charges = data.get('charges')
    rate = data.get('rate')

    record = Record(
        lot_id=lot_id,
        spot_id=spot_id,
        user_id=user_id,
        vehicle_no=vehicle_no,
        start_time=start_time,
        end_time=end_time,
        duration=duration_min,
        charges=charges,
        rate=rate
    )

    db.session.add(record)

    
    reservation.is_parked = False
    spot = Parkingspot.query.get(reservation.spot_id)
    if spot:
        spot.is_occupied = False

    db.session.delete(reservation)
    db.session.commit()
    
    cache.clear()
    return jsonify({'message': 'Reservation released successfully'}), 200

#------------------ User Parking Records -----------------

@app.route('/userrecords')
@login_required
def user_records():
    user = User.query.get(session['user_id'])
    records = Record.query.filter_by(user_id=user.id).all()
    return jsonify([{
        'id': r.id,
        'lot_id': r.lot_id,
        'spot_id': r.spot_id,
        'user_id': r.user_id,
        'vehicle_no': r.vehicle_no,
        'start_time': r.start_time.isoformat(),
        'end_time': r.end_time.isoformat(),
        'duration': r.duration,
        'charges': r.charges
    } for r in records])

# ----------- profile information for user -----------------

@app.route('/userdata')
@login_required
def user_data():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    return jsonify({
        'email': user.email,
        'password': user.password,  
        'fullname': user.fullname,
        'address': user.address,
        'pincode': user.pincode,
        'phone': user.phone
    }), 200

#----------------EDIT USER PROFILE -----------------

@app.route('/edituserdata', methods=['POST'])
@login_required
def edit_user_data():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    data = request.get_json()
    user.email = data.get('email', user.email)
    user.password = data.get('password', user.password)
    user.fullname = data.get('fullname', user.fullname)
    user.address = data.get('address', user.address)
    user.pincode = data.get('pincode', user.pincode)
    user.phone = data.get('phone', user.phone)

    db.session.commit()
    cache.clear()
    return jsonify({'message': 'User information updated successfully!'}), 200


#########################################################################
# ------------------------- SUMMARY ROUTES -------------------------
#########################################################################

#------------------ User Summery ---------------- 

@app.route('/usersummery')
@login_required
def usersummery():
    user=User.query.get(session['user_id'])
    records = Record.query.filter_by(user_id=user.id).all()
    loc_names =list(set(record.parkinglot.loc_name for record in records if record.parkinglot is not None))

    location_frequency = {loc_name: 0 for loc_name in loc_names}
    for record in records:
        if record.parkinglot is not None:
            loc_name = record.parkinglot.loc_name
            location_frequency[loc_name] += 1

    loc_wise_spend = {loc_name: 0 for loc_name in loc_names}
    for record in records:
        if record.charges is not None:
            loc_name = record.parkinglot.loc_name
            loc_wise_spend[loc_name] += record.charges

    
    return jsonify({'location_frequency':location_frequency , 'loc_names': loc_names , 'loc_wise_spend':loc_wise_spend})


#----------------------- admin summery ----------------------

@app.route('/adminsummery')
@admin_required
def adminsummery():
    records = Record.query.all()
    
    
    total_parkingspots = Parkingspot.query.count()
    occupied_spots = Parkingspot.query.filter_by(is_occupied=True).count()
    unoccupied_spots = total_parkingspots - occupied_spots


    loc_names =list(set(record.parkinglot.loc_name for record in records if record.parkinglot is not None))


    revenue_dates = sorted(list(set(record.end_time.date() for record in records if record.parkinglot is not None)))
    revenue_values = [
        sum(record.charges for record in records if record.parkinglot is not None and record.end_time.date() == date)
        for date in revenue_dates
    ]

    loc_wise_revenue = {loc_name: 0 for loc_name in loc_names}
    for record in records:
        if record.charges is not None:
            loc_name = record.parkinglot.loc_name
            loc_wise_revenue[loc_name] += record.charges
    
    return jsonify({'occupied_spots':occupied_spots, 'unoccupied_spots':unoccupied_spots , 'revenue_dates':revenue_dates , 'revenue_values':revenue_values , 'loc_names': loc_names , 'loc_wise_revenue': loc_wise_revenue})

#----------------------- Export CSV to Mail----------------------

from tasks import export_all_records_csv
@app.route('/export-csv', methods=['POST'])
@admin_required
def export_csv_trigger():
    export_all_records_csv.delay()
    return jsonify({"message": "CSV export initiated. It will be emailed to the admin."}), 202