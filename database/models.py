"""SQLite database schema for CyberSmart CX Support Operations Dashboard."""

import sqlite3
import os

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "support_ops.db",
)


def get_connection():
    """Get a database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    """Create all database tables."""
    conn = get_connection()
    cursor = conn.cursor()

    # -- Technical Support Tickets --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            os_type TEXT NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            priority TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'open',
            channel TEXT DEFAULT 'email',
            assigned_to TEXT,
            requester TEXT,
            company_name TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT,
            resolved_at TEXT,
            sla_hours INTEGER DEFAULT 24,
            first_response_minutes INTEGER,
            resolution_notes TEXT
        )
    """)

    # -- Customers (CRM) --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            contact_name TEXT,
            contact_email TEXT,
            plan_type TEXT DEFAULT 'standard',
            subscription_start TEXT,
            subscription_end TEXT,
            mrr REAL DEFAULT 0.0,
            health_score INTEGER DEFAULT 80,
            engagement_score INTEGER DEFAULT 70,
            churn_risk TEXT DEFAULT 'low',
            last_login TEXT,
            devices_protected INTEGER DEFAULT 0,
            status TEXT DEFAULT 'active',
            account_manager TEXT,
            notes TEXT
        )
    """)

    # -- Knowledge Base Articles --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kb_articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT,
            os_type TEXT,
            content_summary TEXT,
            author TEXT,
            created_date TEXT,
            last_updated TEXT,
            view_count INTEGER DEFAULT 0,
            helpful_votes INTEGER DEFAULT 0,
            unhelpful_votes INTEGER DEFAULT 0,
            status TEXT DEFAULT 'published',
            avg_time_on_page_seconds INTEGER DEFAULT 0
        )
    """)

    # -- KB Search Queries --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kb_searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_term TEXT NOT NULL,
            results_count INTEGER DEFAULT 0,
            clicked_article_id TEXT,
            search_date TEXT,
            resolved_by_article INTEGER DEFAULT 0,
            FOREIGN KEY (clicked_article_id) REFERENCES kb_articles(article_id)
        )
    """)

    # -- CSAT / NPS Feedback --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT,
            customer_id INTEGER,
            feedback_type TEXT NOT NULL,
            score INTEGER NOT NULL,
            comment TEXT,
            channel TEXT,
            submitted_at TEXT NOT NULL,
            agent_name TEXT,
            FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id),
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # -- Cyber Essentials Certifications --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS certifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            certification_type TEXT NOT NULL,
            status TEXT DEFAULT 'in_progress',
            assessment_start TEXT,
            assessment_due TEXT,
            completed_date TEXT,
            controls_total INTEGER DEFAULT 5,
            controls_passed INTEGER DEFAULT 0,
            auditor TEXT,
            notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # -- Certification Controls --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cert_controls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            certification_id INTEGER,
            control_name TEXT NOT NULL,
            control_category TEXT,
            status TEXT DEFAULT 'not_started',
            evidence_uploaded INTEGER DEFAULT 0,
            reviewer_notes TEXT,
            last_reviewed TEXT,
            FOREIGN KEY (certification_id) REFERENCES certifications(id)
        )
    """)

    # -- Onboarding Workflows --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS onboarding (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            workflow_name TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            started_at TEXT,
            target_completion TEXT,
            actual_completion TEXT,
            assigned_csm TEXT,
            time_to_value_days INTEGER,
            notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # -- Onboarding Tasks --
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS onboarding_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            onboarding_id INTEGER,
            task_name TEXT NOT NULL,
            category TEXT,
            status TEXT DEFAULT 'pending',
            completed_date TEXT,
            assigned_to TEXT,
            notes TEXT,
            FOREIGN KEY (onboarding_id) REFERENCES onboarding(id)
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully.")
