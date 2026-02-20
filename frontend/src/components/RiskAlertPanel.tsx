import { motion } from 'framer-motion';

interface RiskAlert {
  area_name: string;
  name: string;
  severity: string;
  description: string;
  recommendation: string;
  icon: string;
}

const SEVERITY_COLORS: Record<string, string> = {
  critical: 'border-red-500 bg-red-50',
  high: 'border-orange-500 bg-orange-50',
  medium: 'border-yellow-500 bg-yellow-50',
  low: 'border-blue-500 bg-blue-50',
};

const SEVERITY_BADGES: Record<string, string> = {
  critical: 'bg-red-500 text-white',
  high: 'bg-orange-500 text-white',
  medium: 'bg-yellow-500 text-black',
  low: 'bg-blue-500 text-white',
};

interface Props {
  risks: RiskAlert[];
}

export default function RiskAlertPanel({ risks }: Props) {
  if (!risks.length) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-800 mb-3 flex items-center gap-2">
          <span className="w-2 h-2 bg-red-500 rounded-full" />
          Risk Alerts
        </h2>
        <p className="text-slate-500 text-sm">
          No significant risks detected. All zones appear healthy.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <h2 className="text-lg font-bold text-slate-800 mb-3 flex items-center gap-2">
        <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
        Risk Alerts ({risks.length})
      </h2>

      <div className="space-y-2 max-h-[400px] overflow-y-auto pr-1">
        {risks.map((risk, i) => (
          <motion.div
            key={`${risk.area_name}-${risk.name}-${i}`}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className={`p-3 rounded-lg border-l-4 ${
              SEVERITY_COLORS[risk.severity] || SEVERITY_COLORS.medium
            }`}
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="text-lg mr-1">{risk.icon}</span>
                <span className="font-semibold text-slate-800 text-sm">{risk.name}</span>
                <span className="text-xs text-slate-500 ml-2">— {risk.area_name}</span>
              </div>
              <span
                className={`text-xs px-2 py-0.5 rounded-full font-semibold uppercase whitespace-nowrap ${
                  SEVERITY_BADGES[risk.severity] || SEVERITY_BADGES.medium
                }`}
              >
                {risk.severity}
              </span>
            </div>
            <p className="text-xs text-slate-600 mt-1">{risk.description}</p>
            <p className="text-xs text-blue-600 mt-1 italic">
              → {risk.recommendation}
            </p>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
