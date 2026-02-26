import json
import random
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, Company, Thesis, ConvictionLog, Alert, PriceSnapshot

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///thesisflo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ---------------------------------------------------------------------------
# Mock price service
# ---------------------------------------------------------------------------

MOCK_PRICES = {
    'NVDA': 875.30, 'AAPL': 189.84, 'XOM': 104.57, 'LLY': 782.10,
    'TSLA': 175.22, 'JPM': 196.45, 'AMZN': 178.25, 'PFE': 27.35,
    'MSFT': 415.60, 'GOOGL': 153.80, 'META': 505.75, 'V': 280.40,
}


def get_mock_price(ticker):
    """Return a slightly randomized price for the given ticker."""
    base = MOCK_PRICES.get(ticker.upper())
    if base is None:
        base = round(random.uniform(20, 500), 2)
    noise = random.uniform(-0.02, 0.02)
    return round(base * (1 + noise), 2)


# ---------------------------------------------------------------------------
# Helper: compute current return for a thesis
# ---------------------------------------------------------------------------

def compute_thesis_return(thesis):
    latest = PriceSnapshot.query.filter_by(thesis_id=thesis.id)\
        .order_by(PriceSnapshot.captured_at.desc()).first()
    if not latest or not thesis.entry_price:
        return {'current_price': thesis.entry_price, 'return_pct': 0}

    current_price = latest.price
    ret = (current_price - thesis.entry_price) / thesis.entry_price * 100

    return {
        'current_price': round(current_price, 2),
        'return_pct': round(ret, 2),
    }


# ---------------------------------------------------------------------------
# Helper: check active theses and create alerts when price drops
# ---------------------------------------------------------------------------

def check_and_create_alerts():
    active_theses = Thesis.query.filter_by(status='ACTIVE').all()
    for thesis in active_theses:
        latest = PriceSnapshot.query.filter_by(thesis_id=thesis.id)\
            .order_by(PriceSnapshot.captured_at.desc()).first()
        if not latest:
            continue

        drop_pct = (thesis.entry_price - latest.price) / thesis.entry_price * 100
        if drop_pct >= thesis.alert_threshold_pct:
            # Only create alert if no unresolved alert exists for this thesis
            existing = Alert.query.filter_by(thesis_id=thesis.id, resolved=False).first()
            if not existing:
                alert = Alert(
                    thesis_id=thesis.id,
                    trigger_price=latest.price,
                    drop_pct=round(drop_pct, 2),
                )
                db.session.add(alert)
    db.session.commit()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    check_and_create_alerts()
    unresolved_alerts = Alert.query.filter_by(resolved=False)\
        .order_by(Alert.triggered_at.desc()).all()
    active_theses = Thesis.query.filter_by(status='ACTIVE')\
        .order_by(Thesis.created_at.desc()).all()
    thesis_data = []
    for t in active_theses:
        perf = compute_thesis_return(t)
        thesis_data.append({'thesis': t, 'perf': perf})
    return render_template('index.html', alerts=unresolved_alerts,
                           thesis_data=thesis_data)


@app.route('/alerts')
def alerts():
    unresolved = Alert.query.filter_by(resolved=False)\
        .order_by(Alert.triggered_at.desc()).all()
    return render_template('alerts.html', alerts=unresolved)


@app.route('/alert/<int:id>')
def alert_detail(id):
    alert = Alert.query.get_or_404(id)
    thesis = alert.thesis
    perf = compute_thesis_return(thesis)
    return render_template('alert_detail.html', alert=alert, thesis=thesis,
                           perf=perf)


@app.route('/thesis/<int:id>/resolve', methods=['POST'])
def resolve_thesis(id):
    thesis = Thesis.query.get_or_404(id)
    action = request.form.get('action', '')
    note = request.form.get('note', '').strip()

    if action == 'reaffirm':
        log = ConvictionLog(
            thesis_id=thesis.id,
            log_type='reaffirmation',
            note=note or 'Still believe in this thesis.',
        )
        db.session.add(log)
        # Resolve any unresolved alerts for this thesis
        unresolved = Alert.query.filter_by(thesis_id=thesis.id, resolved=False).all()
        for alert in unresolved:
            alert.resolved = True
            alert.resolved_at = datetime.now(timezone.utc)

    elif action == 'changed':
        if not note:
            note = 'Conviction has changed.'
        log = ConvictionLog(
            thesis_id=thesis.id,
            log_type='conviction_changed',
            note=note,
        )
        db.session.add(log)
        thesis.status = 'CLOSED'
        thesis.closed_at = datetime.now(timezone.utc)
        # Resolve any unresolved alerts for this thesis
        unresolved = Alert.query.filter_by(thesis_id=thesis.id, resolved=False).all()
        for alert in unresolved:
            alert.resolved = True
            alert.resolved_at = datetime.now(timezone.utc)

    db.session.commit()
    return redirect(url_for('thesis_detail', id=thesis.id))


@app.route('/thesis/<int:id>')
def thesis_detail(id):
    thesis = Thesis.query.get_or_404(id)
    perf = compute_thesis_return(thesis)
    snapshots = PriceSnapshot.query.filter_by(thesis_id=id)\
        .order_by(PriceSnapshot.captured_at).all()
    chart_data = json.dumps([
        {'date': s.captured_at.strftime('%Y-%m-%d'), 'price': round(s.price, 2)}
        for s in snapshots
    ])
    return render_template('thesis_detail.html', thesis=thesis, perf=perf,
                           chart_data=chart_data)


@app.route('/journal')
def journal():
    theses = Thesis.query.order_by(Thesis.created_at.desc()).all()
    thesis_data = []
    for t in theses:
        perf = compute_thesis_return(t)
        thesis_data.append({'thesis': t, 'perf': perf})
    return render_template('journal.html', thesis_data=thesis_data)


@app.route('/new', methods=['GET'])
def journal_entry_form():
    companies = Company.query.order_by(Company.ticker).all()
    return render_template('publish.html', companies=companies)


@app.route('/new', methods=['POST'])
def journal_entry_submit():
    ticker = request.form['ticker'].strip().upper()
    company = Company.query.filter_by(ticker=ticker).first()
    if not company:
        company = Company(ticker=ticker, name=ticker, sector='Unknown')
        db.session.add(company)
        db.session.flush()

    entry_price = float(request.form['entry_price'])
    target_price = request.form.get('target_price', '').strip()
    target_price = float(target_price) if target_price else None

    threshold = request.form.get('alert_threshold_pct', '10').strip()
    threshold = float(threshold) if threshold else 10.0

    thesis = Thesis(
        company_id=company.id,
        why_buying=request.form['why_buying'].strip(),
        what_would_change_mind=request.form['what_would_change_mind'].strip(),
        entry_price=entry_price,
        target_price=target_price,
        horizon_months=int(request.form['horizon_months']),
        alert_threshold_pct=threshold,
    )
    db.session.add(thesis)
    db.session.flush()

    # Record initial price snapshot
    snapshot = PriceSnapshot(thesis_id=thesis.id, price=entry_price)
    db.session.add(snapshot)
    db.session.commit()

    return redirect(url_for('thesis_detail', id=thesis.id))


@app.route('/api/price/<ticker>')
def api_price(ticker):
    price = get_mock_price(ticker.upper())
    return jsonify({'ticker': ticker.upper(), 'price': price})


# ---------------------------------------------------------------------------
# App entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
