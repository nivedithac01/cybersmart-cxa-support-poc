"""Realistic sample data for CyberSmart CX Support Operations Dashboard."""

import os
import sys
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.models import get_connection

random.seed(42)

# --------------------------------------------------------------------------- #
#  Helper
# --------------------------------------------------------------------------- #

def _rand_date(start_days_ago=180, end_days_ago=0):
    """Return a random date string between start_days_ago and end_days_ago."""
    delta = random.randint(end_days_ago, start_days_ago)
    return (datetime.now() - timedelta(days=delta)).strftime("%Y-%m-%d")


def _rand_datetime(start_days_ago=90, end_days_ago=0):
    """Return a random datetime string."""
    delta_days = random.randint(end_days_ago, start_days_ago)
    delta_hours = random.randint(0, 23)
    delta_mins = random.randint(0, 59)
    dt = datetime.now() - timedelta(days=delta_days, hours=delta_hours, minutes=delta_mins)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


# --------------------------------------------------------------------------- #
#  Seed: Customers
# --------------------------------------------------------------------------- #

COMPANIES = [
    ("Apex Consulting Ltd", "James Morgan", "james@apexconsulting.co.uk", "premium", 450.0, 92, 88, "low", 42),
    ("BrightPath Education", "Sarah Chen", "sarah@brightpath.edu", "standard", 120.0, 78, 65, "medium", 18),
    ("Castle & Crown Solicitors", "David Hughes", "david@castlecrown.co.uk", "premium", 680.0, 95, 91, "low", 65),
    ("Delta Manufacturing", "Linda Roberts", "linda@deltamfg.co.uk", "enterprise", 1200.0, 85, 72, "low", 120),
    ("Echo Financial Services", "Mark Thompson", "mark@echofinancial.co.uk", "enterprise", 2100.0, 88, 80, "low", 250),
    ("Foxglove Healthcare", "Amy Patel", "amy@foxglovehc.co.uk", "standard", 90.0, 55, 40, "high", 12),
    ("Greenfield Architects", "Tom Wilson", "tom@greenfield.co.uk", "starter", 45.0, 70, 58, "medium", 8),
    ("Harbour IT Solutions", "Nina Kaur", "nina@harbourit.co.uk", "premium", 520.0, 82, 75, "low", 55),
    ("Ironbridge Logistics", "Paul Brown", "paul@ironbridge.co.uk", "standard", 150.0, 60, 48, "high", 22),
    ("Jupiter Media Group", "Claire Davis", "claire@jupitermedia.co.uk", "standard", 110.0, 73, 62, "medium", 15),
    ("Kestrel Engineering", "Ben O'Connor", "ben@kestreleng.co.uk", "premium", 390.0, 90, 85, "low", 38),
    ("Lighthouse Retail", "Emma Scott", "emma@lighthouseretail.co.uk", "starter", 55.0, 45, 35, "high", 10),
    ("Meridian Property Group", "Oliver Grant", "oliver@meridianpg.co.uk", "standard", 130.0, 76, 68, "medium", 20),
    ("Northstar Recruitment", "Hannah Lewis", "hannah@northstar.co.uk", "standard", 100.0, 68, 55, "medium", 14),
    ("Oakwood Dental Practice", "Dr. Priya Sharma", "priya@oakwooddental.co.uk", "starter", 45.0, 80, 70, "low", 6),
    ("Pinnacle Sports Academy", "Ryan Edwards", "ryan@pinnaclesports.co.uk", "standard", 95.0, 42, 30, "high", 11),
    ("Quantum Analytics", "Sophia Taylor", "sophia@quantumanalytics.co.uk", "premium", 750.0, 91, 87, "low", 80),
    ("Redwood Construction", "Jack Murphy", "jack@redwoodconstruction.co.uk", "standard", 140.0, 65, 52, "medium", 25),
    ("Sterling Accountants", "Margaret White", "margaret@sterlingacc.co.uk", "premium", 480.0, 87, 78, "low", 35),
    ("Titan Cybersecurity", "Alex Fernandez", "alex@titancyber.co.uk", "enterprise", 1800.0, 94, 90, "low", 180),
]

