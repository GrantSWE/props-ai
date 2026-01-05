from app import db
from flask_login import UserMixin

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

    def __repr__(self):
        return f"<User {self.username}>"

# Game model
class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.String, unique=True, nullable=False)
    game_date = db.Column(db.String, nullable=False)
    home_team_id = db.Column(db.Integer, nullable=False)
    away_team_id = db.Column(db.Integer, nullable=False)
    home_team_name = db.Column(db.String, nullable=False)
    away_team_name = db.Column(db.String, nullable=False)

# Player model
class Player(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String, nullable=False)
    team_id = db.Column(db.Integer, nullable=False)
    team_name = db.Column(db.String, nullable=False)
    points = db.Column(db.Float)
    rebounds = db.Column(db.Float)
    assists = db.Column(db.Float)
    blocks = db.Column(db.Float)  
    steals = db.Column(db.Float)  
    three_pt_made = db.Column(db.Float)  
    three_pt_attempted = db.Column(db.Float)
    minutes_played = db.Column(db.Float) 