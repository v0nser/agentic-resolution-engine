/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState } from 'react';
import { Navbar } from './components/Navbar';
import { AgentPlayground } from './components/AgentPlayground';
import { TraceViewer } from './components/TraceViewer';
import { EvaluationDashboard } from './components/EvaluationDashboard';
import { DatabaseViewer } from './components/DatabaseViewer';
import { KnowledgeBaseViewer } from './components/KnowledgeBaseViewer';
import { ArchitectureView } from './components/ArchitectureView';
import { RequestTrace } from './types';
import { globalEngine } from './engine/resolutionEngine';

export default function App() {
  const [activeTab, setActiveTab] = useState<string>('playground');
  const [traces, setTraces] = useState<RequestTrace[]>(() => globalEngine.traces);
  const [selectedTrace, setSelectedTrace] = useState<RequestTrace | null>(null);
  const [provider, setProvider] = useState<string>('mock');

  const handleTraceGenerated = (trace: RequestTrace) => {
    setTraces([...globalEngine.traces]);
  };

  const handleViewTrace = (trace: RequestTrace) => {
    setSelectedTrace(trace);
    setActiveTab('traces');
  };

  const handleReset = () => {
    globalEngine.reset();
    setTraces([]);
    setSelectedTrace(null);
  };

  return (
    <div className="min-h-screen bg-[#F5F5F0] text-[#1A1A1A] flex flex-col font-sans selection:bg-[#1A1A1A] selection:text-[#F5F5F0]">
      {/* Top Navigation / Masthead */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        provider={provider}
        setProvider={(p) => {
          setProvider(p);
          globalEngine.provider = p;
        }}
        onReset={handleReset}
        totalTraces={traces.length}
      />

      {/* Main Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'playground' && (
          <AgentPlayground
            onTraceGenerated={handleTraceGenerated}
            onViewTrace={handleViewTrace}
          />
        )}

        {activeTab === 'evaluations' && <EvaluationDashboard />}

        {activeTab === 'traces' && (
          <TraceViewer
            traces={traces}
            selectedTrace={selectedTrace}
            onSelectTrace={setSelectedTrace}
          />
        )}

        {activeTab === 'database' && <DatabaseViewer />}

        {activeTab === 'knowledge' && <KnowledgeBaseViewer />}

        {activeTab === 'architecture' && <ArchitectureView />}
      </main>

      {/* Editorial Footer */}
      <footer className="bg-[#EBEBE6] border-t border-[#1A1A1A]/20 py-6 text-xs text-[#555550]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center space-x-3">
            <span className="font-serif italic font-semibold text-[#1A1A1A] text-sm">Resolution Engine</span>
            <span className="text-[#888880]">—</span>
            <span className="font-sans text-[10px] uppercase tracking-[0.15em] font-medium">
              Deterministic Tool Calling & Policy Guardrails
            </span>
          </div>
          <div className="flex items-center space-x-4 font-sans text-[10px] uppercase tracking-[0.2em] text-[#666660]">
            <span>Vol. 01 / Ed. 2024</span>
            <span>•</span>
            <span className="font-mono">Local Qwen & Llama Ready</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
