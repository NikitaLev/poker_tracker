from app import db
from datetime import datetime

class Tournament(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    format = db.Column(db.String(20), default='mtt')
    
    # Бай-ин обязателен, остальное может быть пустым до финиша
    buyin = db.Column(db.Float, nullable=False)
    total_spent = db.Column(db.Float, default=0.0) # <--- НОВОЕ ПОЛЕ
    reentries = db.Column(db.Integer, default=0) 
    field_size = db.Column(db.Integer, nullable=True) 
    place = db.Column(db.Integer, nullable=True)      
    payout = db.Column(db.Float, default=0.0)         
    bounties = db.Column(db.Float, default=0.0)       
    
    status = db.Column(db.String(10), default='active')

    @property
    def total_investment(self):
        # Теперь просто возвращаем сумму, которую ты ввел вручную
        return self.total_spent

    @property
    def net_result(self):
        return (self.payout + self.bounties) - self.total_investment

class HandNote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournament.id', ondelete='CASCADE'), nullable=False)
    
    hole_cards = db.Column(db.String(10), nullable=False) 
    
    stack_bb = db.Column(db.Float, nullable=True) 
    action = db.Column(db.String(20))             
    position = db.Column(db.String(10))
    result = db.Column(db.String(20))             
    notes = db.Column(db.Text)                    
    
    reviewed = db.Column(db.Boolean, default=False) 

    tournament = db.relationship('Tournament', backref=db.backref('hand_notes', cascade='all, delete-orphan'))