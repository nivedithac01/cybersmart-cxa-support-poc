"""CSAT/NPS Feedback Dashboard — Satisfaction trends, NPS scores, feedback analysis."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.helpers import query_to_dataframe, nps_category


def render():
    st.title("CSAT / NPS Feedback Dashboard")
    st.markdown(
        "Track customer satisfaction trends, Net Promoter Scores, feedback analysis, "
        "and response rates across all support channels."
    )

    feedback = query_to_dataframe("SELECT * FROM feedback")
    if feedback.empty:
        st.info("No feedback data available.")
        return

    # Split by type
    csat_data = feedback[feedback["feedback_type"] == "csat"]
    nps_data = feedback[feedback["feedback_type"] == "nps"]

    # ---- KPI row ----
    avg_csat = csat_data["score"].mean() if not csat_data.empty else 0
    total_responses = feedback.shape[0]

    # NPS calculation
    if not nps_data.empty:
        nps_data = nps_data.copy()
        nps_data["nps_cat"] = nps_data["score"].apply(nps_category)
        promoters = nps_data[nps_data["nps_cat"] == "Promoter"].shape[0]
        detractors = nps_data[nps_data["nps_cat"] == "Detractor"].shape[0]
        nps_total = nps_data.shape[0]
        nps_score = round((promoters - detractors) / nps_total * 100, 0)
    else:
        nps_score = 0
        promoters = 0
        detractors = 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg CSAT Score", f"{avg_csat:.1f}/5")
    c2.metric("NPS Score", f"{nps_score:+.0f}")
    c3.metric("Total Responses", total_responses)
    c4.metric("CSAT Responses", csat_data.shape[0])

    st.markdown("---")

    # ---- CSAT section ----
    left, right = st.columns(2)

    with left:
        st.subheader("CSAT Score Distribution")
        if not csat_data.empty:
            csat_dist = csat_data["score"].value_counts().sort_index().reset_index()
            csat_dist.columns = ["Score", "Count"]
            colours = {1: "#e74c3c", 2: "#e67e22", 3: "#f1c40f", 4: "#2ecc71", 5: "#27ae60"}
            fig = px.bar(
                csat_dist, x="Score", y="Count", color="Score",
                color_discrete_map={str(k): v for k, v in colours.items()},
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("NPS Category Breakdown")
        if not nps_data.empty:
            nps_dist = nps_data["nps_cat"].value_counts().reset_index()
            nps_dist.columns = ["Category", "Count"]
            nps_colours = {"Promoter": "#2ecc71", "Passive": "#f1c40f", "Detractor": "#e74c3c"}
            fig = px.pie(
                nps_dist, values="Count", names="Category",
                color="Category", color_discrete_map=nps_colours,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    # ---- NPS gauge ----
    st.subheader("Net Promoter Score Gauge")
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=nps_score,
        title={"text": "NPS Score"},
        delta={"reference": 50, "increasing": {"color": "green"}, "decreasing": {"color": "red"}},
        gauge={
            "axis": {"range": [-100, 100]},
            "bar": {"color": "#3498db"},
            "steps": [
                {"range": [-100, 0], "color": "#fadbd8"},
                {"range": [0, 50], "color": "#fdebd0"},
                {"range": [50, 100], "color": "#d5f5e3"},
            ],
            "threshold": {
                "line": {"color": "red", "width": 4},
                "thickness": 0.75,
                "value": 0,
            },
        },
    ))
    fig.update_layout(margin=dict(t=40, b=20, l=40, r=40), height=300)
    st.plotly_chart(fig, use_container_width=True)

    # ---- Feedback by channel ----
    left2, right2 = st.columns(2)

    with left2:
        st.subheader("Feedback by Channel")
        chan_dist = feedback["channel"].value_counts().reset_index()
        chan_dist.columns = ["Channel", "Count"]
        fig = px.bar(
            chan_dist, x="Channel", y="Count", color="Channel",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with right2:
        st.subheader("Agent Performance (Avg CSAT)")
        if not csat_data.empty:
            agent_csat = csat_data.groupby("agent_name")["score"].mean().reset_index()
            agent_csat.columns = ["Agent", "Avg CSAT"]
            agent_csat = agent_csat.sort_values("Avg CSAT", ascending=False)
            fig = px.bar(
                agent_csat, x="Agent", y="Avg CSAT", color="Avg CSAT",
                color_continuous_scale="RdYlGn", range_color=[1, 5],
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    # ---- Recent feedback table ----
    st.subheader("Recent Feedback")
    display_cols = [
        "feedback_type", "score", "comment", "channel",
        "agent_name", "submitted_at",
    ]
    st.dataframe(
        feedback[display_cols].sort_values("submitted_at", ascending=False).head(20),
        use_container_width=True,
    )
