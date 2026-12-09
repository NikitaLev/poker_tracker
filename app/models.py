from app import db
from datetime import datetime

class Tournament(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    format = db.Column(db.String(20), default='mtt')
    buyin = db.Column(db.Float, nullable=False)
    field_size = db.Column(db.Integer, nullable=True)
    place = db.Column(db.Integer, nullable=True)
    payout = db.Column(db.Float, default=0.0)
    bounties = db.Column(db.Float, default=0.0)

    @property
    def net_result(self):
        return (self.payout + self.bounties) - self.buyin

class Spot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournament.id', ondelete='CASCADE'), nullable=False)
    stage = db.Column(db.String(20))
    my_stack = db.Column(db.Float)
    position = db.Column(db.String(10))
    action = db.Column(db.String(20))
    reviewed = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text)

    tournament = db.relationship('Tournament', backref=db.backref('spots', cascade='all, delete-orphan'))