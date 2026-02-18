# User Stories: Legal Contract Reviewer Bot

## Epic: Contract Review Automation

**Product**: Legal Contract Reviewer Bot  
**Tech**: Agent + Advanced RAG  
**Target Users**: Small law firms / startups  
**Value**: Saves 10–20 hours per contract review ★★★

---

### US-1: Document Upload and Processing

**As a** legal associate at a small law firm,  
**I want to** upload an NDA or vendor contract and have it analyzed against our templates and case law,  
**so that** I can quickly see how it differs from our standards and what risks it may contain.

**Acceptance criteria:**
- [ ] User can upload PDF or Word documents
- [ ] System extracts text reliably and maps it to sections/clauses
- [ ] System compares uploaded contract against the configured internal template library
- [ ] Processing completes within a reasonable time (e.g., < 2 minutes for typical contracts)

---

### US-2: Risk Flagging and Severity

**As a** partner reviewing contracts,  
**I want** the system to flag risks and deviations from our templates,  
**so that** I can focus on the most important issues first.

**Acceptance criteria:**
- [ ] System flags non-standard clauses, missing terms, and unfavorable provisions
- [ ] Each finding has an assigned severity (high / medium / low)
- [ ] Findings are grouped by section and include a brief explanation
- [ ] Critical items (e.g., unusual indemnification, liability caps) are clearly highlighted

---

### US-3: Suggested Edits and Redlines

**As a** legal associate,  
**I want** suggested edits aligned with our templates and best practices,  
**so that** I can prepare a redlined version faster.

**Acceptance criteria:**
- [ ] Suggested edits are provided for each flagged clause
- [ ] Suggestions are based on internal templates and policy
- [ ] User can apply suggestions individually or in bulk
- [ ] Output supports export as a redlined Word document

---

### US-4: Case Law Citation and Support

**As an** attorney building an argument,  
**I want** the system to cite relevant case law and precedents,  
**so that** I can support our recommendations with legal authority.

**Acceptance criteria:**
- [ ] System cites relevant cases from the configured public case database
- [ ] Each citation includes case name, jurisdiction, key holdings, and relevance
- [ ] Citations are linked to specific clauses or issues
- [ ] User can filter by jurisdiction and date range

---

### US-5: Custom Template and Policy Configuration

**As a** law firm administrator,  
**I want** to configure our internal templates and review policies,  
**so that** the system reflects our firm's standards and preferences.

**Acceptance criteria:**
- [ ] Administrators can upload and manage template libraries
- [ ] Policies can be set for standard clauses, acceptable deviations, and must-have terms
- [ ] Changes to templates propagate to new reviews
- [ ] Role-based access restricts who can edit templates

---

### US-6: Time Savings and Efficiency

**As a** small law firm,  
**I want** contract review to take 10–20 fewer hours per contract,  
**so that** we can serve more clients without adding headcount.

**Acceptance criteria:**
- [ ] First-pass review is reduced from ~20–30 hours to ~5–10 hours per typical contract
- [ ] System provides a clear summary and prioritized findings within minutes
- [ ] Suggested edits reduce drafting time for responses and amendments
- [ ] Citations reduce research time for supporting arguments

---

## Personas

| Persona | Description | Primary needs |
|---------|-------------|---------------|
| **Legal Associate** | Junior attorney handling first-pass reviews | Speed, structure, clear suggestions |
| **Partner** | Senior attorney who signs off on contracts | Risk overview, severity, citations |
| **Startup Founder** | Non-lawyer at startup reviewing vendor contracts | Plain-language explanations, risk and compliance flags |
| **Firm Administrator** | Manages templates and system configuration | Template and policy setup, security, access control |

---

## Technical Components

- **RAG Pipeline**: Internal templates + public case law database
- **Agent Orchestration**: Extraction, comparison, risk analysis, citation generation
- **Document Parsing**: PDF/Word extraction and structured representation
- **Secure Storage**: Access control for sensitive contracts
