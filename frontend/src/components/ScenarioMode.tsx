import { useState } from 'react';
import { Shield, Swords, Target, BarChart3 } from 'lucide-react';

const SCENARIOS = [
  { id: 'balanced', label: 'Balanced', icon: BarChart3, desc: 'Optimize across all dimensions' },
  { id: 'defensive', label: 'Defensive', icon: Shield, desc: 'Protect existing strongholds' },
  { id: 'expansion', label: 'Expansion', icon: Swords, desc: 'Capture new territories' },
  { id: 'swing', label: 'Swing', icon: Target, desc: 'Focus on battleground zones' },
];

interface Props {
  currentScenario: string;
  onScenarioChange: (scenario: string) => void;
  onSimulate: (turnoutChange: number) => void;
  loading: boolean;
}

export default function ScenarioMode({
  currentScenario,
  onScenarioChange,
  onSimulate,
  loading,
}: Props) {
  const [turnout, setTurnout] = useState(0);

  return (
    <div className="bg-slate-800/80 rounded-xl border border-slate-700 p-4">
      <h2 className="text-lg font-bold text-white mb-3">⚔️ War Room Controls</h2>

      {/* Scenario selector */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mb-4">
        {SCENARIOS.map((s) => {
          const Icon = s.icon;
          const active = currentScenario === s.id;
          return (
            <button
              key={s.id}
              onClick={() => onScenarioChange(s.id)}
              disabled={loading}
              className={`p-3 rounded-lg border transition-all text-left ${
                active
                  ? 'border-blue-400 bg-blue-500/20 ring-1 ring-blue-400'
                  : 'border-slate-600 bg-slate-700/50 hover:border-blue-500'
              } disabled:opacity-50`}
            >
              <Icon
                className={`w-5 h-5 mb-1 ${active ? 'text-blue-400' : 'text-slate-400'}`}
              />
              <p className="text-sm font-semibold text-white">{s.label}</p>
              <p className="text-xs text-slate-400">{s.desc}</p>
            </button>
          );
        })}
      </div>

      {/* What-if slider */}
      <div className="border-t border-slate-700 pt-3">
        <h3 className="text-sm font-semibold text-white mb-2">
          📊 What-If: Turnout Simulation
        </h3>
        <div className="flex items-center gap-4">
          <input
            type="range"
            min={-20}
            max={20}
            step={1}
            value={turnout}
            onChange={(e) => setTurnout(Number(e.target.value))}
            className="flex-1 accent-blue-500"
          />
          <span
            className={`text-lg font-bold min-w-[60px] text-right ${
              turnout > 0
                ? 'text-emerald-400'
                : turnout < 0
                ? 'text-red-400'
                : 'text-slate-300'
            }`}
          >
            {turnout > 0 ? '+' : ''}
            {turnout}%
          </span>
          <button
            onClick={() => onSimulate(turnout)}
            disabled={loading || turnout === 0}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-sm font-semibold transition disabled:opacity-50"
          >
            Simulate
          </button>
        </div>
      </div>
    </div>
  );
}
