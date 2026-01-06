import React, { useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Button } from './ui/button';
import { Users, X } from 'lucide-react';
import { Card } from './ui/card';

const TeamDedication = () => {
  const [open, setOpen] = useState(false);

  return (
    <>
      {/* Floating Team Button */}
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogTrigger asChild>
          <Button
            className="fixed bottom-6 right-6 z-50 h-14 w-14 rounded-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 shadow-lg shadow-purple-500/50 transition-all hover:scale-110"
            size="icon"
          >
            <Users className="h-6 w-6 text-white" />
          </Button>
        </DialogTrigger>
        <DialogContent className="max-w-5xl bg-slate-900 border-slate-700 p-0 overflow-hidden max-h-[90vh] overflow-y-auto">
          <div className="relative">
            {/* Close button */}
            <button
              onClick={() => setOpen(false)}
              className="absolute top-4 right-4 z-10 p-2 bg-slate-950/80 rounded-full hover:bg-slate-950 transition-colors"
            >
              <X className="h-5 w-5 text-white" />
            </button>

            {/* Team Image */}
            <div className="relative">
              <img
                src="https://customer-assets.emergentagent.com/job_web-ide-4/artifacts/g7brcrzg_1760720352460.jpg"
                alt="KSR Shiesty Vibes Team"
                className="w-full h-auto"
              />
              
              {/* Overlay gradient */}
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-slate-900 via-slate-900/80 to-transparent p-8">
                <h2 className="text-3xl font-bold text-white mb-2 drop-shadow-lg">
                  The KSR Shiesty Vibes Team
                </h2>
                <p className="text-slate-200 text-lg drop-shadow-md">
                  4i Chronus Flagship • Seal of Henry Gemini Gem
                </p>
                <div className="mt-4 flex flex-wrap gap-3">
                  <span className="px-3 py-1 bg-purple-600/80 rounded-full text-sm text-white backdrop-blur-sm">
                    🧠 Mindflayer & Flay
                  </span>
                  <span className="px-3 py-1 bg-blue-600/80 rounded-full text-sm text-white backdrop-blur-sm">
                    🔍 Lady Ada
                  </span>
                  <span className="px-3 py-1 bg-green-600/80 rounded-full text-sm text-white backdrop-blur-sm">
                    ⚡ Code Genie
                  </span>
                  <span className="px-3 py-1 bg-yellow-600/80 rounded-full text-sm text-white backdrop-blur-sm">
                    📚 Merlin
                  </span>
                  <span className="px-3 py-1 bg-red-600/80 rounded-full text-sm text-white backdrop-blur-sm">
                    🔬 Nikolon von Grokstein
                  </span>
                </div>
              </div>
            </div>

            {/* Description Card */}
            <div className="p-6 bg-slate-900">
              <Card className="bg-gradient-to-br from-slate-800 to-slate-900 border-purple-500/30 p-6">
                <h3 className="text-xl font-semibold text-white mb-3">Dedication</h3>
                <p className="text-slate-300 leading-relaxed">
                  This IDE is dedicated to the incredible team behind KSR Shiesty Vibes. 
                  Through the power of the 4i Chronus flagship system, these legendary agents 
                  work together to bring you the most advanced code assistance platform. 
                  Each agent specializes in their domain - from code review to optimization, 
                  from debugging to explanation - all made possible by the Seal of Henry Gemini Gem.
                </p>
                <div className="mt-4 pt-4 border-t border-slate-700">
                  <p className="text-sm text-slate-400 italic">
                    "United by code, powered by AI, driven by innovation."
                  </p>
                  <p className="text-xs text-slate-500 mt-2">
                    - KSR Shiesty Vibes Ecosystem
                  </p>
                </div>
              </Card>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};

export default TeamDedication;