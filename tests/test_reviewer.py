import sys
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "backend"))

import main as reviewer  # noqa: E402


class ClauseRiskAndApiTests(unittest.TestCase):
    def setUp(self) -> None:
        reviewer.initialize_knowledge_base()
        reviewer.contract_reviews.clear()
        reviewer.uploaded_contracts.clear()
        reviewer.chat_sessions.clear()
        reviewer.analytics.update({
            "total_reviews": 0,
            "total_queries": 0,
            "contracts_uploaded": 0,
            "high_risks_flagged": 0,
            "avg_review_time": 0,
        })

    def test_sample_contract_clause_mapping_and_risks(self) -> None:
        sample_text = (REPO_ROOT / "sample-contract.txt").read_text(encoding="utf-8")
        clauses = reviewer.parse_contract_to_clauses(sample_text)
        titles = [c["title"] for c in clauses]

        self.assertIn("1. DEFINITIONS", titles)
        self.assertIn("3. LIABILITY", titles)
        self.assertIn("4. INDEMNIFICATION", titles)
        self.assertIn("6. MISCELLANEOUS", titles)

        findings = reviewer.analyze_contract_risks(sample_text, clauses)
        by_issue = {f["issue"]: f for f in findings}

        self.assertIn("Unlimited liability", by_issue)
        self.assertEqual(by_issue["Unlimited liability"]["severity"], "high")
        self.assertEqual(by_issue["Unlimited liability"]["clause_id"], "clause-3")

        self.assertIn("One-sided indemnification", by_issue)
        self.assertEqual(by_issue["One-sided indemnification"]["clause_id"], "clause-4")

        self.assertIn("Perpetual term", by_issue)
        self.assertEqual(by_issue["Perpetual term"]["clause_id"], "clause-5")

        self.assertIn("Assignment without consent", by_issue)
        self.assertEqual(by_issue["Assignment without consent"]["clause_id"], "clause-6")

        self.assertTrue(by_issue["Unlimited liability"]["citations"])
        self.assertTrue(by_issue["Unlimited liability"]["template_ref"])

    def test_compliant_contract_has_zero_false_positives(self) -> None:
        compliant_nda = """
MUTUAL NON-DISCLOSURE AGREEMENT

Section 1. Confidentiality Definition
Confidential Information means non-public technical or financial data marked confidential, excluding publicly available or independently developed information.

Section 2. Limitation of Liability
Liability is capped at 2x annual fees. Neither party shall be liable for consequential damages, indirect damages, or lost profits under this waiver.

Section 3. Term & Survival
Initial term is 2 years. Confidentiality obligations survive for 3 years post-termination.

Section 4. Assignment & Background IP
Neither party may assign this Agreement without prior written consent. To the extent background IP is embedded in deliverables, Vendor grants a perpetual royalty-free license.

Section 5. Pricing
Monthly platform fee is $120 per seat with 30 days termination notice.
"""
        clauses = reviewer.parse_contract_to_clauses(compliant_nda)
        findings = reviewer.analyze_contract_risks(compliant_nda, clauses)
        self.assertEqual(findings, [])

    def test_long_termination_notice_pattern_precision(self) -> None:
        contract = (
            "Section 1. Termination\n"
            "Either party may terminate for convenience upon 120 days prior written notice."
        )
        clauses = reviewer.parse_contract_to_clauses(contract)
        findings = reviewer.analyze_contract_risks(contract, clauses)
        issues = [f["issue"] for f in findings]
        self.assertEqual(issues, ["Long notice for termination"])
        self.assertEqual(findings[0]["clause_id"], "clause-1")

    def test_api_upload_review_chat_and_analytics_flow(self) -> None:
        sample_bytes = (REPO_ROOT / "sample-contract.txt").read_bytes()
        with TestClient(reviewer.app) as client:
            health = client.get("/api/v1/health")
            self.assertEqual(health.status_code, 200)
            self.assertEqual(health.json()["status"], "healthy")
            self.assertGreater(health.json()["knowledge_chunks"], 0)

            bad_ext = client.post(
                "/api/v1/contracts/upload",
                files={"file": ("contract.docx", b"hello", "application/octet-stream")},
            )
            self.assertEqual(bad_ext.status_code, 400)

            empty_txt = client.post(
                "/api/v1/contracts/upload",
                files={"file": ("empty.txt", b"   \n  ", "text/plain")},
            )
            self.assertEqual(empty_txt.status_code, 400)

            upload = client.post(
                "/api/v1/contracts/upload",
                files={"file": ("sample-contract.txt", sample_bytes, "text/plain")},
            )
            self.assertEqual(upload.status_code, 200)
            payload = upload.json()
            self.assertTrue(payload["success"])
            self.assertGreaterEqual(payload["summary"]["high_risks"], 2)
            review_id = payload["review_id"]

            detail = client.get(f"/api/v1/reviews/{review_id}")
            self.assertEqual(detail.status_code, 200)
            self.assertEqual(detail.json()["review_id"], review_id)

            chat = client.post("/api/v1/chat", json={"message": "What is the market standard liability cap?"})
            self.assertEqual(chat.status_code, 200)
            self.assertTrue(chat.json()["citations"])

            bad_chat = client.post("/api/v1/chat", json={"message": "   "})
            self.assertEqual(bad_chat.status_code, 400)

            case_search = client.get("/api/v1/case-law", params={"q": "liability cap"})
            self.assertEqual(case_search.status_code, 200)
            self.assertGreater(case_search.json()["total"], 0)

            stats = client.get("/api/v1/analytics").json()
            self.assertEqual(stats["total_reviews"], 1)
            self.assertEqual(stats["contracts_uploaded"], 1)
            self.assertEqual(stats["total_queries"], 1)
            self.assertGreaterEqual(stats["high_risks_flagged"], 2)


if __name__ == "__main__":
    unittest.main()
