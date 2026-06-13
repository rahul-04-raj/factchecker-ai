"""
Web Search Module
Uses DuckDuckGo Search (completely free, no API key needed) to find evidence.
Includes retry logic and delays to avoid rate limiting.
"""

from duckduckgo_search import DDGS
import time


def search_web(query: str) -> list[dict]:
    """
    Search the web using DuckDuckGo (free, no API key required).
    Retries with backoff if rate-limited.
    
    Args:
        query: Search query string
        
    Returns:
        List of search result dicts with 'title', 'snippet', and 'link'
    """
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            with DDGS() as ddgs:
                raw_results = ddgs.text(query, max_results=3)
            
            results = []
            for item in raw_results:
                results.append({
                    "title": item.get("title", ""),
                    "snippet": item.get("body", ""),
                    "link": item.get("href", "")
                })
            
            return results

        except Exception as e:
            error_msg = str(e)
            if ("Ratelimit" in error_msg or "202" in error_msg) and attempt < max_retries - 1:
                wait_time = 10 * (attempt + 1)  # 10s, 20s, 30s
                print(f"Rate limited, waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                print(f"Search error: {e}")
                return []
    
    return []
