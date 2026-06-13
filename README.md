# 🔍 Fact-Checker AI

An AI-powered web app that automates claim verification from PDF documents. Upload any PDF and the system will extract factual claims, cross-reference them against live web data, and flag inaccuracies.

## 🏗️ Architecture

```
PDF Upload → Text Extraction (PyPDF) → Claim Extraction (LangChain + Gemini)
    → Web Search (DuckDuckGo) → Claim Verification (LangChain + Gemini) → Report
```

### Modules

| Module | File | Purpose |
|--------|------|---------|
| PDF Extraction | `pdf_extractor.py` | Extracts raw text from PDF using PyPDF |
| Claim Extraction | `claim_extractor.py` | Uses LangChain + Gemini to identify verifiable claims |
| Web Search | `web_searcher.py` | Searches the web via DuckDuckGo (free, no API key) |
| Claim Verification | `claim_verifier.py` | Compares claims against evidence, produces verdicts |
| Web App | `app.py` | Streamlit frontend tying everything together |

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get API Key (Free)

- **Google Gemini API Key**: [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey) (completely free)

### 3. Set Up Environment

Create a `.env` file in the project root:

```bash
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 4. Run Locally

```bash
streamlit run app.py
```

## ☁️ Deploy to Streamlit Cloud

1. Push this code to a GitHub repository
2. Go to [https://share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Set the main file path to `app.py`
5. Add your `GOOGLE_API_KEY` in **Settings → Secrets**:
   ```toml
   GOOGLE_API_KEY = "your_gemini_api_key_here"
   ```
6. Deploy!

## 📊 How It Works

1. **Extract**: PyPDF reads the PDF and extracts all text
2. **Identify Claims**: Gemini identifies specific verifiable claims (stats, dates, figures)
3. **Search Web**: Each claim is searched on DuckDuckGo (live web data)
4. **Verify**: Gemini compares the claim against search results
5. **Report**: Each claim gets a verdict:
   - ✅ **Verified** — Matches web evidence
   - ⚠️ **Inaccurate** — Contains outdated or wrong data (correct info provided)
   - ❌ **False** — No evidence found or completely fabricated

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **LLM**: Google Gemini 2.0 Flash (free API)
- **PDF Parsing**: PyPDF
- **Web Search**: DuckDuckGo (free, no API key)
- **Framework**: LangChain
- **Deployment**: Streamlit Cloud
