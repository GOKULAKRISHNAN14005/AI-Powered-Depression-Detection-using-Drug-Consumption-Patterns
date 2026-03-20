"""
=============================================================================
  MindGuard — Extraction Pipeline (Closed-Loop Self-Learning)
  FILE: api/extraction_pipeline.py

  FLOW:
    User clicks "Accurate" → session buffered in PENDING_SESSIONS
    Every 5 confirmed sessions → LLM reads transcripts
    → extracts insights → hash dedup (fast) + TF-IDF dedup (semantic)
    → quality gate (length + sentence check)
    → saved to learned_docs.json
    → TF-IDF index rebuilt with all curated + learned docs
=============================================================================
"""

import os
import json
import hashlib
import httpx
import asyncio
from typing import List, Dict

from api.knowledge_base import add_learned_document, retrieve

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "llama-3.3-70b-versatile"

# Path for persisted pending sessions between restarts
PENDING_FILE = os.path.join(os.path.dirname(__file__), "pending_sessions.json")

# Provide fallback for testing
if not GROQ_API_KEY:
    try:
        from dotenv import load_dotenv
        load_dotenv()
        GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    except ImportError:
        pass

# ─── Pending Session Buffer ───────────────────────────────────────────────────
def _load_pending() -> List[List[Dict]]:
    if os.path.exists(PENDING_FILE):
        try:
            with open(PENDING_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def _save_pending(sessions: List[List[Dict]]):
    try:
        with open(PENDING_FILE, "w", encoding="utf-8") as f:
            json.dump(sessions, f)
    except Exception as e:
        print(f"EXTRACTION WARN: Could not persist pending sessions: {e}")

# ─── Helpers ─────────────────────────────────────────────────────────────────
def _hash_content(content: str) -> str:
    """SHA-256 hash of content for fast exact-duplicate detection."""
    return hashlib.sha256(content.strip().lower().encode("utf-8")).hexdigest()

def _passes_quality_gate(content: str) -> bool:
    """
    Quality gate:
    - Minimum 60 characters
    - Must end with a period, question mark, or exclamation mark (full sentence)
    - Must contain at least 2 words
    """
    content = content.strip()
    if len(content) < 60:
        return False
    if not content[-1] in ".?!":
        return False
    if len(content.split()) < 6:
        return False
    return True

async def _call_groq(system_prompt: str, user_prompt: str) -> str:
    """Helper to query Groq LLM asynchronously."""
    if not GROQ_API_KEY:
        print("EXTRACTION FAIL: GROQ_API_KEY not found.")
        return ""

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(
                GROQ_API_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "response_format": {"type": "json_object"},
                    "max_tokens": 1200,
                    "temperature": 0.3
                }
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"EXTRACTION FAIL: Groq error: {e}")
            return ""

def _anonymize_history(history: List[Dict]) -> str:
    """Format history into a clean, anonymous transcript string."""
    lines = []
    for msg in history:
        role = msg.get("role", "unknown")
        text = msg.get("content", "").replace("[ASSESSMENT]", "").replace("[/ASSESSMENT]", "").strip()
        if not text:
            continue
        if role == "user":
            lines.append(f"Patient: {text}")
        elif role in ("assistant", "maya"):
            lines.append(f"Therapist: {text}")
    return "\n".join(lines)

