"""Technical Support Ticket Dashboard — Track tickets by OS, priority, SLA, resolution time."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.helpers import query_to_dataframe, sla_status


def render():
    st.title("Technical Support Ticket Dashboard")
    st.markdown(
        "Monitor support tickets across Windows, macOS, and mobile platforms "
        "with SLA compliance and resolution-time analytics."
    )

    # ---- KPI row ----
    tix = query_to_dataframe("SELECT * FROM tickets")
    if tix.empty:
        st.info("No ticket data available.")
        return

    open_count = tix[tix["status"].isin(["open", "in_progress"])].shape[0]
    resolved_count = tix[tix["status"].isin(["resolved", "closed"])].shape[0]
    total = tix.shape[0]

    # SLA compliance
    tix["sla_result"] = tix.apply(
        lambda r: sla_status(r["created_at"], r["resolved_at"], r["sla_hours"]),
        axis=1,
    )
    sla_met = tix[tix["sla_result"].isin(["Met", "On Track"])].shape[0]
    sla_pct = round(sla_met / total * 100, 1) if total else 0

    # Avg first response
    avg_first_resp = tix["first_response_minutes"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Open Tickets", open_count, f"of {total} total")
    col2.metric("Resolved", resolved_count)
    col3.metric("SLA Compliance", f"{sla_pct}%")
    col4.metric("Avg First Response", f"{avg_first_resp:.0f} min")

    st.markdown("---")

    # ---- Charts ----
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
            "SELECT priority, COUNT(*) as count FROM tickets GROUP BY priority "
            "ORDER BY CASE priority "
            "WHEN 'critical' THEN 1 WHEN 'high' THEN 2 "
            "WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END"
        )
        if not pri_dist.empty:
            colours = {"critical": "#e74c3c", "high": "#e67e22", "medium": "#f1c40f", "low": "#2ecc71"}
            fig = px.bar(
                pri_dist, x="priority", y="count", color="priority",
                color_discrete_map=colours,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    left2, right2 = st.columns(2)

    with left2:
        st.subheader("Tickets by Category")
        cat_dist = query_to_dataframe(
            "SELECT category, COUNT(*) as count FROM tickets GROUP BY category ORDER BY count DESC"
        )
        if not cat_dist.empty:
            fig = px.bar(
                cat_dist, x="count", y="category", orientation="h",
                color="category", color_discrete_sequence=px.colors.qualitative.Pastel,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False, yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)

    with right2:
        st.subheader("Tickets by Channel")
        chan_dist = query_to_dataframe(
            "SELECT channel, COUNT(*) as count FROM tickets GROUP BY channel ORDER BY count DESC"
        )
        if not chan_dist.empty:
            fig = px.pie(
                chan_dist, values="count", names="channel",
                color_discrete_sequence=px.colors.qualitative.Bold,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig, use_container_width=True)

    # ---- SLA breakdown ----
    st.subheader("SLA Compliance Breakdown")
    sla_dist = tix["sla_result"].value_counts().reset_index()
    sla_dist.columns = ["SLA Status", "Count"]
    sla_colours = {"Met": "#2ecc71", "On Track": "#3498db", "At Risk": "#e67e22", "Breached": "#e74c3c"}
    fig = px.bar(
        sla_dist, x="SLA Status", y="Count", color="SLA Status",
        color_discrete_map=sla_colours,
    )
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    # ---- Recent tickets table ----
    st.subheader("Recent Tickets")
    display_cols = [
        "ticket_id", "title", "os_type", "priority", "status",
        "channel", "assigned_to", "company_name", "created_at",
    ]
    st.dataframe(tix[display_cols].sort_values("created_at", ascending=False).head(15), use_container_width=True)
