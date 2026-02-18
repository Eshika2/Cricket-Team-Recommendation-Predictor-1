# -*- coding: utf-8 -*-
"""Team Recommendation - Local Version"""

import pandas as pd

# Load pre-processed match data
all_data = pd.read_csv('filtered_matches.csv')

# Convert date
all_data['start_date'] = pd.to_datetime(all_data['start_date'], errors='coerce')

def recommend_team(data, selected_team, opponent_team, selected_venue, num_batters=5, num_bowlers=5, num_allrounders=5):
    # Step 1: Filter matches where selected team and opponent played at the venue between 2023 and 2026
    recent_data = data[
        (data['start_date'].dt.year >= 2023) &
        (data['start_date'].dt.year <= 2026) &
        (data['venue'] == selected_venue) &
        (
            (data['batting_team'] == selected_team) |
            (data['batting_team'] == opponent_team) |
            (data['bowling_team'] == selected_team) |
            (data['bowling_team'] == opponent_team)
        )
    ]

    # Debugging print to check how many records are found
    print(f"Recent data (filtered) size: {recent_data.shape[0]} rows")

    # If no data found, return a message
    if recent_data.shape[0] == 0:
        return {"error": "No data found for the given filters."}

    # Step 2: Get batting stats for your team (selected_team)
    batting_data = recent_data[recent_data['batting_team'] == selected_team]
    batting_stats = batting_data.groupby('striker').agg(
        total_runs=('runs_off_bat', 'sum'),
        balls_faced=('ball', 'count'),
        matches_played=('match_id', 'nunique')
    ).reset_index()
    batting_stats['strike_rate'] = (batting_stats['total_runs'] / batting_stats['balls_faced']) * 100

    # Filter only active players from your team
    latest_batting = batting_data.groupby('striker')['start_date'].max().reset_index()
    latest_batting['last_played_year'] = latest_batting['start_date'].dt.year
    active_batters = latest_batting[latest_batting['last_played_year'] >= 2023]['striker']
    batting_stats = batting_stats[batting_stats['striker'].isin(active_batters)]

    top_batters = batting_stats.sort_values(by='total_runs', ascending=False).head(num_batters)

    # Step 3: Get bowling stats for your team (selected_team)
    bowling_data = recent_data[recent_data['bowling_team'] == selected_team]
    bowling_stats = bowling_data.groupby('bowler').agg(
        balls_bowled=('ball', 'count'),
        runs_conceded=('runs_off_bat', 'sum'),
        matches_played=('match_id', 'nunique'),
        wickets=('player_dismissed', 'count')
    ).reset_index()
    bowling_stats['overs'] = bowling_stats['balls_bowled'] / 6
    bowling_stats['economy_rate'] = bowling_stats['runs_conceded'] / bowling_stats['overs']

    latest_bowling = bowling_data.groupby('bowler')['start_date'].max().reset_index()
    latest_bowling['last_played_year'] = latest_bowling['start_date'].dt.year
    active_bowlers = latest_bowling[latest_bowling['last_played_year'] >= 2023]['bowler']
    bowling_stats = bowling_stats[bowling_stats['bowler'].isin(active_bowlers)]

    top_bowlers = bowling_stats.sort_values(by='wickets', ascending=False).head(num_bowlers)

    # Step 4: All-rounders (combined batting and bowling stats for your team)
    bat_df = batting_data.groupby('striker').agg(
        total_runs=('runs_off_bat', 'sum'),
        balls_faced=('ball', 'count'),
        batting_matches=('match_id', 'nunique')
    ).reset_index()
    bat_df['strike_rate'] = (bat_df['total_runs'] / bat_df['balls_faced']) * 100

    bowl_df = bowling_data.groupby('bowler').agg(
        balls_bowled=('ball', 'count'),
        runs_conceded=('runs_off_bat', 'sum'),
        wickets=('player_dismissed', 'count'),
        bowling_matches=('match_id', 'nunique')
    ).reset_index()
    bowl_df['overs'] = bowl_df['balls_bowled'] / 6
    bowl_df['economy_rate'] = bowl_df['runs_conceded'] / bowl_df['overs']

    all_rounders = pd.merge(
        bat_df, bowl_df,
        left_on='striker', right_on='bowler'
    )

    recent_players = recent_data.groupby('striker')['start_date'].max().reset_index()
    recent_players['last_played_year'] = recent_players['start_date'].dt.year
    active_rounders = recent_players[recent_players['last_played_year'] >= 2023]['striker']
    all_rounders = all_rounders[all_rounders['striker'].isin(active_rounders)]

    all_rounders['allrounder_score'] = all_rounders['total_runs'] + (all_rounders['wickets'] * 20)
    top_allrounders = all_rounders.sort_values(by='allrounder_score', ascending=False).head(num_allrounders)

    return {
        'batters': top_batters.to_dict(orient='records'),
        'bowlers': top_bowlers.to_dict(orient='records'),
        'allrounders': top_allrounders[['striker', 'total_runs', 'wickets', 'strike_rate', 'economy_rate', 'allrounder_score']].to_dict(orient='records')
    }
