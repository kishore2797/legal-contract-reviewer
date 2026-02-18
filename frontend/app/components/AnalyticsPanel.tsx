"use client";

import { useState, useEffect } from "react";
import { FileText, MessageSquare, AlertTriangle, Database, RefreshCw, AlertCircle } from "lucide-react";
import { API, Analytics } from "../config/api";
export default function AnalyticsPanel() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchAnalytics = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await fetch(API.analytics);
      if (res.ok) {
        setAnalytics(await res.json());
      } else {
        setError("Failed to load analytics");
      }
    } catch {
      setError("Could not connect to backend.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
    const interval = setInterval(fetchAnalytics, 15000);
    return () => clearInterval(interval);
  }, []);

  if (loading && !analytics) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-slate-500 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <p className="text-sm text-slate-400">Loading analytics...</p>
        </div>
      </div>
    );
  }

  if (error && !analytics) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <AlertCircle size={32} className="text-red-400 mx-auto mb-3" />
          <p className="text-sm text-red-400">{error}</p>
          <button onClick={fetchAnalytics} className="mt-3 text-xs text-slate-400 hover:underline">Retry</button>
        </div>
      </div>
    );
  }

  if (!analytics) return null;

  const statCards = [
    { label: "Contracts Reviewed", value: analytics.total_reviews, icon: FileText, color: "text-slate-400", bg: "bg-slate-500/10 border-slate-500/20" },
    { label: "Contracts Uploaded", value: analytics.contracts_uploaded, icon: Database, color: "text-blue-400", bg: "bg-blue-500/10 border-blue-500/20" },
    { label: "High Risks Flagged", value: analytics.high_risks_flagged, icon: AlertTriangle, color: "text-red-400", bg: "bg-red-500/10 border-red-500/20" },
    { label: "Chat Queries", value: analytics.total_queries, icon: MessageSquare, color: "text-emerald-400", bg: "bg-emerald-500/10 border-emerald-500/20" },
    { label: "Active Sessions", value: analytics.active_sessions, icon: MessageSquare, color: "text-amber-400", bg: "bg-amber-500/10 border-amber-500/20" },
  ];

  return (
    <div className="h-full overflow-y-auto p-6 space-y-6">
      <div className="flex justify-end">
        <button onClick={fetchAnalytics} className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-300 transition-colors">
          <RefreshCw size={12} /> Refresh
        </button>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        {statCards.map((card) => (
          <div key={card.label} className={`rounded-xl p-4 border ${card.bg}`}>
            <div className="flex items-center gap-2 mb-2">
              <card.icon size={14} className={card.color} />
              <span className="text-[10px] text-slate-500 uppercase tracking-wider">{card.label}</span>
            </div>
            <p className="text-xl font-bold text-white">{card.value}</p>
          </div>
        ))}
      </div>

      <div className="bg-slate-800/30 border border-slate-700/30 rounded-xl p-4">
        <h3 className="text-sm font-semibold text-white mb-3">System Information</h3>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="text-center p-3 rounded-lg bg-slate-900/30 border border-slate-700/20">
            <p className="text-lg font-bold text-slate-400">Agent + RAG</p>
            <p className="text-[10px] text-slate-500">Architecture</p>
          </div>
          <div className="text-center p-3 rounded-lg bg-slate-900/30 border border-slate-700/20">
            <p className="text-lg font-bold text-slate-400">NDA + Vendor</p>
            <p className="text-[10px] text-slate-500">Template Types</p>
          </div>
          <div className="text-center p-3 rounded-lg bg-slate-900/30 border border-slate-700/20">
            <p className="text-lg font-bold text-slate-400">Case Law</p>
            <p className="text-[10px] text-slate-500">Citation DB</p>
          </div>
          <div className="text-center p-3 rounded-lg bg-slate-900/30 border border-slate-700/20">
            <p className="text-lg font-bold text-emerald-400">10–20 hrs</p>
            <p className="text-[10px] text-slate-500">Saved per review</p>
          </div>
        </div>
      </div>
    </div>
  );
}
