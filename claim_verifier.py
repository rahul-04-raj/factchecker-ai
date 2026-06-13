"""
Claim Verification Module
Uses LangChain + Groq (Llama 3.3 70B) to compare claims against web search evidence
and produce a verification verdict.
"""

from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from web_searcher import search_web
import os
import time


def verify_single_claim(claim: str) -> dict:
    """
    Verify a single claim by searching the web and using Groq/Llama to judge accuracy.
    
    Args:
        claim: The factual claim to verify
        
    Returns:
        Dict with keys: 'claim', 'status', 'explanation', 'correct_info', 'sources'
    """
    # Step 1: Search the web for evidence
    search_results = search_web(claim)
    
    # Format search results as context for the LLM
    evidence = ""
    sources = []
    for i, result in enumerate(search_results, 1):
        evidence += f"\n[Source {i}]: {result['title']}\n{result['snippet']}\nURL: {result['link']}\n"
        if result['link']:
            sources.append(result['link'])
    
    if not evidence.strip():
        evidence = "No search results found for this claim."
    
    # Step 2: Use Groq/Llama to judge the claim against evidence
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a fact-checking expert. Given a claim and web search evidence, 
determine whether the claim is accurate.

You MUST respond in EXACTLY this format (use these exact labels):

STATUS: [Verified / Inaccurate / False]
EXPLANATION: [1-2 sentence explanation of your reasoning]
CORRECT_INFO: [If inaccurate or false, provide the correct fact. If verified, write "N/A"]

Status definitions:
- Verified: The claim matches the evidence from web sources
- Inaccurate: The claim contains outdated or wrong numbers/dates/facts, but is partially based on reality
- False: No evidence supports this claim, or it is completely fabricated

Be strict. If numbers don't match exactly, mark as Inaccurate and provide the correct number."""),
        ("human", """Claim: {claim}

Web Evidence:
{evidence}

Verify this claim:""")
    ])

    chain = prompt | llm

    # Retry with backoff for rate limits
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = chain.invoke({"claim": claim, "evidence": evidence})
            break
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = 15 * (attempt + 1)
                time.sleep(wait_time)
            else:
                raise e
    
    # Parse the structured response
    result = {
        "claim": claim,
        "status": "False",  # Default
        "explanation": "",
        "correct_info": "",
        "sources": sources[:3]
    }
    
    for line in response.content.strip().split("\n"):
        line = line.strip()
        if line.startswith("STATUS:"):
            status = line.replace("STATUS:", "").strip()
            if "verified" in status.lower():
                result["status"] = "Verified ✅"
            elif "inaccurate" in status.lower():
                result["status"] = "Inaccurate ⚠️"
            else:
                result["status"] = "False ❌"
        elif line.startswith("EXPLANATION:"):
            result["explanation"] = line.replace("EXPLANATION:", "").strip()
        elif line.startswith("CORRECT_INFO:"):
            result["correct_info"] = line.replace("CORRECT_INFO:", "").strip()
    
    return result


def verify_all_claims(claims: list[str]) -> list[dict]:
    """
    Verify a list of claims against web evidence.
    
    Args:
        claims: List of factual claim strings
        
    Returns:
        List of verification result dicts
    """
    results = []
    for i, claim in enumerate(claims):
        result = verify_single_claim(claim)
        results.append(result)
        # Delay between claims to avoid DuckDuckGo rate limiting
        if i < len(claims) - 1:
            time.sleep(8)
    return results
