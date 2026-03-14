"""CyberSmart CX Support Operations Dashboard - Main Application."""

import streamlit as st
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.models import create_tables
from database.seed_data import seed_all
from pages import ticket_dashboard, customer_health, knowledge_base, satisfaction, certification, onboarding

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "support_ops.db")


def init_database():
    """Initialise the database and seed data if needed."""
    if not os.path.exists(DB_PATH):
        create_tables()
        seed_all()


def main():
    st.set_page_config(
        page_title="CyberSmart CX Support Ops",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_database()

    st.sidebar.title("CyberSmart CX Ops")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard Overview",
            "Support Tickets",
            "Customer Health",
            "Knowledge Base",
            "CSAT / NPS",
            "Certifications",
            "Onboarding",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("CyberSmart CX Support Operations Dashboard")
    st.sidebar.caption("Built with Streamlit + SQLite + Plotly")

    if page == "Dashboard Overview":
        render_overview()
    elif page == "Support Tickets":
        ticket_dashboard.render()
    elif page == "Customer Health":
        customer_health.render()
    elif page == "Knowledge Base":
        knowledge_base.render()
    elif page == "CSAT / NPS":
        satisfaction.render()
    elif page == "Certifications":
        certification.render()
    elif page == "Onboarding":
        onboarding.render()


def render_overview():
    """Render the main dashboard overview page."""
    st.title("CX Support Operations Dashboard")
    st.markdown(
        "Real-time overview of customer experience operations across "
        "the CyberSmart cybersecurity platform."
    )

    from utils.helpers import query_to_dataframe

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    # Ticket metrics
    tix = query_to_dataframe("SELECT status, COUNT(*) as cnt FROM tickets GROUP BY status")
    open_tix = tix.loc[tix["status"].isin(["open", "in_progress"]), "cnt"].sum() if not tix.empty else 0
    total_tix = tix["cnt"].sum() if not tix.empty else 0
    col1.metric("Open Tickets", int(open_tix), f"of {int(total_tix)} total")

    # Customer metrics
    custs = query_to_dataframe("SELECT churn_risk, COUNT(*) as cnt FROM customers GROUP BY churn_risk")
    total_custs = custs["cnt"].sum() if not custs.empty else 0
    at_risk = custs.loc[custs["churn_risk"] == "high", "cnt"].sum() if not custs.empty else 0
    col2.metric("Customers", int(total_custs), f"{int(at_risk)} at risk")

    # KB metrics
    kb = query_to_dataframe("SELECT COUNT(*) as cnt, SUM(view_count) as views FROM kb_articles")
    col3.metric("KB Articles", int(kb["cnt"].iloc[0]) if not kb.empty else 0)

    # CSAT
    csat = query_to_dataframe("SELECT AVG(score) as avg FROM feedback WHERE feedback_type='csat'")
    avg_csat = csat["avg"].iloc[0] if not csat.empty and csat["avg"].iloc[0] else 0
    col4.metric("Avg CSAT", f"{avg_csat:.1f}/5")

    # Certifications
    certs = query_to_dataframe(
        "SELECT status, COUNT(*) as cnt FROM certifications GROUP BY status"
    )
    cert_active = certs.loc[certs["status"] == "in_progress", "cnt"].sum() if not certs.empty else 0
    col5.metric("Active Certs", int(cert_active))

    # Onboarding
    ob = query_to_dataframe(
        "SELECT status, COUNT(*) as cnt FROM onboarding WHERE status IN ('pending','in_progress') GROUP BY status"
    )
    active_ob = ob["cnt"].sum() if not ob.empty else 0
    col6.metric("Onboardings", int(active_ob))

    st.markdown("---")

    # Charts row
    import plotly.express as px

    left, right = st.columns(2)

    with left:
        st.subheader("Tickets by OS Type")
        os_dist = query_to_dataframe(
            "SELECT os_type, COUNT(*) as count FROM tickets GROUP BY os_type"
        )
        if not os_dist.empty:
            fig = px.pie(
                os_dist, values="count", names="os_type",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Tickets by Priority")
        pri_dist = query_to_dataframe(
            "SELECT priority, COUNT(*) as count FROM tickets GROUP BY priority"
        )
        if not pri_dist.empty:
            fig = px.bar(
                pri_dist, x="priority", y="count", color="priority",
                color_discrete_sequence=px.colors.qualitative.Pastel,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    left2, right2 = st.columns(2)

    with left2:
        st.subheader("Customer Health Distribution")
        health = query_to_dataframe("SELECT churn_risk, COUNT(*) as count FROM customers GROUP BY churn_risk")
        if not health.empty:
            colours = {"low": "#2ecc71", "medium": "#f1c40f", "high": "#e74c3c"}
            fig = px.pie(
                health, values="count", names="churn_risk",
                color="churn_risk", color_discrete_map=colours,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    with right2:
        st.subheader("Certification Status Overview")
        if not certs.empty:
            cert_colours = {
                "completed": "#2ecc71", "in_progress": "#f1c40f",
                "expired": "#e74c3c", "not_started": "#95a5a6",
            }
            fig = px.pie(
                certs, values="cnt", names="status",
                color="status", color_discrete_map=cert_colours,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()
