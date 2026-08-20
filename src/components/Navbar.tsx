import React from 'react';
import { Shield, Sparkles, Database, FileText, Cpu, CheckCircle2, RotateCcw } from 'lucide-react';

interface NavbarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  provider: string;
  setProvider: (p: any) => void;
  onReset: () => void;
  totalTraces: number;
}

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  setActiveTab,
  provider,
  setProvider,
  onReset,
  totalTraces,
}) => {
  const tabs = [
    { id: 'playground', label: '01 — Playground', icon: Sparkles },
    { id: 'evaluations', label: '02 — Golden Suite', icon: CheckCircle2 },
    { id: 'traces', label: `03 — Traces (${totalTraces})`, icon: Cpu },
    { id: 'database', label: '04 — Database & Audits', icon: Database },
    { id: 'knowledge', label: '05 — Knowledge Base', icon: FileText },
    { id: 'architecture', label: '06 — Architecture', icon: Shield },
  ];

  return (
    <header className="sticky top-0 z-30 bg-[#F5F5F0] border-b border-[#1A1A1A] text-[#1A1A1A] shadow-none">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Top Masthead */}
        <div className="flex flex-col md:flex-row md:items-baseline justify-between pt-5 pb-4 border-b border-[#1A1A1A]/20 gap-4">
          {/* Brand Identity */}
          <div className="flex items-baseline space-x-3">
            <h1 className="font-serif text-2xl sm:text-3xl font-bold uppercase tracking-tight text-[#1A1A1A]">
              Agentic Resolution
            </h1>
            <span className="font-sans text-[9px] uppercase tracking-[0.25em] font-bold text-[#666660] border-l border-[#1A1A1A]/30 pl-3">
              Engine v1.0.0 Prod
            </span>
          </div>

          {/* Model Selector & Actions */}
          <div className="flex items-center space-x-3 self-end md:self-auto">
            <div className="flex items-center bg-white border border-[#1A1A1A] px-2.5 py-1 text-xs">
              <span className="font-sans text-[9px] uppercase tracking-widest text-[#666660] mr-2 font-bold">
                Provider:
              </span>
              <select
                aria-label="Model Provider"
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                className="bg-transparent text-[#1A1A1A] outline-none font-sans font-medium text-xs cursor-pointer"
              >
                <option value="mock">Offline Mock Engine (Deterministic)</option>
                <option value="qwen2.5:7b-instruct">Local Qwen 2.5:7b (Ollama)</option>
                <option value="llama3.1:8b-instruct">Local Llama 3.1:8b (Ollama)</option>
                <option value="openai_compatible">OpenAI-Compatible (vLLM / llama.cpp)</option>
              </select>
            </div>

            <button
              onClick={onReset}
              title="Reset state to initial fixture database"
              className="flex items-center space-x-1.5 px-3 py-1.5 bg-[#1A1A1A] hover:bg-[#333333] text-[#F5F5F0] text-[10px] uppercase font-sans tracking-widest font-bold transition shadow-sm"
            >
              <RotateCcw className="w-3 h-3" />
              <span>Reset State</span>
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <nav className="flex space-x-1 overflow-x-auto no-scrollbar py-2.5">
          {tabs.map((tab) => {
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`px-3.5 py-1.5 text-[10px] font-sans uppercase tracking-[0.18em] font-bold whitespace-nowrap transition-all border ${
                  isActive
                    ? 'bg-[#1A1A1A] text-[#F5F5F0] border-[#1A1A1A]'
                    : 'bg-transparent text-[#666660] hover:text-[#1A1A1A] border-transparent hover:border-[#1A1A1A]/30'
                }`}
              >
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};

