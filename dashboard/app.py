"""
IPL Analytics Dashboard - A Comprehensive Analysis Platform
Indian Premier League Data Visualization and Analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys

st.set_page_config(
    page_title="IPL Analytics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_data
def load_data():
    """Load and cache IPL data."""
    # Generate sample data for demonstration
    np.random.seed(42)
    
    teams = ['Mumbai Indians', 'Chennai Super Kings', 'Royal Challengers Bangalore', 
             'Kolkata Knight Riders', 'Delhi Capitals', 'Sunrisers Hyderabad',
             'Rajasthan Royals', 'Punjab Kings', 'Lucknow Super Giants', 'Gujarat Titans']
    
    venues = ['Wankhede Stadium', 'M. Chinnaswamy Stadium', 'Eden Gardens', 
              'MA Chidambaram Stadium', 'Arun Jaitley Stadium', 'Rajiv Gandhi International',
              'Sawai Mansingh Stadium', 'Punjab Cricket Association', 'Brabourne Stadium', 'MCA Stadium']
    
    seasons = list(range(2008, 2024))
    
    # Generate matches data
    matches = []
    match_id = 1
    
    for season in seasons:
        matches_per_season = np.random.randint(50, 70)
        for _ in range(matches_per_season):
            team1 = np.random.choice(teams)
            team2 = np.random.choice([t for t in teams if t != team1])
            venue = np.random.choice(venues)
            
            toss_winner = np.random.choice([team1, team2])
            toss_decision = np.random.choice(['Bat', 'Field'])
            
            # Simulate match outcome
            winner = np.random.choice([team1, team2, 'No Result', 'Tie'], 
                                      p=[0.42, 0.42, 0.1, 0.06])
            
            if winner in [team1, team2]:
                win_by_runs = np.random.randint(0, 120) if winner == team1 else np.random.randint(0, 120)
                win_by_wickets = 0 if win_by_runs > 0 else np.random.randint(1, 10)
            else:
                win_by_runs = 0
                win_by_wickets = 0
            
            matches.append({
                'id': match_id,
                'season': season,
                'date': f'{season}-{np.random.randint(1, 6):02d}-{np.random.randint(1, 28):02d}',
                'team1': team1,
                'team2': team2,
                'venue': venue,
                'toss_winner': toss_winner,
                'toss_decision': toss_decision,
                'winner': winner,
                'win_by_runs': win_by_runs,
                'win_by_wickets': win_by_wickets,
                'player_of_match': np.random.choice(teams) + ' Player'
            })
            match_id += 1
    
    # Generate deliveries data
    deliveries = []
    for match in matches:
        if match['winner'] not in ['No Result', 'Tie']:
            overs = np.random.randint(20, 50)
            for ball in range(overs * 6):
                deliveries.append({
                    'match_id': match['id'],
                    'season': match['season'],
                    'batting_team': match['team1'] if ball % 2 == 0 else match['team2'],
                    'bowling_team': match['team2'] if ball % 2 == 0 else match['team1'],
                    'over': ball // 6 + 1,
                    'ball': ball % 6 + 1,
                    'batsman': f'Batsman_{np.random.randint(1, 5)}',
                    'bowler': f'Bowler_{np.random.randint(1, 5)}',
                    'runs': np.random.choice([0, 1, 2, 3, 4, 6], p=[0.3, 0.25, 0.15, 0.1, 0.15, 0.05]),
                    'is_wicket': 1 if np.random.random() < 0.02 else 0
                })
    
    return pd.DataFrame(matches), pd.DataFrame(deliveries)


def create_team_performance_chart(matches_df):
    """Create team performance visualization."""
    # Calculate wins per team per season
    wins = matches_df[matches_df['winner'] != 'No Result'].groupby(['season', 'winner']).size().reset_index(name='wins')
    
    # Get all teams
    teams = list(set(matches_df['team1'].unique()) | set(matches_df['team2'].unique()))
    
    # Create a complete season-team matrix
    all_data = []
    for season in matches_df['season'].unique():
        season_wins = wins[wins['season'] == season].set_index('winner')['wins'].to_dict()
        for team in teams:
            all_data.append({
                'Season': season,
                'Team': team,
                'Wins': season_wins.get(team, 0)
            })
    
    wins_df = pd.DataFrame(all_data)
    
    fig = px.bar(
        wins_df, 
        x='Season', 
        y='Wins', 
        color='Team',
        title='Team Wins by Season',
        barmode='stack'
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig


def create_venue_analysis(matches_df):
    """Create venue analysis chart."""
    venue_stats = matches_df.groupby('venue').agg({
        'id': 'count',
        'win_by_runs': 'mean',
        'win_by_wickets': 'mean'
    }).reset_index()
    venue_stats.columns = ['Venue', 'Matches', 'Avg Win by Runs', 'Avg Win by Wickets']
    
    fig = px.scatter(
        venue_stats,
        x='Matches',
        y='Avg Win by Runs',
        size='Avg Win by Wickets',
        hover_name='Venue',
        title='Venue Analysis: Matches vs Win Margins',
        color='Avg Win by Runs',
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    
    return fig


def create_toss_analysis(matches_df):
    """Create toss impact analysis."""
    toss_impact = matches_df[matches_df['winner'] != 'No Result'].copy()
    
    # Calculate toss winner wins
    toss_winner_wins = (toss_impact['toss_winner'] == toss_impact['winner']).sum()
    toss_loser_wins = (toss_impact['toss_winner'] != toss_impact['winner']).sum()
    
    # Calculate decision impact
    bat_first_wins = ((toss_impact['toss_decision'] == 'Bat') & 
                      (toss_impact['winner'] == toss_impact['toss_winner'])).sum()
    field_first_wins = ((toss_impact['toss_decision'] == 'Field') & 
                        (toss_impact['winner'] == toss_impact['toss_winner'])).sum()
    
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "pie"}]],
        subplot_titles=("Toss Winner Win Rate", "Decision Impact (Toss Winner)")
    )
    
    fig.add_trace(
        go.Pie(
            labels=['Toss Winner Wins', 'Toss Loser Wins'],
            values=[toss_winner_wins, toss_loser_wins],
            marker=dict(colors=['#7c3aed', '#06b6d4']),
            hole=0.4
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Pie(
            labels=['Choose to Bat & Win', 'Choose to Field & Win'],
            values=[bat_first_wins, field_first_wins],
            marker=dict(colors=['#f59e0b', '#10b981']),
            hole=0.4
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        showlegend=True
    )
    
    return fig


def create_season_trend(matches_df):
    """Create season trend analysis."""
    season_stats = matches_df.groupby('season').agg({
        'id': 'count',
        'win_by_runs': 'mean',
        'win_by_wickets': 'mean'
    }).reset_index()
    season_stats.columns = ['Season', 'Matches', 'Avg Runs Margin', 'Avg Wickets Margin']
    
    fig = make_subplots(
        specs=[[{"secondary_y": True}]],
        subplot_titles=("Season Trends", "Matches per Season")
    )
    
    fig.add_trace(
        go.Scatter(
            x=season_stats['Season'],
            y=season_stats['Matches'],
            name='Matches',
            line=dict(color='#7c3aed', width=3),
            mode='lines+markers'
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=season_stats['Season'],
            y=season_stats['Avg Runs Margin'],
            name='Avg Runs',
            line=dict(color='#06b6d4', width=2),
            mode='lines'
        ),
        secondary_y=True
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis2=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    
    return fig


def create_team_comparison(matches_df):
    """Create team vs team comparison."""
    teams = ['Mumbai Indians', 'Chennai Super Kings', 'Royal Challengers Bangalore', 
             'Kolkata Knight Riders', 'Delhi Capitals']
    
    # Create head-to-head matrix
    h2h = pd.DataFrame(0, index=teams, columns=teams)
    
    for _, match in matches_df[(matches_df['team1'].isin(teams)) & 
                                (matches_df['team2'].isin(teams)) &
                                (matches_df['winner'] != 'No Result')].iterrows():
        if match['winner'] in teams:
            h2h.loc[match['team1'], match['team2']] += 1
    
    fig = px.imshow(
        h2h,
        title='Head-to-Head Win Matrix',
        color_continuous_scale='Blues',
        text_auto=True
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white'
    )
    
    return fig


def create_chase_vs_defend(matches_df):
    """Create chase vs defend analysis."""
    valid_matches = matches_df[matches_df['winner'] != 'No Result'].copy()
    
    chase_wins = valid_matches[valid_matches['win_by_wickets'] > 0].shape[0]
    defend_wins = valid_matches[valid_matches['win_by_runs'] > 0].shape[0]
    
    fig = go.Figure(data=[
        go.Bar(
            x=['Chasing', 'Defending'],
            y=[chase_wins, defend_wins],
            marker_color=['#10b981', '#f59e0b'],
            text=[chase_wins, defend_wins],
            textposition='outside'
        )
    ])
    
    fig.update_layout(
        title='Chasing vs Defending Win Rate',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    
    return fig


def create_win_distribution(matches_df):
    """Create win margin distribution."""
    wins = matches_df[(matches_df['winner'] != 'No Result') & 
                     (matches_df['win_by_runs'] > 0)]
    
    fig = px.histogram(
        wins,
        x='win_by_runs',
        nbins=30,
        title='Win by Runs Distribution',
        color_discrete_sequence=['#7c3aed']
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
    )
    
    return fig


# Custom CSS
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }
    div.stButton > button {
        background: linear-gradient(135deg, #7c3aed 0%, #06b6d4 100%);
        border: none;
        border-radius: 12px;
        padding: 12px 28px;
        font-weight: 600;
    }
    .css-1d391kg {
        padding: 2rem;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


# Header
st.markdown("""
<div style="text-align: center; padding: 20px 0;">
    <h1 style="font-size: 2.5rem; margin-bottom: 10px;">
        🏏 IPL Analytics Dashboard
    </h1>
    <p style="color: #9ca3af; font-size: 1.1rem;">
        Comprehensive Indian Premier League Data Analysis (2008-2023)
    </p>
