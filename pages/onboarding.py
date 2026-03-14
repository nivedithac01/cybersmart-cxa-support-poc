"""Onboarding Workflow Manager — Checklists, progress tracking, time-to-value metrics."""

import streamlit as st
import plotly.express as px
from utils.helpers import query_to_dataframe


def render():
    st.title("Onboarding Workflow Manager")
    st.markdown(
        "Track new customer onboarding workflows, task completion progress, "
        "and time-to-value metrics for the CyberSmart platform."
    )

    workflows = query_to_dataframe("""
        SELECT o.*, cu.company_name, cu.plan_type, cu.devices_protected
        FROM onboarding o
        JOIN customers cu ON o.customer_id = cu.id
    """)

    if workflows.empty:
        st.info("No onboarding data available.")
        return

    # ---- KPI row ----
    total = workflows.shape[0]
    completed = workflows[workflows["status"] == "completed"].shape[0]
    in_progress = workflows[workflows["status"] == "in_progress"].shape[0]
    pending = workflows[workflows["status"] == "pending"].shape[0]
    completed_with_ttv = workflows[workflows["time_to_value_days"].notna()]
    avg_ttv = completed_with_ttv["time_to_value_days"].mean() if not completed_with_ttv.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Onboardings", total)
    c2.metric("Completed", completed)
    c3.metric("In Progress", in_progress)
    c4.metric("Avg Time-to-Value", f"{avg_ttv:.0f} days")

    st.markdown("---")

    # ---- Charts ----
    left, right = st.columns(2)

    with left:
        st.subheader("Onboarding Status Distribution")
        status_dist = workflows["status"].value_counts().reset_index()
        status_dist.columns = ["Status", "Count"]
        colours = {"completed": "#2ecc71", "in_progress": "#f1c40f", "pending": "#95a5a6"}
        fig = px.pie(
            status_dist, values="Count", names="Status",
            color="Status", color_discrete_map=colours,
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Time-to-Value Distribution")
        if not completed_with_ttv.empty:
            fig = px.histogram(
                completed_with_ttv, x="time_to_value_days", nbins=10,
                color_discrete_sequence=["#3498db"],
                labels={"time_to_value_days": "Days to Value"},
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No completed onboardings to show time-to-value.")

    # ---- Tasks breakdown ----
    st.subheader("Onboarding Task Progress")
    tasks = query_to_dataframe("""
        SELECT ot.*, o.customer_id, cu.company_name
        FROM onboarding_tasks ot
        JOIN onboarding o ON ot.onboarding_id = o.id
        JOIN customers cu ON o.customer_id = cu.id
    """)

    if not tasks.empty:
        left2, right2 = st.columns(2)

        with left2:
            task_status = tasks["status"].value_counts().reset_index()
            task_status.columns = ["Status", "Count"]
            task_colours = {
                "completed": "#2ecc71", "in_progress": "#f1c40f", "pending": "#95a5a6",
            }
            fig = px.pie(
                task_status, values="Count", names="Status",
                color="Status", color_discrete_map=task_colours,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

        with right2:
            task_by_cat = tasks.groupby(["category", "status"]).size().reset_index(name="count")
            fig = px.bar(
                task_by_cat, x="category", y="count", color="status",
                color_discrete_map=task_colours,
                barmode="stack",
                labels={"category": "Task Category", "count": "Count"},
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    # ---- Per-customer progress ----
    st.subheader("Customer Onboarding Progress")
    if not tasks.empty:
        customer_progress = tasks.groupby("company_name").apply(
            lambda g: round(g[g["status"] == "completed"].shape[0] / g.shape[0] * 100, 1)
        ).reset_index(name="completion_pct")
        customer_progress = customer_progress.sort_values("completion_pct", ascending=False)
        fig = px.bar(
            customer_progress, x="completion_pct", y="company_name",
            orientation="h", color="completion_pct",
            color_continuous_scale="RdYlGn", range_color=[0, 100],
            labels={"completion_pct": "Completion %", "company_name": ""},
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)

    # ---- Workflow details table ----
    st.subheader("All Onboarding Workflows")
    display_cols = [
        "company_name", "plan_type", "status", "started_at",
        "target_completion", "actual_completion", "time_to_value_days",
        "assigned_csm",
    ]
    st.dataframe(workflows[display_cols].sort_values("status"), use_container_width=True)
