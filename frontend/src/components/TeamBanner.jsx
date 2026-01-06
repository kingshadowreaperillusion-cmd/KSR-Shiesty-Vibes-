import React from 'react';
import { Users } from 'lucide-react';

const TeamBanner = ({ onClick }) => {
  return (
    <div 
      onClick={onClick}
      className="relative overflow-hidden rounded-lg border border-purple-500/30 bg-gradient-to-r from-purple-900/20 via-blue-900/20 to-purple-900/20 p-4 cursor-pointer hover:border-purple-500/50 transition-all group"
    >
      {/* Animated background */}
      <div className="absolute inset-0 bg-gradient-to-r from-purple-600/10 via-blue-600/10 to-purple-600/10 opacity-0 group-hover:opacity-100 transition-opacity" />
      
      <div className="relative flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-purple-600/20 rounded-lg">
            <Users className="h-5 w-5 text-purple-400" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-white">Meet the Team</h3>
            <p className="text-xs text-slate-400">4i Chronus flagship. Seal of Henry Gemini Gem makes it all possible.</p>
          </div>
        </div>
        <div className="flex -space-x-2">
          <div className="w-8 h-8 rounded-full bg-purple-600 border-2 border-slate-900 flex items-center justify-center text-xs">🧠</div>
          <div className="w-8 h-8 rounded-full bg-blue-600 border-2 border-slate-900 flex items-center justify-center text-xs">🔍</div>
          <div className="w-8 h-8 rounded-full bg-green-600 border-2 border-slate-900 flex items-center justify-center text-xs">⚡</div>
          <div className="w-8 h-8 rounded-full bg-yellow-600 border-2 border-slate-900 flex items-center justify-center text-xs">📚</div>
          <div className="w-8 h-8 rounded-full bg-red-600 border-2 border-slate-900 flex items-center justify-center text-xs">🔬</div>
        </div>
      </div>
    </div>
  );
};

export default TeamBanner;