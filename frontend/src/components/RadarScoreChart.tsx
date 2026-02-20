import { AreaScore } from '@/lib/api';
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';

const SCORE_LABELS: Record<string, string> = {
  support_score: 'Support',
  sentiment_score: 'Sentiment',
  mobilization_score: 'Mobilization',
  org_strength_score: 'Organization',
  finance_score: 'Finance',
};

interface Props {
  area: AreaScore | null;
  availableScores: string[];
  title?: string;
}

export default function RadarScoreChart({ area, availableScores, title }: Props) {
  if (!area) {
    return (
      <div className="bg-white backdrop-blur rounded-xl border border-slate-200 p-6 flex items-center justify-center min-h-[360px] shadow-sm">
        <p className="text-slate-500 text-center text-sm">
          Select a zone on the map<br />to view its political profile
        </p>
      </div>
    );
  }

  const data = availableScores.map((key) => ({
    dimension: SCORE_LABELS[key] || key,
    value: (area as any)[key] ?? 0,
    fullMark: 100,
  }));

  return (
    <div className="bg-white backdrop-blur rounded-xl border border-slate-200 p-4 shadow-sm">
      <h2 className="text-lg font-bold text-slate-800 mb-1 flex items-center gap-2">
        <span className="w-2 h-2 bg-cyan-500 rounded-full" />
        {title || area.area_name} — Profile
      </h2>
      <p className="text-sm text-slate-500 mb-2">
        PHI:{' '}
        <span className="text-slate-900 font-bold">
          {area.political_health_index?.toFixed(1)}
        </span>
        <span className="ml-2 capitalize text-xs">
          ({area.health_label || 'unknown'})
        </span>
      </p>

      <ResponsiveContainer width="100%" height={290}>
        <RadarChart data={data}>
          <PolarGrid stroke="#e2e8f0" />
          <PolarAngleAxis
            dataKey="dimension"
            tick={{ fill: '#475569', fontSize: 12 }}
          />
          <PolarRadiusAxis
            angle={90}
            domain={[0, 100]}
            tick={{ fill: '#94a3b8', fontSize: 10 }}
          />
          <Radar
            name={area.area_name}
            dataKey="value"
            stroke="#2563eb"
            fill="#3b82f6"
            fillOpacity={0.2}
            strokeWidth={2}
          />
          <Tooltip
            contentStyle={{
              background: '#ffffff',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              color: '#1e293b',
              boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
            }}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
