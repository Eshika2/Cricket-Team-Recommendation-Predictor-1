from flask import Flask, request, jsonify
import pandas as pd
from team_recommender import recommend_team  # This function is defined in team_recommender.py

app = Flask(__name__)

# Load data once at startup
data = pd.read_csv('filtered_matches.csv')
data['start_date'] = pd.to_datetime(data['start_date'], errors='coerce')

@app.route('/recommend', methods=['POST'])
def recommend():
    content = request.json
    team1 = content['team']        # Team that the user selects
    opponent_team = content['opponent_team']  # Opponent team from the request
    venue = content['venue']
    num_batters = content.get('batters', 5)   # Default to 5 if not provided
    num_bowlers = content.get('bowlers', 5)
    num_allrounders = content.get('allrounders', 5)

    # Get recommendations based on selected team and opponent
    recommended = recommend_team(data, team1, opponent_team, venue, num_batters, num_bowlers, num_allrounders)

    return jsonify(recommended)

if __name__ == '__main__':
    app.run(debug=True)
