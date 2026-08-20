import React, { useState } from 'react';
import { Database, RotateCcw } from 'lucide-react';
import { globalEngine } from '../engine/resolutionEngine';

export const DatabaseViewer: React.FC = () => {
  const [activeSubTab, setActiveSubTab] = useState<'orders' | 'refunds' | 'audit_logs' | 'cache'>('orders');
  const [, setRefreshKey] = useState(0);

  const forceUpdate = () => setRefreshKey((k) => k + 1);

  const handleReset = () => {
    globalEngine.reset();
    forceUpdate();
  };

  const orders = globalEngine.orders;
  const refunds = globalEngine.refunds;
  const auditLogs = globalEngine.auditLogs;
  const cache = globalEngine.cache;

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="bg-white border border-[#1A1A1A] p-6 sm:p-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
        <div>
          <span className="font-sans text-[9px] uppercase tracking-[0.25em] font-bold text-[#666660]">
            Persistence & Audit 03
          </span>
          <div className="flex items-center space-x-2.5 mt-0.5">
            <Database className="w-6 h-6 text-[#1A1A1A]" />
            <h2 className="font-serif text-xl sm:text-2xl font-bold text-[#1A1A1A]">
              Database & Audit Ledger Explorer
            </h2>
          </div>
          <p className="text-xs text-[#555550] mt-1.5 max-w-2xl font-sans leading-relaxed">
            Direct ledger inspection for active relational records, state transitions on customer transactions, programmatic refund approvals, and immutable security audit trails.
          </p>
        </div>

        <button
          onClick={handleReset}
          className="flex items-center space-x-2 px-4 py-2.5 bg-white hover:bg-[#1A1A1A] text-[#1A1A1A] hover:text-[#F5F5F0] text-[10px] uppercase font-sans tracking-widest font-bold border border-[#1A1A1A] transition"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Reseed Fixtures</span>
        </button>
      </div>

      {/* Sub Tabs */}
      <div className="flex space-x-2 border-b border-[#1A1A1A] pb-3 overflow-x-auto no-scrollbar">
        <button
          onClick={() => setActiveSubTab('orders')}
          className={`px-4 py-2 text-[10px] font-sans uppercase font-bold tracking-wider transition ${
            activeSubTab === 'orders'
              ? 'bg-[#1A1A1A] text-[#F5F5F0]'
              : 'text-[#666660] hover:text-[#1A1A1A] bg-white border border-[#1A1A1A]/20'
          }`}
        >
          Orders Table ({orders.length})
        </button>
        <button
          onClick={() => setActiveSubTab('refunds')}
          className={`px-4 py-2 text-[10px] font-sans uppercase font-bold tracking-wider transition ${
            activeSubTab === 'refunds'
              ? 'bg-[#1A1A1A] text-[#F5F5F0]'
              : 'text-[#666660] hover:text-[#1A1A1A] bg-white border border-[#1A1A1A]/20'
          }`}
        >
          Refunds Table ({refunds.length})
        </button>
        <button
          onClick={() => setActiveSubTab('audit_logs')}
          className={`px-4 py-2 text-[10px] font-sans uppercase font-bold tracking-wider transition ${
            activeSubTab === 'audit_logs'
              ? 'bg-[#1A1A1A] text-[#F5F5F0]'
              : 'text-[#666660] hover:text-[#1A1A1A] bg-white border border-[#1A1A1A]/20'
          }`}
        >
          Audit Ledger ({auditLogs.length})
        </button>
        <button
          onClick={() => setActiveSubTab('cache')}
          className={`px-4 py-2 text-[10px] font-sans uppercase font-bold tracking-wider transition ${
            activeSubTab === 'cache'
              ? 'bg-[#1A1A1A] text-[#F5F5F0]'
              : 'text-[#666660] hover:text-[#1A1A1A] bg-white border border-[#1A1A1A]/20'
          }`}
        >
          Semantic Cache ({cache.length})
        </button>
      </div>

      {/* Orders Table */}
      {activeSubTab === 'orders' && (
        <div className="bg-white border border-[#1A1A1A] overflow-hidden">
          <table className="w-full text-left text-xs text-[#1A1A1A]">
            <thead className="bg-[#EBEBE6] text-[#1A1A1A] uppercase font-sans text-[9px] tracking-[0.2em] font-bold border-b border-[#1A1A1A]">
              <tr>
                <th className="px-6 py-3">Order ID</th>
                <th className="px-6 py-3">Item Name</th>
                <th className="px-6 py-3">User ID</th>
                <th className="px-6 py-3">Amount</th>
                <th className="px-6 py-3">Card Mask</th>
                <th className="px-6 py-3">Status</th>
                <th className="px-6 py-3">Created At</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1A1A1A]/15 font-sans">
              {orders.map((o) => (
                <tr key={o.order_id} className="hover:bg-[#FAF9F5]">
                  <td className="px-6 py-3.5 font-mono text-[#1A1A1A] font-bold">{o.order_id}</td>
                  <td className="px-6 py-3.5 text-[#1A1A1A] font-medium font-serif text-sm">{o.item_name}</td>
                  <td className="px-6 py-3.5 font-mono text-[#555550]">{o.user_id}</td>
                  <td className="px-6 py-3.5 font-mono font-bold">${o.amount.toFixed(2)}</td>
                  <td className="px-6 py-3.5 font-mono text-[#73736C]">•••• {o.payment_last4}</td>
                  <td className="px-6 py-3.5">
                    <span className="px-2.5 py-0.5 bg-[#E8E8E2] border border-[#1A1A1A]/20 text-[#1A1A1A] text-[9px] uppercase font-bold tracking-wider">
                      {o.status.toUpperCase()}
                    </span>
                  </td>
                  <td className="px-6 py-3.5 text-[#73736C] font-mono text-[11px]">{o.created_at.slice(0, 10)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Refunds Table */}
      {activeSubTab === 'refunds' && (
        <div className="bg-white border border-[#1A1A1A] overflow-hidden">
          {refunds.length === 0 ? (
            <div className="p-12 text-center text-[#73736C] text-xs font-serif italic">
              No refund transactions recorded in the current session.
            </div>
          ) : (
            <table className="w-full text-left text-xs text-[#1A1A1A]">
              <thead className="bg-[#EBEBE6] text-[#1A1A1A] uppercase font-sans text-[9px] tracking-[0.2em] font-bold border-b border-[#1A1A1A]">
                <tr>
                  <th className="px-6 py-3">Refund ID</th>
                  <th className="px-6 py-3">Order ID</th>
                  <th className="px-6 py-3">Amount</th>
                  <th className="px-6 py-3">Reason</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1A1A1A]/15 font-sans">
                {refunds.map((r) => (
                  <tr key={r.refund_id} className="hover:bg-[#FAF9F5]">
                    <td className="px-6 py-3.5 font-mono text-[#1A1A1A]">#{r.refund_id}</td>
                    <td className="px-6 py-3.5 font-mono font-bold text-[#1A1A1A]">{r.order_id}</td>
                    <td className="px-6 py-3.5 font-mono font-bold">${r.amount.toFixed(2)}</td>
                    <td className="px-6 py-3.5 text-[#555550]">{r.reason}</td>
                    <td className="px-6 py-3.5">
                      <span
                        className={`px-2.5 py-0.5 text-[9px] font-bold uppercase tracking-wider ${
                          r.status === 'approved'
                            ? 'bg-[#1A1A1A] text-[#F5F5F0]'
                            : 'bg-[#E8E8E2] border border-[#1A1A1A]/30 text-[#1A1A1A]'
                        }`}
                      >
                        {r.status.toUpperCase()}
                      </span>
                    </td>
                    <td className="px-6 py-3.5 text-[#73736C] font-mono text-[11px]">{r.created_at}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Audit Logs Table */}
      {activeSubTab === 'audit_logs' && (
        <div className="bg-white border border-[#1A1A1A] overflow-hidden">
          {auditLogs.length === 0 ? (
            <div className="p-12 text-center text-[#73736C] text-xs font-serif italic">
              No audit logs recorded yet. Send chat queries or run evaluations to produce audit entries.
            </div>
          ) : (
            <table className="w-full text-left text-xs text-[#1A1A1A]">
              <thead className="bg-[#EBEBE6] text-[#1A1A1A] uppercase font-sans text-[9px] tracking-[0.2em] font-bold border-b border-[#1A1A1A]">
                <tr>
                  <th className="px-6 py-3">Audit ID</th>
                  <th className="px-6 py-3">Action</th>
                  <th className="px-6 py-3">Trace ID</th>
                  <th className="px-6 py-3">Input Summary</th>
                  <th className="px-6 py-3">Gate Outcome</th>
                  <th className="px-6 py-3">Created At</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1A1A1A]/15 font-sans">
                {auditLogs.map((a) => (
                  <tr key={a.audit_id} className="hover:bg-[#FAF9F5]">
                    <td className="px-6 py-3.5 font-mono text-[#1A1A1A]">#{a.audit_id}</td>
                    <td className="px-6 py-3.5 font-mono font-bold text-[#1A1A1A]">{a.action}</td>
                    <td className="px-6 py-3.5 font-mono text-[#555550] truncate max-w-[120px]">{a.trace_id}</td>
                    <td className="px-6 py-3.5 text-[#555550] truncate max-w-xs">{a.input_summary}</td>
                    <td className="px-6 py-3.5">
                      {a.blocked ? (
                        <span className="px-2 py-0.5 bg-[#8B1E1E] text-white font-bold text-[9px] uppercase tracking-wider">
                          BLOCKED
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 bg-[#1A1A1A] text-[#F5F5F0] text-[9px] font-bold uppercase tracking-wider">
                          PASSED
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-3.5 text-[#73736C] font-mono text-[11px]">{a.created_at}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Semantic Cache */}
      {activeSubTab === 'cache' && (
        <div className="bg-white border border-[#1A1A1A] p-6 sm:p-8 space-y-5">
          <div className="flex items-center justify-between border-b border-[#1A1A1A] pb-3">
            <div>
              <span className="font-sans text-[9px] uppercase tracking-[0.25em] font-bold text-[#666660]">
                Vector Memory
              </span>
              <h3 className="font-serif text-lg font-bold text-[#1A1A1A]">
                Semantic Cache Entries ({cache.length})
              </h3>
            </div>
            <span className="text-[10px] font-mono font-bold text-[#1A1A1A] bg-[#E8E8E2] px-2.5 py-1">
              Cosine Sim Threshold &ge; 0.82
            </span>
          </div>

          {cache.length === 0 ? (
            <p className="text-xs text-[#73736C] font-serif italic text-center py-10">
              Semantic Cache is empty. Transmit policy questions in the chat to populate cached vector embeddings.
            </p>
          ) : (
            <div className="space-y-4">
              {cache.map((c, idx) => (
                <div key={idx} className="bg-[#FAF9F5] p-5 border border-[#1A1A1A]/20 text-xs space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-serif font-bold text-sm text-[#1A1A1A]">Query: "{c.query}"</span>
                    <span className="bg-[#1A1A1A] text-[#F5F5F0] px-2.5 py-0.5 text-[9px] font-mono uppercase font-bold tracking-wider">
                      Hits: {c.hit_count}
                    </span>
                  </div>
                  <p className="text-[#555550] font-sans text-xs leading-relaxed">{c.reply}</p>
                  <div className="flex items-center space-x-3 text-[10px] text-[#73736C] font-mono pt-2 border-t border-[#1A1A1A]/10">
                    <span>Intent: {c.intent}</span>
                    <span>•</span>
                    <span>Sources: {c.sources.join(', ')}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

