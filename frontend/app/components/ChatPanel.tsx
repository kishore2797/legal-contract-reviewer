"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Bot, User, Clock, BookOpen } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { API, ChatMessage } from "../config/api";

export default function ChatPanel() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [showCitations, setShowCitations] = useState<number | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: ChatMessage = { role: "user", content: input.trim() };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const res = await fetch(API.chat, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage.content, session_id: sessionId }),
      });

      if (!res.ok) {
        throw new Error("Failed to get response");
      }

      const data = await res.json();
      if (!sessionId) setSessionId(data.session_id);

      const assistantMessage: ChatMessage = {
        role: "assistant",
        content: data.answer,
        citations: data.citations,
        processing_time: data.processing_time,
        timestamp: data.timestamp,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Sorry, I couldn't connect to the backend. Make sure the API server is running on port 8000.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const suggestions = [
    "What's standard for NDA liability caps?",
    "What does case law say about consequential damages waivers?",
    "Indemnification best practices for vendor agreements",
    "Confidentiality definition — what should be excluded?",
    "GDPR and subprocessor requirements",
    "Work for hire language for copyright",
  ];

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center animate-fade-in">
            <div className="w-16 h-16 rounded-2xl bg-slate-600/20 border border-slate-500/30 flex items-center justify-center mb-4">
              <Bot size={28} className="text-slate-400" />
            </div>
            <h3 className="text-lg font-semibold text-white mb-1">Legal Contract Assistant</h3>
            <p className="text-sm text-slate-400 mb-6 max-w-md">
              Powered by RAG on internal templates + case law. Ask about templates, clauses, and legal precedents.
            </p>
            <div className="grid grid-cols-2 gap-2 max-w-lg">
              {suggestions.map((s, i) => (
                <button
                  key={i}
                  onClick={() => setInput(s)}
                  className="text-left text-xs px-3 py-2.5 rounded-lg bg-slate-800/40 border border-slate-700/30 text-slate-400 hover:text-slate-200 hover:border-slate-600 transition-all"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex gap-3 animate-fade-in ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            {msg.role === "assistant" && (
              <div className="w-7 h-7 rounded-lg bg-slate-600/20 border border-slate-500/30 flex items-center justify-center flex-shrink-0 mt-1">
                <Bot size={14} className="text-slate-400" />
              </div>
            )}

            <div className={`max-w-[75%] ${msg.role === "user" ? "order-first" : ""}`}>
              <div
                className={`rounded-xl px-4 py-3 text-sm ${
                  msg.role === "user"
                    ? "bg-slate-600/20 border border-slate-500/30 text-slate-200"
                    : "bg-slate-800/50 border border-slate-700/30 text-slate-200"
                }`}
              >
                {msg.role === "assistant" ? (
                  <div className="chat-markdown">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                ) : (
                  msg.content
                )}
              </div>

              {msg.role === "assistant" && (
                <div className="flex items-center gap-3 mt-1.5 px-1">
                  {msg.processing_time && (
                    <span className="flex items-center gap-1 text-[10px] text-slate-500">
                      <Clock size={10} />
                      {msg.processing_time}s
                    </span>
                  )}
                  {msg.citations && msg.citations.length > 0 && (
                    <button
                      onClick={() => setShowCitations(showCitations === idx ? null : idx)}
                      className="flex items-center gap-1 text-[10px] text-blue-400/70 hover:text-blue-400 transition-colors"
                    >
                      <BookOpen size={10} />
                      {msg.citations.length} source{msg.citations.length > 1 ? "s" : ""}
                    </button>
                  )}
                </div>
              )}

              {showCitations === idx && msg.citations && msg.citations.length > 0 && (
                <div className="mt-2 p-3 rounded-lg bg-slate-900/50 border border-slate-700/30 space-y-2">
                  <p className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Sources</p>
                  {msg.citations.map((c) => (
                    <div key={c.id} className="text-[11px] p-2 rounded bg-slate-800/40 border border-slate-700/20">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="text-slate-400 font-semibold">[{c.id}]</span>
                        <span className="text-slate-300">{c.source}</span>
                        {c.section && <span className="text-slate-500">— {c.section}</span>}
                      </div>
                      <p className="text-slate-400 text-[10px]">{c.text}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {msg.role === "user" && (
              <div className="w-7 h-7 rounded-lg bg-slate-700/50 border border-slate-600/30 flex items-center justify-center flex-shrink-0 mt-1">
                <User size={14} className="text-slate-300" />
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="flex gap-3 animate-fade-in">
            <div className="w-7 h-7 rounded-lg bg-slate-600/20 border border-slate-500/30 flex items-center justify-center flex-shrink-0">
              <Bot size={14} className="text-slate-400" />
            </div>
            <div className="bg-slate-800/50 border border-slate-700/30 rounded-xl px-4 py-3">
              <div className="flex gap-1.5">
                <div className="w-2 h-2 bg-slate-400 rounded-full typing-dot" />
                <div className="w-2 h-2 bg-slate-400 rounded-full typing-dot" />
                <div className="w-2 h-2 bg-slate-400 rounded-full typing-dot" />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-slate-800 p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
            placeholder="Ask about templates, clauses, case law..."
            className="flex-1 bg-slate-800/40 border border-slate-700/30 rounded-xl px-4 py-3 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-slate-500 focus:ring-1 focus:ring-slate-500/20 transition-all"
          />
          <button
            onClick={sendMessage}
            disabled={!input.trim() || loading}
            className="px-4 py-3 bg-slate-600/20 border border-slate-500/30 rounded-xl text-slate-300 hover:bg-slate-600/40 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
          >
            <Send size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
