"use client";

import { useState } from "react";
import Sidebar from "./components/Sidebar";
import ChatPanel from "./components/ChatPanel";
import ReviewPanel from "./components/ReviewPanel";
import DashboardPanel from "./components/DashboardPanel";
import AnalyticsPanel from "./components/AnalyticsPanel";

type Tab = "chat" | "review" | "dashboard" | "analytics";

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>("review");

  return (
    <div className="flex h-screen bg-[#0a0a0a]">
      <Sidebar activeTab={activeTab} onTabChange={(tab) => setActiveTab(tab as Tab)} />

      <main className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-slate-800 flex items-center justify-between px-6 flex-shrink-0">
          <div>
            <h2 className="text-sm font-semibold text-white">
              {activeTab === "chat" && "Legal Assistant Chat"}
              {activeTab === "review" && "Contract Review"}
              {activeTab === "dashboard" && "Review History"}
              {activeTab === "analytics" && "Analytics"}
            </h2>
            <p className="text-[10px] text-slate-500">
              {activeTab === "chat" && "Ask about templates, case law, and contract clauses"}
              {activeTab === "review" && "Upload NDAs and vendor contracts for risk analysis"}
              {activeTab === "dashboard" && "Past contract reviews and findings"}
              {activeTab === "analytics" && "Usage metrics and system stats"}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="flex items-center gap-1.5 text-[10px] text-slate-400 bg-slate-800/60 border border-slate-700/30 rounded-full px-2.5 py-1">
              <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" />
              Agent + RAG
            </span>
          </div>
        </header>

        <div className="flex-1 min-h-0">
          {activeTab === "chat" && <ChatPanel />}
          {activeTab === "review" && <ReviewPanel />}
          {activeTab === "dashboard" && <DashboardPanel />}
          {activeTab === "analytics" && <AnalyticsPanel />}
        </div>
      </main>
    </div>
  );
}