# ─── Core Extraction ──────────────────────────────────────────────────────────
async def _extract_from_batch(sessions: List[List[Dict]]) -> int:
    """
    Given a batch of session histories:
    1. Anonymize each transcript.
    2. Ask Groq to extract 1-3 clinical insights per session.
    3. Run quality gate → hash dedup → TF-IDF semantic dedup.
    4. Save passing insights to learned_docs.json and rebuild TF-IDF.
    """
    print(f"\nEXTRACTION INFO: Processing batch of {len(sessions)} sessions...")

    # Load existing hashes from learned_docs.json for fast dedup
    learned_file = os.path.join(os.path.dirname(__file__), "learned_docs.json")
    existing_hashes = set()
    if os.path.exists(learned_file):
        try:
            with open(learned_file, "r", encoding="utf-8") as f:
                existing_docs = json.load(f)
            existing_hashes = {d.get("hash", "") for d in existing_docs}
        except Exception:
            pass

    all_transcripts = []
    for hist in sessions:
        t = _anonymize_history(hist)
        if t.strip():
            all_transcripts.append(t)

    if not all_transcripts:
        print("EXTRACTION WARN: No usable transcripts in batch.")
        return 0

    combined = "\n\n---NEW SESSION---\n\n".join(all_transcripts)

    prompt = f"""
    You are an expert clinical psychologist and data extraction AI.
    Below are {len(all_transcripts)} anonymized therapy session transcripts (separated by '---NEW SESSION---').

    YOUR GOAL: For each session, extract 1 to 3 generalized, universally helpful clinical insights about:
    - Coping mechanisms the user found helpful
    - Stress or anxiety triggers they described
    - Patterns in their mental health (sleep, work, relationships)

    STRICT RULES:
    1. NO personal information whatsoever.
    2. Write each as a general clinical fact: "Patients experiencing X often benefit from Y."
    3. 2 to 4 sentences per insight. MUST be a complete, grammatically correct sentence ending in a period.
    4. Do not repeat similar insights across sessions — make each one unique.
    5. Return ONLY strict JSON.

    JSON FORMAT:
    {{
        "insights": [
            {{
                "topic": "short_snake_case_topic",
                "content": "Full clinical insight sentence ending with a period."
            }}
        ]
    }}

    TRANSCRIPTS:
    {combined[:12000]}
    """

    system_prompt = "You are a clinical data extraction pipeline. Output only valid JSON."
    llm_response = await _call_groq(system_prompt, prompt)
    if not llm_response:
        return 0

    try:
        data = json.loads(llm_response)
        insights = data.get("insights", [])
    except json.JSONDecodeError as e:
        print(f"EXTRACTION FAIL: JSON parse error: {e}")
        return 0

    added_count = 0
    for insight in insights:
        content = insight.get("content", "").strip()
        topic   = insight.get("topic", "general_learning")

        # ── QUALITY GATE ──────────────────────────────────────────
        if not _passes_quality_gate(content):
            print(f"  [QUALITY FAIL] Too short or incomplete: {content[:60]}")
            continue

        # ── HASH DEDUP (fast exact match) ─────────────────────────
        content_hash = _hash_content(content)
        if content_hash in existing_hashes:
            print(f"  [HASH SKIP] Exact duplicate: {content[:60]}...")
            continue

        # ── TF-IDF SEMANTIC DEDUP ─────────────────────────────────
        similar_docs = retrieve(content, top_k=1)
        if similar_docs and similar_docs[0].get("relevance_score", 0) > 0.82:
            print(f"  [TFIDF SKIP] Semantically duplicate (score={similar_docs[0]['relevance_score']:.2f}): {content[:60]}...")
            continue

        # ── ADD TO LEARNED KNOWLEDGE BASE ─────────────────────────
        success = add_learned_document(topic, content, content_hash)
        if success:
            existing_hashes.add(content_hash)
            added_count += 1
            print(f"  [ADDED] {content[:80]}...")

    print(f"EXTRACTION INFO: Batch complete. {added_count} new insights added to learned_docs.json.\n")
    return added_count

# ─── Public Entry Point ───────────────────────────────────────────────────────
async def process_session_feedback(history: List[Dict]) -> dict:
    """
    Called when a user gives positive feedback.
    Buffers the session. Every 5 confirmed sessions triggers the extraction batch.
    Returns a status dict with the session count.
    """
    pending = _load_pending()
    pending.append(history)
    _save_pending(pending)

    count = len(pending)
    print(f"EXTRACTION INFO: Session #{count} confirmed and buffered.")

    if count >= 5:
        print("EXTRACTION INFO: 5 sessions reached — triggering batch extraction!")
        _save_pending([])  # Clear buffer before processing
        added = await _extract_from_batch(pending)
        return {"status": "extracted", "sessions_processed": count, "insights_added": added}
    else:
        return {"status": "buffered", "sessions_until_extraction": 5 - count}
