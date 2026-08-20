import React, { useState } from 'react';
import { FileText, Search, BookOpen, Layers } from 'lucide-react';
import { POLICIES } from '../data/mockData';
import { globalEngine } from '../engine/resolutionEngine';

export const KnowledgeBaseViewer: React.FC = () => {
  const [selectedDoc, setSelectedDoc] = useState<string>('refunds.md');
  const [searchQuery, setSearchQuery] = useState<string>('How many days for shipping?');
  const [searchResults, setSearchResults] = useState<any[]>(() => {
    return globalEngine.searchPolicy('How many days for shipping?', 3);
  });

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    const res = globalEngine.searchPolicy(searchQuery, 3);
    setSearchResults(res);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
      {/* Left Documents Selector (4 cols) */}
      <div className="lg:col-span-4 bg-white border border-[#1A1A1A] p-6 space-y-6">
        <div className="border-b border-[#1A1A1A] pb-3">
          <span className="font-sans text-[9px] uppercase tracking-[0.25em] font-bold text-[#666660]">
            Repository 04
          </span>
          <div className="flex items-center space-x-2 mt-0.5">
            <BookOpen className="w-5 h-5 text-[#1A1A1A]" />
            <h3 className="font-serif text-lg font-bold text-[#1A1A1A]">Policy Corpus</h3>
          </div>
        </div>

        <div className="space-y-2">
          {Object.keys(POLICIES).map((docName) => {
            const isSelected = selectedDoc === docName;
            return (
              <button
                key={docName}
                onClick={() => setSelectedDoc(docName)}
                className={`w-full text-left p-3.5 border text-xs transition flex items-center justify-between ${
                  isSelected
                    ? 'bg-[#1A1A1A] text-[#F5F5F0] border-[#1A1A1A]'
                    : 'bg-[#FAF9F5] border-[#1A1A1A]/20 text-[#1A1A1A] hover:bg-[#EBEBE6]'
                }`}
              >
                <div className="flex items-center space-x-2">
                  <FileText className="w-4 h-4" />
                  <span className="font-mono font-medium">{docName}</span>
                </div>
                <span className={`text-[9px] uppercase font-mono px-2 py-0.5 ${isSelected ? 'bg-[#333333] text-white' : 'bg-[#E8E8E2] text-[#1A1A1A]'}`}>
                  MARKDOWN
                </span>
              </button>
            );
          })}
        </div>

        {/* Vector Retrieval Tester */}
        <div className="border-t border-[#1A1A1A] pt-5 space-y-3">
          <div className="flex items-center space-x-2 text-xs font-bold text-[#1A1A1A]">
            <Layers className="w-4 h-4 text-[#1A1A1A]" />
            <span className="font-sans text-[10px] uppercase tracking-wider">Test Vector Chunk Search</span>
          </div>

          <form onSubmit={handleSearch} className="space-y-2">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Enter search phrase..."
              className="w-full bg-[#FAF9F5] border border-[#1A1A1A] text-[#1A1A1A] px-3 py-2 text-xs focus:ring-1 focus:ring-[#1A1A1A] outline-none font-sans"
            />
            <button
              type="submit"
              className="w-full py-2 bg-[#1A1A1A] hover:bg-[#333333] text-[#F5F5F0] text-[10px] uppercase font-sans tracking-widest font-bold transition flex items-center justify-center space-x-1.5"
            >
              <Search className="w-3.5 h-3.5" />
              <span>Search Policy Chunks</span>
            </button>
          </form>

          {searchResults.length > 0 && (
            <div className="space-y-2.5 max-h-56 overflow-y-auto pr-1">
              {searchResults.map((r, idx) => (
                <div key={idx} className="bg-[#FAF9F5] p-3 border border-[#1A1A1A]/20 text-[11px] space-y-1">
                  <div className="flex items-center justify-between text-[#1A1A1A] font-bold">
                    <span className="font-mono text-xs">{r.document}</span>
                    <span className="font-mono text-[10px] bg-[#E8E8E2] px-2 py-0.5">
                      Score: {(r.score * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="text-[#666660] italic font-serif text-[11px]">{r.heading}</p>
                  <p className="text-[#555550] line-clamp-2 text-xs leading-relaxed">{r.text}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Right Document Viewer (8 cols) */}
      <div className="lg:col-span-8 bg-white border border-[#1A1A1A] p-6 sm:p-8 space-y-4">
        <div className="flex items-center justify-between border-b border-[#1A1A1A] pb-3">
          <div className="flex items-center space-x-2 font-mono text-sm text-[#1A1A1A] font-bold">
            <FileText className="w-4 h-4 text-[#1A1A1A]" />
            <span>knowledge_base/{selectedDoc}</span>
          </div>
          <span className="text-[10px] font-sans uppercase tracking-widest text-[#73736C] font-bold">
            Indexed for Vector Retrieval
          </span>
        </div>

        <div className="bg-[#FAF9F5] p-6 border border-[#1A1A1A]/20 overflow-y-auto max-h-[600px]">
          <pre className="text-xs font-mono text-[#1A1A1A] whitespace-pre-wrap leading-relaxed">
            {POLICIES[selectedDoc]}
          </pre>
        </div>
      </div>
    </div>
  );
};

