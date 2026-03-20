"""
=============================================================================
  MindGuard — AI Depression Detection
  FILE: ml/visualize.py
  PURPOSE: Generate all 8 analysis charts from a trained model
=============================================================================
  Run:
      python ml/visualize.py
      python ml/visualize.py --model ml/model.pkl --out outputs/
=============================================================================
"""

import argparse
import os
import pickle
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (ConfusionMatrixDisplay, confusion_matrix,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split

warnings.filterwarnings('ignore')

parser = argparse.ArgumentParser()
parser.add_argument('--model', type=str, default='ml/model.pkl')
parser.add_argument('--data',  type=str, default='drug_consumption.csv')
parser.add_argument('--out',   type=str, default='outputs/')
args = parser.parse_args()

os.makedirs(args.out, exist_ok=True)
plt.style.use('seaborn-v0_8-whitegrid')

# ── Load model ──
with open(args.model, 'rb') as f:
    meta = pickle.load(f)

model       = meta['model']
feature_cols= meta['feature_cols']
CL_MAP      = meta['cl_map']
DRUG_COLS   = meta['drug_cols']
HARD_DRUGS  = meta['hard_drugs']

# ── Rebuild dataset ──
df = pd.read_csv(args.data)
for col in DRUG_COLS:
    if col in df.columns:
        df[col + '_enc'] = df[col].map(CL_MAP).fillna(0).astype(int)

enc_drug_cols = [c + '_enc' for c in DRUG_COLS if c + '_enc' in df.columns]
hd_cols = [c for c in HARD_DRUGS if c in df.columns]
df['hard_drug_score']  = df[hd_cols].sum(axis=1)
df['total_drug_score'] = df[enc_drug_cols].sum(axis=1)
df['drug_variety']     = (df[enc_drug_cols] > 0).sum(axis=1)
df['recent_drug_use']  = (df[enc_drug_cols] >= 4).sum(axis=1)
df['psych_risk_index'] = df['Nscore'] - df['Ascore'] - df['Cscore']

t = meta['thresholds']
df['depression_risk'] = (
    (df['Nscore']          >= t['nscore']) |
    (df['hard_drug_score'] >= t['hard'])   |
    (df['recent_drug_use'] >= t['recent'])
).astype(int)

fc = [c for c in feature_cols if c in df.columns]
X  = df[fc]
y  = df['depression_risk']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]
auc    = roc_auc_score(y_test, y_prob)
cv     = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_scores = cross_val_score(model, X, y, cv=cv, scoring='roc_auc')

all_scores  = [round(float(p)*100, 1) for p in y_prob]
risk_levels = ['Low' if s<35 else 'Moderate' if s<65 else 'High' for s in all_scores]
colors_map  = {'Low':'#43c59e', 'Moderate':'#ffb347', 'High':'#ff6b6b'}

PALETTE = ['#0097a7','#00bcd4','#43c59e','#ffb347','#ff6b6b']

print(f"📈 Generating charts → {args.out}")

# ── 1. SHAP / Feature Importance ──
imp_data = meta.get('feature_importance', [])
if imp_data:
    imp_df = pd.DataFrame(imp_data).sort_values('Importance', ascending=False).head(15)
else:
    from sklearn.inspection import permutation_importance as pi
    perm = pi(model, X_test, y_test, n_repeats=10, random_state=42)
    imp_df = pd.DataFrame({'Feature': fc, 'Importance': perm.importances_mean}
                          ).sort_values('Importance', ascending=False).head(15)

fig, ax = plt.subplots(figsize=(11, 7))
palette = ['#ff6b6b' if i<5 else '#0097a7' if i<10 else '#b0bec5'
           for i in range(len(imp_df))]
ax.barh(imp_df['Feature'], imp_df['Importance'], color=palette,
        edgecolor='white', linewidth=0.6)
ax.set_xlabel('Feature Importance (SHAP)', fontsize=12)
ax.set_title('🔬 SHAP Feature Importance — Top 15\nAI Depression Risk Detection',
             fontsize=14, fontweight='bold', pad=14)
ax.invert_yaxis()
patches = [mpatches.Patch(color='#ff6b6b', label='Critical (Top 5)'),
           mpatches.Patch(color='#0097a7', label='Important (6–10)'),
           mpatches.Patch(color='#b0bec5', label='Others')]
ax.legend(handles=patches, fontsize=10)
plt.tight_layout()
plt.savefig(f'{args.out}/01_shap_feature_importance.png', dpi=150)
plt.close()
print("   ✅ 01_shap_feature_importance.png")

# ── 2. ROC Curve ──
fpr, tpr, _ = roc_curve(y_test, y_prob)
fig, ax = plt.subplots(figsize=(8, 6))
ax.plot(fpr, tpr, color='#0097a7', lw=2.5, label=f'XGBoost (AUC = {auc:.4f})')
ax.plot([0, 1], [0, 1], 'k--', lw=1.5, label='Random Classifier')
ax.fill_between(fpr, tpr, alpha=0.08, color='#0097a7')
ax.set_xlabel('False Positive Rate', fontsize=12)
ax.set_ylabel('True Positive Rate', fontsize=12)
ax.set_title('📈 ROC Curve — Depression Risk Classifier', fontsize=14, fontweight='bold')
ax.legend(fontsize=11)
plt.tight_layout()
plt.savefig(f'{args.out}/02_roc_curve.png', dpi=150)
plt.close()
print("   ✅ 02_roc_curve.png")

