# CyberSmart CX Support Operations Dashboard

A **Streamlit** web application with **SQLite** backend demonstrating customer experience (CX) support operations management for a cybersecurity platform. Built as a proof-of-concept for technical support and customer success workflows.

## Features

### 1. Technical Support Ticket Dashboard
- Track support tickets across **Windows, macOS, and mobile** platforms
- Priority-based queue management (critical/high/medium/low)
- SLA compliance monitoring with first-response time tracking
- Multi-channel support analytics (email, live chat, phone, video)

### 2. CRM & Customer Health Monitor
- Customer engagement and health score tracking
- Churn risk indicators with proactive retention alerts
- Monthly Recurring Revenue (MRR) analysis by plan type
- At-risk customer identification with actionable insights

### 3. Knowledge Base Analytics
- Article performance tracking (views, helpfulness votes)
- Search pattern analysis with zero-result gap detection
- Self-service resolution rate measurement
- Content coverage by OS type and category

### 4. CSAT / NPS Feedback Dashboard
- Customer Satisfaction (CSAT) score distribution and trends
- Net Promoter Score (NPS) gauge with category breakdown
- Agent performance comparison
- Feedback analysis by support channel

### 5. Cyber Essentials Certification Tracker
- CE and CE Plus certification status monitoring
- Five-control assessment progress (Firewalls, Secure Config, Access Control, Malware Protection, Patch Management)
- Control pass-rate analytics
- Audit timeline tracking with assessor details

### 6. Onboarding Workflow Manager
- New customer onboarding checklist tracking
- Task completion progress by category
- Time-to-value metrics for completed onboardings
- Per-customer progress visualisation

## Tech Stack

- **Frontend:** Streamlit, Plotly
- **Backend:** SQLite (auto-seeded with realistic sample data)
- **Language:** Python 3.10+

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

The database is automatically created and seeded with sample data on first run.

## Project Structure

```
cybersmart-cx-support-ops-poc/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── database/
│   ├── __init__.py
│   ├── models.py             # SQLite schema (9 tables)
│   └── seed_data.py          # Realistic sample data generator
├── pages/
│   ├── __init__.py
│   ├── ticket_dashboard.py   # Technical support ticket analytics
│   ├── customer_health.py    # CRM & customer health monitoring
│   ├── knowledge_base.py     # KB usage and content gap analysis
│   ├── satisfaction.py       # CSAT/NPS feedback dashboard
│   ├── certification.py      # Cyber Essentials certification tracker
│   └── onboarding.py         # Customer onboarding workflow manager
└── utils/
    ├── __init__.py
    └── helpers.py             # Shared query and formatting utilities
```

## Sample Data

The application seeds itself with realistic data including:
- **20 customers** across starter, standard, premium, and enterprise plans
- **30 support tickets** covering endpoint security, platform access, certification, and mobile app issues
- **15 knowledge base articles** with search query logs and helpfulness metrics
- **80 feedback responses** (CSAT and NPS) with sentiment-appropriate comments
- **14 Cyber Essentials certifications** with five-control assessment details
- **12 onboarding workflows** with 10-step task checklists

## Author

**Niveditha Cherukuri**
- LinkedIn: [linkedin.com/in/niveditha-cherukuri-8440033b5](https://www.linkedin.com/in/niveditha-cherukuri-8440033b5)
- GitHub: [github.com/nivedithac01](https://github.com/nivedithac01)
