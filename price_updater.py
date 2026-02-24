"""
ThesisFlo — Price Updater
Simulates daily price movements for all active theses.
Run manually or schedule with cron to keep theses evolving.

Usage:
    python price_updater.py
"""

import random
from datetime import datetime, timezone
from app import app, db
from models import Thesis, PriceSnapshot


def update_prices():
    with app.app_context():
        active_theses = Thesis.query.filter_by(status='ACTIVE').all()

        if not active_theses:
            print('No active theses found.')
            return

        for thesis in active_theses:
            latest = PriceSnapshot.query.filter_by(thesis_id=thesis.id)\
                .order_by(PriceSnapshot.captured_at.desc()).first()

            if not latest:
                current_price = thesis.entry_price
            else:
                current_price = latest.price

            # Random walk with slight drift
            # Daily volatility ~1.5%, slight upward bias for LONG, downward for SHORT
            drift = 0.0003 if thesis.position_type == 'LONG' else -0.0003
            daily_return = random.gauss(drift, 0.015)
            new_price = round(current_price * (1 + daily_return), 2)
            new_price = max(new_price, 0.01)

            snapshot = PriceSnapshot(
                thesis_id=thesis.id,
                price=new_price,
                captured_at=datetime.now(timezone.utc),
            )
            db.session.add(snapshot)
            print(f'  {thesis.company.ticker}: ${current_price:.2f} -> ${new_price:.2f}')

        db.session.commit()
        print(f'\nUpdated {len(active_theses)} active theses.')


if __name__ == '__main__':
    print('ThesisFlo Price Updater')
    print('=' * 40)
    update_prices()
