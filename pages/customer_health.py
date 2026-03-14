"""CRM & Customer Health Monitor — Engagement scores, churn risk, retention metrics."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.helpers import query_to_dataframe


def render():
    st.title("CRM & Customer Health Monitor")
    st.markdown(
        "Track customer engagement, health scores, churn risk indicators, "
        "and retention metrics across the CyberSmart customer base."
    )

    customers = query_to_dataframe("SELECT * FROM customers")
    if customers.empty:
        st.info("No customer data available.")
        return

    # ---- KPI row ----
    total = customers.shape[0]
    active = customers[customers["status"] == "active"].shape[0]
    avg_health = customers["health_score"].mean()
    avg_engagement = customers["engagement_score"].mean()
    high_churn = customers[customers["churn_risk"] == "high"].shape[0]
    total_mrr = customers["mrr"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Customers", total, f"{active} active")
    c2.metric("Avg Health Score", f"{avg_health:.0f}/100")
    c3.metric("Avg Engagement", f"{avg_engagement:.0f}/100")
    c4.metric("High Churn Risk", high_churn, delta=f"-{high_churn}" if high_churn else None, delta_color="inverse")
    c5.metric("Total MRR", f"GBP {total_mrr:,.0f}")

    st.markdown("---")

    # ---- Charts ----
    left, right = st.columns(2)

    with left:
        st.subheader("Churn Risk Distribution")
        churn_dist = customers["churn_risk"].value_counts().reset_index()
        churn_dist.columns = ["Risk Level", "Count"]
        colours = {"low": "#2ecc71", "medium": "#f1c40f", "high": "#e74c3c"}
        fig = px.pie(
            churn_dist, values="Count", names="Risk Level",
            color="Risk Level", color_discrete_map=colours,
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Customers by Plan Type")
        plan_dist = customers["plan_type"].value_counts().reset_index()
        plan_dist.columns = ["Plan", "Count"]
        fig = px.bar(
            plan_dist, x="Plan", y="Count", color="Plan",
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # ---- Health vs Engagement scatter ----
    st.subheader("Health Score vs Engagement Score")
    fig = px.scatter(
        customers, x="engagement_score", y="health_score",
        size="mrr", color="churn_risk",
        color_discrete_map=colours,
        hover_data=["company_name", "plan_type", "devices_protected"],
        labels={
            "engagement_score": "Engagement Score",
            "health_score": "Health Score",
            "mrr": "MRR (GBP)",
        },
    )
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig, use_container_width=True)

    # ---- MRR by plan ----
    st.subheader("Monthly Recurring Revenue by Plan")
    mrr_by_plan = customers.groupby("plan_type")["mrr"].sum().reset_index()
    fig = px.bar(
        mrr_by_plan, x="plan_type", y="mrr", color="plan_type",
        labels={"mrr": "MRR (GBP)", "plan_type": "Plan"},
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    # ---- At-risk customers table ----
    st.subheader("At-Risk Customers (Churn Risk: High)")
    at_risk = customers[customers["churn_risk"] == "high"].sort_values("health_score")
    if not at_risk.empty:
        display_cols = [
            "company_name", "contact_name", "plan_type", "mrr",
            "health_score", "engagement_score", "devices_protected", "account_manager",
        ]
        st.dataframe(at_risk[display_cols], use_container_width=True)
    else:
        st.success("No high-risk customers at this time.")

    # ---- Full customer list ----
    st.subheader("All Customers")
    display_cols = [
        "company_name", "contact_name", "plan_type", "mrr",
        "health_score", "engagement_score", "churn_risk",
        "devices_protected", "status",
    ]
    st.dataframe(customers[display_cols].sort_values("health_score"), use_container_width=True)