AGENTS = ["Niveditha C.", "Sophie R.", "Liam K.", "Rachel D.", "Amir H."]
CSMS = ["Niveditha C.", "Sophie R.", "Liam K."]


def seed_customers():
    conn = get_connection()
    c = conn.cursor()
    for co in COMPANIES:
        name, contact, email, plan, mrr, health, engagement, churn, devices = co
        c.execute(
            """INSERT INTO customers
               (company_name, contact_name, contact_email, plan_type,
                subscription_start, subscription_end, mrr, health_score,
                engagement_score, churn_risk, last_login, devices_protected,
                status, account_manager)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                name, contact, email, plan,
                _rand_date(365, 180),
                _rand_date(-30, -365),
                mrr, health, engagement, churn,
                _rand_date(14, 0),
                devices, "active",
                random.choice(CSMS),
            ),
        )
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------- #
#  Seed: Tickets
# --------------------------------------------------------------------------- #

TICKET_TEMPLATES = [
    ("Windows Defender not updating", "Windows", "endpoint_security", "antivirus", "high"),
    ("macOS Gatekeeper blocking CyberSmart agent", "macOS", "endpoint_security", "agent_install", "high"),
    ("Android CyberSmart app crash on launch", "Mobile", "mobile_app", "crash", "medium"),
    ("Cannot access CyberSmart dashboard", "Windows", "platform_access", "login", "high"),
    ("MFA setup not receiving SMS codes", "macOS", "platform_access", "mfa", "medium"),
    ("CE questionnaire submission error", "Windows", "certification", "form_error", "high"),
    ("How to add new users to organisation", "Windows", "account_mgmt", "user_admin", "low"),
    ("Device scan not completing on macOS 14", "macOS", "endpoint_security", "scan_failure", "medium"),
    ("iOS MDM profile installation guidance", "Mobile", "mobile_app", "mdm", "low"),
    ("Firewall rule configuration assistance", "Windows", "endpoint_security", "firewall", "medium"),
    ("Password policy not applying to endpoints", "Windows", "endpoint_security", "policy", "high"),
    ("Dashboard reporting incorrect device count", "macOS", "platform_access", "reporting", "medium"),
    ("Bulk user import CSV format query", "Windows", "account_mgmt", "import", "low"),
    ("CE Plus audit evidence upload failing", "Windows", "certification", "upload_error", "high"),
    ("VPN split-tunnel configuration for agent", "macOS", "endpoint_security", "vpn", "medium"),
    ("Slack integration webhook not firing", "Windows", "integrations", "webhook", "low"),
    ("API key rotation request", "Windows", "account_mgmt", "api_key", "medium"),
    ("Android device not appearing in inventory", "Mobile", "mobile_app", "enrolment", "medium"),
    ("SSO SAML configuration for Okta", "Windows", "platform_access", "sso", "high"),
    ("Compliance report export to PDF not working", "macOS", "certification", "export", "medium"),
    ("Browser extension blocking legitimate sites", "Windows", "endpoint_security", "browser_ext", "low"),
    ("Renewal quote request for enterprise plan", "Windows", "billing", "renewal", "medium"),
    ("macOS Ventura compatibility question", "macOS", "endpoint_security", "compatibility", "low"),
    ("CyberSmart agent high CPU usage", "Windows", "endpoint_security", "performance", "high"),
    ("Live chat - new customer demo walkthrough", "Windows", "onboarding", "demo", "low"),
    ("Phone support - CE scope definition", "macOS", "certification", "scope", "medium"),
    ("Video call - security posture review", "Windows", "account_mgmt", "review", "low"),
    ("Email bounce-back on invitation emails", "Windows", "platform_access", "email", "medium"),
    ("Endpoint patching status not syncing", "Windows", "endpoint_security", "patching", "high"),
    ("Customer requesting data export (GDPR)", "macOS", "account_mgmt", "gdpr", "high"),
]

CHANNELS = ["email", "live_chat", "phone", "video_call"]
STATUSES = ["open", "in_progress", "resolved", "closed"]
PRIORITIES = ["low", "medium", "high", "critical"]


def seed_tickets():
    conn = get_connection()
    c = conn.cursor()
    for i, tpl in enumerate(TICKET_TEMPLATES):
        title, os_type, category, subcat, priority = tpl
        created = _rand_datetime(60, 0)
        status = random.choice(STATUSES)
        resolved = None
        first_resp = random.randint(5, 120)
        if status in ("resolved", "closed"):
            created_dt = datetime.strptime(created, "%Y-%m-%d %H:%M:%S")
            resolved_dt = created_dt + timedelta(hours=random.randint(1, 48))
            resolved = resolved_dt.strftime("%Y-%m-%d %H:%M:%S")
        company = random.choice(COMPANIES)[0]
        sla = 4 if priority in ("high", "critical") else 24
        c.execute(
            """INSERT INTO tickets
               (ticket_id, title, description, os_type, category, subcategory,
                priority, status, channel, assigned_to, requester, company_name,
                created_at, resolved_at, sla_hours, first_response_minutes)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                f"CS-{1001 + i}",
                title,
                f"Customer reported: {title.lower()}",
                os_type,
                category,
                subcat,
                priority,
                status,
                random.choice(CHANNELS),
                random.choice(AGENTS),
                company,
                created,
                resolved,
                sla,
                first_resp,
            ),
        )
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------- #
#  Seed: Knowledge Base
# --------------------------------------------------------------------------- #

