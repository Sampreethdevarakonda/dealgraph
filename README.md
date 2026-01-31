# DealGraph

**DealGraph** is an AI-powered engine that extracts structured investment relationships (investor ↔ investee) from unstructured news articles and transforms them into a machine-readable commercial intelligence graph.

It converts raw articles into clean, structured data that can power:

* Market intelligence platforms
* Revenue intelligence systems
* Commercial graph systems
* RAG / AI knowledge bases
* Graph databases (Neo4j, Neptune, etc.)

## 🧱 Architecture

```
Sources (RSS / URLs)
        ↓
Article Fetcher
        ↓
Content Extractor
        ↓
LLM Semantic Filter
        ↓
Entity Extractor
        ↓
Relationship Builder
        ↓
Structured JSON Output
```

---

## 📦 Prerequisites

Create a `.env` file in the project root:

```env
OPENAI_API_KEY="your-key"
SERP_API_KEY="your-key"  # Optional but recommended
```

---

## 🛠 Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## 🚀 Quick Usage Guide

### Using virtual environment

```bash
source venv/bin/activate
python -m main --fetch-articles
deactivate
```

---

## 🧪 Command Examples

### 1. Auto-fetch investment articles (Recommended)

```bash
python -m main --fetch-articles
```

This will:

* Fetch TechCrunch articles from the venture category
* Use AI to filter real investment content
* Extract investors and investees
* Build structured relationships
* Output normalized JSON

---

### 2. Process specific article URLs

```bash
python -m main --articles \
 https://techcrunch.com/2025/10/21/serval-raises-47-million-to-bring-ai-agent-to-it-service-management
 https://techcrunch.com/2026/01/27/northwood-space-secures-a-100m-series-b-and-a-50m-space-force-contract https://techcrunch.com --print-all
```

---

### 3. Fetch more articles and process more results

```bash
python -m main --fetch-articles --num-articles 50 --max-process 10
```

---

### 4. Print full structured output

```bash
python -m main --fetch-articles --print-all
```

---

## 📤 Sample Output

```json
[
  {
    "investor_name": ["Redpoint Ventures", "First Round", "General Catalyst", "Box Group"],
    "investor_linkedin_url": [
      "https://www.linkedin.com/company/redpointventures",
      "https://www.linkedin.com/company/first-round-capital",
      "https://www.linkedin.com/company/general-catalyst",
      "https://www.linkedin.com/company/boxgroup"
    ],
    "investee_name": "Serval",
    "investee_linkedin_url": "https://www.linkedin.com/company/getserval",
    "article_link": "https://techcrunch.com/2025/10/21/serval-raises-47-million-to-bring-ai-agent-to-it-service-management"
  }
]
```