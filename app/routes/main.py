from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Tournament

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    tournaments = Tournament.query.order_by(Tournament.date.desc()).all()
    # График считаем только по завершенным турнирам
    finished = [t for t in tournaments if t.status == 'finished']
    finished.reverse()
    
    total_profit = sum(t.net_result for t in finished)
    chart_labels = [t.date.strftime('%d.%m') for t in finished]
    chart_data = []
    current = 0
    for t in finished:
        current += t.net_result
        chart_data.append(round(current, 2))

    return render_template('index.html', 
        tournaments=tournaments, 
        total_profit=total_profit,
        chart_labels=chart_labels,
        chart_data=chart_data
    )

@bp.route('/tournament/<int:tournament_id>')
def tournament_detail(tournament_id):
    t = Tournament.query.get_or_404(tournament_id)
    
    # --- Статистика по активным раздачам ---
    notes = t.hand_notes
    total_notes = len(notes)
    
    # Считаем победы
    won_count = sum(1 for n in notes if n.result == 'won')
    winrate = round((won_count / total_notes * 100), 1) if total_notes > 0 else 0
    
    # Считаем по стекам
    deep = sum(1 for n in notes if n.stack_bb and n.stack_bb > 30)
    mid = sum(1 for n in notes if n.stack_bb and 15 <= n.stack_bb <= 30)
    short = sum(1 for n in notes if n.stack_bb and n.stack_bb < 15)
    
    # Считаем по действиям
    actions = {
        'push': sum(1 for n in notes if n.action == 'push'),
        'call': sum(1 for n in notes if n.action == 'call'),
        'fold': sum(1 for n in notes if n.action == 'fold'),
        'raise': sum(1 for n in notes if n.action == 'raise'),
        '3bet': sum(1 for n in notes if n.action == '3bet'),
    }

    # Данные для графика (раздачи по порядку)
    chart_notes_labels = []
    chart_notes_values = []
    chart_notes_colors = []
    
    for i, note in enumerate(reversed(notes)):
        chart_notes_labels.append(f"#{i+1} {note.hole_cards}")
        
        # Используем stack_bb как профит/убыток раздачи
        val = note.stack_bb if note.stack_bb is not None else 0
        chart_notes_values.append(val)
        
        # Цвета: зеленый для плюса, красный для минуса
        if val > 0:
            chart_notes_colors.append('#2ea043') # Зеленый
        elif val < 0:
            chart_notes_colors.append('#f85149') # Красный
        else:
            chart_notes_colors.append('#8b949e') # Серый (если 0 или не указано)

    # Передаем в шаблон
    return render_template('tournament_detail.html', t=t, 
        total_notes=total_notes, winrate=winrate, 
        deep=deep, mid=mid, short=short, actions=actions,
        chart_notes_labels=chart_notes_labels,
        chart_notes_values=chart_notes_values,
        chart_notes_colors=chart_notes_colors
    )

@bp.route('/add', methods=['POST'])
def add_tournament():
    new_t = Tournament(
        title=request.form.get('title'),
        buyin=float(request.form.get('buyin', 0)),
        format=request.form.get('format', 'mtt'),
        status='active' # По умолчанию турнир в процессе
    )
    db.session.add(new_t)
    db.session.commit()
    return redirect(url_for('main.index'))

@bp.route('/tournament/<int:tournament_id>/finish', methods=['POST'])
def finish_tournament(tournament_id):
    t = Tournament.query.get_or_404(tournament_id)
    
    t.reentries = request.form.get('reentries', type=int, default=0)
    t.field_size = request.form.get('field_size', type=int)
    t.place = request.form.get('place', type=int)
    t.payout = request.form.get('payout', type=float, default=0.0)
    t.bounties = request.form.get('bounties', type=float, default=0.0)
    t.status = 'finished'
    
    db.session.commit()
    return redirect(url_for('main.index'))

@bp.route('/tournament/<int:tournament_id>/edit', methods=['POST'])
def edit_tournament(tournament_id):
    t = Tournament.query.get_or_404(tournament_id)
    
    t.title = request.form.get('title')
    t.buyin = request.form.get('buyin', type=float)
    t.total_spent = request.form.get('total_spent', type=float) # <--- ДОБАВИТЬ ЭТО
    
    t.field_size = request.form.get('field_size', type=int)
    t.place = request.form.get('place', type=int)
    t.payout = request.form.get('payout', type=float, default=0.0)
    t.bounties = request.form.get('bounties', type=float, default=0.0)
    
    db.session.commit()
    return redirect(url_for('main.tournament_detail', tournament_id=t.id))