KB_ARTICLES = [
    ("KB-001", "Getting Started with CyberSmart Agent (Windows)", "getting_started", "installation", "Windows", 1420, 185, 8),
    ("KB-002", "Getting Started with CyberSmart Agent (macOS)", "getting_started", "installation", "macOS", 1180, 162, 12),
    ("KB-003", "Setting Up MFA for Your Organisation", "platform_access", "security", None, 890, 120, 5),
    ("KB-004", "Understanding Cyber Essentials Controls", "certification", "overview", None, 2100, 210, 15),
    ("KB-005", "Preparing for CE Plus Technical Audit", "certification", "audit_prep", None, 1650, 195, 22),
    ("KB-006", "Managing Endpoint Firewall Rules", "endpoint_security", "configuration", "Windows", 720, 88, 6),
    ("KB-007", "iOS and Android Device Enrolment", "mobile_app", "setup", "Mobile", 560, 72, 9),
    ("KB-008", "SSO Integration Guide (Okta/Azure AD)", "platform_access", "integrations", None, 480, 65, 4),
    ("KB-009", "Troubleshooting Agent Installation Failures", "endpoint_security", "troubleshooting", "Windows", 1340, 145, 18),
    ("KB-010", "Interpreting Your Compliance Dashboard", "certification", "reporting", None, 980, 110, 7),
    ("KB-011", "Managing User Roles and Permissions", "account_mgmt", "administration", None, 410, 55, 3),
    ("KB-012", "API Documentation and Authentication", "integrations", "developer", None, 320, 42, 2),
    ("KB-013", "Patching Policy Best Practices", "endpoint_security", "patching", "Windows", 870, 98, 11),
    ("KB-014", "macOS Ventura Compatibility Notes", "endpoint_security", "compatibility", "macOS", 290, 38, 14),
    ("KB-015", "Data Export and GDPR Compliance", "account_mgmt", "compliance", None, 650, 78, 5),
]

KB_SEARCHES = [
    ("install agent windows", 3, "KB-001", 1),
    ("mfa setup", 2, "KB-003", 1),
    ("cyber essentials checklist", 4, "KB-004", 1),
    ("firewall rules", 2, "KB-006", 1),
    ("agent not installing", 3, "KB-009", 1),
    ("macos compatibility", 1, "KB-014", 1),
    ("api key", 1, "KB-012", 0),
    ("sso okta", 1, "KB-008", 1),
    ("device enrollment ios", 2, "KB-007", 1),
    ("compliance report", 2, "KB-010", 0),
    ("patch management", 1, "KB-013", 1),
    ("gdpr export", 1, "KB-015", 1),
    ("agent high cpu", 0, None, 0),
    ("vpn split tunnel", 0, None, 0),
    ("browser extension whitelist", 0, None, 0),
    ("billing renewal", 0, None, 0),
    ("slack webhook setup", 0, None, 0),
    ("password policy", 1, "KB-013", 0),
    ("add users bulk", 1, "KB-011", 1),
    ("ce plus audit evidence", 2, "KB-005", 1),
]


