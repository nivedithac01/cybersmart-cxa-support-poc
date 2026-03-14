"""Cyber Essentials Certification Tracker — CE/CE+ status, audit progress, compliance milestones."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.helpers import query_to_dataframe


def render():
    st.title("Cyber Essentials Certification Tracker")
    st.markdown(
        "Monitor customer Cyber Essentials and CE Plus certification status, "
        "control assessment progress, and compliance milestones."
    )

    certs = query_to_dataframe("""
        SELECT c.*, cu.company_name, cu.plan_type, cu.devices_protected
        FROM certifications c
        JOIN customers cu ON c.customer_id = cu.id
    """)

    if certs.empty:
        st.info("No certification data available.")
        return

    # ---- KPI row ----
    total = certs.shape[0]
    completed = certs[certs["status"] == "completed"].shape[0]
    in_progress = certs[certs["status"] == "in_progress"].shape[0]
    expired = certs[certs["status"] == "expired"].shape[0]
    completion_rate = round(completed / total * 100, 1) if total else 0
    avg_controls = certs["controls_passed"].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Certifications", total)
    c2.metric("Completed", completed)
    c3.metric("In Progress", in_progress)
    c4.metric("Expired", expired, delta_color="inverse")
    c5.metric("Completion Rate", f"{completion_rate}%")

    st.markdown("---")

    # ---- Charts ----
    left, right = st.columns(2)

    with left:
        st.subheader("Certification Status")
        status_dist = certs["status"].value_counts().reset_index()
        status_dist.columns = ["Status", "Count"]
        colours = {
            "completed": "#2ecc71", "in_progress": "#f1c40f",
            "expired": "#e74c3c", "not_started": "#95a5a6",
        }
        fig = px.pie(
            status_dist, values="Count", names="Status",
            color="Status", color_discrete_map=colours,
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("CE vs CE Plus Distribution")
        type_dist = certs["certification_type"].value_counts().reset_index()
        type_dist.columns = ["Type", "Count"]
        fig = px.bar(
            type_dist, x="Type", y="Count", color="Type",
            color_discrete_sequence=["#3498db", "#9b59b6"],
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # ---- Controls progress ----
    st.subheader("Controls Assessment Progress")
    controls = query_to_dataframe("""
        SELECT cc.*, c.customer_id, cu.company_name
        FROM cert_controls cc
        JOIN certifications c ON cc.certification_id = c.id
        JOIN customers cu ON c.customer_id = cu.id
    """)

    if not controls.empty:
        left2, right2 = st.columns(2)

        with left2:
            ctrl_status = controls["status"].value_counts().reset_index()
            ctrl_status.columns = ["Status", "Count"]
            ctrl_colours = {
                "passed": "#2ecc71", "in_progress": "#f1c40f",
                "failed": "#e74c3c", "not_started": "#95a5a6",
            }
            fig = px.pie(
                ctrl_status, values="Count", names="Status",
                color="Status", color_discrete_map=ctrl_colours,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

        with right2:
            ctrl_by_name = controls.groupby(["control_name", "status"]).size().reset_index(name="count")
            fig = px.bar(
                ctrl_by_name, x="control_name", y="count", color="status",
                color_discrete_map=ctrl_colours,
                barmode="stack",
                labels={"control_name": "Control", "count": "Count"},
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    # ---- Controls pass rate by control name ----
    st.subheader("Control Pass Rate")
    if not controls.empty:
        pass_rate = controls.groupby("control_name").apply(
            lambda g: round(g[g["status"] == "passed"].shape[0] / g.shape[0] * 100, 1)
        ).reset_index(name="pass_rate_pct")
        fig = px.bar(
            pass_rate, x="control_name", y="pass_rate_pct",
            color="pass_rate_pct", color_continuous_scale="RdYlGn",
            range_color=[0, 100],
            labels={"control_name": "Control", "pass_rate_pct": "Pass Rate (%)"},
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    # ---- Certification table ----
    st.subheader("All Certifications")
    display_cols = [
        "company_name", "certification_type", "status",
        "controls_passed", "controls_total", "assessment_start",
        "assessment_due", "completed_date", "auditor",
    ]
    st.dataframe(certs[display_cols].sort_values("status"), use_container_width=True)