# ── 3. Confusion Matrix ──
fig, ax = plt.subplots(figsize=(7, 6))
cm = confusion_matrix(y_test, y_pred)
ConfusionMatrixDisplay(cm, display_labels=['Low-Risk', 'At-Risk']).plot(
    ax=ax, colorbar=False, cmap='Blues')
ax.set_title('🎯 Confusion Matrix', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{args.out}/03_confusion_matrix.png', dpi=150)
plt.close()
print("   ✅ 03_confusion_matrix.png")

# ── 4. Risk Score Distribution ──
fig, ax = plt.subplots(figsize=(10, 6))
for level, color in colors_map.items():
    subset = [s for s, l in zip(all_scores, risk_levels) if l == level]
    if subset:
        ax.hist(subset, bins=20, color=color, alpha=0.8,
                label=f'{level} Risk ({len(subset)})', edgecolor='white')
ax.axvline(35, color='#ffb347', linestyle='--', lw=2, label='Low→Moderate (35)')
ax.axvline(65, color='#ff6b6b', linestyle='--', lw=2, label='Moderate→High (65)')
ax.set_xlabel('Risk Score (0–100)', fontsize=12)
ax.set_ylabel('Number of Individuals', fontsize=12)
ax.set_title('📊 Depression Risk Score Distribution', fontsize=14, fontweight='bold')
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig(f'{args.out}/04_risk_score_distribution.png', dpi=150)
plt.close()
print("   ✅ 04_risk_score_distribution.png")

# ── 5. Risk Heatmap ──
heat_feats = [c for c in ['Nscore','Cscore','Impulsive','SS','hard_drug_score',
                           'recent_drug_use','total_drug_score','drug_variety',
                           'depression_risk'] if c in df.columns]
corr = df[heat_feats].corr()
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdYlGn_r', center=0,
            ax=ax, linewidths=0.5, annot_kws={'size': 9})
ax.set_title('🌡️ Risk Heatmap — Feature Correlations', fontsize=13, fontweight='bold', pad=14)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig(f'{args.out}/05_risk_heatmap.png', dpi=150)
plt.close()
print("   ✅ 05_risk_heatmap.png")

# ── 6. Drug Profile by Risk Level ──
df_test = X_test.copy()
df_test['risk_level'] = risk_levels
top_enc = [c for c in ['Cannabis_enc','Nicotine_enc','Alcohol_enc',
                        'Coke_enc','Heroin_enc','Ecstasy_enc','Meth_enc']
           if c in df_test.columns]
drug_profile = df_test.groupby('risk_level')[top_enc].mean()
fig, ax = plt.subplots(figsize=(12, 6))
lvls_present = drug_profile.index.tolist()
bar_colors = [colors_map.get(l, '#999') for l in lvls_present]
drug_profile.T.plot(kind='bar', ax=ax, color=bar_colors, edgecolor='white', width=0.7)
ax.set_xlabel('Drug', fontsize=12)
ax.set_ylabel('Mean Usage Score (0–6)', fontsize=12)
ax.set_title('💊 Drug Usage Profile by Risk Level', fontsize=14, fontweight='bold')
ax.set_xticklabels([c.replace('_enc','') for c in top_enc], rotation=30)
ax.legend(title='Risk Level', fontsize=10)
plt.tight_layout()
plt.savefig(f'{args.out}/06_drug_profile_by_risk.png', dpi=150)
plt.close()
print("   ✅ 06_drug_profile_by_risk.png")

# ── 7. Cross-Validation ──
fig, ax = plt.subplots(figsize=(8, 5))
bar_c = ['#0097a7'] * 5
ax.bar(range(1, 6), cv_scores, color=bar_c, edgecolor='white', width=0.55)
ax.axhline(cv_scores.mean(), color='#ff6b6b', linestyle='--', lw=2,
           label=f'Mean AUC = {cv_scores.mean():.4f}')
ax.set_xlabel('Fold', fontsize=12)
ax.set_ylabel('ROC-AUC Score', fontsize=12)
ax.set_title('📉 5-Fold Cross-Validation AUC', fontsize=14, fontweight='bold')
ax.set_ylim(0, 1.1)
ax.set_xticks(range(1, 6))
ax.legend(fontsize=11)
plt.tight_layout()
plt.savefig(f'{args.out}/07_cross_validation.png', dpi=150)
plt.close()
print("   ✅ 07_cross_validation.png")

# ── 8. Risk Pie Chart ──
lvl_counts = pd.Series(risk_levels).value_counts()
fig, ax = plt.subplots(figsize=(7, 7))
wedge_colors = [colors_map.get(l, '#999') for l in lvl_counts.index]
wedges, texts, autotexts = ax.pie(
    lvl_counts.values, labels=lvl_counts.index, autopct='%1.1f%%',
    colors=wedge_colors, startangle=140,
    textprops={'fontsize': 12},
    wedgeprops={'edgecolor': 'white', 'linewidth': 2.5})
for at in autotexts:
    at.set_fontweight('bold')
ax.set_title('🥧 Depression Risk Level Distribution', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(f'{args.out}/08_risk_pie.png', dpi=150)
plt.close()
print("   ✅ 08_risk_pie.png")

print(f"\n✅ All 8 charts saved to {args.out}")