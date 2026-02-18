const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const API = {
  base: API_BASE_URL,
  chat: `${API_BASE_URL}/api/v1/chat`,
  contractsUpload: `${API_BASE_URL}/api/v1/contracts/upload`,
  reviews: `${API_BASE_URL}/api/v1/reviews`,
  reviewDetail: (id: string) => `${API_BASE_URL}/api/v1/reviews/${id}`,
  templates: `${API_BASE_URL}/api/v1/templates`,
  caseLaw: (q?: string) => `${API_BASE_URL}/api/v1/case-law${q ? `?q=${encodeURIComponent(q)}` : ""}`,
  analytics: `${API_BASE_URL}/api/v1/analytics`,
  health: `${API_BASE_URL}/api/v1/health`,
};

export interface Citation {
  id: number;
  source: string;
  section: string;
  text: string;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  processing_time?: number;
  timestamp?: string;
}

export interface ContractFinding {
  id: string;
  severity: "high" | "medium" | "low";
  issue: string;
  excerpt: string;
  clause_id: string;
  clause_title: string;
  explanation: string;
  suggested_edit: string;
  template_ref?: string;
  citations: { case: string; citation: string; holding: string }[];
}

export interface ContractReview {
  review_id: string;
  contract_id: string;
  contract_type: string;
  clauses_extracted: number;
  findings: ContractFinding[];
  summary: { high_risks: number; medium_risks: number; low_risks: number; total: number };
  filename: string;
  processing_time?: number;
  timestamp?: string;
}

export interface Analytics {
  total_reviews: number;
  total_queries: number;
  contracts_uploaded: number;
  high_risks_flagged: number;
  avg_review_time: number;
  active_sessions: number;
}
