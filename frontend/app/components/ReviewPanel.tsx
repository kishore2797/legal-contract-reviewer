"use client";

import { useState, useRef } from "react";
import { Upload, FileText, AlertTriangle, AlertCircle, CheckCircle, ChevronDown, ChevronUp, BookOpen } from "lucide-react";
import { API, ContractFinding } from "../config/api";

export default function ReviewPanel() {
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<{
    contract_id: string;
    review_id: string;
    filename: string;
    summary: { high_risks: number; medium_risks: number; low_risks: number; total: number };
    findings: ContractFinding[];
    clauses_extracted: number;
    contract_type: string;
    processing_time: number;
  } | null>(null);
  const [error, setError] = useState("");
  const [expandedFinding, setExpandedFinding] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(API.contractsUpload, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        setError(err.detail || "Upload failed");
        return;
      }

      const data = await res.json();
      setResult(data);
    } catch {
      setError("Could not connect to backend. Make sure the API is running on port 8000.");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const getSeverityColor = (s: string) => {
    if (s === "high") return "text-red-400 bg-red-500/10 border-red-500/20";
    if (s === "medium") return "text-amber-400 bg-amber-500/10 border-amber-500/20";
    return "text-slate-400 bg-slate-600/20 border-slate-600/30";
  };

  const getSeverityIcon = (s: string) => {
    if (s === "high") return <AlertTriangle size={14} className="text-red-400" />;
    if (s === "medium") return <AlertCircle size={14} className="text-amber-400" />;
    return <CheckCircle size={14} className="text-slate-400" />;
  };

  return (
    <div className="flex flex-col h-full">
      {/* Upload Zone */}
      <div className="p-6 border-b border-slate-800">
        <div className="flex items-center gap-4">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt"
            onChange={handleUpload}
            className="hidden"
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="flex items-center gap-2 px-4 py-3 rounded-xl bg-slate-800/60 border border-slate-700/50 hover:border-slate-600 text-slate-300 hover:text-white transition-all disabled:opacity-50"
          >
            {uploading ? (
              <>
                <div className="w-4 h-4 border-2 border-slate-400 border-t-transparent rounded-full animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Upload size={18} />
                Upload NDA or Vendor Contract (PDF, TXT)
              </>
            )}
          </button>
          <p className="text-[11px] text-slate-500">
            RAG compares against internal templates + case law. Saves 10–20 hrs per review.
          </p>
        </div>
        {error && (
          <p className="mt-2 text-sm text-red-400 flex items-center gap-1.5">
            <AlertCircle size={14} />
            {error}
          </p>
        )}
      </div>

      {/* Results */}
      <div className="flex-1 overflow-y-auto p-6">
        {!result && !uploading && (
          <div className="flex flex-col items-center justify-center h-64 text-center text-slate-500">
            <FileText size={48} className="mb-4 opacity-40" />
            <p className="text-sm">Upload a contract to get started</p>
            <p className="text-[11px] mt-1">Supported: PDF, TXT</p>
          </div>
        )}

        {result && (
          <div className="space-y-6 animate-fade-in">
            {/* Summary */}
            <div className="grid grid-cols-2 gap-4">
              <div className="rounded-xl p-4 bg-slate-800/40 border border-slate-700/30">
                <div className="flex items-center gap-2 mb-1">
                  <FileText size={14} className="text-slate-400" />
                  <span className="text-[10px] text-slate-500 uppercase tracking-wider">Contract</span>
                </div>
                <p className="text-lg font-semibold text-white">{result.filename}</p>
                <p className="text-[11px] text-slate-500 mt-1">
                  {result.contract_type} • {result.clauses_extracted} clauses • {result.processing_time}s
                </p>
              </div>
              <div className="rounded-xl p-4 bg-slate-800/40 border border-slate-700/30">
                <div className="flex items-center gap-2 mb-1">
                  <AlertTriangle size={14} className="text-red-400" />
                  <span className="text-[10px] text-slate-500 uppercase tracking-wider">Risks</span>
                </div>
                <div className="flex gap-3 mt-1">
                  <span className="text-red-400 font-semibold">{result.summary.high_risks} high</span>
                  <span className="text-amber-400 font-semibold">{result.summary.medium_risks} medium</span>
                  <span className="text-slate-400 font-semibold">{result.summary.low_risks} low</span>
                </div>
              </div>
            </div>

            {/* Findings */}
            <div>
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                <AlertTriangle size={14} className="text-amber-400" />
                Findings ({result.findings.length})
              </h3>
              <div className="space-y-2">
                {result.findings.map((f) => (
                  <div
                    key={f.id}
                    className="rounded-xl border border-slate-700/30 bg-slate-800/30 overflow-hidden"
                  >
                    <button
                      onClick={() => setExpandedFinding(expandedFinding === f.id ? null : f.id)}
                      className="w-full flex items-center gap-3 px-4 py-3 text-left hover:bg-slate-800/50 transition-colors"
                    >
                      <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[10px] font-medium border ${getSeverityColor(f.severity)}`}>
                        {getSeverityIcon(f.severity)}
                        {f.severity}
                      </span>
                      <span className="text-sm font-medium text-white flex-1">{f.issue}</span>
                      {f.clause_title && <span className="text-[10px] text-slate-500">{f.clause_title}</span>}
                      {expandedFinding === f.id ? <ChevronUp size={14} className="text-slate-500" /> : <ChevronDown size={14} className="text-slate-500" />}
                    </button>
                    {expandedFinding === f.id && (
                      <div className="px-4 py-3 border-t border-slate-700/30 space-y-3 bg-slate-900/30">
                        <div>
                          <p className="text-[10px] text-slate-500 uppercase mb-1">Excerpt</p>
                          <p className="text-xs text-slate-400 font-mono bg-slate-800/50 rounded p-2">{f.excerpt}</p>
                        </div>
                        <div>
                          <p className="text-[10px] text-slate-500 uppercase mb-1">Explanation</p>
                          <p className="text-sm text-slate-300">{f.explanation}</p>
                        </div>
                        <div>
                          <p className="text-[10px] text-slate-500 uppercase mb-1">Suggested Edit</p>
                          <p className="text-sm text-emerald-400/90 bg-emerald-500/5 border border-emerald-500/20 rounded p-3">{f.suggested_edit}</p>
                        </div>
                        {f.citations && f.citations.length > 0 && (
                          <div>
                            <p className="text-[10px] text-slate-500 uppercase mb-1 flex items-center gap-1">
                              <BookOpen size={10} />
                              Case Law Citations
                            </p>
                            <div className="space-y-2">
                              {f.citations.map((c, i) => (
                                <div key={i} className="text-[11px] p-2 rounded bg-slate-800/50 border border-slate-700/30">
                                  <span className="text-slate-300 font-medium">{c.case}</span>
                                  <span className="text-slate-500 ml-2">— {c.citation}</span>
                                  <p className="text-slate-400 mt-1">{c.holding}</p>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
