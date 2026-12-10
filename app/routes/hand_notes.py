from flask import Blueprint, request, redirect, url_for
from app import db
from app.models import HandNote, Tournament

bp = Blueprint('hand_notes', __name__)

@bp.route('/tournament/<int:tournament_id>/notes', methods=['POST'])
def manage_notes(tournament_id):
    # Проверяем, что турнир существует
    tournament = Tournament.query.get_or_404(tournament_id)
    
    # Забираем данные из формы
    hole_cards = request.form.get('hole_cards')
    action = request.form.get('action')
    position = request.form.get('position')
    result = request.form.get('result')
    notes = request.form.get('notes')
    
    # Получаем значение bb и убираем возможные минусы, чтобы контролировать знак вручную
    stack_bb = request.form.get('stack_bb', type=float)
    if stack_bb is None:
        stack_bb = 0.0
    else:
        stack_bb = abs(stack_bb) # Делаем число положительным (по модулю)

    # ЛОГИКА ОПРЕДЕЛЕНИЯ ЗНАКА:
    # Если результат "Проиграл" или "Вылетел", а стек больше 0, ставим минус
    if result in ['lost', 'busted'] and stack_bb > 0:
        stack_bb = -stack_bb

    if hole_cards:
        new_note = HandNote(
            tournament_id=tournament.id,
            hole_cards=hole_cards,
            action=action,
            position=position,
            result=result,
            stack_bb=stack_bb, # Сохраняем уже с правильным знаком
            notes=notes
        )
        db.session.add(new_note)
        db.session.commit()
    
    # Перенаправляем обратно на страницу турнира
    return redirect(url_for('main.tournament_detail', tournament_id=tournament.id))

@bp.route('/note/<int:note_id>/delete', methods=['POST'])
def delete_note(note_id):
    note = HandNote.query.get_or_404(note_id)
    tournament_id = note.tournament_id
    db.session.delete(note)
    db.session.commit()
    return redirect(url_for('main.tournament_detail', tournament_id=tournament_id))

@bp.route('/note/<int:note_id>/edit', methods=['POST'])
def edit_note(note_id):
    note = HandNote.query.get_or_404(note_id)
    
    # Забираем новые данные
    note.hole_cards = request.form.get('hole_cards', note.hole_cards)
    note.position = request.form.get('position')
    note.action = request.form.get('action')
    note.result = request.form.get('result')
    note.notes = request.form.get('notes')
    
    # Корректируем bb с учетом результата
    stack_bb = request.form.get('stack_bb', type=float)
    if stack_bb is None:
        stack_bb = 0.0
    else:
        stack_bb = abs(stack_bb)
        
    if note.result in ['lost', 'busted'] and stack_bb > 0:
        stack_bb = -stack_bb
        
    note.stack_bb = stack_bb
    
    db.session.commit()
    return redirect(url_for('main.tournament_detail', tournament_id=note.tournament_id))