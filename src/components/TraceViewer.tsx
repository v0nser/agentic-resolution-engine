import React, { useState } from 'react';
import { Cpu, ShieldAlert, CheckCircle2, Copy, Check, Filter } from 'lucide-react';
import { RequestTrace } from '../types';

interface TraceViewerProps {
  traces: RequestTrace[];
  selectedTrace: RequestTrace | null;
  onSelectTrace: (trace: RequestTrace) => void;
}

export const TraceViewer: React.FC<TraceViewerProps> = ({
  traces,
  selectedTrace,
  onSelectTrace,
}) => {
  const [copied, setCopied] = useState(false);
  const [filterBlocked, setFilterBlocked] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');

  const activeTrace = selectedTrace || (traces.length > 0 ? traces[0] : null);

  const filteredTraces = traces.filter((t) => {
    if (filterBlocked === 'blocked' && !t.blocked) return false;
    if (filterBlocked === 'passed' && t.blocked) return false;
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      return (
        t.trace_id.toLowerCase().includes(q) ||
        t.raw_input.toLowerCase().includes(q) ||
        t.intent.toLowerCase().includes(q)
      );
    }
    return true;
  });

  const handleCopyJson = () => {
    if (!activeTrace) return;
    navigator.clipboard.writeText(JSON.stringify(activeTrace, null, 2));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 h-full">
      {/* Left List of Traces (4 cols) */}
      <div className="lg:col-span-4 bg-white border border-[#1A1A1A] p-6 flex flex-col space-y-4 max-h-[750px]">
        <div className="flex items-center justify-between border-b border-[#1A1A1A] pb-3">
          <div>
            <span className="font-sans text-[9px] uppercase tracking-[0.25em] font-bold text-[#666660]">
              Telemetry Log
            </span>
            <div className="flex items-center space-x-2 mt-0.5">
              <Cpu className="w-5 h-5 text-[#1A1A1A]" />
              <h3 className="font-serif text-lg font-bold text-[#1A1A1A]">Traces</h3>
            </div>
          </div>
          <span className="text-[10px] bg-[#E8E8E2] text-[#1A1A1A] px-2.5 py-1 font-mono font-bold">
            {filteredTraces.length} / {traces.length}
          </span>
        </div>

        {/* Search & Filter */}
        <div className="space-y-2.5">
          <input
            type="text"
            placeholder="Search trace ID or query..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-[#FAF9F5] border border-[#1A1A1A] text-[#1A1A1A] px-3 py-2 text-xs focus:ring-1 focus:ring-[#1A1A1A] outline-none placeholder-[#888880] font-sans"
          />
          <div className="flex items-center space-x-1 text-xs">
            <Filter className="w-3.5 h-3.5 text-[#666660]" />
            <button
              onClick={() => setFilterBlocked('all')}
              className={`px-2.5 py-1 text-[9px] font-sans uppercase font-bold tracking-wider border transition ${
                filterBlocked === 'all'
                  ? 'bg-[#1A1A1A] text-[#F5F5F0] border-[#1A1A1A]'
                  : 'bg-white text-[#666660] border-[#1A1A1A]/20 hover:border-[#1A1A1A]'
              }`}
            >
              All
            </button>
            <button
              onClick={() => setFilterBlocked('passed')}
              className={`px-2.5 py-1 text-[9px] font-sans uppercase font-bold tracking-wider border transition ${
                filterBlocked === 'passed'
                  ? 'bg-[#1A1A1A] text-[#F5F5F0] border-[#1A1A1A]'
                  : 'bg-white text-[#666660] border-[#1A1A1A]/20 hover:border-[#1A1A1A]'
              }`}
            >
              Passed
            </button>
            <button
              onClick={() => setFilterBlocked('blocked')}
              className={`px-2.5 py-1 text-[9px] font-sans uppercase font-bold tracking-wider border transition ${
                filterBlocked === 'blocked'
                  ? 'bg-[#8B1E1E] text-white border-[#8B1E1E]'
                  : 'bg-white text-[#666660] border-[#1A1A1A]/20 hover:border-[#1A1A1A]'
              }`}
            >
              Blocked
            </button>
          </div>
        </div>

        {/* List items */}
        <div className="flex-1 overflow-y-auto space-y-2.5 pr-1">
          {filteredTraces.length === 0 ? (
            <p className="text-xs text-[#73736C] font-serif italic text-center py-8">
              No traces recorded yet. Execute queries in the Playground to generate telemetry.
            </p>
          ) : (
            filteredTraces.map((t) => {
              const isSelected = activeTrace?.trace_id === t.trace_id;
              return (
                <button
                  key={t.trace_id}
                  onClick={() => onSelectTrace(t)}
                  className={`w-full text-left p-3.5 border transition ${
                    isSelected
                      ? 'bg-[#1A1A1A] text-[#F5F5F0] border-[#1A1A1A]'
                      : 'bg-[#FAF9F5] hover:bg-[#EBEBE6] border-[#1A1A1A]/20 text-[#1A1A1A]'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="font-mono text-xs font-bold truncate max-w-[140px]">
                      {t.trace_id}
                    </span>
                    <span className={`text-[10px] font-mono ${isSelected ? 'text-[#C5C5BF]' : 'text-[#73736C]'}`}>
                      {t.latency_ms.toFixed(1)}ms
                    </span>
                  </div>
                  <p className={`text-xs truncate mb-2 font-serif italic ${isSelected ? 'text-[#E5E5DF]' : 'text-[#555550]'}`}>
                    "{t.raw_input}"
                  </p>
                  <div className="flex items-center space-x-1.5 text-[9px]">
                    {t.blocked ? (
                      <span className="px-2 py-0.5 bg-[#8B1E1E] text-white font-bold uppercase tracking-wider">
                        BLOCKED
                      </span>
                    ) : (
                      <span className={`px-2 py-0.5 uppercase tracking-wider font-bold ${isSelected ? 'bg-[#333333] text-white' : 'bg-[#E8E8E2] text-[#1A1A1A]'}`}>
                        {t.intent}
                      </span>
                    )}
                    {t.tool_calls.map((tc, idx) => (
                      <span key={idx} className={`px-1.5 py-0.5 font-mono border ${isSelected ? 'border-white/30 text-white' : 'border-[#1A1A1A]/20 bg-[#E8E8E2] text-[#1A1A1A]'}`}>
                        {tc}
                      </span>
                    ))}
                  </div>
                </button>
              );
            })
          )}
        </div>
      </div>

      {/* Right Detail Inspection Panel (8 cols) */}
      <div className="lg:col-span-8 bg-white border border-[#1A1A1A] p-6 sm:p-8 flex flex-col space-y-6">
        {activeTrace ? (
          <>
            <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-[#1A1A1A] pb-4 gap-4">
              <div>
                <span className="font-sans text-[9px] uppercase tracking-[0.25em] font-bold text-[#666660]">
                  Inspection Dossier
                </span>
                <div className="flex items-center space-x-3 mt-0.5">
                  <h3 className="font-serif text-xl font-bold text-[#1A1A1A]">Trace: {activeTrace.trace_id}</h3>
                  {activeTrace.blocked ? (
                    <span className="px-2.5 py-0.5 text-[9px] uppercase tracking-wider font-bold bg-[#8B1E1E] text-white flex items-center space-x-1">
                      <ShieldAlert className="w-3 h-3" />
                      <span>Security Blocked</span>
                    </span>
                  ) : (
                    <span className="px-2.5 py-0.5 text-[9px] uppercase tracking-wider font-bold bg-[#1A1A1A] text-[#F5F5F0] flex items-center space-x-1">
                      <CheckCircle2 className="w-3 h-3" />
                      <span>Execution Succeeded</span>
                    </span>
                  )}
                </div>
                <p className="text-xs text-[#73736C] font-mono mt-1">Session: {activeTrace.session_id} | User: {activeTrace.user_id}</p>
              </div>

              <button
                onClick={handleCopyJson}
                className="flex items-center space-x-1.5 px-4 py-2 bg-white hover:bg-[#F5F5F0] text-[#1A1A1A] text-[10px] uppercase font-sans tracking-widest font-bold border border-[#1A1A1A] transition self-start sm:self-auto"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-[#1A1A1A]" /> : <Copy className="w-3.5 h-3.5" />}
                <span>{copied ? 'Copied Payload!' : 'Copy JSON'}</span>
              </button>
            </div>

            {/* Input & Redaction Breakdown */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-[#FAF9F5] p-4 border border-[#1A1A1A]/20">
                <span className="text-[9px] font-sans uppercase tracking-[0.2em] font-bold text-[#73736C] block mb-1">
                  Raw Ingress Payload
                </span>
                <p className="text-xs text-[#1A1A1A] font-mono whitespace-pre-wrap">{activeTrace.raw_input}</p>
              </div>
              <div className="bg-[#FAF9F5] p-4 border border-[#1A1A1A]/20">
                <span className="text-[9px] font-sans uppercase tracking-[0.2em] font-bold text-[#73736C] block mb-1 flex items-center justify-between">
                  <span>Redacted Input (Agent Context)</span>
                  {activeTrace.pii_redacted && (
                    <span className="text-[#8B1E1E] font-bold text-[9px]">PII MASKED</span>
                  )}
                </span>
                <p className="text-xs text-[#1A1A1A] font-mono whitespace-pre-wrap">{activeTrace.redacted_input}</p>
              </div>
            </div>

            {/* Guardrail & Policy Gating */}
            <div className="bg-[#FAF9F5] p-5 border border-[#1A1A1A]/20 space-y-3">
              <span className="text-[10px] font-sans uppercase tracking-wider font-bold text-[#1A1A1A] block">
                Guardrails & Security Verification
              </span>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                <div className="bg-white p-3 border border-[#1A1A1A]/15">
                  <span className="text-[#73736C] text-[9px] uppercase font-bold tracking-wider block">INPUT GUARDRAIL</span>
                  <span className={`text-xs font-bold font-mono mt-0.5 block ${activeTrace.blocked ? 'text-[#8B1E1E]' : 'text-[#1A1A1A]'}`}>
                    {activeTrace.blocked ? `Blocked (${activeTrace.block_reason})` : 'Passed (Clean)'}
                  </span>
                </div>
                <div className="bg-white p-3 border border-[#1A1A1A]/15">
                  <span className="text-[#73736C] text-[9px] uppercase font-bold tracking-wider block">OUTPUT GUARDRAIL</span>
                  <span className="text-xs font-bold font-mono text-[#1A1A1A] mt-0.5 block">
                    {activeTrace.output_guardrail_result.passed ? 'Sanitized & Passed' : 'Violations Fixed'}
                  </span>
                </div>
                <div className="bg-white p-3 border border-[#1A1A1A]/15">
                  <span className="text-[#73736C] text-[9px] uppercase font-bold tracking-wider block">CACHE EVALUATION</span>
                  <span className="text-xs font-bold font-mono text-[#1A1A1A] mt-0.5 block">
                    {activeTrace.cache_hit ? 'Cache Hit (0 LLM overhead)' : 'Cache Miss (Evaluated)'}
                  </span>
                </div>
              </div>
            </div>

            {/* Agent Steps & Tool Calls */}
            <div className="bg-[#FAF9F5] p-5 border border-[#1A1A1A]/20 space-y-3">
              <span className="text-[10px] font-sans uppercase tracking-wider font-bold text-[#1A1A1A] block">
                Multi-Step Tool Reasoning Log
              </span>
              {activeTrace.steps.length === 0 ? (
                <p className="text-xs text-[#73736C] font-serif italic">No tools invoked for this query.</p>
              ) : (
                activeTrace.steps.map((st, idx) => (
                  <div key={idx} className="bg-white p-4 border border-[#1A1A1A]/15 text-xs space-y-2">
                    <div className="flex items-center justify-between text-[#1A1A1A] font-mono font-bold text-xs">
                      <span>Step #{st.step_number}: Tool '{st.tool}'</span>
                      <span className="text-[10px] text-[#73736C]">{st.timestamp}</span>
                    </div>
                    {st.thought && (
                      <p className="text-[#555550] italic font-serif text-xs">Thought: "{st.thought}"</p>
                    )}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-[10px] font-mono">
                      <div>
                        <span className="text-[#73736C] block mb-1 uppercase font-bold tracking-wider">INPUT ARGS:</span>
                        <pre className="bg-[#FAF9F5] p-2.5 border border-[#1A1A1A]/15 text-[#1A1A1A] overflow-x-auto">
                          {JSON.stringify(st.tool_input, null, 2)}
                        </pre>
                      </div>
                      <div>
                        <span className="text-[#73736C] block mb-1 uppercase font-bold tracking-wider">OUTPUT RESULT:</span>
                        <pre className="bg-[#FAF9F5] p-2.5 border border-[#1A1A1A]/15 text-[#1A1A1A] overflow-x-auto">
                          {JSON.stringify(st.tool_output, null, 2)}
                        </pre>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>

            {/* Complete JSON Viewer */}
            <div>
              <span className="text-[10px] font-sans uppercase tracking-[0.2em] font-bold text-[#73736C] block mb-1.5">
                Full Telemetry JSON Payload
              </span>
              <pre className="bg-[#FAF9F5] p-5 border border-[#1A1A1A] text-[11px] font-mono text-[#1A1A1A] overflow-x-auto max-h-64">
                {JSON.stringify(activeTrace, null, 2)}
              </pre>
            </div>
          </>
        ) : (
          <div className="text-center py-20 text-[#73736C] text-xs font-serif italic">
            No trace selected. Select a trace from the left panel to inspect.
          </div>
        )}
      </div>
    </div>
  );
};

