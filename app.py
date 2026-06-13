"""
Fact-Checker Web App
A Streamlit app that verifies claims from uploaded PDFs against live web data.

Architecture:
1. User uploads PDF → PyPDF extracts text
2. LangChain + Gemini extracts factual claims
3. DuckDuckGo searches the web for each claim
4. LangChain + Gemini compares claim vs evidence → verdict

Usage:
    streamlit run app.py
"""

import streamlit as st
from dotenv import load_dotenv
import os

from pdf_extractor import extract_text_from_pdf
from claim_extractor import extract_claims
from claim_verifier import verify_all_claims

# Load API keys from .env file
load_dotenv()

# ─── Page Configuration ───
st.set_page_config(
    page_title="Fact Checker AI",
    page_icon="🔍",
    layout="wide"
)

# ─── Custom Styling ───
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
    }
    .claim-card {
        background-color: #f8f9fa;
        color: #000000;
        border-radius: 10px;
        padding: 1.2rem;
        margin: 0.8rem 0;
        border-left: 5px solid #ccc;
    }
    .verified {
        border-left-color: #28a745;
        background-color: #f0fff4;
    }
    .inaccurate {
        border-left-color: #ffc107;
        background-color: #fffbeb;
    }
    .false-claim {
        border-left-color: #dc3545;
        background-color: #fff5f5;
    }
    .stat-box {
        text-align: center;
        padding: 1rem;
        border-radius: 10px;
        font-size: 1.5rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ─── Header ───
st.markdown("<div class='main-header'>", unsafe_allow_html=True)
st.title("🔍 Fact-Checker AI")
st.markdown("*Upload a PDF and let AI verify the claims against live web data.*")
st.markdown("</div>", unsafe_allow_html=True)

# ─── Sidebar ───
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("---")
    st.markdown("""
    ### How it works
    1. 📄 Upload a PDF document
    2. 🔎 AI extracts factual claims
    3. 🌐 Each claim is searched on the web
    4. ✅ Claims are verified against evidence
    
    ### Tech Stack
    - **LLM**: Llama 3.3 70B (via Groq)
    - **Search**: DuckDuckGo (live web)
    - **Framework**: LangChain + Streamlit
    """)
    
    # Check if API key is configured
    if not os.getenv("GROQ_API_KEY"):
        st.error("⚠️ GROQ_API_KEY not found in .env file!")
    else:
        st.success("✅ API key loaded from .env")

# ─── Main Content ───
uploaded_file = st.file_uploader(
    "Upload a PDF document to fact-check",
    type=["pdf"],
    help="Upload any PDF containing factual claims, statistics, or data"
)

# Check if API key is available
api_key_available = bool(os.getenv("GROQ_API_KEY"))

if uploaded_file and api_key_available:
    
    if st.button("🚀 Start Fact-Checking", type="primary", use_container_width=True):
        
        # Step 1: Extract text from PDF
        with st.status("🔄 Processing your document...", expanded=True) as status:
            
            st.write("📄 Extracting text from PDF...")
            text = extract_text_from_pdf(uploaded_file)
            
            if not text:
                st.error("Could not extract any text from the PDF. Please try a different file.")
                st.stop()
            
            st.write(f"✅ Extracted {len(text)} characters from the PDF")
            
            # Step 2: Extract claims
            st.write("🔎 Identifying factual claims...")
            claims = extract_claims(text)
            st.write(f"✅ Found {len(claims)} verifiable claims")
            
            if not claims:
                st.warning("No factual claims were found in this document.")
                st.stop()
            
            # Step 3: Verify each claim
            st.write("🌐 Verifying claims against live web data...")
            results = verify_all_claims(claims)
            
            status.update(label="✅ Fact-checking complete!", state="complete")
        
        # ─── Results Section ───
        st.markdown("---")
        st.header("📊 Fact-Check Results")
        
        # Summary statistics
        verified = sum(1 for r in results if "Verified" in r["status"])
        inaccurate = sum(1 for r in results if "Inaccurate" in r["status"])
        false_claims = sum(1 for r in results if "False" in r["status"])
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Claims", len(results))
        with col2:
            st.metric("✅ Verified", verified)
        with col3:
            st.metric("⚠️ Inaccurate", inaccurate)
        with col4:
            st.metric("❌ False", false_claims)
        
        st.markdown("---")
        
        # Detailed results
        for i, result in enumerate(results, 1):
            
            # Determine card styling
            if "Verified" in result["status"]:
                card_class = "verified"
            elif "Inaccurate" in result["status"]:
                card_class = "inaccurate"
            else:
                card_class = "false-claim"
            
            st.markdown(f"""
            <div class='claim-card {card_class}'>
                <strong>Claim {i}:</strong> {result['claim']}<br>
                <strong>Status:</strong> {result['status']}<br>
                <strong>Explanation:</strong> {result['explanation']}
            </div>
            """, unsafe_allow_html=True)
            
            # Show correct info if claim is wrong
            if result["correct_info"] and result["correct_info"] != "N/A":
                st.info(f"📌 **Correct Information:** {result['correct_info']}")
            
            # Show sources
            if result["sources"]:
                with st.expander(f"🔗 Sources for Claim {i}"):
                    for source in result["sources"]:
                        st.markdown(f"- [{source}]({source})")
        
        # ─── Summary at the bottom ───
        st.markdown("---")
        if false_claims > 0 or inaccurate > 0:
            st.error(
                f"⚠️ Found {inaccurate + false_claims} problematic claims "
                f"({inaccurate} inaccurate, {false_claims} false). "
                f"Review the flagged items above."
            )
        else:
            st.success("✅ All claims in this document appear to be verified!")

elif uploaded_file and not api_key_available:
    st.error("⚠️ GROQ_API_KEY not found. Please add it to your .env file.")
