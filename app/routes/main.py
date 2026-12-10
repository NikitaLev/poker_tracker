from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Tournament

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    tournaments = Tournament.query.order_by(Tournament.date.asc()).all()
    total_profit = sum(t.net_result for t in tournaments)
    
    chart_labels = []
    chart_data = []
    current_profit = 0
    
    for t in tournaments:
        current_profit += t.net_result
        chart_labels.append(t.date.strftime('%d.%m'))
        chart_data.append(round(current_profit, 2))

    table_tournaments = list(reversed(tournaments))

    return render_template(
        'index.html', 
        tournaments=table_tournaments, 
        total_profit=total_profit,
        chart_labels=chart_labels,
        chart_data=chart_data
    )

@bp.route('/add', methods=['POST'])
def add_tournament():
    buyin = float(request.form.get('buyin', 0))
    payout = float(request.form.get('payout', 0))
    bounties = float(request.form.get('bounties', 0))
    format_type = request.form.get('format', 'mtt')
    field_size = request.form.get('field_size', type=int)
    place = request.form.get('place', type=int)
    
    new_t = Tournament(
        title=request.form.get('title'),
        buyin=buyin, payout=payout, bounties=bounties, format=format_type,
        field_size=field_size, place=place
    )
    db.session.add(new_t)
    db.session.commit()
    return redirect(url_for('main.index'))