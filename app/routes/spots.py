from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Tournament, Spot

bp = Blueprint('spots', __name__)

@bp.route('/tournament/<int:tournament_id>/spots', methods=['GET', 'POST'])
def manage_spots(tournament_id):
    tournament = Tournament.query.get_or_404(tournament_id)
    
    if request.method == 'POST':
        new_spot = Spot(
            tournament_id=tournament.id,
            my_stack=request.form.get('my_stack', type=float),
            position=request.form.get('position'),
            action=request.form.get('action'),
            stage=request.form.get('stage'),
            notes=request.form.get('notes')
        )
        db.session.add(new_spot)
        db.session.commit()
        return redirect(url_for('spots.manage_spots', tournament_id=tournament.id))
    
    spots = Spot.query.filter_by(tournament_id=tournament.id).order_by(Spot.id.desc()).all()
    return render_template('spots.html', tournament=tournament, spots=spots)

@bp.route('/spot/<int:spot_id>/toggle_reviewed', methods=['POST'])
def toggle_reviewed(spot_id):
    spot = Spot.query.get_or_404(spot_id)
    spot.reviewed = not spot.reviewed
    db.session.commit()
    return redirect(url_for('spots.manage_spots', tournament_id=spot.tournament_id))