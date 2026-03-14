"""Knowledge Base Analytics — Article usage, search patterns, FAQ effectiveness, content gaps."""

import streamlit as st
import plotly.express as px
from utils.helpers import query_to_dataframe


def render():
    st.title("Knowledge Base Analytics")
    st.markdown(
        "Analyse article performance, search patterns, self-service resolution rates, "
        "and identify content gaps in the CyberSmart knowledge base."
    )

    articles = query_to_dataframe("SELECT * FROM kb_articles")
    searches = query_to_dataframe("SELECT * FROM kb_searches")

    if articles.empty:
        st.info("No knowledge base data available.")
        return

    # ---- KPI row ----
    total_articles = articles.shape[0]
    total_views = articles["view_count"].sum()
    total_helpful = articles["helpful_votes"].sum()
    total_unhelpful = articles["unhelpful_votes"].sum()
    helpfulness_rate = round(total_helpful / (total_helpful + total_unhelpful) * 100, 1) if (total_helpful + total_unhelpful) > 0 else 0

    total_searches = searches.shape[0]
    zero_result_searches = searches[searches["results_count"] == 0].shape[0]
    self_service_resolved = searches[searches["resolved_by_article"] == 1].shape[0]
    self_service_rate = round(self_service_resolved / total_searches * 100, 1) if total_searches > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Published Articles", total_articles)
    c2.metric("Total Views", f"{total_views:,}")
    c3.metric("Helpfulness Rate", f"{helpfulness_rate}%")
    c4.metric("Self-Service Rate", f"{self_service_rate}%")

    st.markdown("---")

    # ---- Charts ----
    left, right = st.columns(2)

    with left:
        st.subheader("Most Viewed Articles")
        top_articles = articles.nlargest(10, "view_count")
        fig = px.bar(
            top_articles, x="view_count", y="title", orientation="h",
            color="view_count", color_continuous_scale="Blues",
        )
        fig.update_layout(
            margin=dict(t=20, b=20, l=20, r=20),
            yaxis_title="", xaxis_title="Views",
            yaxis=dict(autorange="reversed"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Articles by Category")
        cat_dist = articles["category"].value_counts().reset_index()
        cat_dist.columns = ["Category", "Count"]
        fig = px.pie(
            cat_dist, values="Count", names="Category",
            color_discrete_sequence=px.colors.qualitative.Set3,
        )
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

    # ---- Search pattern analysis ----
    st.subheader("Search Pattern Analysis")
    left2, right2 = st.columns(2)

    with left2:
        st.markdown("**Top Search Terms**")
        search_terms = searches["search_term"].value_counts().reset_index()
        search_terms.columns = ["Search Term", "Count"]
        st.dataframe(search_terms.head(10), use_container_width=True)

    with right2:
        st.markdown("**Zero-Result Searches (Content Gaps)**")
        zero_results = searches[searches["results_count"] == 0]
        if not zero_results.empty:
            st.dataframe(
                zero_results[["search_term", "search_date"]].rename(
                    columns={"search_term": "Search Term", "search_date": "Date"}
                ),
                use_container_width=True,
            )
            st.warning(
                f"{zero_result_searches} searches returned zero results. "
                "Consider creating articles for these topics."
            )
        else:
            st.success("All searches returned at least one result.")

    # ---- Article helpfulness ----
    st.subheader("Article Helpfulness Breakdown")
    articles["helpfulness_pct"] = articles.apply(
        lambda r: round(
            r["helpful_votes"] / (r["helpful_votes"] + r["unhelpful_votes"]) * 100, 1
        )
        if (r["helpful_votes"] + r["unhelpful_votes"]) > 0
        else 0,
        axis=1,
    )
    fig = px.bar(
        articles.sort_values("helpfulness_pct"),
        x="helpfulness_pct", y="title", orientation="h",
        color="helpfulness_pct", color_continuous_scale="RdYlGn",
        labels={"helpfulness_pct": "Helpfulness %", "title": ""},
    )
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

    # ---- Articles by OS coverage ----
    st.subheader("Articles by OS Coverage")
    os_dist = articles["os_type"].fillna("Platform-agnostic").value_counts().reset_index()
    os_dist.columns = ["OS Type", "Count"]
    fig = px.pie(
        os_dist, values="Count", names="OS Type",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig, use_container_width=True)

    # ---- Full article table ----
    st.subheader("All Articles")
    display_cols = [
        "article_id", "title", "category", "os_type",
        "view_count", "helpful_votes", "unhelpful_votes",
        "helpfulness_pct", "status",
    ]
    st.dataframe(articles[display_cols].sort_values("view_count", ascending=False), use_container_width=True)
