from app import celery, mail, app
from models import User ,Record ,db
from flask_mail import Message
from datetime import datetime
import csv
from io import StringIO

@celery.task
def daily_reminder():
    print(" Daily reminder task triggered.")
    with app.app_context():
        users = User.query.filter_by(is_admin=False).all()
        for user in users:
            msg = Message(
                subject="Daily Parking Reminder",
                recipients=[user.email],
                
                body = (
                        f"Hi {user.fullname},\n\n"
                        "Just a friendly reminder to book your parking spot today and avoid any last-minute hassle.\n"
                        "Reserve now and enjoy a smooth and convenient parking experience!\n\n"
                        "Have a great day!\n"
                        "- Parking Management Team"
                        )

            )
            mail.send(msg)

@celery.task
def monthly_report():
    print(" Monthly report task triggered.")
    with app.app_context():
        users = User.query.filter_by(is_admin=False).all()
        for user in users:
            total = Record.query.filter(
                Record.user_id == user.id,
                db.extract('month', Record.start_time) == datetime.now().month,
                db.extract('year', Record.start_time) == datetime.now().year
            ).count()

            month = datetime.now().strftime("%B")
            total_spend = db.session.query(db.func.sum(Record.charges)).filter_by(user_id=user.id).scalar() or 0
            msg = Message(
                subject="Monthly Report",
                recipients=[user.email],
                # body=f"Hi {user.fullname}, you had {total} reservations this month.  "
                body = (
                        f"Hello {user.fullname},\n\n"
                        f"Here's your parking summary for the month of {month}:\n"
                        f"• Total reservations made: {total}\n"
                        f"• Total amount spent: ₹{total_spend:.2f}\n\n"
                        "We're glad to have supported your parking needs this month.\n"
                        "If you have any suggestions or feedback, we’d love to hear from you!\n\n"
                        "Looking forward to serving you again next month.\n\n"
                        "Best regards,\n"
                        "-The Parking Management Team"
                        )

            )
            mail.send(msg)


@celery.task
def export_all_records_csv():
    print("Export all records task triggered.")
    with app.app_context():
        admin = User.query.filter_by(is_admin=True).first()
        if not admin:
            print("No admin user found.")
            return

        records = Record.query.all()
        if not records:
            print("No parking records found.")
            return

        output = StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "User ID", "Slot ID", "Spot ID", "Vehicle No",
            "Start Time", "End Time", "Duration", "Charges"
        ])

        for r in records:
            writer.writerow([
                r.user_id,
                r.lot_id,
                r.spot_id,
                r.vehicle_no,
                r.start_time.strftime("%Y-%m-%d %H:%M:%S") if r.start_time else "",
                r.end_time.strftime("%Y-%m-%d %H:%M:%S") if r.end_time else "",
                r.duration,
                f"{r.charges:.2f}"
            ])

        csv_data = output.getvalue()

        msg = Message(
            subject="Parking Records Export",
            recipients=[admin.email],
            body="Dear Admin,\n\nPlease find attached the latest parking records in CSV format.\n\nBest regards,\nParking Management System"
        )
        msg.attach("parking_records.csv", "text/csv", csv_data)
        mail.send(msg)
        print(f"CSV sent to {admin.email}")
            
