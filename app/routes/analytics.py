from flask import Blueprint, render_template, request
from app.models import HandNote
from app import db

bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@bp.route('/')
def index():
    # Получаем фильтры из URL
    action_filter = request.args.get('action', '')
    result_filter = request.args.get('result', '')
    stack_filter = request.args.get('stack', '') # 'low' (до 15bb), 'mid' (15-30bb), 'high' (30+)

    query = HandNote.query

    # Применяем фильтры
    if action_filter:
        query = query.filter(HandNote.action == action_filter)
    if result_filter:
        query = query.filter(HandNote.result == result_filter)
    if stack_filter and stack_filter != '':
        if stack_filter == 'low':
            query = query.filter(HandNote.stack_bb <= 15)
        elif stack_filter == 'mid':
            query = query.filter(HandNote.stack_bb > 15, HandNote.stack_bb <= 30)
        elif stack_filter == 'high':
            query = query.filter(HandNote.stack_bb > 30)

    notes = query.order_by(HandNote.id.desc()).all()

    # --- АНАЛИТИКА ---
    total_notes = len(notes)
    
    # Считаем результаты
    won_count = sum(1 for n in notes if n.result == 'won')
    lost_count = sum(1 for n in notes if n.result == 'lost')
    busted_count = sum(1 for n in notes if n.result == 'busted')
    
    winrate = round((won_count / total_notes * 100), 1) if total_notes > 0 else 0

    # Считаем действия
    actions_count = {
        'push': sum(1 for n in notes if n.action == 'push'),
        'call': sum(1 for n in notes if n.action == 'call'),
        'fold': sum(1 for n in notes if n.action == 'fold'),
        'raise': sum(1 for n in notes if n.action == 'raise'),
        '3bet': sum(1 for n in notes if n.action == '3bet'),
    }

    return render_template(
        'analytics.html', 
        notes=notes,
        total_notes=total_notes,
        won_count=won_count,
        lost_count=lost_count,
        busted_count=busted_count,
        winrate=winrate,
        actions_count=actions_count,
        current_filters={'action': action_filter, 'result': result_filter, 'stack': stack_filter}
    )