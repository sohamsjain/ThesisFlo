"""
ThesisFlo — Seed Data
Creates companies, theses, conviction logs, alerts, and price snapshots
for a single retail investor's conviction journal.
"""

import random
from datetime import datetime, timedelta, timezone
from app import app, db
from models import Company, Thesis, ConvictionLog, Alert, PriceSnapshot


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ---------------------------------------------------------------
        # Companies
        # ---------------------------------------------------------------
        companies_data = [
            ('NVDA', 'NVIDIA Corporation', 'Technology'),
            ('AAPL', 'Apple Inc.', 'Technology'),
            ('XOM', 'Exxon Mobil Corporation', 'Energy'),
            ('TSLA', 'Tesla, Inc.', 'Consumer Discretionary'),
            ('AMZN', 'Amazon.com, Inc.', 'Technology'),
        ]
        companies = {}
        for ticker, name, sector in companies_data:
            c = Company(ticker=ticker, name=name, sector=sector)
            db.session.add(c)
            db.session.flush()
            companies[ticker] = c

        now = datetime.now(timezone.utc)

        # ---------------------------------------------------------------
        # Thesis 1: NVDA — ACTIVE, price is UP (no alert)
        # ---------------------------------------------------------------
        t1 = Thesis(
            company_id=companies['NVDA'].id,
            why_buying=(
                'AI infrastructure spending is accelerating and NVIDIA owns the '
                'dominant GPU platform. Data center revenue is growing faster than '
                'the street expects.'
            ),
            what_would_change_mind=(
                'If hyperscaler capex guidance starts declining or if custom silicon '
                '(TPU, Trainium) takes meaningful share from CUDA ecosystem.'
            ),
            entry_price=875.30,
            target_price=1100.00,
            horizon_months=12,
            alert_threshold_pct=10.0,
            status='ACTIVE',
            created_at=now - timedelta(days=45),
        )

        # ---------------------------------------------------------------
        # Thesis 2: TSLA — ACTIVE, price has DROPPED past threshold (alert)
        # ---------------------------------------------------------------
        t2 = Thesis(
            company_id=companies['TSLA'].id,
            why_buying=(
                'Energy storage business is inflecting and robotaxi optionality is '
                'underpriced. The market is too focused on auto margins and missing '
                'the platform shift.'
            ),
            what_would_change_mind=(
                'If FSD regulatory approval keeps getting delayed beyond 2026, or if '
                'energy storage margins disappoint on the next two earnings calls.'
            ),
            entry_price=175.22,
            target_price=230.00,
            horizon_months=12,
            alert_threshold_pct=10.0,
            status='ACTIVE',
            created_at=now - timedelta(days=60),
        )

        # ---------------------------------------------------------------
        # Thesis 3: AAPL — ACTIVE, price has DROPPED past threshold (alert)
        # ---------------------------------------------------------------
        t3 = Thesis(
            company_id=companies['AAPL'].id,
            why_buying=(
                'Services revenue is compounding at 15%+ and the installed base is '
                'at all-time highs. iPhone upgrade cycle should accelerate with '
                'on-device AI features.'
            ),
            what_would_change_mind=(
                'If services growth decelerates below 10% for two consecutive quarters '
                'or if China iPhone demand deteriorates further.'
            ),
            entry_price=189.84,
            target_price=220.00,
            horizon_months=9,
            alert_threshold_pct=8.0,
            status='ACTIVE',
            created_at=now - timedelta(days=40),
        )

        # ---------------------------------------------------------------
        # Thesis 4: XOM — CLOSED via conviction_changed
        # ---------------------------------------------------------------
        t4 = Thesis(
            company_id=companies['XOM'].id,
            why_buying=(
                'Capital discipline and Permian Basin production growth. Free cash '
                'flow yield is attractive and the Pioneer acquisition adds scale.'
            ),
            what_would_change_mind=(
                'If oil drops below $60 sustained, or if the Pioneer integration '
                'runs into major cost overruns.'
            ),
            entry_price=104.57,
            target_price=125.00,
            horizon_months=12,
            alert_threshold_pct=10.0,
            status='CLOSED',
            created_at=now - timedelta(days=120),
            closed_at=now - timedelta(days=15),
        )

        # ---------------------------------------------------------------
        # Thesis 5: AMZN — ACTIVE, price near flat (no alert)
        # ---------------------------------------------------------------
        t5 = Thesis(
            company_id=companies['AMZN'].id,
            why_buying=(
                'AWS reacceleration is underappreciated. Retail margins are expanding '
                'from fulfillment optimization and advertising is a high-margin growth '
                'driver.'
            ),
            what_would_change_mind=(
                'If AWS growth decelerates again below 12%, or if retail margins '
                'compress from another round of heavy investment spending.'
            ),
            entry_price=178.25,
            target_price=210.00,
            horizon_months=12,
            alert_threshold_pct=10.0,
            status='ACTIVE',
            created_at=now - timedelta(days=30),
        )

        db.session.add_all([t1, t2, t3, t4, t5])
        db.session.flush()

        # ---------------------------------------------------------------
        # Price Snapshots
        # ---------------------------------------------------------------
        all_theses = [t1, t2, t3, t4, t5]

        # Define price trajectories:
        # t1 (NVDA): drifts UP from 875 to ~920
        # t2 (TSLA): drifts DOWN from 175 to ~148 (triggers alert)
        # t3 (AAPL): drifts DOWN from 189 to ~168 (triggers alert)
        # t4 (XOM): drifts DOWN from 104 to ~89, then closed
        # t5 (AMZN): stays roughly flat ~178

        drift_map = {
            t1.id: 0.0015,    # gentle upward
            t2.id: -0.003,    # downward past threshold
            t3.id: -0.0028,   # downward past threshold
            t4.id: -0.002,    # moderate decline before closing
            t5.id: 0.0002,    # near flat
        }

        for thesis in all_theses:
            start_date = thesis.created_at
            end_date = thesis.closed_at or now
            days = (end_date - start_date).days
            daily_drift = drift_map[thesis.id]

            price = thesis.entry_price
            interval = max(1, days // 30)  # ~30 data points
            for d in range(0, days + 1, max(interval, 1)):
                date = start_date + timedelta(days=d)
                noise = random.gauss(0, price * 0.008)
                price = price * (1 + daily_drift * interval) + noise
                price = max(price, 1.0)
                snap = PriceSnapshot(
                    thesis_id=thesis.id,
                    price=round(price, 2),
                    captured_at=date,
                )
                db.session.add(snap)

        db.session.flush()

        # ---------------------------------------------------------------
        # Conviction Logs
        # ---------------------------------------------------------------

        # t1 (NVDA): one reaffirmation after earnings
        log1 = ConvictionLog(
            thesis_id=t1.id,
            log_type='reaffirmation',
            note=(
                'Q4 data center revenue beat expectations. Blackwell demand pipeline '
                'looks strong. Thesis intact, holding.'
            ),
            created_at=now - timedelta(days=20),
        )

        # t4 (XOM): alert triggered, then conviction changed
        log2 = ConvictionLog(
            thesis_id=t4.id,
            log_type='conviction_changed',
            note=(
                'Oil dropped below $65 and OPEC signaled willingness to increase '
                'production. Pioneer integration costs are running higher than '
                'expected. The macro setup I was counting on has deteriorated. '
                'Closing this position.'
            ),
            created_at=now - timedelta(days=15),
        )

        # t2 (TSLA): a past reaffirmation before the current drop
        log3 = ConvictionLog(
            thesis_id=t2.id,
            log_type='reaffirmation',
            note=(
                'FSD v13 demo looks promising. Energy storage bookings up 40% QoQ. '
                'Still believe in the platform thesis despite price weakness.'
            ),
            created_at=now - timedelta(days=30),
        )

        db.session.add_all([log1, log2, log3])

        # ---------------------------------------------------------------
        # Alerts (for theses that have dropped past threshold)
        # ---------------------------------------------------------------

        # t2 (TSLA): unresolved alert — price dropped ~15%
        tsla_latest = PriceSnapshot.query.filter_by(thesis_id=t2.id)\
            .order_by(PriceSnapshot.captured_at.desc()).first()
        tsla_drop = (t2.entry_price - tsla_latest.price) / t2.entry_price * 100
        alert1 = Alert(
            thesis_id=t2.id,
            trigger_price=tsla_latest.price,
            drop_pct=round(tsla_drop, 2),
            triggered_at=now - timedelta(days=3),
            resolved=False,
        )

        # t3 (AAPL): unresolved alert — price dropped ~11%
        aapl_latest = PriceSnapshot.query.filter_by(thesis_id=t3.id)\
            .order_by(PriceSnapshot.captured_at.desc()).first()
        aapl_drop = (t3.entry_price - aapl_latest.price) / t3.entry_price * 100
        alert2 = Alert(
            thesis_id=t3.id,
            trigger_price=aapl_latest.price,
            drop_pct=round(aapl_drop, 2),
            triggered_at=now - timedelta(days=1),
            resolved=False,
        )

        # t4 (XOM): resolved alert (was resolved when conviction changed)
        xom_latest = PriceSnapshot.query.filter_by(thesis_id=t4.id)\
            .order_by(PriceSnapshot.captured_at.desc()).first()
        xom_drop = (t4.entry_price - xom_latest.price) / t4.entry_price * 100
        alert3 = Alert(
            thesis_id=t4.id,
            trigger_price=xom_latest.price,
            drop_pct=round(xom_drop, 2),
            triggered_at=now - timedelta(days=18),
            resolved=True,
            resolved_at=now - timedelta(days=15),
        )

        db.session.add_all([alert1, alert2, alert3])
        db.session.commit()

        print('Seed data created successfully.')
        print(f'  Companies: {Company.query.count()}')
        print(f'  Theses: {Thesis.query.count()}')
        print(f'  Conviction Logs: {ConvictionLog.query.count()}')
        print(f'  Alerts: {Alert.query.count()}')
        print(f'  Price Snapshots: {PriceSnapshot.query.count()}')


if __name__ == '__main__':
    seed()
