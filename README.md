# Legal Contract Reviewer Bot

[![CI](https://github.com/kishore2797/legal-contract-reviewer/actions/workflows/ci.yml/badge.svg)](https://github.com/kishore2797/legal-contract-reviewer/actions/workflows/ci.yml)

**Agent + RAG** — Contract review assistant for NDAs and vendor agreements against internal clause templates and legal precedent case law. Flags clause-level risks with severity, redline suggestions, and case law citations.

## Architecture

```mermaid
flowchart LR
  UI["Next.js Frontend (ReviewPanel / ChatPanel / Analytics)"] -->|"HTTP REST /api/v1/*"| API["FastAPI Backend (backend/main.py)"]
  API --> Parser["Clause Parser (Section & Numbered Headings)"]
  Parser --> Risk["Clause Risk Engine (Offset-Mapped + Negation-Aware)"]
  Risk --> RAG["TF/Cosine Retriever (Templates + Case Law Corpus)"]
  API --> Chat["Legal Q&A Endpoint (/api/v1/chat)"]
  Chat --> RAG
```

## Features

- **Document Upload & Clause Parsing**: Upload `.txt` or `.pdf` contracts with offset-mapped `Section X.Y` and numbered heading extraction.
- **Negation-Aware Risk Flagging**: High / Medium / Low severity risk detection mapped to the exact originating clause (`Unlimited liability`, `One-sided indemnification`, `Perpetual term`, `Assignment without consent`, etc.).
- **Suggested Redlines & Case Law Citations**: Template-aligned edits paired with case law precedents (`Smith v. TechCorp Inc.`, `DataSecure LLC v. CloudVendor`, `InnovateCo v. DevPartner`, `PrivacyFirst v. SaaS Provider`, `McCarthy v. Confidential Inc.`).
- **Legal Chat & Analytics**: Grounded Q&A endpoint and live review/risk analytics.

## Screenshots

### Contract Review Interface
![Contract Review Interface](assets/image_0.png)

### Analytics Dashboard
![Analytics Dashboard](assets/image_1.png)

## Quick Start

### 1. Environment Setup

Copy the example environment file (optional defaults work out of the box locally):

```bash
cp .env.example .env
```

### 2. Backend

```bash
cd backend
pip install -r requirements.txt
python3 main.py
```

API runs at `http://localhost:8000` (Swagger docs at `http://localhost:8000/docs`).

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

App runs at `http://localhost:3000`.

## Testing (Offline, Zero Paid API Keys)

```bash
python3 -m unittest discover -s tests -v
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Service health and knowledge chunk count |
| `/api/v1/contracts/upload` | POST | Upload `.txt`/`.pdf` contract for clause risk review |
| `/api/v1/chat` | POST | Chat with legal RAG assistant |
| `/api/v1/reviews` | GET | List past reviews |
| `/api/v1/reviews/{review_id}` | GET | Retrieve single review details |
| `/api/v1/templates` | GET | List internal NDA & vendor templates |
| `/api/v1/case-law` | GET | Search case law precedents |
| `/api/v1/analytics` | GET | Usage and risk metrics |

## User Stories

See [docs/USER_STORY.md](docs/USER_STORY.md) for full user stories and acceptance criteria.
