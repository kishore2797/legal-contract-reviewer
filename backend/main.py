"""
Legal Contract Reviewer Bot — Agent + Advanced RAG
For small law firms / startups reviewing NDAs, vendor contracts against company templates + case law.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
import uuid
import time
import re
import math
from collections import Counter
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialize_knowledge_base()
    yield


app = FastAPI(
    title="Legal Contract Reviewer Bot API",
    description="Agent + Advanced RAG — Review NDAs, vendor contracts against templates + case law",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

_cors_origins = [origin.strip() for origin in os.environ.get("CORS_ORIGINS", "*").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=_cors_origins != ["*"],
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD"],
    allow_headers=["*"],
)

# ─── In-Memory Stores ────────────────────────────────────────
contract_reviews: List[Dict[str, Any]] = []
chat_sessions: Dict[str, List[Dict[str, Any]]] = {}
uploaded_contracts: List[Dict[str, Any]] = []
analytics: Dict[str, Any] = {
    "total_reviews": 0,
    "total_queries": 0,
    "contracts_uploaded": 0,
    "high_risks_flagged": 0,
    "avg_review_time": 0,
}

# ─── Internal Template Library (RAG corpus) ────────────────────
TEMPLATE_KNOWLEDGE = [
    {
        "id": "tpl-nda-001",
        "title": "Standard NDA Template",
        "category": "nda",
        "sections": [
            {
                "section": "Confidentiality Definition",
                "clause_id": "2.1",
                "content": "Confidential Information means all non-public information disclosed by the Disclosing Party, including but not limited to business plans, financial data, customer lists, and technical specifications. The definition should explicitly exclude publicly available information and information independently developed.",
            },
            {
                "section": "Term & Survival",
                "clause_id": "5.1",
                "content": "Standard NDA term is 2-3 years from execution. survival clause should extend obligations 3-5 years post-termination for trade secrets. Shorter survival (1-2 years) for general confidential information is acceptable.",
            },
            {
                "section": "Permitted Disclosures",
                "clause_id": "3.2",
                "content": "Recipient may disclose Confidential Information if required by law, provided Recipient gives prompt notice and cooperates in seeking protective order. Must require advance notice before disclosure.",
            },
            {
                "section": "Return of Materials",
                "clause_id": "4.1",
                "content": "Upon termination, Recipient must return or destroy all Confidential Information within 30 days. Legal counsel may retain copies for compliance. Certify destruction in writing upon request.",
            },
            {
                "section": "Liability Cap",
                "clause_id": "7.1",
                "content": "Liability cap for breach should be limited to direct damages. Mutual cap at 2x fees paid or $500K, whichever is greater, is market standard. Unlimited liability for willful breach or misuse is negotiable.",
            },
        ],
    },
    {
        "id": "tpl-vendor-001",
        "title": "Vendor Agreement Template",
        "category": "vendor",
        "sections": [
            {
                "section": "Indemnification",
                "clause_id": "8.1",
                "content": "Vendor shall indemnify Company for third-party claims arising from Vendor's breach, negligence, or IP infringement. Company indemnifies Vendor for Company's misuse of deliverables. Mutual indemnification scope must be symmetrical.",
            },
            {
                "section": "Limitation of Liability",
                "clause_id": "9.1",
                "content": "Market standard: Cap liability at 12 months of fees or amount paid in preceding 12 months. Exclude: willful misconduct, breach of confidentiality, IP infringement, gross negligence. Consequential damages waiver is standard.",
            },
            {
                "section": "Termination for Convenience",
                "clause_id": "6.2",
                "content": "Company should have right to terminate for convenience with 30-60 days notice. Vendor may require wind-down period. Early termination fees if applicable should be capped at 3 months of fees.",
            },
            {
                "section": "Data Security & Privacy",
                "clause_id": "10.1",
                "content": "Vendor must comply with GDPR, CCPA, and applicable data protection laws. Subprocessor authorization required. Data Processing Agreement (DPA) as exhibit. Breach notification within 72 hours.",
            },
            {
                "section": "IP Ownership",
                "clause_id": "5.1",
                "content": "Work for hire: deliverables are Company property. Pre-existing IP remains with respective party. Vendor grants license to pre-existing IP necessary for use of deliverables. Background IP license should be perpetual, irrevocable.",
            },
        ],
    },
]

# ─── Case Law Database (RAG corpus) ─────────────────────────────
CASE_LAW_DB = [
    {
        "id": "case-001",
        "name": "Smith v. TechCorp Inc.",
        "citation": "2023 WL 1234567 (9th Cir. 2023)",
        "jurisdiction": "Federal",
        "court": "9th Circuit",
        "year": 2023,
        "holdings": [
            "Unlimited liability clauses in NDAs were deemed unconscionable when grossly disproportionate to transaction value.",
            "Court upheld mutual cap at 2x annual contract value as commercially reasonable.",
        ],
        "keywords": ["liability cap", "NDA", "unconscionable", "damages"],
    },
    {
        "id": "case-002",
        "name": "DataSecure LLC v. CloudVendor",
        "citation": "2022 U.S. Dist. LEXIS 45678 (N.D. Cal. 2022)",
        "jurisdiction": "California",
        "court": "Northern District of California",
        "year": 2022,
        "holdings": [
            "Consequential damages waiver upheld when clearly stated and in bold.",
            "Exclusion for willful misconduct must be expressly carved out.",
        ],
        "keywords": ["consequential damages", "waiver", "vendor", "limitation of liability"],
    },
    {
        "id": "case-003",
        "name": "InnovateCo v. DevPartner",
        "citation": "2024 WL 789012 (Del. Ch. 2024)",
        "jurisdiction": "Delaware",
        "court": "Court of Chancery",
        "year": 2024,
        "holdings": [
            "Work-for-hire clause must expressly include 'specially ordered or commissioned' language for copyright.",
            "Pre-existing IP license must be perpetual and irrevocable for deliverables to be usable.",
        ],
        "keywords": ["work for hire", "IP ownership", "copyright", "vendor agreement"],
    },
    {
        "id": "case-004",
        "name": "PrivacyFirst v. SaaS Provider",
        "citation": "2023 F. Supp. 3d 234 (S.D.N.Y. 2023)",
        "jurisdiction": "New York",
        "court": "Southern District of New York",
        "year": 2023,
        "holdings": [
            "72-hour breach notification requirement in DPA aligns with GDPR Art. 33.",
            "Subprocessor without prior authorization constitutes material breach.",
        ],
        "keywords": ["GDPR", "data breach", "DPA", "subprocessor"],
    },
    {
        "id": "case-005",
        "name": "McCarthy v. Confidential Inc.",
        "citation": "2022 Cal. App. 5th 789",
        "jurisdiction": "California",
        "court": "California Court of Appeal",
        "year": 2022,
        "holdings": [
            "Overbroad confidentiality definition (including 'all information') may be unenforceable.",
            "Survival beyond 5 years for general confidential info struck as unreasonable.",
        ],
        "keywords": ["confidentiality", "NDA", "survival", "overbroad"],
    },
]

# ─── RAG Retrieval ────────────────────────────────────────────
knowledge_chunks: List[Dict[str, Any]] = []


def initialize_knowledge_base():
    knowledge_chunks.clear()
    for doc in TEMPLATE_KNOWLEDGE:
        for i, section in enumerate(doc["sections"]):
            knowledge_chunks.append({
                "id": str(uuid.uuid4()),
                "document_id": doc["id"],
                "chunk_index": i,
                "text": section["content"],
                "section": section["section"],
                "clause_id": section.get("clause_id"),
                "category": doc["category"],
                "title": doc["title"],
                "type": "template",
            })
    for case in CASE_LAW_DB:
        for i, holding in enumerate(case["holdings"]):
            knowledge_chunks.append({
                "id": str(uuid.uuid4()),
                "document_id": case["id"],
                "chunk_index": i,
                "text": f"{case['name']}: {holding}",
                "section": case["name"],
                "clause_id": case["citation"],
                "category": "case_law",
                "title": case["name"],
                "type": "case",
                "citation": case["citation"],
                "jurisdiction": case["jurisdiction"],
                "keywords": case["keywords"],
            })


def text_to_vector(text: str) -> Counter:
    return Counter(re.findall(r'\w+', text.lower()))


def cosine_sim(v1: Counter, v2: Counter) -> float:
    inter = set(v1.keys()) & set(v2.keys())
    num = sum(v1[x] * v2[x] for x in inter)
    d1 = math.sqrt(sum(v1[x] ** 2 for x in v1))
    d2 = math.sqrt(sum(v2[x] ** 2 for x in v2))
    return num / (d1 * d2) if d1 * d2 else 0.0


def retrieve_chunks(query: str, top_k: int = 5, category: Optional[str] = None) -> List[Dict]:
    if not knowledge_chunks:
        initialize_knowledge_base()
    qv = text_to_vector(query)
    filtered = knowledge_chunks
    if category:
        filtered = [c for c in knowledge_chunks if c.get("category") == category]
    scored = [(cosine_sim(qv, text_to_vector(c["text"])), c) for c in filtered]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{**c, "relevance_score": round(s, 4)} for s, c in scored[:top_k] if s > 0.05]


def retrieve_case_law(issue: str, top_k: int = 3) -> List[Dict]:
    if not knowledge_chunks:
        initialize_knowledge_base()
    cases = [c for c in knowledge_chunks if c.get("type") == "case"]
    qv = text_to_vector(issue)
    scored = [(cosine_sim(qv, text_to_vector(c["text"])), c) for c in cases]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{**c, "relevance_score": round(s, 4)} for s, c in scored[:top_k] if s > 0.03]


# ─── Contract Parsing ───────────────────────────────────────────
def extract_text_from_file(content: bytes, filename: str) -> str:
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    if ext == "txt":
        return content.decode("utf-8", errors="ignore")
    if ext == "pdf":
        try:
            from PyPDF2 import PdfReader
            import io
            reader = PdfReader(io.BytesIO(content))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""
    return ""


_CLAUSE_HEADER_RE = re.compile(
    r"(?m)^\s*(?:(?:Section|Article|Clause)\s+)?(\d+(?:\.\d+)*)[.:\)]\s+([^\n]+)"
)


def parse_contract_to_clauses(text: str) -> List[Dict]:
    clauses: List[Dict] = []
    matches = list(_CLAUSE_HEADER_RE.finditer(text))

    if matches:
        preamble = text[: matches[0].start()].strip()
        if preamble:
            clauses.append({
                "id": "intro",
                "title": "Intro/Preamble",
                "content": preamble[:500],
                "start": 0,
                "end": matches[0].start(),
            })

        for idx, match in enumerate(matches):
            sec_num = match.group(1).strip()
            heading = match.group(2).strip()
            body_start = match.end()
            body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
            body = text[body_start:body_end].strip()
            content = body if body else heading
            if len(content) > 10:
                clauses.append({
                    "id": f"clause-{sec_num}",
                    "title": f"{sec_num}. {heading}"[:80],
                    "content": content[:800],
                    "start": match.start(),
                    "end": body_end,
                })
        return clauses

    # Fallback: split by paragraphs preserving character offsets
    cursor = 0
    for para in text.split("\n\n"):
        pos = text.find(para, cursor)
        stripped = para.strip()
        if len(stripped) > 20:
            clauses.append({
                "id": f"clause-{len(clauses) + 1}",
                "title": f"Paragraph {len(clauses) + 1}",
                "content": stripped[:500],
                "start": pos,
                "end": pos + len(para),
            })
        cursor = max(cursor, pos + len(para))
    return clauses


# ─── Agent: Risk Analysis Engine ───────────────────────────────
RISK_PATTERNS = [
    {"pattern": r"unlimited liability|uncapped liability|no (?:cap|limit) (?:on )?liability|no liability cap", "severity": "high", "issue": "Unlimited liability"},
    {"pattern": r"consequential damages|indirect damages|lost profits", "severity": "medium", "issue": "Consequential damages exposure"},
    {"pattern": r"\b(?:perpetual|indefinite(?:ly)?)\b|no (?:end|expiration)", "severity": "medium", "issue": "Perpetual term"},
    {"pattern": r"survival.{0,40}\b(?:[6-9]|[1-9]\d)\s*(?:year|yr)s?\b", "severity": "low", "issue": "Extended survival"},
    {"pattern": r"one-sided|unilateral|vendor shall (?:only|solely)|does not apply to (?:the )?(?:disclosing|other) party", "severity": "high", "issue": "One-sided indemnification"},
    {"pattern": r"\b(?:all|any) information\b|everything disclosed", "severity": "medium", "issue": "Overbroad confidentiality"},
    {"pattern": r"assign\b[^\n.]{0,60}without (?:the )?(?:prior )?(?:written )?consent", "severity": "medium", "issue": "Assignment without consent"},
    {"pattern": r"terminate\b[^\n.]{0,60}(?:convenience|without cause)\b[^\n.]{0,40}\b(?:90|120)\b", "severity": "low", "issue": "Long notice for termination"},
    {"pattern": r"subprocessor|sub-processor", "severity": "low", "issue": "Subprocessor terms"},
    {"pattern": r"work for hire|work made for hire", "severity": "low", "issue": "IP ownership"},
]

_NEGATION_RE = re.compile(r"\b(?:neither party|shall not|may not|must not|cannot|not\s+permitted\s+to)\b", re.IGNORECASE)


def _is_negated_or_benign(issue: str, text_lower: str, start: int, end: int) -> bool:
    sentence_start = max(text_lower.rfind(".", 0, start) + 1, text_lower.rfind("\n", 0, start) + 1, max(0, start - 80))
    prefix = text_lower[sentence_start:start]
    window = text_lower[sentence_start:min(len(text_lower), end + 60)]

    if issue == "Assignment without consent" and _NEGATION_RE.search(prefix):
        return True
    if issue == "Perpetual term" and "license" in window and "agreement" not in window:
        return True
    if issue == "Consequential damages exposure" and ("neither party shall be liable" in window or "waiver" in window):
        return True
    return False


def _find_clause_for_offset(clauses: List[Dict], offset: int) -> Dict:
    for clause in clauses:
        if "start" in clause and "end" in clause and clause["start"] <= offset < clause["end"]:
            return clause
    return clauses[0] if clauses else {"id": "?", "title": "?"}


def analyze_contract_risks(text: str, clauses: List[Dict]) -> List[Dict]:
    findings = []
    text_lower = text.lower()

    for pattern_info in RISK_PATTERNS:
        matches = re.finditer(pattern_info["pattern"], text_lower, re.IGNORECASE)
        for m in matches:
            if _is_negated_or_benign(pattern_info["issue"], text_lower, m.start(), m.end()):
                continue
            start = max(0, m.start() - 50)
            end = min(len(text), m.end() + 100)
            excerpt = text[start:end]
            related_clause = _find_clause_for_offset(clauses, m.start())

            template_chunks = retrieve_chunks(pattern_info["issue"], top_k=2, category="nda")
            if not template_chunks:
                template_chunks = retrieve_chunks(pattern_info["issue"], top_k=2, category="vendor")
            case_chunks = retrieve_case_law(pattern_info["issue"], top_k=2)

            suggested_edit = _generate_suggestion(pattern_info, template_chunks)

            findings.append({
                "id": str(uuid.uuid4()),
                "severity": pattern_info["severity"],
                "issue": pattern_info["issue"],
                "excerpt": excerpt[:300],
                "clause_id": related_clause.get("id"),
                "clause_title": related_clause.get("title"),
                "explanation": _explain_risk(pattern_info),
                "suggested_edit": suggested_edit,
                "template_ref": template_chunks[0]["section"] if template_chunks else None,
                "citations": [{"case": c.get("section"), "citation": c.get("clause_id"), "holding": c["text"][:200]} for c in case_chunks],
            })

    # Deduplicate by (issue, clause_id) to avoid repeated alerts for the same clause
    seen = set()
    unique = []
    for f in findings:
        key = (f["issue"], f["clause_id"])
        if key not in seen:
            seen.add(key)
            unique.append(f)

    return sorted(unique, key=lambda x: ({"high": 0, "medium": 1, "low": 2}[x["severity"]], x["issue"]))


def _explain_risk(pattern_info: Dict) -> str:
    explanations = {
        "Unlimited liability": "Unlimited liability exposes the party to uncapped damages. Market standard caps at 2x fees or 12 months of payments.",
        "Consequential damages exposure": "Consequential damages (lost profits, reputational harm) can be substantial. Standard practice is mutual waiver.",
        "Perpetual term": "Perpetual agreements reduce flexibility. Consider 2-3 year initial term with renewal options.",
        "Extended survival": "Survival beyond 5 years for general confidential info may be unreasonable. 3-5 years for trade secrets is standard.",
        "One-sided indemnification": "Indemnification should be mutual and symmetrical. One-sided indemnification creates unacceptable risk.",
        "Overbroad confidentiality": "Definition of 'Confidential Information' that includes 'all information' may be unenforceable as overbroad.",
        "Assignment without consent": "Assignment without consent can transfer obligations to an unsuitable party. Require prior written consent.",
        "Long notice for termination": "90-120 day notice for termination for convenience is above market. 30-60 days is typical.",
        "Subprocessor terms": "Ensure subprocessor authorization and DPA requirements are clearly stated for GDPR/CCPA compliance.",
        "IP ownership": "Work-for-hire language must expressly include copyright 'specially ordered' language for full protection.",
    }
    return explanations.get(pattern_info["issue"], f"Review recommended for {pattern_info['issue']}.")


def _generate_suggestion(pattern_info: Dict, template_chunks: List[Dict]) -> str:
    suggestions = {
        "Unlimited liability": "Consider: 'Liability shall be capped at two (2) times the total fees paid in the twelve (12) months preceding the claim, or $500,000, whichever is greater. This cap does not apply to willful misconduct, breach of confidentiality, or IP infringement.'",
        "Consequential damages exposure": "Add: 'NEITHER PARTY SHALL BE LIABLE FOR INDIRECT, INCIDENTAL, CONSEQUENTIAL, SPECIAL, OR PUNITIVE DAMAGES, INCLUDING LOST PROFITS OR DATA.'",
        "Perpetual term": "Consider: 'Initial term of two (2) years, with automatic one-year renewals unless either party provides 60 days written notice of non-renewal.'",
        "Extended survival": "Consider: 'Survival for three (3) years for general Confidential Information; five (5) years for trade secrets.'",
        "One-sided indemnification": "Ensure mutual indemnification: 'Each party shall indemnify the other for claims arising from the indemnifying party's breach, negligence, or IP infringement.'",
        "Overbroad confidentiality": "Narrow definition: 'Confidential Information means non-public business, technical, or financial information disclosed in writing or marked confidential, excluding information that is publicly available or independently developed.'",
        "Assignment without consent": "Add: 'Neither party may assign this Agreement without the prior written consent of the other party, except to an affiliate or in connection with a merger or sale of substantially all assets.'",
        "Long notice for termination": "Consider: 'Either party may terminate for convenience upon thirty (30) days written notice.'",
        "Subprocessor terms": "Add: 'Vendor shall not engage subprocessors without prior written consent. Vendor shall ensure subprocessors are bound by equivalent data protection obligations.'",
        "IP ownership": "Ensure: 'Deliverables are work made for hire. To the extent pre-existing IP is incorporated, Vendor grants a perpetual, irrevocable, royalty-free license.'",
    }
    return suggestions.get(pattern_info["issue"], "Review against internal template and consult template library.")


# ─── Agent Tools ─────────────────────────────────────────────
def tool_review_contract(text: str) -> Dict:
    clauses = parse_contract_to_clauses(text)
    findings = analyze_contract_risks(text, clauses)
    high = len([f for f in findings if f["severity"] == "high"])
    medium = len([f for f in findings if f["severity"] == "medium"])
    low = len([f for f in findings if f["severity"] == "low"])
    analytics["total_reviews"] += 1
    analytics["high_risks_flagged"] += high
    return {
        "review_id": f"REV-{uuid.uuid4().hex[:8].upper()}",
        "contract_type": "NDA" if "nda" in text.lower() or "confidential" in text.lower() else "Vendor",
        "clauses_extracted": len(clauses),
        "findings": findings,
        "summary": {
            "high_risks": high,
            "medium_risks": medium,
            "low_risks": low,
            "total": len(findings),
        },
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def tool_chat_response(query: str, chunks: List[Dict]) -> str:
    if not chunks:
        return "I'm your Legal Contract Reviewer Bot. I can help you:\n\n- **Review contracts** — Upload an NDA or vendor agreement for risk analysis\n- **Compare to templates** — Check clauses against our standard templates\n- **Case law** — Get citations for liability, indemnification, confidentiality issues\n- **Suggest edits** — Receive redline suggestions for flagged clauses\n\nUpload a contract to get started, or ask about a specific clause or legal concept."
    best = chunks[0]
    parts = [f"Based on **{best.get('title', '')}** ({best.get('section', '')}):\n\n> {best['text']}"]
    for c in chunks[1:3]:
        parts.append(f"\n- **{c.get('section', '')}** ({c.get('title', '')}): {c['text'][:150]}...")
    return "\n".join(parts)


# ─── Pydantic Models ─────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    message: str
    answer: str
    citations: List[Dict[str, Any]]
    processing_time: float
    timestamp: str


# ─── Routes ──────────────────────────────────────────────────
initialize_knowledge_base()


@app.get("/")
async def root():
    return {
        "name": "Legal Contract Reviewer Bot API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "chat": "POST /api/v1/chat",
            "upload_review": "POST /api/v1/contracts/upload",
            "reviews": "GET /api/v1/reviews",
            "templates": "GET /api/v1/templates",
            "case_law": "GET /api/v1/case-law",
            "analytics": "GET /api/v1/analytics",
            "health": "GET /api/v1/health",
        },
    }


@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "legal-contract-reviewer",
        "version": "1.0.0",
        "knowledge_chunks": len(knowledge_chunks),
    }


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    start_time = time.time()
    session_id = request.session_id or str(uuid.uuid4())
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []
    query = request.message.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    chunks = retrieve_chunks(query, top_k=4)
    answer = tool_chat_response(query, chunks)
    processing_time = round(time.time() - start_time, 3)
    analytics["total_queries"] += 1

    chat_sessions[session_id].append({"role": "user", "content": query})
    chat_sessions[session_id].append({"role": "assistant", "content": answer})

    citations = [{"id": i + 1, "source": c.get("title", ""), "section": c.get("section", ""), "text": c["text"][:200]} for i, c in enumerate(chunks[:5])]

    return ChatResponse(
        session_id=session_id,
        message=query,
        answer=answer,
        citations=citations,
        processing_time=processing_time,
        timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
    )


@app.post("/api/v1/contracts/upload")
async def upload_and_review(file: UploadFile = File(...)):
    ext = file.filename.lower().split(".")[-1] if "." in file.filename else ""
    allowed = {"txt", "pdf"}
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"Only .txt and .pdf files supported. Got: {ext}")

    content = await file.read()
    text = extract_text_from_file(content, file.filename)

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Uploaded file contains no readable text.",
        )

    start_time = time.time()
    result = tool_review_contract(text)
    processing_time = round(time.time() - start_time, 3)

    prev_total = max(0, analytics["total_reviews"] - 1)
    analytics["avg_review_time"] = round(
        ((analytics["avg_review_time"] * prev_total) + processing_time) / analytics["total_reviews"],
        4,
    )

    contract_id = f"CTR-{uuid.uuid4().hex[:8].upper()}"
    uploaded_contracts.append({
        "id": contract_id,
        "filename": file.filename,
        "upload_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "review_id": result["review_id"],
        "findings_count": result["summary"]["total"],
    })
    contract_reviews.append({
        **result,
        "contract_id": contract_id,
        "filename": file.filename,
        "processing_time": processing_time,
    })
    analytics["contracts_uploaded"] += 1

    return {
        "success": True,
        "contract_id": contract_id,
        "review_id": result["review_id"],
        "filename": file.filename,
        "summary": result["summary"],
        "findings": result["findings"],
        "clauses_extracted": result["clauses_extracted"],
        "contract_type": result["contract_type"],
        "processing_time": processing_time,
    }


@app.get("/api/v1/reviews")
async def list_reviews():
    return {
        "total": len(contract_reviews),
        "reviews": list(reversed(contract_reviews[-20:])),
    }


@app.get("/api/v1/reviews/{review_id}")
async def get_review(review_id: str):
    for r in contract_reviews:
        if r.get("review_id") == review_id:
            return r
    raise HTTPException(status_code=404, detail="Review not found")


@app.get("/api/v1/templates")
async def list_templates():
    return {"templates": TEMPLATE_KNOWLEDGE}


@app.get("/api/v1/case-law")
async def search_case_law(q: str = ""):
    if not q:
        return {"cases": CASE_LAW_DB, "total": len(CASE_LAW_DB)}
    chunks = retrieve_case_law(q, top_k=5)
    return {"cases": chunks, "total": len(chunks), "query": q}


@app.get("/api/v1/analytics")
async def get_analytics():
    return {
        **analytics,
        "active_sessions": len(chat_sessions),
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True, log_level="info")
