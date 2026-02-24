import json
import random
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, User, Company, Thesis, ThesisUpdate, PriceSnapshot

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
# Helper: compute track-record stats for an analyst
# ---------------------------------------------------------------------------

def compute_analyst_stats(analyst):
    theses = analyst.theses
    if not theses:
        return {'avg_return': 0, 'win_rate': 0, 'active': 0, 'closed': 0, 'total': 0}

    active = sum(1 for t in theses if t.status == 'ACTIVE')
    closed = sum(1 for t in theses if t.status == 'CLOSED')
    returns = []

    for t in theses:
        latest = PriceSnapshot.query.filter_by(thesis_id=t.id)\
            .order_by(PriceSnapshot.captured_at.desc()).first()
        if latest and t.entry_price:
            if t.position_type == 'LONG':
                ret = (latest.price - t.entry_price) / t.entry_price * 100
            else:
                ret = (t.entry_price - latest.price) / t.entry_price * 100
            returns.append(ret)

    avg_return = round(sum(returns) / len(returns), 2) if returns else 0
    wins = sum(1 for r in returns if r > 0)
    win_rate = round(wins / len(returns) * 100, 1) if returns else 0

    return {
        'avg_return': avg_return,
        'win_rate': win_rate,
        'active': active,
        'closed': closed,
        'total': len(theses),
    }


# ---------------------------------------------------------------------------
# Helper: compute current return for a thesis
# ---------------------------------------------------------------------------

def compute_thesis_return(thesis):
    latest = PriceSnapshot.query.filter_by(thesis_id=thesis.id)\
        .order_by(PriceSnapshot.captured_at.desc()).first()
    if not latest or not thesis.entry_price:
        return {'current_price': thesis.entry_price, 'return_pct': 0, 'benchmark_return': 0}

    current_price = latest.price
    if thesis.position_type == 'LONG':
        ret = (current_price - thesis.entry_price) / thesis.entry_price * 100
    else:
        ret = (thesis.entry_price - current_price) / thesis.entry_price * 100

    # Simple benchmark simulation: S&P 500 ~10% annualized
    days = (latest.captured_at - thesis.created_at).days or 1
    benchmark_return = round(10.0 * days / 365, 2)

    return {
        'current_price': round(current_price, 2),
        'return_pct': round(ret, 2),
        'benchmark_return': benchmark_return,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    analysts = User.query.order_by(User.name).all()
    analyst_data = []
    for a in analysts:
        stats = compute_analyst_stats(a)
        analyst_data.append({'analyst': a, 'stats': stats})
    recent_theses = Thesis.query.order_by(Thesis.created_at.desc()).limit(6).all()
    return render_template('index.html', analyst_data=analyst_data,
                           recent_theses=recent_theses)


@app.route('/analyst/<int:id>')
def analyst_profile(id):
    analyst = User.query.get_or_404(id)
    stats = compute_analyst_stats(analyst)
    theses = Thesis.query.filter_by(user_id=id)\
        .order_by(Thesis.created_at.desc()).all()
    thesis_data = []
    for t in theses:
        perf = compute_thesis_return(t)
        thesis_data.append({'thesis': t, 'perf': perf})
    return render_template('analyst.html', analyst=analyst, stats=stats,
                           thesis_data=thesis_data)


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


@app.route('/publish', methods=['GET'])
def publish_form():
    analyst_id = request.args.get('analyst_id', type=int)
    analysts = User.query.order_by(User.name).all()
    companies = Company.query.order_by(Company.ticker).all()
    return render_template('publish.html', analysts=analysts,
                           companies=companies, selected_analyst_id=analyst_id)


@app.route('/publish', methods=['POST'])
def publish_thesis():
    ticker = request.form['ticker'].strip().upper()
    company = Company.query.filter_by(ticker=ticker).first()
    if not company:
        company = Company(ticker=ticker, name=ticker, sector='Unknown')
        db.session.add(company)
        db.session.flush()

    entry_price = float(request.form['entry_price'])
    target_price = request.form.get('target_price', '').strip()
    target_price = float(target_price) if target_price else None

    thesis = Thesis(
        user_id=int(request.form['analyst_id']),
        company_id=company.id,
        position_type=request.form['position_type'],
        title=request.form['title'].strip(),
        thesis_summary=request.form['thesis_summary'].strip(),
        key_drivers=request.form['key_drivers'].strip(),
        risks=request.form['risks'].strip(),
        entry_price=entry_price,
        target_price=target_price,
        horizon_months=int(request.form['horizon_months']),
    )
    db.session.add(thesis)
    db.session.flush()

    # Record initial price snapshot
    snapshot = PriceSnapshot(thesis_id=thesis.id, price=entry_price)
    db.session.add(snapshot)
    db.session.commit()

    return redirect(url_for('thesis_projection', id=thesis.id))


@app.route('/thesis/<int:id>/projection')
def thesis_projection(id):
    thesis = Thesis.query.get_or_404(id)
    projected_return = None
    projected_alpha = None

    if thesis.target_price and thesis.entry_price:
        if thesis.position_type == 'LONG':
            projected_return = round(
                (thesis.target_price - thesis.entry_price) / thesis.entry_price * 100, 2)
        else:
            projected_return = round(
                (thesis.entry_price - thesis.target_price) / thesis.entry_price * 100, 2)

        # Annualized benchmark assumption: ~10% per year
        benchmark_projected = round(10.0 * thesis.horizon_months / 12, 2)
        projected_alpha = round(projected_return - benchmark_projected, 2)

    return render_template('projection.html', thesis=thesis,
                           projected_return=projected_return,
                           projected_alpha=projected_alpha)


@app.route('/thesis/<int:id>/update', methods=['GET'])
def update_form(id):
    thesis = Thesis.query.get_or_404(id)
    return render_template('update_thesis.html', thesis=thesis)


@app.route('/thesis/<int:id>/update', methods=['POST'])
def submit_update(id):
    thesis = Thesis.query.get_or_404(id)
    update = ThesisUpdate(
        thesis_id=thesis.id,
        update_text=request.form['update_text'].strip(),
    )
    db.session.add(update)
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
