import React from 'react';
import { Play, LogOut } from 'lucide-react';

interface DemoModeBannerProps {
  onExitDemo: () => void;
}

export const DemoModeBanner: React.FC<DemoModeBannerProps> = ({ onExitDemo }) => {
  return (
    <div className="bg-gradient-to-r from-amber-950/80 via-indigo-950/80 to-cyan-950/80 border-b border-amber-500/30 px-4 py-2 text-xs flex flex-wrap items-center justify-between gap-2 z-40 backdrop-blur-md">
      <div className="flex items-center space-x-2 text-amber-200">
        <span className="px-2 py-0.5 text-[10px] font-bold bg-amber-500/20 border border-amber-500/40 rounded-full text-amber-300 flex items-center space-x-1">
          <Play className="w-2.5 h-2.5" />
          <span>ISOLATED DEMO MODE</span>
        </span>
        <span className="font-semibold text-white">Acme Global Dynamics (Synthetic Workspace)</span>
        <span className="text-slate-400 hidden sm:inline">• Exploring pre-seeded AI employees, sample tasks, and knowledge docs with zero production impact.</span>
      </div>

      <button
        onClick={onExitDemo}
        className="px-3 py-1 bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/40 rounded-lg text-amber-200 font-bold text-xs flex items-center space-x-1.5 transition-all"
      >
        <span>Exit Demo Mode</span>
        <LogOut className="w-3 h-3" />
      </button>
    </div>
  );
};
