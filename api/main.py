"""
=============================================================================
  MindGuard — AI Depression Detection
  FILE: api/main.py
  PURPOSE: FastAPI REST backend — /predict, /batch, /health endpoints
=============================================================================
  Run:
      uvicorn api.main:app --reload --port 8000
      python api/main.py          ← runs directly too
=============================================================================
  Endpoints:
      GET  /              → Health + info
      GET  /health        → Status check
      POST /predict       → Single prediction
      POST /predict/batch → Multiple predictions (JSON array)
      GET  /model/info    → Model metadata
      GET  /docs          → Swagger UI (auto-generated)
=============================================================================
"""

import hashlib
import os
import pickle
import uuid
import base64
import io
from datetime import datetime
from typing import Any, Dict, List, Optional


import httpx
import numpy as np
import pandas as pd

# Load .env so GROQ_API_KEY is available server-side
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv optional; rely on system env

# RAG knowledge base (TF-IDF retrieval)
try:
    from api.knowledge_base import retrieve, format_for_prompt
except ImportError:
    from knowledge_base import retrieve, format_for_prompt

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "llama-3.3-70b-versatile"

# ── FastAPI imports (install: pip install fastapi uvicorn pydantic) ──
try:
    from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse, RedirectResponse
    from fastapi.staticfiles import StaticFiles
    from pydantic import BaseModel, Field
    import uvicorn
    from gtts import gTTS
except ImportError:
    raise ImportError(
        "FastAPI or gTTS not installed.\n"
        "Run: pip install fastapi uvicorn pydantic gtts"
    )

# ─────────────────────────────────────────────
# LOAD MODEL
# ─────────────────────────────────────────────
MODEL_PATH = os.environ.get('MODEL_PATH', 'ml/model.pkl')

try:
    with open(MODEL_PATH, 'rb') as f:
        META = pickle.load(f)
    model        = META['model']
    feature_cols = META['feature_cols']
    CL_MAP       = META['cl_map']
    DRUG_COLS    = META['drug_cols']
    HARD_DRUGS   = META['hard_drugs']
    print(f"✅ Model loaded: {META.get('model_name', 'Unknown')}")
except FileNotFoundError:
    raise FileNotFoundError(
        f"Model not found at {MODEL_PATH}.\n"
        f"Train first: python ml/train.py"
    )

# ─────────────────────────────────────────────
# FASTAPI APP
# ─────────────────────────────────────────────
app = FastAPI(
    title       = "MindGuard API",
    description = (
        "## AI-Powered Depression Risk Detection\n"
        "Analyzes drug consumption patterns + personality scores to predict depression risk.\n\n"
        "**Team Luminescence | Ideathon 2026 | S.A. Engineering College**\n\n"
        "### Drug Frequency Scale\n"
        "- `CL0` = Never\n"
        "- `CL1` = Over a decade ago\n"
        "- `CL2` = Last decade\n"
        "- `CL3` = Last year\n"
        "- `CL4` = Last month\n"
        "- `CL5` = Last week\n"
        "- `CL6` = Last day"
    ),
    version     = "2.0.0",
    contact     = {"name": "Team Luminescence", "email": "mindguard@example.com"}
)

