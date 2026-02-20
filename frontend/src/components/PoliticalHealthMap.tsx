import { AreaScore } from '@/lib/api';
import { motion } from 'framer-motion';

const HEALTH_COLORS: Record<string, string> = {
  stronghold: 'bg-emerald-500/80 border-emerald-400',
  favorable: 'bg-green-400/60 border-green-300',
  competitive: 'bg-yellow-400/60 border-yellow-300',
  vulnerable: 'bg-orange-500/70 border-orange-400',
  critical: 'bg-red-500/70 border-red-400',
};

const HEALTH_EMOJI: Record<string, string> = {
  stronghold: '🟢',
  favorable: '🟩',
  competitive: '🟡',
  vulnerable: '🟠',
  critical: '🔴',
};

interface Props {
  areas: AreaScore[];
  selectedArea: string | null;
  onSelectArea: (name: string | null) => void;
}

export default function PoliticalHealthMap({ areas, selectedArea, onSelectArea }: Props) {
  return (
    <div className="bg-white backdrop-blur rounded-xl border border-slate-200 p-4 shadow-sm">
      <h2 className="text-lg font-bold text-slate-800 mb-3 flex items-center gap-2">
        <span className="w-2 h-2 bg-blue-500 rounded-full" />
        Political Health Map
      </h2>

      {/* Legend */}
      <div className="flex flex-wrap gap-3 mb-4">
        {Object.entries(HEALTH_EMOJI).map(([key, emoji]) => (
          <span key={key} className="text-xs text-slate-600">
            {emoji} {key.charAt(0).toUpperCase() + key.slice(1)}
          </span>
        ))}
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-3">
        {areas.map((area, i) => {
          const label = area.health_label || 'competitive';
          const colorClass = HEALTH_COLORS[label] || 'bg-slate-600 border-slate-500';
          const isSelected = selectedArea === area.area_name;

          return (
            <motion.button
              key={area.area_name}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: i * 0.04 }}
              onClick={() => onSelectArea(isSelected ? null : area.area_name)}
              className={`relative p-3 rounded-lg border-2 text-left transition-all cursor-pointer hover:scale-[1.04]
                ${colorClass}
                ${isSelected ? 'ring-2 ring-slate-800 ring-offset-2 ring-offset-white scale-[1.04]' : ''}`}
            >
              <div className="font-semibold text-sm text-white truncate">{area.area_name}</div>
              <div className="text-2xl font-bold text-white mt-1">
                {area.political_health_index?.toFixed(0) ?? '–'}
              </div>
              <div className="text-xs text-white/70 capitalize">{label}</div>
              <div className="text-[10px] text-white/50 mt-0.5">{area.row_count} records</div>
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}
