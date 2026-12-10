from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Tournament, HandNote

bp = Blueprint('hand_notes', __name__)

@bp.route('/tournament/<int:tournament_id>/notes', methods=['GET', 'POST'])
def manage_notes(tournament_id):
    tournament = Tournament.query.get_or_404(tournament_id)
    
    if request.method == 'POST':
        hole_cards = request.form.get('hole_cards')
        action = request.form.get('action')
        result = request.form.get('result')
        stack_bb = request.form.get('stack_bb', type=float)
        notes = request.form.get('notes')
        
        new_note = HandNote(
            tournament_id=tournament.id,
            hole_cards=hole_cards,
            action=action,
            position=request.form.get('position'),
            result=result,
            stack_bb=stack_bb,
            notes=notes
        )
        db.session.add(new_note)
        db.session.commit()
        return redirect(url_for('hand_notes.manage_notes', tournament_id=tournament.id))
    
    notes = HandNote.query.filter_by(tournament_id=tournament.id).order_by(HandNote.id.desc()).all()
    return render_template('hand_notes.html', tournament=tournament, notes=notes)