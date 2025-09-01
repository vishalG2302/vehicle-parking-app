from flask import Flask
from flask_cors import CORS
from flask_mail import Mail
from celery import Celery
from celery.schedules import crontab




app = Flask(__name__) 

app.config['SECRET_KEY'] = '23f3003477'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False

from flask_caching import Cache

app.config['CACHE_TYPE'] = 'RedisCache'
app.config['CACHE_REDIS_HOST'] = 'localhost'       
app.config['CACHE_REDIS_PORT'] = 6379              
app.config['CACHE_REDIS_DB'] = 0                   
app.config['CACHE_REDIS_URL'] = 'redis://localhost:6379/0' 
app.config['CACHE_DEFAULT_TIMEOUT'] = 300           

cache = Cache(app)


CORS(app, supports_credentials=True, origins=["http://localhost:5173"])

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'vishalgaikwad8990@gmail.com'
app.config['MAIL_PASSWORD'] = 'rnrl wlpv icsm hwfm'
app.config['MAIL_DEFAULT_SENDER'] = app.config['MAIL_USERNAME']

mail = Mail(app)


def make_celery(app):
    celery = Celery(
        app.import_name,
        broker='redis://localhost:6379/0',
        backend='redis://localhost:6379/0'
    )
    celery.conf.update(
        timezone='Asia/Kolkata',
        enable_utc=True,
        task_serializer='json',
        result_serializer='json',
        accept_content=['json'],
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery

celery = make_celery(app)

celery.conf.beat_schedule = {
    'daily-reminder-task': {
        'task': 'tasks.daily_reminder',
        # 'schedule': crontab(hour=20, minute=0),
        'schedule': crontab(), #it trigger every minute for testing purposes

    },
    'monthly-report-task': {
        'task': 'tasks.monthly_report',
        # 'schedule': crontab(day_of_month=1, hour=9, minute=0),
        'schedule': crontab(), 

    },
}







import models
import routes
import tasks