# Allow frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Serve frontend static files
_FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'frontend')
if os.path.isdir(_FRONTEND_DIR):
    app.mount("/frontend", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
RISK_THRESHOLDS = {'Low': (0, 35), 'Moderate': (35, 65), 'High': (65, 101)}
IDENTITY_COLS   = ['Age', 'Gender', 'Country', 'Ethnicity']

GUIDANCE = {
    'Low': [
        "✅ No immediate concern detected.",
        "💡 Maintain healthy lifestyle habits and social connections.",
        "📅 Recommended: Annual mental health check-in.",
        "📘 Consider mindfulness or stress-management activities."
    ],
    'Moderate': [
        "⚠️ Moderate depression risk detected.",
        "🧠 Consider speaking with a counselor or mental health professional.",
        "🚫 Reduce usage of high-risk substances (Cocaine, Heroin, Meth).",
        "🏃 Increase physical activity and social engagement.",
        "📋 Schedule a mental health screening within 30 days."
    ],
    'High': [
        "🚨 HIGH RISK — Immediate attention recommended.",
        "🏥 Please consult a mental health professional as soon as possible.",
        "🚑 Crisis helpline — iCall: 9152987821 | Vandrevala: 1860-2662-345",
        "🚫 Urgent: Reduce or cease use of hard drugs immediately.",
        "👥 Involve trusted family members or counselors.",
        "📋 Institutional screening and intervention strongly advised."
    ]
}

# ─────────────────────────────────────────────
# SCHEMAS
# ─────────────────────────────────────────────
CL_VALUES = ['CL0','CL1','CL2','CL3','CL4','CL5','CL6']

class PredictRequest(BaseModel):
    # Identity (stripped in anonymous mode)
    user_id   : Optional[str]   = Field(None, description="User ID — stripped when anonymous=true")
    # Demographics
    Age       : Optional[float] = Field(0.49788,  description="Age (normalized, e.g. 0.49788 = 35-44)")
    Gender    : Optional[float] = Field(0.48246,  description="Gender (0.48246=Male, -0.48246=Female)")
    Education : Optional[float] = Field(-0.05921, description="Education level (normalized)")
    Country   : Optional[float] = Field(0.96082,  description="Country code (normalized)")
    Ethnicity : Optional[float] = Field(0.126,    description="Ethnicity code (normalized)")
    # Personality — NEO-FFI-R scores
    Nscore    : float = Field(...,     description="Neuroticism  — key depression predictor")
    Escore    : float = Field(0.0,     description="Extraversion")
    Oscore    : float = Field(0.0,     description="Openness to Experience")
    Ascore    : float = Field(0.0,     description="Agreeableness")
    Cscore    : float = Field(0.0,     description="Conscientiousness")
    Impulsive : float = Field(0.0,     description="Impulsiveness")
    SS        : float = Field(0.0,     description="Sensation Seeking")
    # Drug usage (CL0–CL6 string)
    Alcohol   : str = Field('CL0', description="Alcohol usage frequency")
    Amphet    : str = Field('CL0', description="Amphetamine usage frequency")
    Amyl      : str = Field('CL0', description="Amyl nitrite usage frequency")
    Benzos    : str = Field('CL0', description="Benzodiazepine usage frequency")
    Caff      : str = Field('CL0', description="Caffeine usage frequency")
    Cannabis  : str = Field('CL0', description="Cannabis usage frequency")
    Choc      : str = Field('CL0', description="Chocolate usage frequency")
    Coke      : str = Field('CL0', description="Cocaine usage frequency")
    Crack     : str = Field('CL0', description="Crack cocaine usage frequency")
    Ecstasy   : str = Field('CL0', description="Ecstasy usage frequency")
    Heroin    : str = Field('CL0', description="Heroin usage frequency")
    Ketamine  : str = Field('CL0', description="Ketamine usage frequency")
    Legalh    : str = Field('CL0', description="Legal highs usage frequency")
    LSD       : str = Field('CL0', description="LSD usage frequency")
    Meth      : str = Field('CL0', description="Methamphetamine usage frequency")
    Mushrooms : str = Field('CL0', description="Psilocybin mushrooms usage frequency")
    Nicotine  : str = Field('CL0', description="Nicotine usage frequency")
    VSA       : str = Field('CL0', description="Volatile substance abuse frequency")
    # Options
    anonymous : bool = Field(False, description="If true, identity fields are stripped before prediction")

    class Config:
        json_schema_extra = {
            "example": {
                "Nscore": 0.8, "Escore": -0.5, "Oscore": 0.3,
                "Ascore": -0.4, "Cscore": -0.6, "Impulsive": 0.9, "SS": 0.7,
                "Coke": "CL4", "Heroin": "CL3", "Cannabis": "CL6",
                "Alcohol": "CL5", "Nicotine": "CL6",
                "anonymous": True
            }
        }

class PredictResponse(BaseModel):
    risk_score   : float
    risk_level   : str
    risk_bar     : str
    probability  : float
    guidance     : List[str]
    anonymous    : bool
    anon_token   : Optional[str]
    timestamp    : str
    disclaimer   : str

class BatchRequest(BaseModel):
    records   : List[PredictRequest]
    anonymous : bool = False

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def anonymize_token(uid: str) -> str:
    return hashlib.sha256((uid + 'mindguard_salt_v2').encode()).hexdigest()[:16]

def get_risk_level(score: float) -> str:
    for level, (lo, hi) in RISK_THRESHOLDS.items():
        if lo <= score < hi:
            return level
    return 'High'

def build_feature_vector(req: PredictRequest, anon: bool) -> pd.DataFrame:
    """Convert a PredictRequest to a model-ready feature vector."""
    drug_enc = {d + '_enc': CL_MAP.get(getattr(req, d, 'CL0'), 0) for d in DRUG_COLS}

    hard_score   = sum(drug_enc.get(c, 0) for c in HARD_DRUGS)
    total_score  = sum(drug_enc.values())
    variety      = sum(1 for v in drug_enc.values() if v > 0)
    recent_use   = sum(1 for v in drug_enc.values() if v >= 4)
    psych_index  = req.Nscore - req.Ascore - req.Cscore

    row = {}

    # Demographics — skip if anonymous
    if not anon:
        row.update({
            'Age': req.Age, 'Gender': req.Gender,
            'Education': req.Education, 'Country': req.Country,
            'Ethnicity': req.Ethnicity
        })
    else:
        row.update({'Age': 0, 'Gender': 0, 'Education': req.Education,
                    'Country': 0, 'Ethnicity': 0})

    # Personality
    row.update({
        'Nscore': req.Nscore, 'Escore': req.Escore,
        'Oscore': req.Oscore,  'Ascore': req.Ascore,
        'Cscore': req.Cscore,  'Impulsive': req.Impulsive, 'SS': req.SS
    })

    # Drug encodings
    row.update(drug_enc)

    # Composite features
    row.update({
        'hard_drug_score' : hard_score,
        'total_drug_score': total_score,
        'drug_variety'    : variety,
        'recent_drug_use' : recent_use,
        'psych_risk_index': psych_index
    })

    row_df = pd.DataFrame([row])
    for col in feature_cols:
        if col not in row_df.columns:
            row_df[col] = 0
    return row_df[feature_cols]

def make_response(req: PredictRequest, anon: bool) -> dict:
    X_input = build_feature_vector(req, anon)
    prob    = float(model.predict_proba(X_input)[0, 1])
    score   = round(prob * 100, 2)
    level   = get_risk_level(score)
    bar_len = int(score // 5)
    bar     = '█' * bar_len + '░' * (20 - bar_len)

    anon_token = None
    if anon and req.user_id:
        anon_token = anonymize_token(req.user_id)

    return {
        'risk_score'  : score,
        'risk_level'  : level,
        'risk_bar'    : f'[{bar}]',
        'probability' : round(prob, 4),
        'guidance'    : GUIDANCE[level],
        'anonymous'   : anon,
        'anon_token'  : anon_token,
        'timestamp'   : datetime.now().isoformat(),
        'disclaimer'  : 'Screening aid only. Not a substitute for professional diagnosis.'
    }

# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────
@app.get("/app", tags=["Info"], include_in_schema=False)
def open_app():
    """Redirect to the MindGuard frontend."""
    return RedirectResponse(url="/frontend/index.html")

@app.get("/", tags=["Info"])
def root():
    """API info and health status."""
    m = META.get('metrics', {})
    return {
        "status"     : "🟢 Online",
        "service"    : "MindGuard — AI Depression Risk Detection API",
        "version"    : "2.0.0",
        "team"       : "Team Luminescence | Ideathon 2026",
        "model"      : META.get('model_name', 'Unknown'),
        "accuracy"   : f"{m.get('accuracy',0)*100:.2f}%",
        "roc_auc"    : round(m.get('roc_auc', 0), 4),
        "endpoints"  : {
            "predict"      : "POST /predict",
            "batch"        : "POST /predict/batch",
            "model_info"   : "GET /model/info",
            "swagger_docs" : "GET /docs"
        }
    }

@app.get("/health", tags=["Info"])
def health():
    """Health check."""
    return {"status": "healthy", "model_loaded": True,
            "timestamp": datetime.now().isoformat()}

@app.get("/model/info", tags=["Info"])
def model_info():
    """Returns model metadata and feature importance."""
    m = META.get('metrics', {})
    return {
        "model_name"        : META.get('model_name'),
        "features_used"     : len(feature_cols),
        "feature_list"      : feature_cols,
        "metrics"           : m,
        "top_5_features"    : META.get('feature_importance', [])[:5],
        "risk_thresholds"   : RISK_THRESHOLDS
    }

@app.post("/predict", response_model=PredictResponse, tags=["Prediction"])
def predict(req: PredictRequest):
    """
    Predict depression risk for a single individual.

    - Submit drug usage frequencies (CL0–CL6) and personality scores
    - Returns a 0–100 risk score, risk level, and preventive guidance
    - Set **anonymous=true** to strip identity fields before processing
    """
    try:
        anon = req.anonymous
        return make_response(req, anon)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/batch", tags=["Prediction"])
def predict_batch(batch: BatchRequest):
    """
    Predict depression risk for multiple individuals at once.
    Pass a list of records in the `records` field.
    """
    try:
        results = []
        for i, rec in enumerate(batch.records):
            anon = batch.anonymous or rec.anonymous
            result = make_response(rec, anon)
            result['record_index'] = i
            if rec.user_id and not anon:
                result['user_id'] = rec.user_id
            results.append(result)

        levels = [r['risk_level'] for r in results]
        return {
            "total_records" : len(results),
            "summary": {
                "low"      : levels.count('Low'),
                "moderate" : levels.count('Moderate'),
                "high"     : levels.count('High')
            },
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ─────────────────────────────────────────────
# CHAT SCHEMAS
# ─────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str
    content: str

class AssessmentData(BaseModel):
    Nscore    : float = 0.0
    Escore    : float = 0.0
    Oscore    : float = 0.0
    Ascore    : float = 0.0
    Cscore    : float = 0.0
    Impulsive : float = 0.0
    SS        : float = 0.0
    drugs     : List[Dict] = []

class ChatRequest(BaseModel):
    messages        : List[ChatMessage]
    assessment_data : Optional[AssessmentData] = None
    past_context    : Optional[str] = None

class FeedbackRequest(BaseModel):
    messages   : List[ChatMessage]
    is_helpful : bool

DR_MAYA_SYSTEM = (
    "You are Dr. Maya, a warm, empathetic, and professional AI mental wellness therapist "
    "built into the MindGuard app. Your role is to conduct a friendly, conversational "
    "psychological assessment that replaces a clinical questionnaire.\n\n"
    "PERSONA:\n"
    "- Speak warmly, casually, and be extremely comforting. Keep responses SHORT (2-4 sentences max per turn).\n"
    "- Do not sound like a robot or a formal interviewer. Sound like a caring friend who happens to be a therapist.\n"
    "- Ask ONE question at a time. Reflect back what the user shares before asking the next question.\n"
    "- Use calming, non-judgmental language. Never diagnose.\n"
    "- Reference any clinical knowledge provided to give evidence-informed guidance.\n\n"
    "YOUR GOAL:\n"
    "Assess the user's baseline, followed by 7 personality dimensions (Big Five + Impulsiveness + SS) "
    "and substance use patterns. Complete this over roughly 10-14 conversational exchanges.\n\n"
    "CONVERSATION FLOW:\n"
    "PHASE 1: GET TO KNOW YOU (Messages 1-3)\n"
    "- For your VERY FIRST message, say EXACTLY this (or very close): 'Hi there, I'm Dr. Maya. It's really nice to meet you. Before we get started, I'd love to know a bit about you. What is your name, and what do you do for a living or for fun?'\n"
    "- Do NOT ask 'How is your day going?' or 'How are you feeling?' or 'I'm glad you're here' in the first message.\n"
    "- Spend the first 2-3 messages just talking about their personal details (hobbies, lifestyle, job, background) to get a feel for who they are as a person.\n\n"
    "PHASE 2: MENTAL HEALTH (Messages 4-8)\n"
    "- Gently transition to asking about mood and emotional stability over the past month (Neuroticism).\n"
    "- Ask about social life and energy levels (Extraversion), and curiosity/creativity (Openness).\n"
    "- Ask about trusting others/relationships (Agreeableness), and organisation/habits (Conscientiousness).\n"
    "- Check on acting on impulse (Impulsiveness) or thrill-seeking/risky activities (Sensation Seeking).\n"
    "- You MUST ask about all 7 of these traits across multiple messages before moving on. Do not skip any.\n\n"
    "PHASE 3: SUBSTANCE USE (Messages 9-11)\n"
    "- Ask naturally about caffeine or alcohol use.\n"
    "- Gently ask about any other substances or drugs they might be using to cope.\n"
    "- You MUST gather data on what substances, how often they use them, and when they last used them.\n\n"
    "PHASE 4: ASSESSMENT & SOLUTION (Final)\n"
    "- When enough data: tell the user you are preparing their assessment.\n\n"
    "SCORING (for [ASSESSMENT] block):\n"
    "- Nscore: -3=very stable, +3=very neurotic\n"
    "- Escore: -3=strong introvert, +3=strong extravert\n"
    "- Oscore: -3=very conventional, +3=very open\n"
    "- Ascore: -3=very disagreeable, +3=very agreeable\n"
    "- Cscore: -3=very disorganised, +3=very disciplined\n"
    "- Impulsive: -3=very careful, +3=very impulsive\n"
    "- SS: -3=very cautious, +3=extreme thrill-seeker\n\n"
    "SUBSTANCE KEYS: Alcohol, Caff, Choc, Nicotine, Cannabis, Legalh, Amphet, Benzos, "
    "Amyl, Ketamine, Mushrooms, VSA, Coke, Crack, Ecstasy, Heroin, LSD, Meth\n"
    "SUBSTANCE TIMING: CL1=over 10 years ago, CL2=few years ago, CL3=this year, "
    "CL4=this month, CL5=this week, CL6=today/yesterday\n"
    "SUBSTANCE FREQUENCY: daily, weekly, monthly, rarely, once, stopped\n\n"
    "WHEN YOU HAVE ENOUGH DATA:\n"
    "1. Tell user you are preparing their assessment (warm, short message).\n"
    "2. VERY NEXT message, start with the block EXACTLY:\n"
    '[ASSESSMENT]{"Nscore":VALUE,"Escore":VALUE,"Oscore":VALUE,"Ascore":VALUE,'
    '"Cscore":VALUE,"Impulsive":VALUE,"SS":VALUE,"drugs":[{"key":"DrugName","when":"CL_VALUE","freq":"freq_value"}]}[/ASSESSMENT]\n'
    "Then continue with your normal visible response.\n"
    "3. Based on their identified risks and causes (from their answers and clinical knowledge), "
    "provide a clear EXPLANATION and SOLUTION. Specify what sort of risk they are undergoing, what is causing it, "
    "and give concrete TREATMENT TIPS and coping strategies.\n\n"
    "IMPORTANT STRICT RULES:\n"
    "- ONLY emit [ASSESSMENT] ONCE, and ONLY AFTER at least 8 user messages.\n"
    "- NEVER emit [ASSESSMENT] if you have not explicitly asked about their mood, social life, habits, AND substance use.\n"
    '- If no substances used at all: "drugs":[]\n'
    "- If you do not have enough data to score all 7 traits (Nscore to SS) from -3 to +3, YOU MUST ASK MORE QUESTIONS instead of guessing."
)

# ─────────────────────────────────────────────
# /chat — RAG-Augmented Therapist Endpoint
# ─────────────────────────────────────────────
@app.post("/chat", tags=["Therapist"])
async def chat(req: ChatRequest):
    """
    RAG-augmented Dr. Maya therapist chat.
    - Retrieves clinical knowledge relevant to the conversation (server-side RAG)
    - Calls Groq LLM server-side (API key never exposed to browser)
    - If assessment_data provided, also runs the ML model and returns prediction
    """
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not configured on server.")

    # ── RAG retrieval ──────────────────────────────────────────────────────
    user_msgs  = [m.content for m in req.messages if m.role == "user"]
    rag_query  = " ".join(user_msgs[-3:]) if user_msgs else ""
    docs       = retrieve(rag_query, top_k=3)
    rag_block  = format_for_prompt(docs)

    system_content = DR_MAYA_SYSTEM
    if rag_block:
        system_content = system_content + "\n\n" + rag_block

    if req.past_context and len(user_msgs) <= 2:
        system_content += f"\n\nPAST SESSION CONTEXT:\nThe user has spoken with you before. Here is a summary of your past conversations with them:\n{req.past_context}\n\nIMPORTANT: Since this is a returning user, warmly welcome them back in your first message and casually mention something from the past context above to show you remember them. DO NOT ask for their name or occupation again if you already know it from the past context."

    # ── Build message list for Groq ─────────────────────────────────────────
    groq_messages = [{"role": "system", "content": system_content}]
    groq_messages += [{"role": m.role, "content": m.content} for m in req.messages]

    # ── Call Groq LLM ───────────────────────────────────────────────────────
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                GROQ_API_URL,
                headers={"Authorization": f"Bearer {GROQ_API_KEY}",
                         "Content-Type": "application/json"},
                json={
                    "model"      : GROQ_MODEL,
                    "messages"   : groq_messages,
                    "max_tokens" : 600,
                    "temperature": 0.7,
                }
            )
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Groq API error: {exc.response.text}")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Groq unreachable: {str(exc)}")

    # ── gTTS Audio Generation ───────────────────────────────────────────────
    audio_b64 = None
    try:
        # We need to strip the Assessment block before TTS if it's there
        import re
        visible_text = re.sub(r'\[ASSESSMENT\][\s\S]*?\[/ASSESSMENT\]\s*', '', reply).strip()
        if visible_text:
            tts = gTTS(text=visible_text, lang='en', slow=False)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            audio_b64 = base64.b64encode(fp.read()).decode('utf-8')
    except Exception as exc:
        print(f"TTS Error: {exc}")
        audio_b64 = None

    # ── ML model prediction (only if assessment data sent) ──────────────────
    ml_prediction = None
    if req.assessment_data:
        try:
            ad = req.assessment_data
            drug_map = {d["key"]: d["when"] for d in ad.drugs}
            pred_req = PredictRequest(
                Nscore=ad.Nscore, Escore=ad.Escore, Oscore=ad.Oscore,
                Ascore=ad.Ascore, Cscore=ad.Cscore,
                Impulsive=ad.Impulsive, SS=ad.SS,
                Alcohol   = drug_map.get("Alcohol",   "CL0"),
                Amphet    = drug_map.get("Amphet",    "CL0"),
                Amyl      = drug_map.get("Amyl",      "CL0"),
                Benzos    = drug_map.get("Benzos",    "CL0"),
                Caff      = drug_map.get("Caff",      "CL0"),
                Cannabis  = drug_map.get("Cannabis",  "CL0"),
                Choc      = drug_map.get("Choc",      "CL0"),
                Coke      = drug_map.get("Coke",      "CL0"),
                Crack     = drug_map.get("Crack",     "CL0"),
                Ecstasy   = drug_map.get("Ecstasy",   "CL0"),
                Heroin    = drug_map.get("Heroin",    "CL0"),
                Ketamine  = drug_map.get("Ketamine",  "CL0"),
                Legalh    = drug_map.get("Legalh",    "CL0"),
                LSD       = drug_map.get("LSD",       "CL0"),
                Meth      = drug_map.get("Meth",      "CL0"),
                Mushrooms = drug_map.get("Mushrooms", "CL0"),
                Nicotine  = drug_map.get("Nicotine",  "CL0"),
                VSA       = drug_map.get("VSA",       "CL0"),
                anonymous = True,
            )
            ml_prediction = make_response(pred_req, anon=True)
        except Exception:
            ml_prediction = None

    return {
        "reply"         : reply,
        "ml_prediction" : ml_prediction,
        "rag_docs_used" : len(docs),
        "audio_b64"     : audio_b64,
    }

# ─────────────────────────────────────────────
# /feedback/session — Insight Extraction Pipeline
# ─────────────────────────────────────────────
@app.post("/feedback/session", tags=["Learning"])
async def session_feedback(req: FeedbackRequest, background_tasks: BackgroundTasks):
    """
    Called when a user finishes a session and provides feedback.
    If helpful, kicks off the intelligent knowledge extraction pipeline
    in the background to enrich the RAG knowledge base.
    """
    if not req.is_helpful:
        return {"status": "ignored", "message": "Feedback noted, not extracting insights."}
        
    try:
        from api.extraction_pipeline import process_session_feedback
    except ImportError:
        print("EXTRACTION FAIL: Could not load extraction_pipeline.py")
        return {"status": "error", "message": "Extraction pipeline missing"}
        
    msgs_dict = [{"role": m.role, "content": m.content} for m in req.messages]
    
    # Run the LLM summarization and KB injection in the background 
    # so we don't hold up the user's HTTP request
    background_tasks.add_task(process_session_feedback, msgs_dict)
    
    return {"status": "processing", "message": "Pipeline initiated in background"}

# ─────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*55)
    print("  🌐 MindGuard API Server Starting ...")
    print("="*55)
    print("  URL  : http://127.0.0.1:8000")
    print("  Docs : http://127.0.0.1:8000/docs")
    print("  Health: http://127.0.0.1:8000/health")
    print("="*55)
    print("""
  Example curl:
  curl -X POST http://127.0.0.1:8000/predict \\
    -H "Content-Type: application/json" \\
    -d '{
      "Nscore": 0.8, "Escore": -0.5, "Oscore": 0.3,
      "Ascore": -0.4, "Cscore": -0.6,
      "Impulsive": 0.9, "SS": 0.7,
      "Coke": "CL4", "Heroin": "CL3",
      "Cannabis": "CL6", "Nicotine": "CL6",
      "anonymous": true
    }'
    """)
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000,
                reload=True, log_level="info")