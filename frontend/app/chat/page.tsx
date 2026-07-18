'use client';

import React, { useState, useEffect, useRef } from 'react';
import Link from 'next/link';
import { Wind, MessageSquare, Send, ArrowLeft, RefreshCw, User, ShieldAlert, Sparkles, BookOpen, AlertCircle } from 'lucide-react';
import api, { ChatRequestMessage, ChatResponse } from '../../services/api';
import { toast } from 'sonner';

interface UIMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  sources?: any[];
  risk_level?: string;
  aqi?: number;
}

export default function ChatPage() {
  const [messages, setMessages] = useState<UIMessage[]>([
    {
      role: 'assistant',
      content: "Hello! I am **AirGuardian AI**, your personalized public health assistant. I analyze Delhi's air quality index, weather data, and your medical profile to generate actionable safety advisories. How can I help you today?",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [activeSources, setActiveSources] = useState<any[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Quick prompt questions
  const SUGGESTED_PROMPTS = [
    "Should I go for a run in Connaught Place tomorrow morning?",
    "What precautions should my asthmatic child take today?",
    "Under what GRAP stage do schools move to virtual classes?",
    "Tell me about WHO PM2.5 daily recommended exposure limits."
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSendMessage = async (textToSend: string) => {
    if (!textToSend.trim() || loading) return;

    const userMsg: UIMessage = {
      role: 'user',
      content: textToSend,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    // Prepare API conversation history (last 10 messages to limit tokens)
    const history: ChatRequestMessage[] = messages
      .slice(-10)
      .map((m) => ({ role: m.role, content: m.content }));
    history.push({ role: 'user', content: textToSend });

    try {
      // Fetch Delhi coordinates
      const lat = 28.6139;
      const lon = 77.2090;

      const res = await api.post<ChatResponse>('/chat', {
        messages: history,
        lat,
        lon,
      });

      const assistantMsg: UIMessage = {
        role: 'assistant',
        content: res.data.response,
        timestamp: new Date(),
        sources: res.data.sources,
        risk_level: res.data.risk_level,
        aqi: res.data.aqi,
      };

      setMessages((prev) => [...prev, assistantMsg]);
      
      // Selectively focus on sources retrieved
      if (res.data.sources && res.data.sources.length > 0) {
        setActiveSources(res.data.sources);
      }
    } catch (err: any) {
      toast.error('Failed to communicate with RAG agent. Ensure backend is running.');
      const errMsg: UIMessage = {
        role: 'assistant',
        content: "⚠️ **System Communication Error**: I could not retrieve advice from the agent mesh. Please verify the Python FastAPI server is active.",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setLoading(false);
    }
  };

  // Simple markdown renderer for code/bold formatting inside chat bubble
  const renderMessageContent = (content: string) => {
    // Basic formatting replacement for bold markers: **text** -> <strong>text</strong>
    const parts = content.split(/(\*\*.*?\*\*)/g);
    return parts.map((part, index) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={index} className="font-extrabold text-white">{part.slice(2, -2)}</strong>;
      }
      // Simple newlines
      const subParts = part.split('\n');
      return subParts.map((sub, i) => (
        <span key={`${index}-${i}`}>
          {sub}
          {i < subParts.length - 1 && <br />}
        </span>
      ));
    });
  };

  return (
    <div className="relative h-screen bg-slate-950 text-slate-100 flex flex-col justify-between selection:bg-cyan-500 selection:text-slate-900 overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-[10%] left-[10%] w-[35%] h-[35%] rounded-full bg-cyan-950/10 blur-[130px] pointer-events-none" />
      <div className="absolute bottom-[10%] right-[10%] w-[35%] h-[35%] rounded-full bg-indigo-950/10 blur-[130px] pointer-events-none" />

      {/* Header */}
      <header className="w-full border-b border-slate-900 bg-slate-950/20 backdrop-blur-md px-6 py-4 flex items-center justify-between z-10">
        <div className="flex items-center gap-3">
          <Link href="/" className="p-2 border border-slate-800 hover:border-slate-700 bg-slate-900/50 rounded-xl transition text-slate-400 hover:text-slate-200">
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div className="flex items-center gap-2">
            <div className="p-2 bg-teal-500/10 border border-teal-500/20 rounded-xl text-teal-400 animate-pulse">
              <MessageSquare className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-extrabold text-sm tracking-tight">AI Health Assistant</h1>
              <p className="text-[9px] text-slate-500 font-mono">Agent Mesh RAG (LangGraph)</p>
            </div>
          </div>
        </div>

        {/* Live Status indicator */}
        <div className="flex items-center gap-2 bg-slate-900/80 border border-slate-850 px-3 py-1.5 rounded-full">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          <span className="text-[10px] font-mono text-slate-400">RAG ONLINE</span>
        </div>
      </header>

      {/* Core chat space (Grid of Messages and Sources sidebar) */}
      <div className="flex-1 w-full max-w-7xl mx-auto flex overflow-hidden z-10">
        
        {/* Left Side: Message Feeds (8 cols/flex-1) */}
        <div className="flex-1 flex flex-col justify-between h-full border-r border-slate-900/60">
          
          {/* Messages Flow Area */}
          <div className="flex-1 overflow-y-auto px-6 py-8 space-y-6 scrollbar-thin">
            {messages.map((msg, index) => {
              const isUser = msg.role === 'user';
              return (
                <div key={index} className={`flex gap-4 ${isUser ? 'justify-end' : 'justify-start'}`}>
                  
                  {/* Bot Icon */}
                  {!isUser && (
                    <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-cyan-500 to-indigo-500 flex items-center justify-center text-slate-950 font-bold text-sm shrink-0">
                      AG
                    </div>
                  )}

                  {/* Message Bubble */}
                  <div className={`max-w-[75%] rounded-3xl p-5 border text-sm leading-relaxed ${
                    isUser
                      ? 'bg-cyan-500 border-cyan-500/25 text-slate-950 font-medium rounded-tr-none'
                      : 'bg-slate-900/40 border-slate-850 text-slate-350 rounded-tl-none'
                  }`}>
                    <div className="space-y-2">
                      {isUser ? msg.content : renderMessageContent(msg.content)}
                    </div>

                    {/* Metadata tags for bot message */}
                    {!isUser && (msg.risk_level || msg.aqi || (msg.sources && msg.sources.length > 0)) && (
                      <div className="flex flex-wrap gap-2 mt-4 pt-3 border-t border-slate-800/40 text-[10px] font-mono">
                        {msg.aqi && (
                          <span className="bg-slate-950/60 text-cyan-400 border border-slate-800 px-2 py-0.5 rounded-full">
                            AQI: {msg.aqi}
                          </span>
                        )}
                        {msg.risk_level && (
                          <span className="bg-slate-950/60 text-orange-400 border border-slate-800 px-2 py-0.5 rounded-full">
                            Risk: {msg.risk_level}
                          </span>
                        )}
                        {msg.sources && msg.sources.length > 0 && (
                          <button
                            onClick={() => setActiveSources(msg.sources || [])}
                            className="bg-teal-950/40 text-teal-400 border border-teal-900/40 px-2 py-0.5 rounded-full hover:bg-teal-900/20 transition flex items-center gap-1"
                          >
                            <BookOpen className="w-3 h-3" /> Reference Docs ({msg.sources.length})
                          </button>
                        )}
                      </div>
                    )}
                  </div>

                  {/* User Icon */}
                  {isUser && (
                    <div className="w-9 h-9 rounded-xl bg-slate-800 flex items-center justify-center text-slate-300 shrink-0 border border-slate-700">
                      <User className="w-4 h-4" />
                    </div>
                  )}
                </div>
              );
            })}

            {/* Thinking status */}
            {loading && (
              <div className="flex gap-4 justify-start">
                <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-cyan-500 to-indigo-500 flex items-center justify-center text-slate-950 font-bold text-sm shrink-0 animate-pulse">
                  AG
                </div>
                <div className="rounded-3xl p-5 border bg-slate-900/40 border-slate-850 text-slate-400 rounded-tl-none flex items-center gap-3">
                  <RefreshCw className="w-4 h-4 animate-spin text-cyan-400" />
                  <span className="text-xs font-mono tracking-widest text-slate-500 uppercase">Consulting Agent Mesh & Elasticsearch...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Quick recommendations block (when history is fresh) */}
          {messages.length === 1 && (
            <div className="px-6 py-2 flex flex-wrap gap-2 max-w-4xl mx-auto w-full mb-2">
              {SUGGESTED_PROMPTS.map((p, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSendMessage(p)}
                  className="text-xs bg-slate-900 hover:bg-slate-850 border border-slate-850 hover:border-slate-800 text-slate-400 hover:text-slate-300 transition py-2 px-3 rounded-2xl text-left"
                >
                  {p}
                </button>
              ))}
            </div>
          )}

          {/* Prompt Entry Box */}
          <div className="p-6 border-t border-slate-900 bg-slate-950/20">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSendMessage(input);
              }}
              className="relative max-w-4xl mx-auto"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about AQI safety, GRAP guidelines, WHO thresholds, or current risks..."
                className="w-full pl-5 pr-14 py-3.5 bg-slate-900 border border-slate-850 rounded-2xl focus:border-cyan-500 focus:outline-none text-sm transition text-slate-200"
              />
              <button
                type="submit"
                disabled={loading || !input.trim()}
                className="absolute right-2 top-2 p-2 bg-cyan-500 hover:bg-cyan-400 disabled:bg-slate-800 text-slate-950 disabled:text-slate-500 rounded-xl transition shadow-lg shadow-cyan-500/10"
              >
                <Send className="w-4 h-4" />
              </button>
            </form>
          </div>
        </div>

        {/* Right Side: RAG Documents Context Drawer (320px sidebar) */}
        <div className="hidden md:block w-80 flex-shrink-0 bg-slate-950/40 p-6 overflow-y-auto space-y-6">
          <h3 className="text-xs font-bold text-slate-350 uppercase tracking-widest font-mono border-b border-slate-850 pb-3 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-cyan-400" /> Grounded Context (RAG)
          </h3>

          {activeSources.length > 0 ? (
            <div className="space-y-4">
              {activeSources.map((doc, idx) => (
                <div key={idx} className="bg-slate-900/50 border border-slate-850 rounded-2xl p-4 space-y-2 relative overflow-hidden group">
                  <div className="absolute top-0 right-0 w-20 h-20 bg-teal-500/5 rounded-full blur-xl pointer-events-none" />
                  <div className="flex items-center justify-between">
                    <span className="text-[9px] font-mono font-bold text-teal-400 border border-teal-900/40 bg-teal-950/20 px-2 py-0.5 rounded">
                      {doc.source_type}
                    </span>
                    <span className="text-[9px] font-mono text-slate-500">Score: {doc.score ? doc.score.toFixed(2) : '1.0'}</span>
                  </div>
                  <h4 className="text-xs font-extrabold text-slate-250 leading-tight">
                    {doc.title}
                  </h4>
                  <p className="text-[11px] text-slate-500 leading-relaxed pt-1">
                    {doc.content}
                  </p>
                </div>
              ))}
            </div>
          ) : (
            <div className="h-48 border border-dashed border-slate-850 rounded-2xl flex flex-col justify-center items-center text-center p-6 text-slate-600 space-y-2">
              <AlertCircle className="w-6 h-6 text-slate-700" />
              <p className="text-xs font-medium leading-relaxed">No references loaded yet. Send a query to execute search indices.</p>
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
