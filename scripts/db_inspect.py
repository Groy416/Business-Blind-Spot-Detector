"""Inspect the Business Blind Spot Detector database (tables, row counts, companies, and sessions).

Usage:
    python scripts/db_inspect.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import func, select

from config.settings import settings
from database.connection import init_db, session_scope
from database.models import (
    AnalysisSession,
    AspectSentiment,
    BlindSpotResult,
    BusinessRecommendation,
    Company,
    CompanyCommunication,
    CompanyMessagingTheme,
    CustomerConversation,
    CustomerExpectation,
    DataSource,
    DetectedTopic,
    SentimentResult,
    TrendMetric,
)

MODELS = [
    ("companies", Company),
    ("data_sources", DataSource),
    ("customer_conversations", CustomerConversation),
    ("company_communications", CompanyCommunication),
    ("analysis_sessions", AnalysisSession),
    ("detected_topics", DetectedTopic),
    ("sentiment_results", SentimentResult),
    ("aspect_sentiments", AspectSentiment),
    ("customer_expectations", CustomerExpectation),
    ("company_messaging_themes", CompanyMessagingTheme),
    ("blind_spot_results", BlindSpotResult),
    ("trend_metrics", TrendMetric),
    ("business_recommendations", BusinessRecommendation),
]


def main() -> None:
    init_db()
    db_target = settings.database_url.split("@")[-1] if "@" in settings.database_url else settings.database_url
    print(f"Database: {db_target}\n")

    with session_scope() as db:
        print("=== Table Row Counts ===")
        for name, model in MODELS:
            count = db.scalar(select(func.count()).select_from(model)) or 0
            print(f"  {name:<26} {count}")

        companies = db.scalars(select(Company).order_by(Company.id)).all()
        print(f"\n=== Companies ({len(companies)}) ===")
        for c in companies:
            n_sources = db.scalar(select(func.count()).select_from(DataSource).where(DataSource.company_id == c.id)) or 0
            n_sessions = db.scalar(select(func.count()).select_from(AnalysisSession).where(AnalysisSession.company_id == c.id)) or 0
            print(f"  [{c.id}] {c.name} (industry={c.industry or 'n/a'}, datasets={n_sources}, sessions={n_sessions})")

        sessions = db.scalars(select(AnalysisSession).order_by(AnalysisSession.id.desc()).limit(5)).all()
        print(f"\n=== Recent Analysis Sessions ({len(sessions)}) ===")
        for s in sessions:
            print(
                f"  session={s.id} company_id={s.company_id} status={s.status} "
                f"progress={s.progress}% customer={s.n_customer} company={s.n_company}"
            )


if __name__ == "__main__":
    main()
