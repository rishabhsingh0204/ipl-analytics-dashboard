
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="IPL Analytics Dashboard",
    page_icon="🏏",
    layout="wide"
)

matches = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "matches.csv")
deliveries = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "deliveries.csv")

st.title("🏏 IPL Analytics Dashboard")
st.caption("IPL Data Analysis | Python, Pandas & Streamlit")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Team Performance",
        "Batting Analysis",
        "Bowling Analysis",
        "Venue Analysis",
        "Toss Analysis",
        "Season-wise Analysis"
    ]
)

if page == "Overview":
    st.header("Tournament Overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Matches", f"{len(matches):,}")
    c2.metric("Total Seasons", matches["season"].nunique())
    c3.metric("Total Teams", pd.unique(
        pd.concat([matches["team1"], matches["team2"]]).dropna()
    ).size)
    c4.metric("Total Runs", f"{deliveries['total_runs'].sum():,}")

    st.subheader("Matches Across Seasons")
    st.bar_chart(matches.groupby("season").size())

    st.subheader("Top 10 Teams by Wins")
    st.bar_chart(matches["winner"].value_counts().head(10))

elif page == "Team Performance":
    st.header("Team Performance Analysis")

    wins = matches["winner"].value_counts()
    st.subheader("Most Successful Teams")
    st.bar_chart(wins)

    st.subheader("Team-wise Matches Played")
    teams = pd.concat([matches["team1"], matches["team2"]])
    st.bar_chart(teams.value_counts())

elif page == "Batting Analysis":
    st.header("Batting Analysis")

    batting = deliveries.groupby("batter").agg(
        Runs=("batsman_runs", "sum"),
        Balls=("ball", "count")
    )

    balls_faced = deliveries[
        deliveries["extras_type"].fillna("") != "wides"
    ].groupby("batter").size()

    batting["Balls"] = balls_faced
    batting["Strike Rate"] = (
        batting["Runs"] / batting["Balls"] * 100
    )
    batting = batting.fillna(0)

    st.subheader("Top 10 Run Scorers")
    st.bar_chart(batting["Runs"].sort_values(ascending=False).head(10))

    st.subheader("Top 10 Strike Rates (minimum 500 runs)")
    qualified = batting[batting["Runs"] >= 500]
    st.bar_chart(
        qualified["Strike Rate"].sort_values(ascending=False).head(10)
    )

    st.dataframe(
        batting.sort_values("Runs", ascending=False).head(20),
        use_container_width=True
    )

elif page == "Bowling Analysis":
    st.header("Bowling Analysis")

    credited = deliveries[
        (deliveries["is_wicket"] == 1) &
        (~deliveries["dismissal_kind"].isin(
            ["run out", "retired hurt", "obstructing the field", "retired out"]
        ))
    ]

    wickets = credited.groupby("bowler").size()

    st.subheader("Top 10 Wicket Takers")
    st.bar_chart(wickets.sort_values(ascending=False).head(10))

    st.subheader("Bowling Statistics")
    st.dataframe(
        wickets.sort_values(ascending=False).head(20).rename("Wickets"),
        use_container_width=True
    )

elif page == "Venue Analysis":
    st.header("Venue Analysis")

    venue_matches = matches["venue"].value_counts().head(15)
    st.subheader("Matches by Venue")
    st.bar_chart(venue_matches)

    st.subheader("Top Venues by Average First Innings Score")
    first_innings = deliveries[deliveries["inning"] == 1].groupby(
        "match_id"
    )["total_runs"].sum().reset_index(name="score")

    venue_scores = first_innings.merge(
        matches[["id", "venue"]],
        left_on="match_id",
        right_on="id"
    )

    averages = venue_scores.groupby("venue")["score"].mean()
    st.bar_chart(averages.sort_values(ascending=False).head(15))

elif page == "Toss Analysis":
    st.header("Toss Analysis")

    toss_data = matches.dropna(
        subset=["toss_winner", "winner", "toss_decision"]
    ).copy()

    toss_data["Toss Result"] = (
        toss_data["toss_winner"] == toss_data["winner"]
    )

    st.metric(
        "Matches where toss winner also won",
        f"{toss_data['Toss Result'].sum():,}"
    )

    st.subheader("Toss Decisions")
    st.bar_chart(matches["toss_decision"].value_counts())

    st.subheader("Toss Winner vs Match Winner")
    st.bar_chart(toss_data["Toss Result"].value_counts())

elif page == "Season-wise Analysis":
    st.header("Season-wise Analysis")

    st.subheader("Matches per Season")
    st.bar_chart(matches.groupby("season").size())

    st.subheader("Season-wise Total Runs")
    season_runs = deliveries.merge(
        matches[["id", "season"]],
        left_on="match_id",
        right_on="id"
    ).groupby("season")["total_runs"].sum()

    st.bar_chart(season_runs)

    st.subheader("Season-wise Winning Teams")
    season_wins = matches.groupby(
        ["season", "winner"]
    ).size().reset_index(name="Wins")

    st.dataframe(
        season_wins.sort_values(["season", "Wins"], ascending=[True, False]),
        use_container_width=True
    )

st.divider()
st.caption("IPL Analytics Project | Data Analyst Portfolio")
