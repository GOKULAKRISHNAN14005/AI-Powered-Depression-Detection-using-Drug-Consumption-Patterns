import os
import json
import asyncio
import httpx
from bs4 import BeautifulSoup

# Ensure we can import from api
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.knowledge_base import add_document, retrieve

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "llama-3.3-70b-versatile"

# Provide fallback for testing
if not GROQ_API_KEY:
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
        GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    except ImportError:
        pass

# Hardcoded official sources to scrape
SOURCES = [
    {
        "name": "WHO Depression Fact Sheet",
        "url": "https://www.who.int/news-room/fact-sheets/detail/depression",
        "topic": "who_depression_facts"
    },
    {
        "name": "NIMH Anxiety Disorders",
        "url": "https://www.nimh.nih.gov/health/topics/anxiety-disorders",
        "topic": "nimh_anxiety_facts"
    }
]

async def fetch_and_clean_html(url: str) -> str:
    """Download a webpage and strip out all HTML tags to get raw text."""
    print(f"🌍 Fetching data from: {url}")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            
            # Parse HTML and extract text
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # Remove scripts, styles, and empty elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
                
            text = soup.get_text(separator=' ', strip=True)
            
            # Basic cleanup of extra whitespace
            import re
            text = re.sub(r'\s+', ' ', text)
            
            print(f"✅ Downloaded and cleaned {len(text)} characters of text.")
            return text
        except Exception as e:
            print(f"❌ Failed to fetch {url}: {e}")
            return ""

async def extract_facts_via_llm(text: str, source_name: str, topic_tag: str) -> list:
    """Send the raw text to Groq LLM to extract JSON facts."""
    if not GROQ_API_KEY:
        print("❌ Cannot extract facts: GROQ_API_KEY is missing.")
        return []
        
    print(f"🧠 Asking Groq to extract clinical insights for {source_name}...")
    
    # We truncate the text to ~15,000 characters to fit well within Groq's context window
    truncated_text = text[:15000]
    
    prompt = f"""
    You are an expert clinical data extraction AI.
    I am providing you with the raw text scraped from an official health webpage ({source_name}).
    
    YOUR GOAL: Extract 3 to 5 of the most important, factual, and scientifically accurate clinical insights, statistics, or treatment guidelines found in this text.
    
    RULES:
    1. Write each insight as a standalone, generalized clinical fact (2-4 sentences max).
    2. Ensure the facts include important statistics or core definitions if present.
    3. MUST output in strict JSON format.
    
    JSON FORMAT MUST BE EXACTLY:
    {{
        "insights": [
            {{
                "topic": "{topic_tag}",
                "content": "The clinical insight sentence..."
            }}
        ]
    }}
    
    RAW WEBPAGE TEXT:
    {truncated_text}
    """
    
    system_prompt = "You extract clinical knowledge from raw webpage text in strict JSON format."
    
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
                        {"role": "user", "content": prompt}
                    ],
                    "response_format": {"type": "json_object"},
                    "max_tokens": 1500,
                    "temperature": 0.2
                }
            )
            resp.raise_for_status()
            llm_response = resp.json()["choices"][0]["message"]["content"]
            
            data = json.loads(llm_response)
            return data.get("insights", [])
            
        except Exception as e:
            print(f"❌ Groq API error: {e}")
            return []

async def run_ingestion():
    print("\n" + "="*50)
    print(" 🚀 STARTING OFFICIAL DATA INGESTION PIPELINE")
    print("="*50)
    
    total_added = 0
    
    for source in SOURCES:
        text = await fetch_and_clean_html(source["url"])
        if not text:
            continue
            
        insights = await extract_facts_via_llm(text, source["name"], source["topic"])
        
        if not insights:
            print(f"⚠️ No insights extracted from {source['name']}.")
            continue
            
        print(f"📊 Extracted {len(insights)} potential insights. Running deduplication check...")
        
        source_added = 0
        for insight in insights:
            content = insight.get("content", "")
            topic = insight.get("topic", source["topic"])
            
            if not content:
                continue
                
            # DEDUPLICATION CHECK via TF-IDF
            # If the closest document has a similarity > 0.85, we assume we already know it.
            similar_docs = retrieve(content, top_k=1)
            is_dup = False
            if similar_docs:
                closest_score = similar_docs[0].get("relevance_score", 0)
                if closest_score > 0.85:
                    print(f"  [SKIP] Duplicate found (score {closest_score}): {content[:60]}...")
                    is_dup = True
                    
            if not is_dup:
                success = add_document(topic, content)
                if success:
                    source_added += 1
                    total_added += 1
                    print(f"  [ADD] New Knowledge: {content[:80]}...")
                    
        print(f"✅ Finished processing {source['name']}. Added {source_added} new facts to KB.\n")
        
    print("="*50)
    print(f" 🎉 PIPELINE COMPLETE. Total new facts injected: {total_added}")
    print("="*50 + "\n")

if __name__ == "__main__":
    asyncio.run(run_ingestion())
