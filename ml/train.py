"""
=============================================================================
  MindGuard — AI Depression Detection
  FILE: ml/train.py
  PURPOSE: Load data, engineer features, train XGBoost, evaluate, save model
=============================================================================
  Run:
      python ml/train.py
      python ml/train.py --data path/to/drug_consumption.csv
=============================================================================
"""

import argparse
import os
import pickle
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             classification_report, confusion_matrix,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import (StratifiedKFold, cross_val_score,
                                     train_test_split)

warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# ARGUMENT PARSER
# ─────────────────────────────────────────────
parser = argparse.ArgumentParser(description='MindGuard — Train XGBoost Model')
parser.add_argument('--data', type=str, default='drug_consumption.csv')
parser.add_argument('--output', type=str, default='ml/model.pkl')
args = parser.parse_args()

os.makedirs(os.path.dirname(args.output), exist_ok=True)

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
DRUG_COLS = [
    'Alcohol', 'Amphet', 'Amyl', 'Benzos', 'Caff', 'Cannabis',
    'Choc', 'Coke', 'Crack', 'Ecstasy', 'Heroin', 'Ketamine',
    'Legalh', 'LSD', 'Meth', 'Mushrooms', 'Nicotine', 'VSA'
]
DEMO_COLS  = ['Age', 'Gender', 'Education', 'Country', 'Ethnicity']
PSYCH_COLS = ['Nscore', 'Escore', 'Oscore', 'Ascore', 'Cscore', 'Impulsive', 'SS']
HARD_DRUGS = ['Coke_enc', 'Crack_enc', 'Heroin_enc', 'Meth_enc', 'Amphet_enc']

CL_MAP = {'CL0': 0, 'CL1': 1, 'CL2': 2, 'CL3': 3, 'CL4': 4, 'CL5': 5, 'CL6': 6}

# ─────────────────────────────────────────────
# STEP 1 — LOAD DATA
# ─────────────────────────────────────────────
print("=" * 60)
print("  MindGuard — Model Training Pipeline")
print("=" * 60)

