import fitz
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import anthropic
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re
import os
import time
from typing import Optional

fields = {
    "Fund Name": "What is the exact legal name of the fund as specified in its charter?",
    "Sponsor": "Who is the parent entity responsible for the fund’s overall organization, governance, and management support? Specifically, provide the ultimate owner or controlling entity of the investment adviser (e.g., 'Ares Management').",
    "Inception Year": "When did the fund commence operations? Provide only the four-digit year.",
     "Total Return": (
    "What is the total return based on net asset value (NAV) for Class I shares for the most recent completed year? "
    "Only return the percentage value. If there are multiple years, pick the latest full calendar year."
    ),
    "Annualized Distribution Rate": (
    "What is the annualized distribution rate for Class I shares for the most recent year? "
    "IMPORTANT: If monthly distributions are mentioned (e.g., '$0.21430 per share' monthly), "
    "calculate: (monthly_distribution × 12) ÷ NAV_per_share × 100. "
    "Example: If monthly is $0.21430 and NAV is $27.61, then (0.21430 × 12) ÷ 27.61 × 100 = 9.32%. "
    "Always perform this calculation if monthly distribution and NAV are provided. "
    "Output only the percentage value (e.g., '9.32%')."
    ),
    "Net Asset Value": (
    "What is the fund’s total net asset value (NAV) at the end of the most recent reporting period among all the periods mentioned? "
    "Return only the consolidated NAV dollar amount for the most recent reporting period. "
    ),
    "Management Fee": (
    "What is the base management fee percentage charged by the fund as a percentage of net assets? "
    "If incentive fees or waivers are mentioned, you may note them briefly, but always provide the base management fee first. "
    "Return only the percentage rate."
    ),
    "Incentive Fee": (
    "What is the incentive fee percentage charged on net investment income? "
    "If a hurdle rate is mentioned, specify it as well (e.g., '12.5% (over a 5% hurdle)'). "
    "Return only the percentage and hurdle."
    ),
    "Sector Allocation": (
    "What is the fund's sector or industry allocation as of the most recent year? "
    "List the sectors and their corresponding percentages, as shown in the table. "
    "If possible, present at least the top 5 sectors and their percentages, followed by 'Other' and 'Total'."
    ),
    "Asset Allocation": (
    "What is the asset allocation by fair value hierarchy (Level 1, Level 2, Level 3) as of the most recent reporting date? "
    "Calculate the percentage of total investments for Level 1, Level 2, and Level 3. Format as: 'Level 1 = X%, Level 2 = Y%, Level 3 = Z%'."
    ),
    "Suitability Requirements": "What are the suitability requirements for investors? Include minimum income and net worth, and any state-specific limits.",
    "Minimum Investment": (
    "What is the minimum initial investment amount required to purchase shares in the fund? "
    "Return only the lowest dollar value mentioned, as a single value."
    ),
    "Liquidity": (
        "Summarize the liquidity available to investors, focusing on the maximum amount or percentage of shares or NAV eligible for repurchase in the fund's share repurchase program. "
        "If the fund allows quarterly repurchases up to a fixed percent, output only that core fact. "
    )
    }

# Shortened prompt to reduce token usage significantly
example_prompt = """Extract financial data from prospectus. Output only the value, no labels. If not found, say 'Not found' with brief reason.

Examples:
- Fund Name: "Ares Strategic Income Fund"
- Sponsor: "Ares Management" (parent entity of investment adviser)
- Inception Year: "2022" (4-digit year from commencement date)
- Total Return: "10.64%" (Class I, most recent year)
- Annualized Distribution Rate: "9.32%" (MUST calculate if monthly dist and NAV given: (monthly × 12) ÷ NAV × 100)
- Net Asset Value: "$5,900,696" (most recent period)
- Management Fee: "1.25%" (base annual rate)
- Incentive Fee: "12.5% (over 5% hurdle)"
- Sector Allocation: "Software: 21.8%, Healthcare: 9.0%, ..." (most recent, top sectors)
- Asset Allocation: "Level 1 = 0%, Level 2 = 48.6%, Level 3 = 51.4%"
- Suitability: "Income $70k + net worth $70k, OR net worth $250k"
- Minimum Investment: "$2,500" (lowest amount)
- Liquidity: "Quarterly up to 5% of NAV"

"""
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

