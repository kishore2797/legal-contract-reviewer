# Legal Contract Reviewer Bot

**Agent + Advanced RAG** — Small law firms and startups can review NDAs and vendor contracts against company templates and case law. RAG on internal templates + public case DB; agent flags risks, suggests edits, cites clauses.

**Value**: Saves 10–20 hours per contract review ★★★

## Features

- 📄 **Document Upload**: Upload PDF or TXT contracts for analysis
- ⚠️ **Risk Flagging**: High / Medium / Low severity with explanations
- ✏️ **Suggested Edits**: Template-aligned redline suggestions
- ⚖️ **Case Law Citations**: Relevant precedents with holdings
- 💬 **Legal Chat**: Ask about templates, clauses, and case law

## Screenshots

### 🖥️ Contract Review Interface
![Contract Review Interface](assets/image_0.png)

### 📊 Analytics Dashboard
![Analytics Dashboard](assets/image_1.png)

## 🚀 Quick Start

### 🔧 Backend

```bash
cd legal-contract-reviewer/backend
pip install -r requirements.txt
python main.py
```

API runs at `http://localhost:8000`. Docs: `http://localhost:8000/docs`

### 🎨 Frontend

```bash
cd legal-contract-reviewer/frontend
npm install
npm run dev
```

App runs at `http://localhost:3000`

## 📁 Project Structure

```
legal-contract-reviewer/
├── backend/
│   ├── main.py          # FastAPI app, RAG, agent logic
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   ├── components/   # ReviewPanel, ChatPanel, Dashboard, Analytics
│   │   ├── config/      # API config
│   │   └── ...
│   └── package.json
├── docs/
│   └── USER_STORY.md    # User stories
└── README.md
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/contracts/upload` | POST | Upload contract for review |
| `/api/v1/chat` | POST | Chat with legal assistant |
| `/api/v1/reviews` | GET | List past reviews |
| `/api/v1/templates` | GET | List internal templates |
| `/api/v1/case-law` | GET | Search case law |
| `/api/v1/analytics` | GET | Usage analytics |

## 📖 User Stories

See [docs/USER_STORY.md](docs/USER_STORY.md) for full user stories and acceptance criteria.
