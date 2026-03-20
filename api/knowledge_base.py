"""
=============================================================================
  MindGuard — RAG Knowledge Base
  FILE: api/knowledge_base.py
  PURPOSE: Curated clinical knowledge store for RAG-augmented Dr. Maya.
           Uses TF-IDF cosine similarity (pure sklearn) — no vector DB needed.
=============================================================================
"""

import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# ─────────────────────────────────────────────────────────────────────────────
# CLINICAL KNOWLEDGE BASE
# Starts with ~30 documents covering depression, anxiety, substance use, personality.
# Can be dynamically appended to via add_document().
# ─────────────────────────────────────────────────────────────────────────────
KB_FILE = os.path.join(os.path.dirname(__file__), 'knowledge_base_data.json')

DEFAULT_DOCUMENTS = [
    # ── DEPRESSION BASICS ────────────────────────────────────────────────────
    {
        "id": "dep_001",
        "topic": "depression_symptoms",
        "content": (
            "Depression is characterised by persistent sadness, loss of interest in activities, "
            "fatigue, changes in sleep and appetite, feelings of worthlessness or guilt, "
            "difficulty concentrating, and in severe cases thoughts of death or suicide. "
            "Symptoms must persist for at least two weeks to meet clinical criteria (DSM-5)."
        ),
    },
    {
        "id": "dep_002",
        "topic": "depression_phq9",
        "content": (
            "The PHQ-9 is a validated 9-item questionnaire for depression screening. "
            "It asks about: (1) little interest or pleasure, (2) feeling down or hopeless, "
            "(3) sleep problems, (4) fatigue, (5) appetite changes, (6) feeling bad about yourself, "
            "(7) concentration difficulty, (8) psychomotor changes, (9) thoughts of self-harm. "
            "Scores: 5–9 mild, 10–14 moderate, 15–19 moderately severe, 20+ severe depression."
        ),
    },
    {
        "id": "dep_003",
        "topic": "depression_risk_factors",
        "content": (
            "Key depression risk factors include: family history of depression, prior depressive episodes, "
            "high neuroticism personality trait, chronic stress or trauma, social isolation, "
            "substance abuse (especially alcohol and hard drugs), chronic illness, "
            "low self-esteem, and major life changes (job loss, bereavement, relationship breakdown)."
        ),
    },
    {
        "id": "dep_004",
        "topic": "depression_neuroticism",
        "content": (
            "Neuroticism is the strongest personality predictor of depression. "
            "Highly neurotic individuals experience more negative emotions, have heightened stress reactivity, "
            "and are more prone to rumination. A score above +1.5 on the NEO-FFI-R scale "
            "indicates elevated vulnerability to depression and anxiety disorders."
        ),
    },

    # ── ANXIETY ──────────────────────────────────────────────────────────────
    {
        "id": "anx_001",
        "topic": "anxiety_symptoms",
        "content": (
            "Generalised Anxiety Disorder (GAD) symptoms include persistent worry, "
            "restlessness, feeling on edge, irritability, muscle tension, sleep disturbances, "
            "and difficulty controlling the worry. The GAD-7 is the standard screening tool. "
            "GAD-7 scores: 5–9 mild, 10–14 moderate, 15+ severe anxiety."
        ),
    },
    {
        "id": "anx_002",
        "topic": "anxiety_comorbidity",
        "content": (
            "Anxiety and depression frequently co-occur — over 50% of those with depression "
            "also have an anxiety disorder. Comorbid anxiety-depression leads to worse outcomes, "
            "higher disability, and greater substance use. Treatment must address both conditions. "
            "High neuroticism combined with low conscientiousness is a strong dual predictor."
        ),
    },

    # ── SUBSTANCE USE & MENTAL HEALTH ────────────────────────────────────────
    {
        "id": "sub_001",
        "topic": "alcohol_depression",
        "content": (
            "Alcohol is a CNS depressant. Regular heavy drinking disrupts serotonin and dopamine, "
            "worsening depression. Alcohol dependence increases depression risk 3–4x. "
            "People often drink to 'self-medicate' anxiety or sadness (short-term relief, long-term harm). "
            "Reducing alcohol is one of the highest-impact lifestyle changes for mental health."
        ),
    },
    {
        "id": "sub_002",
        "topic": "cannabis_mental_health",
        "content": (
            "Regular cannabis use, especially high-THC strains, is associated with increased risk of "
            "depression, anxiety, and psychosis. Daily use from a young age significantly raises "
            "vulnerability. Cannabis can temporarily reduce anxiety but leads to rebound anxiety "
            "and motivational impairment with chronic use."
        ),
    },
    {
        "id": "sub_003",
        "topic": "hard_drugs_mental_health",
        "content": (
            "Hard drug use (cocaine, heroin, methamphetamine, crack) carries the highest mental health risk. "
            "These substances cause severe dopamine dysregulation, withdrawal depression, paranoia, and "
            "psychosis. Methamphetamine and cocaine users have 2–5x higher depression rates. "
            "Any current or recent hard drug use is a major depression and crisis risk factor."
        ),
    },
    {
        "id": "sub_004",
        "topic": "nicotine_caffeine",
        "content": (
            "Nicotine is associated with increased anxiety and depression, partly due to withdrawal cycles. "
            "Smokers have significantly higher rates of depression. Caffeine in moderate amounts is generally "
            "safe, but excess caffeine (>400mg/day) can worsen anxiety, disrupt sleep, and trigger panic attacks. "
            "Caffeine withdrawal causes headaches, irritability and low mood."
        ),
    },
    {
        "id": "sub_005",
        "topic": "polydrug_use",
        "content": (
            "Using multiple substances simultaneously (polydrug use) compounds mental health risks. "
            "Each additional substance meaningfully increases depression risk. "
            "Common combinations like alcohol+cannabis, or stimulants+alcohol, create unpredictable "
            "neurochemical effects and are associated with greater impulsivity, relationship problems, "
            "and treatment resistance."
        ),
    },
    {
        "id": "sub_006",
        "topic": "ecstasy_lsd_mushrooms",
        "content": (
            "MDMA (ecstasy) causes serotonin depletion after use — the 'comedown' includes depression, "
            "anxiety and fatigue lasting days. Regular use leads to lasting serotonergic damage. "
            "LSD and psilocybin (mushrooms) carry lower addiction risk but can trigger psychosis in "
            "predisposed individuals. Ketamine in clinical settings is used for treatment-resistant depression, "
            "but recreational use is associated with cognitive impairment and depression."
        ),
    },

    # ── PERSONALITY & MENTAL HEALTH ──────────────────────────────────────────
    {
        "id": "per_001",
        "topic": "big_five_mental_health",
        "content": (
            "The Big Five personality traits relate to mental health as follows: "
            "High Neuroticism → greatest depression and anxiety risk. "
            "Low Conscientiousness → poor self-care, impulsive decisions, worse treatment adherence. "
            "Low Agreeableness → interpersonal conflict, social isolation. "
            "Low Extraversion (introversion) → smaller social support network, loneliness risk. "
            "High Openness → generally protective but can correlate with existential anxiety."
        ),
    },
    {
        "id": "per_002",
        "topic": "impulsivity_mental_health",
        "content": (
            "High impulsivity is a transdiagnostic risk factor for depression, bipolar disorder, "
            "ADHD, substance use disorders, and self-harm. Impulsive individuals act before thinking, "
            "have difficulty regulating emotions, and struggle with long-term goal adherence. "
            "DBT (Dialectical Behaviour Therapy) is particularly effective for high-impulsivity profiles."
        ),
    },
    {
        "id": "per_003",
        "topic": "sensation_seeking",
        "content": (
            "High sensation seeking drives risk-taking, novelty pursuit and substance experimentation. "
            "While not inherently pathological, high SS combined with high impulsivity and low conscientiousness "
            "predicts risky substance use patterns and associated depression. "
            "Channelling sensation seeking into healthy activities (sport, travel, creative arts) is protective."
        ),
    },

    # ── COPING STRATEGIES — LOW RISK ─────────────────────────────────────────
    {
        "id": "cop_low_001",
        "topic": "coping_low_risk",
        "content": (
            "For low depression risk, focus on prevention and resilience building: "
            "1) Regular aerobic exercise (30 min, 5x/week) — as effective as antidepressants for mild depression. "
            "2) Sleep hygiene: consistent 7–9 hour sleep schedule. "
            "3) Social connection: prioritise meaningful relationships. "
            "4) Mindfulness meditation: 10 minutes daily reduces stress reactivity. "
            "5) Limit alcohol to <2 units/day. "
            "6) Annual mental health check-in with a professional."
        ),
    },
    {
        "id": "cop_low_002",
        "topic": "mindfulness_benefits",
        "content": (
            "Mindfulness-Based Cognitive Therapy (MBCT) reduces depression relapse by 43% in those "
            "with 3+ past episodes. Key practices: body scan meditation, mindful breathing, "
            "observing thoughts without judgment. Apps like Headspace and Insight Timer provide accessible entry. "
            "Even 5–10 minutes daily produces measurable neurological changes within 8 weeks."
        ),
    },

    # ── COPING STRATEGIES — MODERATE RISK ────────────────────────────────────
    {
        "id": "cop_mod_001",
        "topic": "coping_moderate_risk",
        "content": (
            "For moderate depression risk, evidence-based interventions include: "
            "1) CBT (Cognitive Behavioural Therapy) — gold standard, 12–16 sessions, 60–80% response rate. "
            "2) Behavioural Activation: scheduling pleasant activities to break withdrawal cycles. "
            "3) Exercise prescription: structured programme 3–5x/week. "
            "4) Social support groups. "
            "5) Reducing or eliminating substance use. "
            "6) Sleep-focused CBT if insomnia is present. "
            "Recommend seeking a counsellor or therapist within 30 days."
        ),
    },
    {
        "id": "cop_mod_002",
        "topic": "cbt_techniques",
        "content": (
            "CBT core techniques for depression: "
            "1) Thought records — identify automatic negative thoughts and challenge evidence for/against them. "
            "2) Behavioural activation — schedule activities that provide pleasure or achievement. "
            "3) Activity monitoring — track mood and activity to spot patterns. "
            "4) Problem solving — structured approach to life stressors. "
            "5) Gratitude journaling — 3 things daily. "
            "These can be started immediately without a therapist via apps like MoodGym or Woebot."
        ),
    },
    {
        "id": "cop_mod_003",
        "topic": "social_support",
        "content": (
            "Strong social support is one of the most powerful buffers against depression. "
            "Key actions: reach out to one trusted person daily, join a community group or club, "
            "be honest with friends/family about struggles. Loneliness amplifies depression; "
            "even brief social contact reduces cortisol. Peer support groups (in-person or online) "
            "provide validation and reduce stigma around mental health challenges."
        ),
    },

    # ── COPING STRATEGIES — HIGH RISK ────────────────────────────────────────
    {
        "id": "cop_high_001",
        "topic": "coping_high_risk",
        "content": (
            "For high depression risk, urgent professional intervention is recommended: "
            "1) Consult a psychiatrist or clinical psychologist as soon as possible. "
            "2) A GP/doctor can assess need for medication (SSRIs are first-line, effective in ~60%). "
            "3) If substance dependence, seek addiction counselling alongside depression treatment. "
            "4) Safety planning if there are any thoughts of self-harm. "
            "5) Involve a trusted family member or friend as support. "
            "6) Consider intensive outpatient programme or day hospital if severe."
        ),
    },
    {
        "id": "cop_high_002",
        "topic": "crisis_resources_india",
        "content": (
            "India mental health crisis resources: "
            "iCall (TISS): 9152987821 — Mon–Sat 8am–10pm, free, confidential counselling. "
            "Vandrevala Foundation: 1860-2662-345 — 24/7, multilingual. "
            "AASRA: 9820466627 — 24/7 suicide prevention. "
            "Snehi: 044-24640050 — emotional support. "
            "iCall also offers WhatsApp support at +91-9152987821. "
            "NIMHANS Bangalore helpline: 080-46110007. "
            "If in immediate danger, go to nearest hospital emergency or call 112."
        ),
    },
    {
        "id": "cop_high_003",
        "topic": "medication_therapy",
        "content": (
            "For moderate-to-severe depression, combined medication + psychotherapy is most effective. "
            "SSRIs (fluoxetine, sertraline, escitalopram) are first-line — take 4–6 weeks for full effect. "
            "Never stop antidepressants abruptly. SNRIs, bupropion or mirtazapine are alternatives. "
            "For treatment-resistant depression, options include ketamine infusion, TMS, or ECT. "
            "Regular follow-up with psychiatrist every 2–4 weeks initially is essential."
        ),
    },

    # ── SLEEP & MENTAL HEALTH ────────────────────────────────────────────────
    {
        "id": "slp_001",
        "topic": "sleep_depression",
        "content": (
            "Sleep disturbance is both a symptom and a cause of depression — a bidirectional relationship. "
            "Insomnia increases depression risk by 2x. Poor sleep impairs emotional regulation, "
            "increases cortisol, reduces serotonin. CBT-I (CBT for Insomnia) is more effective long-term "
            "than sleep medication. Key sleep hygiene: consistent wake time, no screens 1hr before bed, "
            "dark cool room, no alcohol before sleep (disrupts REM)."
        ),
    },

    # ── EXERCISE & MENTAL HEALTH ─────────────────────────────────────────────
    {
        "id": "exc_001",
        "topic": "exercise_mental_health",
        "content": (
            "Exercise is a powerful, evidence-based antidepressant. 30 minutes of moderate aerobic "
            "exercise 3–5x/week is as effective as SSRIs for mild-moderate depression (SMILE trial). "
            "Exercise increases BDNF (brain growth factor), serotonin, dopamine and endorphins. "
            "Even a 10-minute walk improves mood within hours. "
            "Strength training also significantly reduces depression and anxiety symptoms."
        ),
    },

    # ── DIET & MENTAL HEALTH ─────────────────────────────────────────────────
    {
        "id": "nut_001",
        "topic": "nutrition_mental_health",
        "content": (
            "Diet significantly impacts mental health via the gut-brain axis. "
            "Mediterranean diet (rich in vegetables, legumes, whole grains, fish, olive oil) reduces "
            "depression risk by 25–35%. Key nutrients: omega-3 fatty acids (fish, walnuts), "
            "magnesium (leafy greens, nuts), B vitamins (whole grains, eggs), zinc (seeds, meat). "
            "Ultra-processed food diets are independently associated with higher depression rates."
        ),
    },

    # ── WORK & STRESS ────────────────────────────────────────────────────────
    {
        "id": "str_001",
        "topic": "work_stress_burnout",
        "content": (
            "Chronic work stress and burnout are major depression triggers. "
            "Warning signs: persistent exhaustion, cynicism, reduced professional efficacy. "
            "Evidence-based responses: set clear work-life boundaries, use micro-breaks (5 mins/hour), "
            "practice 'psychological detachment' after work (leave phone away), prioritise vacation. "
            "If burnout is severe, a structured leave period combined with therapy is more effective "
            "than pushing through."
        ),
    },

    # ── RELATIONSHIPS ────────────────────────────────────────────────────────
    {
        "id": "rel_001",
        "topic": "relationships_mental_health",
        "content": (
            "Relationship quality is a primary driver of mental wellbeing. "
            "Conflict-ridden or abusive relationships increase depression risk 3x. "
            "Conversely, positive close relationships are the strongest predictor of happiness and resilience. "
            "Couples therapy (e.g., EFT — Emotionally Focused Therapy) is highly effective for relational depression. "
            "Improving communication skills — active listening, 'I' statements, validating feelings — "
            "is a practical first step."
        ),
    },

    # ── YOUNG ADULTS ────────────────────────────────────────────────────────
    {
        "id": "age_001",
        "topic": "young_adults_mental_health",
        "content": (
            "Young adults (18–30) face unique mental health challenges: academic pressure, "
            "identity development, financial stress, social media comparison, career uncertainty. "
            "This age group has the highest rates of first-onset depression and anxiety. "
            "Social media use >3hrs/day is associated with significant depression increases. "
            "Early intervention is critical — 75% of mental health conditions onset before age 24."
        ),
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# STATE & TF-IDF INDEX
# ─────────────────────────────────────────────────────────────────────────────
DOCUMENTS = []
_texts = []
_vectorizer = None
_matrix = None

# Path for AI-learned documents (kept separate from curated clinical docs)
LEARNED_FILE = os.path.join(os.path.dirname(__file__), 'learned_docs.json')

def _load_or_init_db():
    global DOCUMENTS
    # 1. Load curated knowledge base
    if os.path.exists(KB_FILE):
        try:
            with open(KB_FILE, 'r', encoding='utf-8') as f:
                DOCUMENTS = json.load(f)
        except Exception:
            DOCUMENTS = list(DEFAULT_DOCUMENTS)
    else:
        DOCUMENTS = list(DEFAULT_DOCUMENTS)
        try:
            with open(KB_FILE, 'w', encoding='utf-8') as f:
                json.dump(DOCUMENTS, f, indent=2)
        except Exception:
            pass

    # 2. Also load learned docs and merge into DOCUMENTS for TF-IDF
    if os.path.exists(LEARNED_FILE):
        try:
            with open(LEARNED_FILE, 'r', encoding='utf-8') as f:
                learned = json.load(f)
            DOCUMENTS.extend(learned)
            print(f"[KB] Loaded {len(learned)} learned docs from learned_docs.json")
        except Exception:
            pass

    _build_index()

def _build_index():
    global _texts, _vectorizer, _matrix
    _texts = [doc["content"] for doc in DOCUMENTS]
    _vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    if _texts:
        _matrix = _vectorizer.fit_transform(_texts)
    else:
        _matrix = None

_load_or_init_db()

def add_document(topic: str, content: str) -> bool:
    """
    Dynamically add a new document to the curated knowledge base, save to disk,
    and rebuild the TF-IDF index. Returns True if added, False if duplicate/error.
    """
    global DOCUMENTS
    # Basic deduplication by exact content
    if any(d['content'] == content for d in DOCUMENTS):
        return False

    new_doc = {
        "id": f"gen_{len(DOCUMENTS)}_{np.random.randint(1000, 9999)}",
        "topic": topic,
        "content": content
    }
    DOCUMENTS.append(new_doc)

    try:
        with open(KB_FILE, 'w', encoding='utf-8') as f:
            json.dump(DOCUMENTS, f, indent=2)
    except Exception as e:
        print(f"Failed to save KB: {e}")

    _build_index()
    return True

def add_learned_document(topic: str, content: str, content_hash: str = "") -> bool:
    """
    Add a new AI-learned document from session feedback to learned_docs.json.
    Keeps learned data separate from curated clinical knowledge.
    Rebuilds the combined TF-IDF index after adding.
    """
    global DOCUMENTS

    # Load existing learned docs
    learned_docs = []
    if os.path.exists(LEARNED_FILE):
        try:
            with open(LEARNED_FILE, 'r', encoding='utf-8') as f:
                learned_docs = json.load(f)
        except Exception:
            learned_docs = []

    # Dedup by exact content match in learned file
    if any(d['content'] == content for d in learned_docs):
        return False

    new_doc = {
        "id": f"learned_{len(learned_docs)}_{np.random.randint(1000, 9999)}",
        "topic": topic,
        "content": content,
        "source": "session_feedback",
        "hash": content_hash
    }
    learned_docs.append(new_doc)

    try:
        with open(LEARNED_FILE, 'w', encoding='utf-8') as f:
            json.dump(learned_docs, f, indent=2)
    except Exception as e:
        print(f"Failed to save learned_docs: {e}")
        return False

    # Append to in-memory DOCUMENTS and rebuild combined index
    DOCUMENTS.append(new_doc)
    _build_index()
    return True



def retrieve(query: str, top_k: int = 3) -> list[dict]:
    """
    Return the top-k most relevant documents for the given query string.
    Uses TF-IDF cosine similarity.
    """
    if not query.strip() or _matrix is None:
        return []
    q_vec = _vectorizer.transform([query])
    scores = cosine_similarity(q_vec, _matrix).flatten()
    # Handle cases where we ask for more docs than exist
    k = min(top_k, len(scores))
    if k == 0:
        return []
        
    top_indices = np.argsort(scores)[::-1][:k]
    results = []
    for idx in top_indices:
        if scores[idx] > 0.01:          # relevance threshold
            results.append({
                **DOCUMENTS[idx],
                "relevance_score": round(float(scores[idx]), 4),
            })
    return results


def format_for_prompt(docs: list[dict]) -> str:
    """Format retrieved docs as a compact block to inject into the system prompt."""
    if not docs:
        return ""
    lines = ["[CLINICAL KNOWLEDGE BASE — use this to inform your response]"]
    for doc in docs:
        lines.append(f"• {doc['content']}")
    return "\n".join(lines)
