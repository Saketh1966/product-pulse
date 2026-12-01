# System Architecture — ProductPulse
```text
Synthetic Product Telemetry + Feedback Corpus
        │
        ▼
Analytics & PM Engine (engine.py)
  ├── Funnel & Cohort Retention Aggregator
  ├── Frequentist A/B Significance & Power Calculator (scipy.stats)
  ├── RICE Feature Prioritizer & Roadmap Manager
  ├── Feedback Sentiment/Theme Classifier
  └── Grounded PRD Generator & AI Product Strategy Assistant
        │
        ▼
FastAPI + React/TypeScript PM & Analytics Workbench
```