def extract_inception_year(text: str) -> Optional[str]:
    patterns = [
        r"(inception\s+(?:date|year).{0,80}?)(?P<year>20\d{2}|19\d{2})",
        r"(commenc(?:ed|ement)\s+of\s+operations.{0,80}?)(?P<year>20\d{2}|19\d{2})",
        r"(began\s+trading.{0,80}?)(?P<year>20\d{2}|19\d{2})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group("year")
    return None


def extract_suitability_requirements(text: str) -> Optional[str]:
    blocks = re.split(r"\n\s*\n", text)
    keywords = ["suitability", "net worth", "income", "investor qualification", "financial suitability"]
    for block in blocks:
        if any(kw in block.lower() for kw in keywords):
            cleaned = " ".join(block.split())
            if cleaned:
                return cleaned
    return None

def extract_total_return(text: str) -> Optional[str]:
    """Fallback extraction for Total Return - look for percentage patterns"""
    patterns = [
        r"total\s+return.*?(?:class\s+i|common\s+shares).*?(\d+\.?\d*)\s*%",
        r"total\s+return.*?(\d+\.?\d*)\s*%.*?(?:class\s+i|most\s+recent)",
        r"(\d+\.?\d*)\s*%.*?total\s+return.*?(?:class\s+i|for\s+the\s+year)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return f"{match.group(1)}%"
    return None

def extract_distribution_rate(text: str) -> Optional[str]:
    """Fallback extraction for Annualized Distribution Rate"""
    # Multiple patterns to catch different formats
    
    # Pattern 1: Look for monthly distribution per share followed by NAV
    # Example: "$0.21430 per share" and "NAV $27.61" or "$27.61 for Class I"
    monthly_dist_patterns = [
        r"\$(\d+\.?\d+)\s+per\s+share",  # More specific: "$0.21430 per share"
        r"(?:monthly|each\s+month).*?\$(\d+\.?\d+)\s*(?:per\s+share)?",
        r"distribution.*?\$(\d+\.?\d+)\s*(?:per\s+share)?.*?(?:monthly|each\s+month)",
        r"\$(\d+\.?\d*)\s*(?:per\s+share)?.*?(?:monthly|distribution)",
    ]
    
    nav_patterns = [
        r"class\s+i.*?(?:at\s+year-end|year-end\s+\d+).*?\$(\d+[,\d]*\.?\d+)",  # "$27.61 for Class I at year-end 2024"
        r"\$(\d+[,\d]*\.?\d+).*?for\s+class\s+i.*?(?:at\s+year-end|year-end)",  # "$27.61 for Class I at year-end"
        r"(?:nav|net\s+asset\s+value).*?(?:per\s+share|of|is).*?\$(\d+[,\d]*\.?\d+)",
        r"nav.*?\$(\d+[,\d]*\.?\d+)",
        r"\$(\d+[,\d]*\.?\d*).*?(?:nav|for\s+class\s+i)",
        r"class\s+i.*?\$(\d+[,\d]*\.?\d*)",
    ]
    
    # Try to find monthly distribution amount
    monthly_dist = None
    for pattern in monthly_dist_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            try:
                monthly_dist = float(match.group(1))
                # Validate it's a reasonable monthly distribution (usually between 0.01 and 10)
                if 0.01 <= monthly_dist <= 10:
                    break
            except:
                continue
    
    # Try to find NAV per share
    nav_per_share = None
    for pattern in nav_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            try:
                nav_per_share = float(match.group(1).replace(',', ''))
                # Validate it's a reasonable NAV (usually between 1 and 1000)
                if 1 <= nav_per_share <= 1000:
                    break
            except:
                continue
    
    # Calculate annualized rate if we have both
    if monthly_dist and nav_per_share:
        try:
            annual_dist = monthly_dist * 12
            rate = (annual_dist / nav_per_share) * 100
            # Validate rate is reasonable (usually between 0% and 50%)
            if 0 <= rate <= 50:
                return f"{rate:.2f}%"
        except:
            pass
    
    # Pattern 2: Look for explicit annualized distribution rate
    rate_patterns = [
        r"annualized\s+distribution\s+rate.*?(\d+\.?\d*)\s*%",
        r"distribution\s+rate.*?(?:annualized|annual).*?(\d+\.?\d*)\s*%",
        r"annualized\s+yield.*?(\d+\.?\d*)\s*%",
    ]
    
    for pattern in rate_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            try:
                rate = float(match.group(1))
                if 0 <= rate <= 50:
                    return f"{rate:.2f}%"
            except:
                continue
    
    # Pattern 3: Look for quarterly distribution and calculate
    quarterly_patterns = [
        r"(?:quarterly|per\s+quarter).*?distribution.*?\$(\d+\.?\d*)",
        r"\$(\d+\.?\d*).*?(?:per\s+quarter|quarterly\s+distribution)",
    ]
    
    for pattern in quarterly_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match and nav_per_share:
            try:
                quarterly_dist = float(match.group(1))
                if 0.01 <= quarterly_dist <= 50:
                    annual_dist = quarterly_dist * 4
                    rate = (annual_dist / nav_per_share) * 100
                    if 0 <= rate <= 50:
                        return f"{rate:.2f}%"
            except:
                continue
    
    return None

def extract_liquidity(text: str) -> Optional[str]:
    """Fallback extraction for Liquidity terms"""
    patterns = [
        r"(?:quarterly|annual).*?liquidity.*?(\d+)\s*%",
        r"repurchase.*?(\d+)\s*%.*?nav",
        r"up\s+to\s+(\d+)\s*%.*?(?:nav|outstanding)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return f"Quarterly liquidity up to {match.group(1)}% of NAV"
    return None

def extract_sponsor(text: str) -> Optional[str]:
    """Fallback extraction for Sponsor - look for common sponsor patterns"""
    # Look for "managed by" or "investment adviser" patterns
    patterns = [
        r"(?:managed\s+by|investment\s+adviser).*?([A-Z][a-zA-Z\s&]+?)\s+(?:LLC|Corporation|Inc|L\.P\.)",
        r"([A-Z][a-zA-Z\s&]+?)\s+(?:Management|Capital|Partners).*?(?:LLC|Corporation|Inc)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            sponsor = match.group(1).strip()
            # Clean up common prefixes
            sponsor = re.sub(r'^(The|Our)\s+', '', sponsor, flags=re.IGNORECASE)
            if len(sponsor) > 2 and len(sponsor) < 50:
                return sponsor
    return None


def extract_fields_from_pdf(pdf_path):
    # 1. Read and chunk PDF
    doc = fitz.open(pdf_path)
    all_text = ""
    for page in doc:
        all_text += page.get_text()

    # Intelligent Chunking (further reduced to minimize token usage)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=80,
        separators=["\n\n", "\n", ".", "!", "?", " "]
    )
    chunks = splitter.split_text(all_text)
    if not chunks:
        raise ValueError("No readable text found in PDF. Ensure the file is a text-based PDF.")

    # Embedding and FAISS Indexing
    model = SentenceTransformer('all-MiniLM-L6-v2')
    chunk_embeddings = model.encode(chunks)
    if chunk_embeddings.ndim == 1:
        chunk_embeddings = chunk_embeddings.reshape(-1, chunk_embeddings.shape[0])
    dimension = chunk_embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(chunk_embeddings)

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    def get_llm_answer(field, question, context, retry_count=3):
        prompt = example_prompt + f"\nField: {field}\nQUESTION: {question}\n\nCONTEXT:\n{context}\n\n"
        for attempt in range(retry_count):
            try:
                response = client.messages.create(
                    model="claude-3-7-sonnet-20250219",
                    max_tokens=350,
                    temperature=0,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text.strip()
            except anthropic.RateLimitError as e:
                if attempt < retry_count - 1:
                    # Exponential backoff: wait 2^attempt seconds
                    wait_time = 2 ** attempt
                    print(f"Rate limit hit for {field}, waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    raise e
            except Exception as e:
                if attempt < retry_count - 1:
                    time.sleep(1)
                else:
                    raise e

    results = {}

    # RAG Extraction for All Fields (with aggressive rate limiting)
    for idx, (field, question) in enumerate(fields.items()):
        q_embed = model.encode([question])
        D, I = index.search(q_embed, k=7)  # Further reduced to 7 chunks to minimize tokens
        # Include first chunk for Fund Name, Sponsor, Inception Year fields
        context_chunks = [chunks[0]] if field in ["Fund Name", "Sponsor", "Inception Year"] else []
        context_chunks += [chunks[i] for i in I[0] if i != 0]  # avoid duplicate if 0 already included
        # Limit context to max 5 chunks to reduce token usage
        context_chunks = context_chunks[:5]
        context = "\n---\n".join(context_chunks)
        answer = get_llm_answer(field, question, context)
        
        # Add longer delay between API calls to respect rate limits (except for last field)
        if idx < len(fields) - 1:
            time.sleep(2.0)  # 2 second delay between calls to stay under 10k tokens/min
        
        # Apply fallback extraction if LLM returns "Not found" or empty
        if (not answer or answer.lower().startswith("not found")):
            fallback = None
            if field == "Inception Year":
                fallback = extract_inception_year(all_text)
            elif field == "Suitability Requirements":
                fallback = extract_suitability_requirements(all_text)
            elif field == "Total Return":
                fallback = extract_total_return(all_text)
            elif field == "Annualized Distribution Rate":
                fallback = extract_distribution_rate(all_text)
            elif field == "Liquidity":
                fallback = extract_liquidity(all_text)
            elif field == "Sponsor":
                fallback = extract_sponsor(all_text)
            
            if fallback:
                answer = fallback
            # If still not found, try expanding context and retry once
            elif not answer or answer.lower().startswith("not found"):
                # Expand context to more chunks for second attempt
                q_embed = model.encode([question])
                D, I = index.search(q_embed, k=15)  # Get more chunks
                expanded_context_chunks = [chunks[0]] if field in ["Fund Name", "Sponsor", "Inception Year"] else []
                expanded_context_chunks += [chunks[i] for i in I[0] if i != 0]
                expanded_context_chunks = expanded_context_chunks[:10]  # Use up to 10 chunks
                expanded_context = "\n---\n".join(expanded_context_chunks)
                retry_answer = get_llm_answer(field, question, expanded_context)
                if retry_answer and not retry_answer.lower().startswith("not found"):
                    answer = retry_answer
        results[field] = {
            "answer": answer
        }
    return results

# --- You can add an optional 'main' to test locally ---
if __name__ == "__main__":
    # TEST: Give a local PDF path to see results as JSON
    import sys
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "apollo prospectus apr25.pdf"
    results = extract_fields_from_pdf(pdf_path)
    with open("extracted_fund_fields_rag_only.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))