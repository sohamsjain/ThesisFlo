from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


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
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    why_buying = db.Column(db.Text, nullable=False)
    what_would_change_mind = db.Column(db.Text, nullable=False)
    entry_price = db.Column(db.Float, nullable=False)
    target_price = db.Column(db.Float, nullable=True)
    horizon_months = db.Column(db.Integer, nullable=False)
    alert_threshold_pct = db.Column(db.Float, default=10.0)
    status = db.Column(db.String(10), default='ACTIVE')  # ACTIVE or CLOSED
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    closed_at = db.Column(db.DateTime, nullable=True)

    conviction_logs = db.relationship('ConvictionLog', backref='thesis', lazy=True,
                                      order_by='ConvictionLog.created_at')
    alerts = db.relationship('Alert', backref='thesis', lazy=True,
                             order_by='Alert.triggered_at')
    snapshots = db.relationship('PriceSnapshot', backref='thesis', lazy=True,
                                order_by='PriceSnapshot.captured_at')


class ConvictionLog(db.Model):
    __tablename__ = 'conviction_log'

    id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(db.Integer, db.ForeignKey('thesis.id'), nullable=False)
    log_type = db.Column(db.String(20), nullable=False)  # 'reaffirmation' or 'conviction_changed'
    note = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Alert(db.Model):
    __tablename__ = 'alert'

    id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(db.Integer, db.ForeignKey('thesis.id'), nullable=False)
    triggered_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    trigger_price = db.Column(db.Float, nullable=False)
    drop_pct = db.Column(db.Float, nullable=False)
    resolved = db.Column(db.Boolean, default=False)
    resolved_at = db.Column(db.DateTime, nullable=True)


class PriceSnapshot(db.Model):
    __tablename__ = 'price_snapshot'

    id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(db.Integer, db.ForeignKey('thesis.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    captured_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
