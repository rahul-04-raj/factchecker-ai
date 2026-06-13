"""
Claim Extraction Module
Uses LangChain + Groq (Llama 3.3 70B) to identify factual claims from text.
"""

from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
import os
import time


def extract_claims(text: str) -> list[str]:
    """
    Extract specific factual claims from the given text using Groq (Llama 3.3).
    
    Args:
        text: Raw text extracted from the PDF
        
    Returns:
        List of extracted claim strings
    """
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a fact-checking assistant. Your job is to extract 
specific, verifiable factual claims from the given text.

Focus on:
- Statistics and numbers (e.g., "X% of users prefer...")
- Dates and timelines (e.g., "Founded in 2015")
- Financial figures (e.g., "Revenue of $10 billion")
- Technical specifications
- Rankings and comparisons
- Any statement that can be verified against real-world data

Rules:
- Extract each claim as a complete, self-contained sentence
- Include enough context so the claim can be verified independently
- Do NOT extract opinions, subjective statements, or marketing fluff
- Return ONLY the claims, one per line, numbered
- Extract at most 10 most important claims"""),
        ("human", "Extract factual claims from this text:\n\n{text}")
    ])

    chain = prompt | llm

    # Retry with backoff for rate limits
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = chain.invoke({"text": text[:8000]})
            break
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = 15 * (attempt + 1)
                time.sleep(wait_time)
            else:
                raise e

    # Parse the numbered list into a clean list of claims
    claims = []
    for line in response.content.strip().split("\n"):
        line = line.strip()
        if line:
            cleaned = line.lstrip("0123456789.)-) ").strip()
            if cleaned:
                claims.append(cleaned)

    return claims
