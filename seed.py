"""
ThesisFlo — Seed Data
Creates analysts, companies, theses, updates, and price snapshots
to make the platform feel alive immediately.
"""

import random
from datetime import datetime, timedelta, timezone
from app import app, db
from models import User, Company, Thesis, ThesisUpdate, PriceSnapshot


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ---------------------------------------------------------------
        # Analysts
        # ---------------------------------------------------------------
        elena = User(
            name='Elena Vasquez',
            email='elena.vasquez@thesisflo.com',
            bio='Equity research professional focused on semiconductor and enterprise '
                'software companies. Previously covered technology names at Meridian '
                'Capital for six years. Concentrated approach with emphasis on secular '
                'growth drivers and competitive positioning.',
            sector_focus='Technology',
            created_at=datetime(2025, 3, 15, tzinfo=timezone.utc),
        )
        james = User(
            name='James Whitfield',
            email='james.whitfield@thesisflo.com',
            bio='Macro strategist and fundamental analyst covering energy, industrials, '
                'and financials. Background in commodity research at Hargrove Partners. '
                'Focuses on capital allocation, cycle positioning, and structural shifts '
                'in traditional industries.',
            sector_focus='Energy & Industrials',
            created_at=datetime(2025, 4, 2, tzinfo=timezone.utc),
        )
        priya = User(
            name='Priya Ramanathan',
            email='priya.ramanathan@thesisflo.com',
            bio='Healthcare and life sciences analyst with a background in biotech equity '
                'research. Specializes in large-cap pharma pipeline analysis and regulatory '
                'catalyst assessment. Former associate at Stonebridge Health Advisors.',
            sector_focus='Healthcare & Life Sciences',
            created_at=datetime(2025, 5, 10, tzinfo=timezone.utc),
        )
        db.session.add_all([elena, james, priya])
        db.session.flush()

        # ---------------------------------------------------------------
        # Companies
        # ---------------------------------------------------------------
        companies_data = [
            ('NVDA', 'NVIDIA Corporation', 'Technology'),
            ('AAPL', 'Apple Inc.', 'Technology'),
            ('XOM', 'Exxon Mobil Corporation', 'Energy'),
            ('LLY', 'Eli Lilly and Company', 'Healthcare'),
            ('TSLA', 'Tesla, Inc.', 'Consumer Discretionary'),
            ('JPM', 'JPMorgan Chase & Co.', 'Financials'),
            ('AMZN', 'Amazon.com, Inc.', 'Technology'),
            ('PFE', 'Pfizer Inc.', 'Healthcare'),
        ]
        companies = {}
        for ticker, name, sector in companies_data:
            c = Company(ticker=ticker, name=name, sector=sector)
            db.session.add(c)
            db.session.flush()
            companies[ticker] = c

        # ---------------------------------------------------------------
        # Theses
        # ---------------------------------------------------------------
        now = datetime.now(timezone.utc)

        # Thesis 1: Elena — NVDA LONG (ACTIVE)
        t1 = Thesis(
            user_id=elena.id,
            company_id=companies['NVDA'].id,
            position_type='LONG',
            title='NVIDIA: Data Center Demand Inflection Remains Underappreciated',
            thesis_summary=(
                'NVIDIA is positioned at the center of the AI infrastructure buildout, '
                'with data center revenue likely to sustain above-consensus growth through '
                '2026. The market is underpricing the durability of the upgrade cycle as '
                'enterprise adoption of accelerated computing moves from experimentation '
                'to production deployment. Gross margins should remain structurally '
                'elevated as the software ecosystem deepens competitive moats.'
            ),
            key_drivers=(
                '1. Data center revenue growth driven by hyperscaler capex expansion\n'
                '2. Enterprise AI adoption moving from pilot to production workloads\n'
                '3. Networking revenue (Spectrum-X, InfiniBand) adding incremental growth vectors\n'
                '4. CUDA ecosystem creating significant switching costs\n'
                '5. Gross margin resilience from mix shift toward higher-value systems'
            ),
            risks=(
                '1. Customer concentration risk with top hyperscalers\n'
                '2. Potential slowdown in AI capex if ROI expectations disappoint\n'
                '3. Custom silicon efforts (TPU, Trainium) gaining traction\n'
                '4. Export restrictions reducing addressable market in China\n'
                '5. Valuation premium leaves limited margin of safety'
            ),
            entry_price=875.30,
            target_price=1100.00,
            horizon_months=12,
            status='ACTIVE',
            created_at=now - timedelta(days=45),
        )

        # Thesis 2: Elena — TSLA SHORT (ACTIVE)
        t2 = Thesis(
            user_id=elena.id,
            company_id=companies['TSLA'].id,
            position_type='SHORT',
            title='Tesla: Margin Compression and Competitive Headwinds Warrant Caution',
            thesis_summary=(
                'Tesla faces accelerating margin pressure as pricing discipline erodes '
                'in a market with expanding EV competition. The automotive business is '
                'entering a commoditization phase while the premium valuation reflects '
                'optionality in energy storage and autonomy that remains unproven at '
                'scale. Near-term earnings revisions are likely negative.'
            ),
            key_drivers=(
                '1. Automotive gross margins declining as pricing cuts persist\n'
                '2. Chinese EV competitors (BYD, NIO) gaining share in key markets\n'
                '3. FSD revenue recognition uncertain without regulatory approval\n'
                '4. Inventory days increasing, suggesting demand softening\n'
                '5. Energy storage growth insufficient to offset auto margin erosion'
            ),
            risks=(
                '1. FSD regulatory breakthrough could re-rate the stock significantly\n'
                '2. Robotaxi announcement creating speculative enthusiasm\n'
                '3. Energy storage segment exceeding growth expectations\n'
                '4. Short squeeze risk given high short interest and retail following\n'
                '5. Cost reductions from next-generation vehicle platform'
            ),
            entry_price=175.22,
            target_price=120.00,
            horizon_months=6,
            status='ACTIVE',
            created_at=now - timedelta(days=30),
        )

        # Thesis 3: James — XOM LONG (ACTIVE)
        t3 = Thesis(
            user_id=james.id,
            company_id=companies['XOM'].id,
            position_type='LONG',
            title='Exxon Mobil: Capital Discipline and Permian Basin Execution',
            thesis_summary=(
                'Exxon Mobil offers compelling value as the company executes on capital '
                'discipline while expanding low-cost Permian Basin production. The Pioneer '
                'acquisition adds scale advantages, and the structural underinvestment in '
                'global upstream capacity supports a favorable medium-term price environment. '
                'Free cash flow yield remains attractive relative to the market.'
            ),
            key_drivers=(
                '1. Permian Basin production growth at industry-leading unit costs\n'
                '2. Pioneer Natural Resources integration adding scale and inventory depth\n'
                '3. Global upstream underinvestment supporting commodity prices\n'
                '4. Shareholder return program (dividends + buybacks) well-covered by FCF\n'
                '5. Downstream and chemical segments providing earnings diversification'
            ),
            risks=(
                '1. Commodity price decline on global recession\n'
                '2. Regulatory pressure on fossil fuel investment and carbon intensity\n'
                '3. Pioneer integration execution risk and potential write-downs\n'
                '4. OPEC+ production decisions creating supply volatility\n'
                '5. Long-term demand destruction from energy transition'
            ),
            entry_price=104.57,
            target_price=125.00,
            horizon_months=12,
            status='ACTIVE',
            created_at=now - timedelta(days=60),
        )

        # Thesis 4: James — JPM LONG (CLOSED)
        t4 = Thesis(
            user_id=james.id,
            company_id=companies['JPM'].id,
            position_type='LONG',
            title='JPMorgan Chase: Net Interest Income Upside in Higher-Rate Environment',
            thesis_summary=(
                'JPMorgan Chase was well-positioned to benefit from a higher-for-longer '
                'rate environment, with net interest income exceeding street estimates. '
                'Strong credit quality and market share gains in investment banking and '
                'wealth management supported the thesis through completion.'
            ),
            key_drivers=(
                '1. Net interest income benefiting from higher rate environment\n'
                '2. Credit quality remaining benign despite macro uncertainty\n'
                '3. Investment banking pipeline recovery as capital markets reopen\n'
                '4. Wealth management AUM growth from market appreciation and net flows\n'
                '5. Operational efficiency from technology investment'
            ),
            risks=(
                '1. Credit cycle deterioration in commercial real estate\n'
                '2. Regulatory capital requirements reducing return on equity\n'
                '3. Rate cuts compressing net interest margins\n'
                '4. Litigation and regulatory costs\n'
                '5. Fintech competition in consumer banking'
            ),
            entry_price=172.80,
            target_price=200.00,
            horizon_months=9,
            status='CLOSED',
            created_at=now - timedelta(days=180),
            closed_at=now - timedelta(days=20),
        )

        # Thesis 5: Priya — LLY LONG (ACTIVE)
        t5 = Thesis(
            user_id=priya.id,
            company_id=companies['LLY'].id,
            position_type='LONG',
            title='Eli Lilly: GLP-1 Franchise Creates Multi-Year Revenue Inflection',
            thesis_summary=(
                'Eli Lilly\'s GLP-1 portfolio (Mounjaro/Zepbound) represents a generational '
                'commercial opportunity in obesity and diabetes. Supply constraints are '
                'being resolved through manufacturing expansion, and the addressable '
                'market continues to expand as clinical data supports broader indications. '
                'The pipeline beyond GLP-1 adds further optionality.'
            ),
            key_drivers=(
                '1. Mounjaro/Zepbound demand significantly exceeding supply capacity\n'
                '2. Manufacturing expansion investments de-risking supply timeline\n'
                '3. Additional indications (NASH, cardiovascular) expanding TAM\n'
                '4. Favorable competitive positioning vs. semaglutide on efficacy data\n'
                '5. Pipeline diversification (Alzheimer\'s, immunology) providing optionality'
            ),
            risks=(
                '1. Manufacturing scale-up delays extending supply constraints\n'
                '2. Payer pushback on pricing for obesity indication\n'
                '3. Safety signal emergence from post-marketing surveillance\n'
                '4. Competitive entrants reducing pricing power over time\n'
                '5. Valuation already reflects substantial commercial success'
            ),
            entry_price=782.10,
            target_price=950.00,
            horizon_months=18,
            status='ACTIVE',
            created_at=now - timedelta(days=75),
        )

        # Thesis 6: Priya — PFE SHORT (CLOSED)
        t6 = Thesis(
            user_id=priya.id,
            company_id=companies['PFE'].id,
            position_type='SHORT',
            title='Pfizer: Post-COVID Revenue Cliff and Pipeline Uncertainty',
            thesis_summary=(
                'Pfizer faced a severe revenue cliff as COVID-related product demand '
                'normalized. The acquisition-heavy strategy to fill the revenue gap '
                'carried integration risk, and the base business growth was insufficient '
                'to offset the decline. The thesis played out as earnings estimates '
                'were revised downward through the holding period.'
            ),
            key_drivers=(
                '1. COVID vaccine and Paxlovid revenue declining faster than expected\n'
                '2. Seagen acquisition integration complexity and dilution risk\n'
                '3. Pipeline readouts providing mixed results\n'
                '4. Consensus earnings estimates likely to be revised lower\n'
                '5. Dividend sustainability concerns pressuring the stock'
            ),
            risks=(
                '1. Successful pipeline readout re-rating growth expectations\n'
                '2. Cost restructuring exceeding targets\n'
                '3. COVID resurgence boosting vaccine demand\n'
                '4. Activist investor involvement driving strategic changes\n'
                '5. Acquisition targets providing unexpected synergies'
            ),
            entry_price=31.50,
            target_price=24.00,
            horizon_months=6,
            status='CLOSED',
            created_at=now - timedelta(days=150),
            closed_at=now - timedelta(days=40),
        )

        db.session.add_all([t1, t2, t3, t4, t5, t6])
        db.session.flush()

        # ---------------------------------------------------------------
        # Thesis Updates
        # ---------------------------------------------------------------
        updates = [
            ThesisUpdate(
                thesis_id=t1.id,
                update_text=(
                    'Q4 data center revenue came in above high end of guidance range. '
                    'Management commentary on Blackwell demand pipeline reinforces the '
                    'thesis. Maintaining position with increased conviction.'
                ),
                created_at=now - timedelta(days=20),
            ),
            ThesisUpdate(
                thesis_id=t3.id,
                update_text=(
                    'Pioneer integration proceeding ahead of schedule. Permian production '
                    'costs tracking below initial estimates. WTI holding above $75 supports '
                    'free cash flow generation. Position unchanged.'
                ),
                created_at=now - timedelta(days=35),
            ),
            ThesisUpdate(
                thesis_id=t5.id,
                update_text=(
                    'Zepbound prescription volumes accelerating as supply improves. '
                    'New manufacturing facility on track for mid-year completion. '
                    'Maintaining thesis with original target.'
                ),
                created_at=now - timedelta(days=15),
            ),
            ThesisUpdate(
                thesis_id=t2.id,
                update_text=(
                    'Q1 delivery numbers missed consensus estimates. Inventory build '
                    'continues in key markets. Maintaining short position. Monitoring '
                    'FSD regulatory developments as primary risk to thesis.'
                ),
                created_at=now - timedelta(days=10),
            ),
        ]
        db.session.add_all(updates)

        # ---------------------------------------------------------------
        # Price Snapshots (simulate historical data)
        # ---------------------------------------------------------------
        all_theses = [t1, t2, t3, t4, t5, t6]
        for thesis in all_theses:
            start_date = thesis.created_at
            end_date = thesis.closed_at or now
            days = (end_date - start_date).days

            price = thesis.entry_price
            # Determine drift direction
            if thesis.status == 'CLOSED' and thesis.target_price:
                # Move toward target for closed theses
                total_move = thesis.target_price - thesis.entry_price
                daily_drift = total_move / max(days, 1) * 0.6
            else:
                # Slight random drift for active theses
                daily_drift = price * 0.0003 * (1 if thesis.position_type == 'LONG' else -1)

            interval = max(1, days // 30)  # ~30 data points
            for d in range(0, days + 1, max(interval, 1)):
                date = start_date + timedelta(days=d)
                noise = random.gauss(0, price * 0.012)
                price = price + daily_drift * interval + noise
                price = max(price, 1.0)  # floor
                snap = PriceSnapshot(
                    thesis_id=thesis.id,
                    price=round(price, 2),
                    captured_at=date,
                )
                db.session.add(snap)

        db.session.commit()
        print('Seed data created successfully.')
        print(f'  Analysts: {User.query.count()}')
        print(f'  Companies: {Company.query.count()}')
        print(f'  Theses: {Thesis.query.count()}')
        print(f'  Updates: {ThesisUpdate.query.count()}')
        print(f'  Price Snapshots: {PriceSnapshot.query.count()}')


if __name__ == '__main__':
    seed()
