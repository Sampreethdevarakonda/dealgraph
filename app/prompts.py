from langchain_core.prompts import ChatPromptTemplate

def get_investment_filter_prompt():
    """Prompt to determine if article is about investment/funding"""
    return ChatPromptTemplate.from_messages([
        ("system", "You are an expert at identifying investment and funding news articles. Respond with only 'true' or 'false'."),
        ("user", """Does this article describe an actual investment, funding round, or capital raise?

Title: {title}
Description: {description}

Return 'true' only if the article is about:
- A company raising funding/investment
- A funding round announcement
- Venture capital investment news
- Acquisition with investment details

Return 'false' if it's about:
- Conference announcements
- General VC firm news
- Opinion pieces
- Personnel changes
- Product launches without funding

Respond with only: true or false""")
    ])

def get_extraction_prompt():
    """Prompt to extract investor-investee relationships with few-shot examples"""
    return ChatPromptTemplate.from_messages([
        ("system", "You are an expert at extracting structured investment data from news articles."),
        ("user", """Analyze the following TechCrunch article and extract ALL investor-investee relationships.

Article Title: {title}
Article Content: {content}

Extract:
1. Investor names (companies or individuals providing funding)
2. Investee/Startup names (companies receiving funding)

Rules:
- Extract ONLY actual investor-investee relationships mentioned in funding announcements
- Use exact company names as mentioned in the article
- If multiple investors for one investee, return a single entry with all investors in an array
- Return empty relationships array if no investment relationships found

FEW-SHOT EXAMPLES:

Example 1:
Title: "Anthropic raises $450M Series C led by Spark Capital"
Content: "AI safety startup Anthropic announced today it has raised $450 million in Series C funding. The round was led by Spark Capital, with participation from Google, Salesforce Ventures, and Zoom."

Output:
{{
  "relationships": [
    {{"investor_name": ["Spark Capital", "Google", "Salesforce Ventures", "Zoom"], "investee_name": "Anthropic", "article_link": "..."}}
  ]
}}

Example 2:
Title: "Scale AI closes $1B Series F at $13.8B valuation"
Content: "Scale AI, the data labeling platform, has raised $1 billion in Series F funding at a $13.8 billion valuation. Accel led the round with participation from existing investors including Index Ventures, Founders Fund, and new investor Coatue."

Output:
{{
  "relationships": [
    {{"investor_name": ["Accel", "Index Ventures", "Founders Fund", "Coatue"], "investee_name": "Scale AI", "article_link": "..."}}
  ]
}}

Example 3:
Title: "TechCrunch Disrupt 2026 tickets on sale"
Content: "Join us at TechCrunch Disrupt 2026 for the biggest startup conference of the year."

Output:
{{
  "relationships": []
}}

Now analyze the actual article:

{format_instructions}""")
    ])
