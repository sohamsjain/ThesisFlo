from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    bio = db.Column(db.Text, nullable=True)
    sector_focus = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    theses = db.relationship('Thesis', backref='analyst', lazy=True)


class Company(db.Model):
    __tablename__ = 'company'

    id = db.Column(db.Integer, primary_key=True)
    ticker = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    sector = db.Column(db.String(100), nullable=True)

    theses = db.relationship('Thesis', backref='company', lazy=True)


class Thesis(db.Model):
    __tablename__ = 'thesis'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    position_type = db.Column(db.String(10), nullable=False)  # LONG or SHORT
    title = db.Column(db.String(300), nullable=False)
    thesis_summary = db.Column(db.Text, nullable=False)
    key_drivers = db.Column(db.Text, nullable=False)
    risks = db.Column(db.Text, nullable=False)
    entry_price = db.Column(db.Float, nullable=False)
    target_price = db.Column(db.Float, nullable=True)
    benchmark = db.Column(db.String(50), default='S&P 500')
    horizon_months = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(10), default='ACTIVE')  # ACTIVE or CLOSED
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    closed_at = db.Column(db.DateTime, nullable=True)

    updates = db.relationship('ThesisUpdate', backref='thesis', lazy=True,
                              order_by='ThesisUpdate.created_at')
    snapshots = db.relationship('PriceSnapshot', backref='thesis', lazy=True,
                                order_by='PriceSnapshot.captured_at')


class ThesisUpdate(db.Model):
    __tablename__ = 'thesis_update'

    id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(db.Integer, db.ForeignKey('thesis.id'), nullable=False)
    update_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class PriceSnapshot(db.Model):
    __tablename__ = 'price_snapshot'

    id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(db.Integer, db.ForeignKey('thesis.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    captured_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
