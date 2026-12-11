# Database Schema & Entity Relationship Reference

The Business Blind Spot Detector uses **SQLAlchemy 2** (`database/models.py`) with dual support for **SQLite** (default zero-setup local mode, with `PRAGMA foreign_keys=ON` and `WAL` journal mode) and **PostgreSQL** (production / Docker Compose via `DATABASE_URL`).

## Key Design Principles

1. **Strict Company Isolation**: Every `DataSource`, `CustomerConversation`, `CompanyCommunication`, and `AnalysisSession` belongs to exactly one `Company` via `company_id` foreign keys with `ondelete="CASCADE"`.
2. **Reproducible Evidence Storage**: All ML outputs hang off `AnalysisSession` (`session_id` FK with `CASCADE`), storing `keywords`, `representative_docs`, `evidence_quotes`, `closest_company_messages`, and `scoring_config` in `JSON` columns so any dashboard score can be audited and re-scored deterministically without re-running NLP.
3. **Cross-Dialect Migrations**: Pre-generated SQL DDL scripts live in `database/migrations/` for both SQLite (`001_initial_schema.sqlite.sql`) and PostgreSQL (`001_initial_schema.postgresql.sql`).

## Entity Relationship Diagram

```mermaid
erDiagram
    companies ||--o{ data_sources : owns
    companies ||--o{ analysis_sessions : runs
    data_sources ||--o{ customer_conversations : contains
    data_sources ||--o{ company_communications : contains
    analysis_sessions ||--o{ detected_topics : produces
    analysis_sessions ||--o{ sentiment_results : produces
    analysis_sessions ||--o{ aspect_sentiments : produces
    analysis_sessions ||--o{ customer_expectations : produces
    analysis_sessions ||--o{ company_messaging_themes : produces
    analysis_sessions ||--o{ blind_spot_results : produces
    analysis_sessions ||--o{ trend_metrics : produces
    analysis_sessions ||--o{ business_recommendations : produces
```

## Table Summary (12 Tables)

| # | Table | Model Class | Purpose |
|---|---|---|---|
| 1 | `companies` | `Company` | Tenant root (`name`, `industry`, `description`) |
| 2 | `data_sources` | `DataSource` | Uploaded CSV/Excel/TXT, URL, manual, or sample batches |
| 3 | `customer_conversations` | `CustomerConversation` | Raw customer feedback (`text`, `source`, `date`, `rating`) |
| 4 | `company_communications` | `CompanyCommunication` | Raw company messaging (`text`, `source`, `date`, `category`) |
| 5 | `analysis_sessions` | `AnalysisSession` | Background job state (`status`, `progress`, `overview`, `meta`) |
| 6 | `detected_topics` | `DetectedTopic` | BERTopic/KMeans topics, shares, sentiment, importance |
| 7 | `sentiment_results` | `SentimentResult` | Document-level VADER / transformer sentiment |
| 8 | `aspect_sentiments` | `AspectSentiment` | Clause-level topic sentiment and explicit request flags |
| 9 | `customer_expectations` | `CustomerExpectation` | Observed and inferred customer needs per topic |
| 10 | `company_messaging_themes` | `CompanyMessagingTheme` | Themes extracted from company communications |
| 11 | `blind_spot_results` | `BlindSpotResult` | Ranked blind spots with score, gap, trend, and evidence |
| 12 | `trend_metrics` | `TrendMetric` | Time-series, spikes, and emerging issue summaries |
| 13* | `business_recommendations` | `BusinessRecommendation` | Actionable recommendations by category and priority |
