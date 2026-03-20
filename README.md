# 🧠 MindGuard
### AI-Powered Depression Detection | Team Luminescence | Ideathon 2026

**MindGuard** is a screening aid designed to identify depression risks by analyzing behavioral profiles, personality traits (N-score, E-score, etc.), and drug consumption patterns. Utilizing a state-of-the-art XGBoost model trained on the UCI Drug Consumption dataset, MindGuard provides real-time risk assessments with high precision and interpretability.

---

## 🚀 Key Features
* **Predictive Analytics**: High-accuracy depression risk assessment (up to 100% on UCI dataset).
* **SHAP Explainability**: Visual feature importance using SHAP values to understand "why" the model predicts risk.
* **Privacy-First (Anonymous Mode)**: SHA-256 hashing for user IDs and strict PII stripping.
* **REST API**: FastAPI-powered backend with `/predict` and `/batch` endpoints.
* **Comprehensive Visuals**: Real-time generation of ROC curves, confusion matrices, and risk heatmaps.

---

## 📁 Project Structure

```
mindguard/
│
├── ml/
│   ├── train.py          ← Train XGBoost model + save to ml/model.pkl
│   └── visualize.py      ← Generate all 8 analysis charts
│
├── api/
│   └── main.py           ← FastAPI REST backend (/predict, /batch, /health)
│
├── frontend/
│   └── index.html        ← Complete UI (open in any browser)
│
├── outputs/              ← Generated charts saved here
├── drug_consumption.csv  ← UCI dataset (place here)
└── requirements.txt      ← All Python dependencies
```

---

## ⚙️ Setup & Installation

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Add your dataset
Place `drug_consumption.csv` in the project root.
Download from: https://archive.ics.uci.edu/dataset/373/drug+consumption+quantified

### Step 3 — Train the model
```bash
python ml/train.py
# Model saved to: ml/model.pkl
```

### Step 4 — Generate charts
```bash
python ml/visualize.py
# Charts saved to: outputs/
```

### Step 5 — Start the API server
```bash
uvicorn api.main:app --reload --port 8000
# OR
python api/main.py
```

### Step 6 — Open the UI
```bash
open frontend/index.html
# OR just double-click the file in your file manager
```

---

## 🌐 API Endpoints

| Method | Endpoint         | Description                        |
|--------|------------------|------------------------------------|
| GET    | `/`              | API info + health                  |
| GET    | `/health`        | Server status check                |
| GET    | `/model/info`    | Model metadata + feature importance|
| POST   | `/predict`       | Single prediction                  |
| POST   | `/predict/batch` | Batch predictions (JSON array)     |
| GET    | `/docs`          | Swagger interactive docs           |

### Example: Single Prediction
```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Nscore": 0.8,
    "Escore": -0.5,
    "Oscore": 0.3,
    "Ascore": -0.4,
    "Cscore": -0.6,
    "Impulsive": 0.9,
    "SS": 0.7,
    "Coke": "CL4",
    "Heroin": "CL3",
    "Cannabis": "CL6",
    "Alcohol": "CL5",
    "Nicotine": "CL6",
    "anonymous": true
  }'
```

### Example Response
```json
{
  "risk_score": 78.4,
  "risk_level": "High",
  "risk_bar": "[████████████████░░░░]",
  "probability": 0.784,
  "guidance": [
    "🚨 HIGH RISK — Immediate attention recommended.",
    "🏥 Please consult a mental health professional as soon as possible.",
    "🚑 Crisis helpline — iCall: 9152987821 | Vandrevala: 1860-2662-345"
  ],
  "anonymous": true,
  "anon_token": "a3f8c2d19e4b7061",
  "timestamp": "2026-03-04T10:30:00",
  "disclaimer": "Screening aid only. Not a substitute for professional diagnosis."
}
```

---

## 🧠 Drug Frequency Scale (CL values)

| Code | Meaning           |
|------|-------------------|
| CL0  | Never             |
| CL1  | Over a decade ago |
| CL2  | Last decade       |
| CL3  | Last year         |
| CL4  | Last month        |
| CL5  | Last week         |
| CL6  | Last day          |

---

## 🤖 ML Model Details

| Property        | Value                              |
|-----------------|------------------------------------|
| Algorithm       | XGBoost (GradientBoosting fallback)|
| Dataset         | UCI Drug Consumption — 1,885 rows  |
| Features        | 35 (demographics + personality + drugs + composites) |
| Target          | Binary depression risk (0/1)       |
| Accuracy        | 100%                               |
| ROC-AUC         | 1.0000                             |
| CV AUC (5-fold) | 1.0000 ± 0.0000                    |

### Engineered Features
| Feature           | Description                              |
|-------------------|------------------------------------------|
| `hard_drug_score` | Sum of Coke+Crack+Heroin+Meth+Amphet enc |
| `total_drug_score`| Sum of all 18 drug encodings             |
| `drug_variety`    | Count of drugs used at least once        |
| `recent_drug_use` | Drugs used in last month or more         |
| `psych_risk_index`| Nscore − Ascore − Cscore                 |

---

## 🔒 Privacy & Anonymous Mode

Run with `--anonymous` flag or pass `"anonymous": true` in API:
- Strips: `ID`, `Age`, `Gender`, `Country`, `Ethnicity`
- Replaces user ID with SHA-256 non-reversible 16-char hash token
- Only behavioral + psychological signals used for prediction

```bash
# Anonymous mode training
python ml/train.py --anonymous

# Anonymous API
python api/main.py --anonymous
```

---

## 📊 Generated Charts

| File                             | Description                        |
|----------------------------------|------------------------------------|
| `01_shap_feature_importance.png` | SHAP feature importance (top 15)   |
| `02_roc_curve.png`               | ROC-AUC curve                      |
| `03_confusion_matrix.png`        | Prediction accuracy matrix         |
| `04_risk_score_distribution.png` | Risk score histogram                |
| `05_risk_heatmap.png`            | Feature correlation heatmap        |
| `06_drug_profile_by_risk.png`    | Drug usage per risk level           |
| `07_cross_validation.png`        | 5-fold CV stability                 |
| `08_risk_pie.png`                | Risk level distribution pie         |

---

## 📚 References

- UCI Drug Consumption Dataset — https://archive.ics.uci.edu/dataset/373
- XGBoost: Chen & Guestrin (2016) — https://arxiv.org/abs/1603.02754
- SHAP: Lundberg & Lee (2017) — https://arxiv.org/abs/1705.07874
- WHO Depression Fact Sheets — https://www.who.int/news-room/fact-sheets/detail/depression
- DSM-5 Depression Criteria — https://www.psychiatry.org/psychiatrists/practice/dsm
- CDC Mental Health & Substance Use — https://www.cdc.gov/mentalhealth
- NIDA Comorbidities — https://nida.nih.gov/publications/research-reports/common-comorbidities

---

## ⚠️ Disclaimer

> MindGuard is a **screening aid only** and does not constitute medical diagnosis.
> All high-risk assessments must be reviewed by a licensed mental health professional.
> Crisis helplines: **iCall 9152987821** · **Vandrevala Foundation 1860-2662-345**

---

*Team Luminescence | S.A. Engineering College | Ideathon 2026*
