import { PoliticalScores, StrategicPatterns, AreaScore } from '@/lib/api';
import { motion } from 'framer-motion';
import {
  Activity,
  TrendingUp,
  TrendingDown,
  Users,
  ShieldAlert,
  Lightbulb,
  BarChart3,
  Info,
} from 'lucide-react';

interface Props {
  scores: PoliticalScores;
  patterns: StrategicPatterns;
}

interface Metric {
  label: string;
  value: string;
  description: string;
  icon: React.ReactNode;
  color: string;
  bgColor: string;
}

export default function AnalysisMetrics({ scores, patterns }: Props) {
  const areas = scores.area_scores || [];
  const totalAreas = areas.length;

  // ---------- Compute metrics ----------

  // 1. Average PHI
  const phiValues = areas.map((a) => a.political_health_index).filter((v): v is number => v !== null);
  const avgPhi = phiValues.length ? phiValues.reduce((s, v) => s + v, 0) / phiValues.length : 0;

  // 2. Health distribution
  const healthCounts: Record<string, number> = {};
  areas.forEach((a) => {
    const label = a.health_label || 'unknown';
    healthCounts[label] = (healthCounts[label] || 0) + 1;
  });
  const strongholds = healthCounts['stronghold'] || 0;
  const critical = (healthCounts['critical'] || 0) + (healthCounts['vulnerable'] || 0);

  // 3. Strongest / Weakest dimension
  const dimAvg = (key: keyof AreaScore) => {
    const vals = areas.map((a) => a[key] as number | null).filter((v): v is number => v !== null);
    return vals.length ? vals.reduce((s, v) => s + v, 0) / vals.length : null;
  };
  const DIMS: { key: keyof AreaScore; label: string }[] = [
    { key: 'support_score', label: 'Support Strength' },
    { key: 'sentiment_score', label: 'Voter Sentiment' },
    { key: 'mobilization_score', label: 'Mobilization' },
    { key: 'org_strength_score', label: 'Organizational Strength' },
    { key: 'finance_score', label: 'Financial Health' },
  ];
  const dimScores = DIMS.map((d) => ({ ...d, avg: dimAvg(d.key) })).filter((d) => d.avg !== null) as { key: keyof AreaScore; label: string; avg: number }[];
  dimScores.sort((a, b) => b.avg - a.avg);
  const strongest = dimScores[0];
  const weakest = dimScores[dimScores.length - 1];

  // 4. PHI spread (max - min, indicates uniformity)
  const phiMax = phiValues.length ? Math.max(...phiValues) : 0;
  const phiMin = phiValues.length ? Math.min(...phiValues) : 0;
  const phiSpread = phiMax - phiMin;

  // 5. Risk density (risks per zone)
  const riskDensity = totalAreas > 0 ? patterns.total_risks / totalAreas : 0;

  // 6. Opportunity ratio
  const oppRatio = totalAreas > 0 ? ((patterns.total_opportunities / totalAreas) * 100) : 0;

  // 7. Quick wins count
  const quickWins = (patterns.opportunity_matrix || []).filter((m) => m.quadrant === 'Quick Wins').length;

  // 8. At-risk percentage
  const atRiskPct = totalAreas > 0 ? (critical / totalAreas) * 100 : 0;

  // ---------- Build metric cards ----------

  const metrics: Metric[] = [
    {
      label: 'Average PHI',
      value: avgPhi.toFixed(1),
      description:
        'Political Health Index averaged across all zones. Scores above 60 indicate overall campaign strength; below 40 signals systemic weakness needing urgent intervention.',
      icon: <Activity className="w-5 h-5" />,
      color: avgPhi >= 60 ? 'text-emerald-400' : avgPhi >= 40 ? 'text-yellow-400' : 'text-red-400',
      bgColor: avgPhi >= 60 ? 'bg-emerald-500/10' : avgPhi >= 40 ? 'bg-yellow-500/10' : 'bg-red-500/10',
    },
    {
      label: 'Strongholds',
      value: `${strongholds} / ${totalAreas}`,
      description:
        'Zones with PHI ≥ 75 where your position is dominant. These are your base — high support, positive sentiment, and active ground operations. Protect turnout here.',
      icon: <ShieldAlert className="w-5 h-5" />,
      color: 'text-emerald-400',
      bgColor: 'bg-emerald-500/10',
    },
    {
      label: 'At-Risk Zones',
      value: `${critical} (${atRiskPct.toFixed(0)}%)`,
      description:
        'Zones classified as "vulnerable" (PHI 25–40) or "critical" (PHI < 25). These areas show weak support, negative sentiment, or poor mobilization — they need immediate ground-level response.',
      icon: <TrendingDown className="w-5 h-5" />,
      color: critical > 0 ? 'text-red-400' : 'text-emerald-400',
      bgColor: critical > 0 ? 'bg-red-500/10' : 'bg-emerald-500/10',
    },
    {
      label: 'Strongest Dimension',
      value: strongest ? `${strongest.label}` : 'N/A',
      description: strongest
        ? `Your best-performing political dimension with an avg score of ${strongest.avg.toFixed(1)}/100. This is your competitive advantage — build campaign messaging around it.`
        : 'No dimension scores available.',
      icon: <TrendingUp className="w-5 h-5" />,
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
    },
    {
      label: 'Weakest Dimension',
      value: weakest ? `${weakest.label}` : 'N/A',
      description: weakest
        ? `Your lowest-scoring dimension at ${weakest.avg.toFixed(1)}/100. This is the biggest gap opponents can exploit — prioritize improvement programs in this area.`
        : 'No dimension scores available.',
      icon: <BarChart3 className="w-5 h-5" />,
      color: 'text-amber-400',
      bgColor: 'bg-amber-500/10',
    },
    {
      label: 'PHI Spread',
      value: phiSpread.toFixed(1),
      description:
        'Difference between your highest and lowest zone PHI. A spread over 50 means extreme inequality across zones — some areas thrive while others collapse. Aim to reduce this gap.',
      icon: <BarChart3 className="w-5 h-5" />,
      color: phiSpread > 50 ? 'text-red-400' : phiSpread > 30 ? 'text-yellow-400' : 'text-emerald-400',
      bgColor: phiSpread > 50 ? 'bg-red-500/10' : phiSpread > 30 ? 'bg-yellow-500/10' : 'bg-emerald-500/10',
    },
    {
      label: 'Risk Density',
      value: riskDensity.toFixed(2) + ' / zone',
      description:
        'Average number of strategic risks detected per zone. Above 1.5 means most zones carry multiple overlapping risks (e.g., erosion + mobilization gap). Below 0.5 is healthy.',
      icon: <ShieldAlert className="w-5 h-5" />,
      color: riskDensity > 1.5 ? 'text-red-400' : riskDensity > 0.8 ? 'text-yellow-400' : 'text-emerald-400',
      bgColor: riskDensity > 1.5 ? 'bg-red-500/10' : riskDensity > 0.8 ? 'bg-yellow-500/10' : 'bg-emerald-500/10',
    },
    {
      label: 'Quick Win Zones',
      value: `${quickWins}`,
      description:
        'Zones in the "Quick Wins" quadrant of the opportunity matrix — high gain potential with low effort required. These are your best ROI targets for immediate campaign resource deployment.',
      icon: <Lightbulb className="w-5 h-5" />,
      color: 'text-purple-400',
      bgColor: 'bg-purple-500/10',
    },
  ];

  // ---------- Dimension breakdown table ----------

  return (
    <div className="space-y-4">
      {/* Metric cards grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {metrics.map((m, i) => (
          <motion.div
            key={m.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className={`group relative p-4 rounded-xl border border-slate-200 ${m.bgColor} hover:border-slate-300 hover:shadow-md transition-all bg-white`}
          >
            <div className="flex items-center gap-2 mb-2">
              <span className={m.color}>{m.icon}</span>
              <span className="text-xs text-slate-500 font-medium uppercase tracking-wide">
                {m.label}
              </span>
            </div>
            <p className={`text-2xl font-bold ${m.color}`}>{m.value}</p>

            {/* Explanation tooltip — visible on hover */}
            <div className="mt-2 flex items-start gap-1.5">
              <Info className="w-3.5 h-3.5 text-slate-400 mt-0.5 shrink-0" />
              <p className="text-xs text-slate-500 leading-relaxed">
                {m.description}
              </p>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Dimension Scores Breakdown */}
      {dimScores.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
          <h3 className="text-md font-bold text-slate-800 mb-3 flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-cyan-600" />
            Score Dimensions Breakdown
          </h3>
          <div className="space-y-3">
            {dimScores.map((dim) => {
              const pct = Math.min(dim.avg, 100);
              const barColor =
                pct >= 65 ? 'bg-emerald-500' : pct >= 45 ? 'bg-yellow-500' : 'bg-red-500';
              return (
                <div key={dim.label}>
                  <div className="flex justify-between items-center mb-1">
                    <span className="text-sm text-slate-700">{dim.label}</span>
                    <span className="text-sm font-bold text-slate-900">{dim.avg.toFixed(1)}</span>
                  </div>
                  <div className="w-full bg-slate-200 rounded-full h-2.5">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${pct}%` }}
                      transition={{ duration: 0.8, ease: 'easeOut' }}
                      className={`h-2.5 rounded-full ${barColor}`}
                    />
                  </div>
                  <p className="text-xs text-slate-400 mt-1">
                    {dim.label === 'Support Strength' &&
                      'Measures electoral vote share and trends — how many people vote for you vs opponents.'}
                    {dim.label === 'Voter Sentiment' &&
                      'Captures public mood from feedback, satisfaction ratings, and field notes using AI sentiment analysis.'}
                    {dim.label === 'Mobilization' &&
                      'Reflects ground-level campaign activity — door visits, rallies, turnout, digital outreach effectiveness.'}
                    {dim.label === 'Organizational Strength' &&
                      'Measures party machinery health — active volunteers, booth agents, local committee presence.'}
                    {dim.label === 'Financial Health' &&
                      'Tracks fundraising vs expenditure balance — well-funded zones can sustain longer campaign pushes.'}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