def seed_kb():
    conn = get_connection()
    c = conn.cursor()
    for art in KB_ARTICLES:
        aid, title, cat, subcat, os_type, views, helpful, unhelpful = art
        c.execute(
            """INSERT INTO kb_articles
               (article_id, title, category, subcategory, os_type,
                content_summary, author, created_date, last_updated,
                view_count, helpful_votes, unhelpful_votes, status,
                avg_time_on_page_seconds)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                aid, title, cat, subcat, os_type,
                f"Comprehensive guide on {title.lower()}",
                random.choice(AGENTS),
                _rand_date(365, 90),
                _rand_date(60, 0),
                views, helpful, unhelpful,
                "published",
                random.randint(60, 300),
            ),
        )
    for s in KB_SEARCHES:
        term, results, clicked, resolved = s
        c.execute(
            """INSERT INTO kb_searches
               (search_term, results_count, clicked_article_id, search_date,
                resolved_by_article)
               VALUES (?,?,?,?,?)""",
            (term, results, clicked, _rand_date(30, 0), resolved),
        )
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------- #
#  Seed: CSAT / NPS Feedback
# --------------------------------------------------------------------------- #

FEEDBACK_COMMENTS = {
    "promoter": [
        "Excellent support, resolved my issue quickly!",
        "Very knowledgeable agent, great walkthrough.",
        "CyberSmart makes cybersecurity so easy for our team.",
        "Fantastic onboarding experience, very smooth.",
        "Love the dashboard, very intuitive.",
    ],
    "passive": [
        "Good service but took a while to get a response.",
        "The agent was helpful but the process was complex.",
        "Decent experience overall.",
    ],
    "detractor": [
        "Waited too long for a callback.",
        "Issue was not fully resolved on first contact.",
        "Documentation could be clearer.",
    ],
}


def seed_feedback():
    conn = get_connection()
    c = conn.cursor()
    for _ in range(80):
        feedback_type = random.choice(["csat", "nps"])
        if feedback_type == "csat":
            score = random.choices([1, 2, 3, 4, 5], weights=[3, 5, 10, 30, 52])[0]
        else:
            score = random.choices(
                list(range(0, 11)),
                weights=[2, 1, 1, 2, 3, 5, 8, 12, 15, 25, 26],
            )[0]
        if score >= 9 or (feedback_type == "csat" and score >= 5):
            bucket = "promoter"
        elif score >= 7 or (feedback_type == "csat" and score >= 4):
            bucket = "passive"
        else:
            bucket = "detractor"
        c.execute(
            """INSERT INTO feedback
               (ticket_id, customer_id, feedback_type, score, comment,
                channel, submitted_at, agent_name)
               VALUES (?,?,?,?,?,?,?,?)""",
            (
                f"CS-{random.randint(1001, 1030)}",
                random.randint(1, len(COMPANIES)),
                feedback_type,
                score,
                random.choice(FEEDBACK_COMMENTS[bucket]),
                random.choice(CHANNELS),
                _rand_datetime(90, 0),
                random.choice(AGENTS),
            ),
        )
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------- #
#  Seed: Certifications
# --------------------------------------------------------------------------- #

CE_CONTROLS = [
    ("Firewalls", "boundary_firewalls"),
    ("Secure Configuration", "secure_config"),
    ("Access Control", "access_control"),
    ("Malware Protection", "malware_protection"),
    ("Patch Management", "patch_management"),
]


def seed_certifications():
    conn = get_connection()
    c = conn.cursor()
    for cust_id in range(1, len(COMPANIES) + 1):
        if random.random() < 0.7:  # 70% of customers pursue certification
            cert_type = random.choice(["Cyber Essentials", "Cyber Essentials Plus"])
            status = random.choice(["in_progress", "completed", "expired", "not_started"])
            controls_passed = random.randint(0, 5) if status != "completed" else 5
            completed = _rand_date(60, 0) if status == "completed" else None
            c.execute(
                """INSERT INTO certifications
                   (customer_id, certification_type, status, assessment_start,
                    assessment_due, completed_date, controls_total, controls_passed,
                    auditor, notes)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (
                    cust_id, cert_type, status,
                    _rand_date(120, 30),
                    _rand_date(-1, -90),
                    completed,
                    5, controls_passed,
                    random.choice(["IASME Assessor", "Blockmark IT", "CyberSmart Auto"]),
                    f"{'Auto-assessed' if cert_type == 'Cyber Essentials' else 'Requires technical audit'}",
                ),
            )
            cert_id = c.lastrowid
            for ctrl_name, ctrl_cat in CE_CONTROLS:
                ctrl_status = random.choice(["passed", "in_progress", "failed", "not_started"])
                if status == "completed":
                    ctrl_status = "passed"
                c.execute(
                    """INSERT INTO cert_controls
                       (certification_id, control_name, control_category,
                        status, evidence_uploaded, reviewer_notes, last_reviewed)
                       VALUES (?,?,?,?,?,?,?)""",
                    (
                        cert_id, ctrl_name, ctrl_cat, ctrl_status,
                        1 if ctrl_status == "passed" else random.randint(0, 1),
                        f"Review notes for {ctrl_name}",
                        _rand_date(30, 0) if ctrl_status != "not_started" else None,
                    ),
                )
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------- #
#  Seed: Onboarding Workflows
# --------------------------------------------------------------------------- #