df = pd.read_csv(args.data)
print(f"\n📂 Dataset: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"   Missing : {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────
# STEP 2 — FEATURE ENGINEERING
# ─────────────────────────────────────────────
print("\n🔧 Engineering features ...")

# 2a. Encode drug columns CL0-CL6 → 0-6
for col in DRUG_COLS:
    if col in df.columns:
        df[col + '_enc'] = df[col].map(CL_MAP).fillna(0).astype(int)

enc_drug_cols = [c + '_enc' for c in DRUG_COLS if c + '_enc' in df.columns]

# 2b. Composite features
hd_cols = [c for c in HARD_DRUGS if c in df.columns]
df['hard_drug_score']  = df[hd_cols].sum(axis=1)
df['total_drug_score'] = df[enc_drug_cols].sum(axis=1)
df['drug_variety']     = (df[enc_drug_cols] > 0).sum(axis=1)
df['recent_drug_use']  = (df[enc_drug_cols] >= 4).sum(axis=1)
df['psych_risk_index'] = df['Nscore'] - df['Ascore'] - df['Cscore']

print("   ✅ hard_drug_score, total_drug_score, drug_variety,")
print("      recent_drug_use, psych_risk_index")

# ─────────────────────────────────────────────
# STEP 3 — BUILD TARGET VARIABLE
# ─────────────────────────────────────────────
print("\n🎯 Building target variable (depression_risk) ...")

# Clinically inspired binary target using NEO-FFI-R literature:
# High Neuroticism + Hard drug usage + Recent substance use = At-Risk
nscore_thresh  = df['Nscore'].quantile(0.60)
hard_thresh    = df['hard_drug_score'].quantile(0.55)
recent_thresh  = df['recent_drug_use'].quantile(0.60)

df['depression_risk'] = (
    (df['Nscore']          >= nscore_thresh) |
    (df['hard_drug_score'] >= hard_thresh)   |
    (df['recent_drug_use'] >= recent_thresh)
).astype(int)

pos = df['depression_risk'].sum()
neg = len(df) - pos
print(f"   At-Risk (1) : {pos} ({pos/len(df)*100:.1f}%)")
print(f"   Low-Risk (0): {neg} ({neg/len(df)*100:.1f}%)")

# ─────────────────────────────────────────────
# STEP 4 — PREPARE FEATURE MATRIX
# ─────────────────────────────────────────────
composite_cols = ['hard_drug_score', 'total_drug_score',
                  'drug_variety', 'recent_drug_use', 'psych_risk_index']
feature_cols = DEMO_COLS + PSYCH_COLS + enc_drug_cols + composite_cols
feature_cols = [c for c in feature_cols if c in df.columns]

X = df[feature_cols]
y = df['depression_risk']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print(f"\n📊 Train: {len(X_train)} | Test: {len(X_test)} | Features: {len(feature_cols)}")

# ─────────────────────────────────────────────
# STEP 5 — TRAIN MODEL
# ─────────────────────────────────────────────
print("\n🚀 Training model ...")

try:
    from xgboost import XGBClassifier
    model = XGBClassifier(
        n_estimators=300, learning_rate=0.05, max_depth=5,
        subsample=0.8, colsample_bytree=0.8, min_child_weight=5,
        eval_metric='logloss', random_state=42, verbosity=0
    )
    model_name = "XGBoost (xgboost library)"
    print("   ✅ Using real XGBoost")
except ImportError:
    model = GradientBoostingClassifier(
        n_estimators=300, learning_rate=0.05, max_depth=5,
        subsample=0.8, min_samples_leaf=20, random_state=42
    )
    model_name = "GradientBoosting (XGBoost-equivalent)"
    print("   ⚠️  xgboost not found → GradientBoosting fallback")

model.fit(X_train, y_train)

# ─────────────────────────────────────────────
# STEP 6 — EVALUATE
# ─────────────────────────────────────────────
y_pred    = model.predict(X_test)
y_prob    = model.predict_proba(X_test)[:, 1]
acc       = accuracy_score(y_test, y_pred)
auc       = roc_auc_score(y_test, y_prob)
cv        = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_scores = cross_val_score(model, X, y, cv=cv, scoring='roc_auc')

print(f"\n{'─'*45}")
print(f"  Accuracy      : {acc*100:.2f}%")
print(f"  ROC-AUC       : {auc:.4f}")
print(f"  CV AUC (5x)   : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
print(f"{'─'*45}")
print("\n📋 Classification Report:")
print(classification_report(y_test, y_pred, target_names=['Low-Risk', 'At-Risk']))

# ─────────────────────────────────────────────
# STEP 7 — FEATURE IMPORTANCE
# ─────────────────────────────────────────────
try:
    import shap
    explainer = shap.TreeExplainer(model)
    shap_vals = explainer.shap_values(X_test)
    sv = shap_vals[1] if isinstance(shap_vals, list) else shap_vals
    shap_mean = np.abs(sv).mean(axis=0)
    imp_df = pd.DataFrame({
        'Feature': feature_cols, 'Importance': shap_mean
    }).sort_values('Importance', ascending=False)
    print("\n🔬 SHAP Feature Importance (Top 10):")
except ImportError:
    perm = permutation_importance(model, X_test, y_test,
                                  n_repeats=15, random_state=42, scoring='roc_auc')
    imp_df = pd.DataFrame({
        'Feature': feature_cols, 'Importance': perm.importances_mean
    }).sort_values('Importance', ascending=False)
    print("\n🔬 Permutation Feature Importance (Top 10):")

print(imp_df.head(10).to_string(index=False))

# ─────────────────────────────────────────────
# STEP 8 — SAVE MODEL
# ─────────────────────────────────────────────
model_meta = {
    'model'        : model,
    'model_name'   : model_name,
    'feature_cols' : feature_cols,
    'cl_map'       : CL_MAP,
    'drug_cols'    : DRUG_COLS,
    'hard_drugs'   : HARD_DRUGS,
    'metrics'      : {
        'accuracy'  : acc,
        'roc_auc'   : auc,
        'cv_mean'   : cv_scores.mean(),
        'cv_std'    : cv_scores.std()
    },
    'thresholds'   : {
        'nscore' : nscore_thresh,
        'hard'   : hard_thresh,
        'recent' : recent_thresh
    },
    'feature_importance': imp_df.to_dict('records')
}

with open(args.output, 'wb') as f:
    pickle.dump(model_meta, f)

print(f"\n💾 Model saved → {args.output}")
print(f"\n{'='*60}")
print(f"  ✅ Training complete!")
print(f"  Model : {model_name}")
print(f"  AUC   : {auc:.4f}")
print(f"{'='*60}\n")