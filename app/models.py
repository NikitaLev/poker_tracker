from app import db
from datetime import datetime

class Tournament(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=True) 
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

# Новая модель вместо Spot
class HandNote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournament.id', ondelete='CASCADE'), nullable=False)
    
    # Карты: сохраняем строкой, например "AsKh" (Ace of spades, King of hearts)
    hole_cards = db.Column(db.String(10), nullable=False) 
    
    stack_bb = db.Column(db.Float, nullable=True) # Опционально, сколько было bb
    action = db.Column(db.String(20))             # push, call, fold, raise, 3bet
    position = db.Column(db.String(10))
    result = db.Column(db.String(20))             # won, lost, busted
    notes = db.Column(db.Text)                    # Текстовое описание
    
    reviewed = db.Column(db.Boolean, default=False) # Полезный флаг

    tournament = db.relationship('Tournament', backref=db.backref('hand_notes', cascade='all, delete-orphan'))