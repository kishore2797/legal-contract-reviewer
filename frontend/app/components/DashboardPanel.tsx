"use client";

import { useState, useEffect } from "react";
import { FileText, AlertTriangle, RefreshCw, AlertCircle } from "lucide-react";
import { API, ContractReview } from "../config/api";

export default function DashboardPanel() {
  const [reviews, setReviews] = useState<ContractReview[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchReviews = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await fetch(API.reviews);
      if (res.ok) {
        const data = await res.json();
        setReviews(data.reviews || []);
      } else {
        setError("Failed to load reviews");
      }
    } catch {
      setError("Could not connect to backend. Make sure the API is running.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReviews();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-slate-500 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <p className="text-sm text-slate-400">Loading review history...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <AlertCircle size={32} className="text-red-400 mx-auto mb-3" />
          <p className="text-sm text-red-400">{error}</p>
          <button onClick={fetchReviews} className="mt-3 text-xs text-slate-400 hover:underline">Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      <div className="flex justify-end">
        <button onClick={fetchReviews} className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-300 transition-colors">
          <RefreshCw size={12} /> Refresh
        </button>
      </div>

      {reviews.length === 0 ? (
        <div className="flex flex-col items-center justify-center h-64 text-center text-slate-500">
          <FileText size={48} className="mb-4 opacity-40" />
          <p className="text-sm">No contract reviews yet</p>
          <p className="text-[11px] mt-1">Upload a contract to get started</p>
        </div>
      ) : (
        <div className="space-y-4">
          <h3 className="text-sm font-semibold text-white">Recent Reviews</h3>
          <div className="grid gap-3">
            {reviews.map((r) => (
              <div
                key={r.review_id}
                className="rounded-xl p-4 bg-slate-800/40 border border-slate-700/30 hover:border-slate-600/50 transition-colors"
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-10 h-10 rounded-lg bg-slate-700/50 border border-slate-600/30 flex items-center justify-center flex-shrink-0">
                      <FileText size={18} className="text-slate-400" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-white truncate">{r.filename || "Contract"}</p>
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {r.contract_type} • {r.clauses_extracted} clauses • {r.processing_time}s
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <span className="text-[10px] text-red-400 font-medium">{r.summary?.high_risks ?? 0} high</span>
                    <span className="text-[10px] text-amber-400 font-medium">{r.summary?.medium_risks ?? 0} med</span>
                    <span className="text-[10px] text-slate-500">{r.summary?.low_risks ?? 0} low</span>
                  </div>
                </div>
                <p className="text-[10px] text-slate-500 mt-2">
                  {r.review_id} • {r.timestamp || "—"}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
