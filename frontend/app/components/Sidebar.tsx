"use client";

import { useState } from "react";
import {
  MessageSquare,
  FileSearch,
  LayoutDashboard,
  BarChart3,
  ChevronLeft,
  ChevronRight,
  Scale,
  BookOpen,
  Shield,
} from "lucide-react";

interface SidebarProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
}

export default function Sidebar({ activeTab, onTabChange }: SidebarProps) {
  const [collapsed, setCollapsed] = useState(false);

  const navItems = [
    { id: "review", label: "Review Contract", icon: FileSearch },
    { id: "chat", label: "Legal Chat", icon: MessageSquare },
    { id: "dashboard", label: "Review History", icon: LayoutDashboard },
    { id: "analytics", label: "Analytics", icon: BarChart3 },
  ];

  return (
    <aside
      className={`${
        collapsed ? "w-16" : "w-72"
      } h-screen bg-[#0d0d0d] border-r border-slate-800 flex flex-col transition-all duration-300 flex-shrink-0`}
    >
      <div className="h-14 border-b border-slate-800 flex items-center justify-between px-3 flex-shrink-0">
        {!collapsed && (
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-slate-600/20 border border-slate-500/30 flex items-center justify-center">
              <Scale size={16} className="text-slate-400" />
            </div>
            <div>
              <h1 className="text-sm font-bold text-white leading-tight">Contract Reviewer</h1>
              <p className="text-[9px] text-slate-500">Agent + Advanced RAG</p>
            </div>
          </div>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="p-1.5 rounded-lg hover:bg-slate-800/60 text-slate-500 hover:text-white transition-colors"
        >
          {collapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
        </button>
      </div>

      <nav className="p-2 space-y-1">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => onTabChange(item.id)}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all ${
              activeTab === item.id
                ? "bg-slate-600/20 text-slate-200 border border-slate-500/30"
                : "text-slate-400 hover:bg-slate-800/60 hover:text-white border border-transparent"
            }`}
          >
            <item.icon size={16} />
            {!collapsed && <span>{item.label}</span>}
          </button>
        ))}
      </nav>

      {!collapsed && (
        <div className="px-3 mt-auto mb-4">
          <div className="space-y-2">
            <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800/30 border border-slate-700/30">
              <Shield size={12} className="text-amber-400" />
              <div>
                <p className="text-[10px] text-slate-300">Risk Flagging</p>
                <p className="text-[9px] text-slate-500">High / Medium / Low</p>
              </div>
            </div>
            <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800/30 border border-slate-700/30">
              <BookOpen size={12} className="text-blue-400" />
              <div>
                <p className="text-[10px] text-slate-300">RAG on Templates</p>
                <p className="text-[9px] text-slate-500">NDA + Vendor standards</p>
              </div>
            </div>
            <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800/30 border border-slate-700/30">
              <FileSearch size={12} className="text-green-400" />
              <div>
                <p className="text-[10px] text-slate-300">Case Law DB</p>
                <p className="text-[9px] text-slate-500">Cited with holdings</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </aside>
  );
}
