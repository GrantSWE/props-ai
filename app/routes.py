from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from nba_api.stats.endpoints import commonteamroster, playergamelog, ScoreboardV2
from nba_api.stats.static import teams
from sklearn.ensemble import RandomForestRegressor
import pandas as pd
import os
import joblib
import datetime
from app.models import User
from app import db

# Blueprint for routes
main = Blueprint('main', __name__)

DATA_DIR = "data"
MODEL_DIR = "models"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and user.password == password:  # Simple password check (no hashing for now)
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password', 'danger')

    return render_template('login.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

# Dashboard route
@main.route('/dashboard')
@login_required
def dashboard():
    try:
        today = datetime.date.today().strftime('%Y-%m-%d')
        tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime('%Y-%m-%d')

        # Fetch today's games
        games_data = ScoreboardV2(game_date=today).get_data_frames()[0]
        print("Today's games_data fetched successfully")  # Debug line

        if games_data.empty:
            print("No games for today. Fetching tomorrow's games.")  # Debug line
            games_data = ScoreboardV2(game_date=tomorrow).get_data_frames()[0]
            print("Tomorrow's games_data fetched successfully")  # Debug line

            if games_data.empty:
                print("No games available for today or tomorrow.")  # Debug line
                flash("No games available for today or tomorrow.", "info")
                return render_template('dashboard.html', username=current_user.username, games=[])

        # Get a dictionary mapping team IDs to abbreviations
        nba_teams = teams.get_teams()
        team_id_to_abbreviation = {int(team['id']): team['abbreviation'] for team in nba_teams}

        # Format games for the front-end
        games = []
        for _, game in games_data.iterrows():
            home_team_abbreviation = team_id_to_abbreviation.get(game['HOME_TEAM_ID'], f"Team {game['HOME_TEAM_ID']}")
            away_team_abbreviation = team_id_to_abbreviation.get(game['VISITOR_TEAM_ID'], f"Team {game['VISITOR_TEAM_ID']}")

            # Use GAME_STATUS_TEXT for time if available, fallback to GAME_DATE_EST
            game_time = game.get('GAME_STATUS_TEXT', game['GAME_DATE_EST'])

            games.append({
                "home_team": home_team_abbreviation,
                "away_team": away_team_abbreviation,
                "game_time": game_time,
                "game_id": game['GAME_ID']
            })

        return render_template('dashboard.html', username=current_user.username, games=games)

    except Exception as e:
        flash(f"Error fetching games: {str(e)}", "danger")
        print(f"Error: {str(e)}")  # Debug line, can remove later
        return render_template('dashboard.html', username=current_user.username, games=[])

@main.route('/fetch-team-data/<game_id>')
def fetch_team_data(game_id):
    try:
        print(f"Received game_id: {game_id}")

        # Fetch game data for the provided game_id
        games_data = ScoreboardV2(game_date=datetime.date.today().strftime('%Y-%m-%d')).get_data_frames()[0]
        game = games_data[games_data['GAME_ID'] == game_id].iloc[0]

        home_team_id = game['HOME_TEAM_ID']
        away_team_id = game['VISITOR_TEAM_ID']

        print(f"Home Team ID: {home_team_id}, Away Team ID: {away_team_id}")

        # Fetch game logs and stats
        home_team_csvs = fetch_and_save_team_players(home_team_id)
        away_team_csvs = fetch_and_save_team_players(away_team_id)

        home_stats = process_players_from_csvs(home_team_csvs)
        away_stats = process_players_from_csvs(away_team_csvs)

        return jsonify({
            "home_team": home_stats,
            "away_team": away_stats
        })
    except Exception as e:
        return jsonify({"error": str(e)})


# Helper functions
def fetch_and_save_team_players(team_id, season_start=2022, season_end=2025):
    try:
        roster = commonteamroster.CommonTeamRoster(team_id=team_id).get_data_frames()[0]
        players = roster[['PLAYER_ID', 'PLAYER']]
        file_paths = []

        for _, player in players.iterrows():
            player_id = player['PLAYER_ID']
            player_name = player['PLAYER']
            file_path = os.path.join(DATA_DIR, f"{player_name.lower().replace(' ', '_')}_game_logs.csv")

            if not os.path.exists(file_path):  # Avoid duplicate API calls
                all_game_logs = []

                for season in range(season_start, season_end + 1):
                    season_str = f"{season}-{str(season + 1)[-2:]}"
                    try:
                        game_logs = playergamelog.PlayerGameLog(player_id=player_id, season=season_str).get_data_frames()[0]
                        all_game_logs.append(game_logs)
                    except Exception as e:
                        print(f"Error fetching data for {player_name} in season {season_str}: {e}")

                if all_game_logs:
                    combined_logs = pd.concat(all_game_logs, ignore_index=True)
                    combined_logs.to_csv(file_path, index=False)
                    print(f"Saved game logs for {player_name} to {file_path}")
                else:
                    print(f"No game logs found for {player_name} across seasons {season_start}-{season_end}")

            file_paths.append(file_path)

        return file_paths

    except Exception as e:
        print(f"Error fetching roster for team {team_id}: {e}")
        return []

def process_players_from_csvs(csv_paths):
    player_stats = []
    for file_path in csv_paths:
        player_name = os.path.basename(file_path).replace("_game_logs.csv", "").replace("_", " ").title()
        predictions = predict_next_game(None, player_name, file_path)
        player_stats.append({
            "name": player_name,
            "points": predictions.get("pts", 0),
            "rebounds": predictions.get("reb", 0),
            "assists": predictions.get("ast", 0),
            "blocks": predictions.get("blk", 0),
            "steals": predictions.get("stl", 0),
            "fg3a": predictions.get("fg3a", 0),
            "fg3m": predictions.get("fg3m", 0),
        })
    return player_stats

def predict_next_game(player_id, player_name, file_path):
    try:
        # Load CSV
        df = pd.read_csv(file_path)
        
        # Handle 'NOV 10, 2024' format explicitly
        try:
            df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE'], format='%b %d, %Y', errors='coerce')
            print(f"Parsed GAME_DATE for {player_name}. Remaining rows: {len(df)}")
        except Exception as e:
            print(f"Error parsing GAME_DATE for {player_name}: {e}")
            return {k: 0 for k in ['pts', 'reb', 'ast', 'blk', 'stl', 'fg3a', 'fg3m']}

        # Drop invalid dates and sort by date
        df = df.dropna(subset=['GAME_DATE']).sort_values(by='GAME_DATE')

        # Ensure all required columns exist
        required_columns = ['PTS', 'REB', 'AST', 'BLK', 'STL', 'FG3A', 'FG3M']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"Missing required columns {missing_columns} in {file_path}")
            return {k: 0 for k in ['pts', 'reb', 'ast', 'blk', 'stl', 'fg3a', 'fg3m']}

        # Create lag features
        for lag in range(1, 6):
            for stat in required_columns:
                df[f'{stat}_lag{lag}'] = df[stat].shift(lag)

        # Drop rows with missing lag features
        df = df.dropna()

        # Check if data is sufficient
        if df.empty:
            print(f"No valid data for player {player_name} after creating lag features.")
            return {k: 0 for k in ['pts', 'reb', 'ast', 'blk', 'stl', 'fg3a', 'fg3m']}

        # Prepare features for prediction
        features = [f'{stat}_lag{i}' for stat in required_columns for i in range(1, 6)]
        X = df[features].iloc[-1:].to_numpy()

        if X.shape[0] == 0:
            print(f"No valid rows in X for player {player_name}.")
            return {k: 0 for k in ['pts', 'reb', 'ast', 'blk', 'stl', 'fg3a', 'fg3m']}

        # Train or load the model
        model_path = os.path.join(MODEL_DIR, f"{player_name.lower().replace(' ', '_')}_model.pkl")
        if not os.path.exists(model_path):
            print(f"Training new model for {player_name}")
            model = RandomForestRegressor(random_state=42)
            y = df[['PTS', 'REB', 'AST', 'BLK', 'STL', 'FG3A', 'FG3M']].to_numpy()
            model.fit(df[features], y)
            joblib.dump(model, model_path)
        else:
            print(f"Loaded existing model for {player_name}")
            model = joblib.load(model_path)

        # Predict
        preds = model.predict(X)[0]
        print(f"Predictions for {player_name}: {preds}")
        return {
            "pts": round(preds[0], 1),
            "reb": round(preds[1], 1),
            "ast": round(preds[2], 1),
            "blk": round(preds[3], 1),
            "stl": round(preds[4], 1),
            "fg3a": round(preds[5], 1),
            "fg3m": round(preds[6], 1),
        }
    except Exception as e:
        print(f"Error in predict_next_game for player {player_name}: {e}")
        return {k: 0 for k in ['pts', 'reb', 'ast', 'blk', 'stl', 'fg3a', 'fg3m']}
