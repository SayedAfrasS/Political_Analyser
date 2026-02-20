import { Strategy } from '@/lib/api';
import { Target } from 'lucide-react';
import { motion } from 'framer-motion';

const PRIORITY_COLORS: Record<string, string> = {
  immediate: 'bg-red-500',
  high: 'bg-orange-500',
  medium: 'bg-yellow-500',
  low: 'bg-blue-500',
};

interface Props {
  strategy: Strategy;
}

export default function TacticalPanel({ strategy }: Props) {
  return (
    <div className="space-y-4">
      {/* Executive Summary */}
      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
        <h2 className="text-lg font-bold text-slate-800 mb-2 flex items-center gap-2">
          <Target className="w-5 h-5 text-blue-600" />
          Strategic Intelligence
          <span className="ml-auto text-xs text-slate-500 font-normal uppercase tracking-wider">
            {strategy.source === 'groq_ai' ? '🤖 AI-Generated' : '📋 Rule-Based'}
          </span>
        </h2>
        <p className="text-slate-700 text-sm leading-relaxed">
          {strategy.executive_summary}
        </p>
        {strategy.overall_health_assessment && (
          <p className="text-xs text-slate-500 mt-2">
            Assessment: {strategy.overall_health_assessment}
          </p>
        )}
      </div>

      {/* Tactical Recommendations */}
      {strategy.tactical_recommendations?.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
          <h3 className="text-md font-bold text-slate-800 mb-3">
            🎯 Tactical Recommendations
          </h3>
          <div className="space-y-2">
            {strategy.tactical_recommendations.map((rec, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.06 }}
                className="p-3 bg-slate-50 rounded-lg border border-slate-200"
              >
                <div className="flex items-center gap-2 mb-1">
                  <span
                    className={`w-2 h-2 rounded-full ${
                      PRIORITY_COLORS[rec.priority] || 'bg-gray-500'
                    }`}
                  />
                  <span className="font-semibold text-slate-800 text-sm">{rec.title}</span>
                  <span className="text-xs text-slate-500 uppercase ml-auto">
                    {rec.priority}
                  </span>
                </div>
                <p className="text-xs text-slate-600">{rec.description}</p>
                {rec.target_zones?.length > 0 && (
                  <p className="text-xs text-blue-600 mt-1">
                    Targets: {rec.target_zones.join(', ')}
                  </p>
                )}
                {rec.expected_impact && (
                  <p className="text-xs text-emerald-600 mt-1">
                    Impact: {rec.expected_impact}
                  </p>
                )}
              </motion.div>
            ))}
          </div>
        </div>
      )}

    </div>
  );
}