</div>
""", unsafe_allow_html=True)

# Load data
matches_df, deliveries_df = load_data()

# Sidebar
with st.sidebar:
    st.markdown("### 🧭 Navigation")
    page = st.radio("Go to", ["Overview", "Teams", "Players", "Venues", "Analysis"])
    
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    st.info("Explore 15+ seasons of IPL data with interactive visualizations")


if page == "Overview":
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Matches", len(matches_df))
    with col2:
        st.metric("Teams", matches_df['team1'].nunique())
    with col3:
        st.metric("Seasons", matches_df['season'].nunique())
    with col4:
        st.metric("Venues", matches_df['venue'].nunique())
    
    st.markdown("---")
    
    # Charts
    st.plotly_chart(create_season_trend(matches_df), use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(create_toss_analysis(matches_df), use_container_width=True)
    with col2:
        st.plotly_chart(create_chase_vs_defend(matches_df), use_container_width=True)

elif page == "Teams":
    st.markdown("### 🏆 Team Performance")
    
    # Team selector
    team = st.selectbox("Select Team", 
                        sorted(list(set(matches_df['team1'].unique()) | 
                                   set(matches_df['team2'].unique()))))
    
    # Team stats
    team_matches = matches_df[(matches_df['team1'] == team) | (matches_df['team2'] == team)]
    team_wins = matches_df[matches_df['winner'] == team]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Matches", len(team_matches))
    with col2:
        st.metric("Wins", len(team_wins))
    with col3:
        st.metric("Win Rate", f"{(len(team_wins)/len(team_matches)*100):.1f}%")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(create_team_performance_chart(matches_df), use_container_width=True)
    with col2:
        st.plotly_chart(create_team_comparison(matches_df), use_container_width=True)

elif page == "Players":
    st.markdown("### ⭐ Player Statistics")
    
    # Player of match stats
    pom_stats = matches_df['player_of_match'].value_counts().head(20)
    
    fig = px.bar(
        x=pom_stats.values,
        y=[p.replace(' Player', '') for p in pom_stats.index],
        orientation='h',
        title='Top 20 Player of Match Awards',
        color=pom_stats.values,
        color_continuous_scale='Viridis'
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        yaxis=dict(autorange='reversed')
    )
    
    st.plotly_chart(fig, use_container_width=True)

elif page == "Venues":
    st.markdown("### 📍 Venue Analysis")
    
    venue_stats = matches_df.groupby('venue').agg({
        'id': 'count',
        'win_by_runs': 'mean',
        'win_by_wickets': 'mean'
    }).reset_index()
    venue_stats.columns = ['Venue', 'Matches', 'Avg Win by Runs', 'Avg Win by Wickets']
    venue_stats = venue_stats.sort_values('Matches', ascending=False)
    
    st.plotly_chart(create_venue_analysis(matches_df), use_container_width=True)
    
    st.dataframe(venue_stats, use_container_width=True)

elif page == "Analysis":
    st.markdown("### 📈 Detailed Analysis")
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(create_chase_vs_defend(matches_df), use_container_width=True)
    with col2:
        st.plotly_chart(create_win_distribution(matches_df), use_container_width=True)
    
    st.plotly_chart(create_toss_analysis(matches_df), use_container_width=True)


# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; padding: 20px;">
    <p>Built by N. SAI SRIKAR | B.Tech AI | Mahindra University</p>
    <p>📧 nadipallisrikar@gmail.com</p>
</div>
""", unsafe_allow_html=True)