ONBOARDING_TASKS = [
    ("Welcome call with CSM", "kickoff"),
    ("Send platform credentials", "access"),
    ("Install CyberSmart agent on all endpoints", "deployment"),
    ("Configure firewall policies", "configuration"),
    ("Set up user roles and permissions", "access"),
    ("Enable MFA for all admin users", "security"),
    ("Run initial vulnerability scan", "assessment"),
    ("Review compliance dashboard", "training"),
    ("Schedule CE readiness check", "certification"),
    ("Customer signs off onboarding", "completion"),
]


def seed_onboarding():
    conn = get_connection()
    c = conn.cursor()
    for cust_id in random.sample(range(1, len(COMPANIES) + 1), 12):
        status = random.choice(["pending", "in_progress", "completed"])
        started = _rand_date(60, 10)
        target = _rand_date(-5, -30)
        actual = _rand_date(5, 0) if status == "completed" else None
        ttv = random.randint(7, 30) if status == "completed" else None
        c.execute(
            """INSERT INTO onboarding
               (customer_id, workflow_name, status, started_at,
                target_completion, actual_completion, assigned_csm,
                time_to_value_days, notes)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                cust_id,
                "New Customer Onboarding",
                status,
                started,
                target,
                actual,
                random.choice(CSMS),
                ttv,
                "Standard onboarding workflow",
            ),
        )
        ob_id = c.lastrowid
        for task_name, task_cat in ONBOARDING_TASKS:
            if status == "completed":
                t_status = "completed"
            elif status == "in_progress":
                t_status = random.choice(["completed", "in_progress", "pending"])
            else:
                t_status = "pending"
            c.execute(
                """INSERT INTO onboarding_tasks
                   (onboarding_id, task_name, category, status,
                    completed_date, assigned_to, notes)
                   VALUES (?,?,?,?,?,?,?)""",
                (
                    ob_id, task_name, task_cat, t_status,
                    _rand_date(10, 0) if t_status == "completed" else None,
                    random.choice(AGENTS),
                    None,
                ),
            )
    conn.commit()
    conn.close()


# --------------------------------------------------------------------------- #
#  Master seeder
# --------------------------------------------------------------------------- #

def seed_all():
    """Seed all tables with sample data."""
    seed_customers()
    seed_tickets()
    seed_kb()
    seed_feedback()
    seed_certifications()
    seed_onboarding()


if __name__ == "__main__":
    from database.models import create_tables
    create_tables()
    seed_all()
    print("Database seeded successfully.")
