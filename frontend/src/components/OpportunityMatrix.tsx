import { OpportunityItem } from '@/lib/api';
import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  ReferenceLine,
  Label,
} from 'recharts';

const QUADRANT_COLORS: Record<string, string> = {
  'Quick Wins': '#22c55e',
  'Strategic Investments': '#3b82f6',
  'Maintain & Protect': '#eab308',
  Deprioritize: '#ef4444',
};

interface Props {
  matrix: OpportunityItem[];
}

export default function OpportunityMatrix({ matrix }: Props) {
  if (!matrix.length) return null;

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
      <h2 className="text-lg font-bold text-slate-800 mb-3 flex items-center gap-2">
        <span className="w-2 h-2 bg-emerald-500 rounded-full" />
        Opportunity–Effort Matrix
      </h2>

      {/* Quadrant legend */}
      <div className="flex flex-wrap gap-3 mb-3">
        {Object.entries(QUADRANT_COLORS).map(([q, c]) => (
          <span key={q} className="flex items-center gap-1 text-xs text-slate-600">
            <span className="w-3 h-3 rounded-full inline-block" style={{ background: c }} />
            {q}
          </span>
        ))}
      </div>

      <ResponsiveContainer width="100%" height={320}>
        <ScatterChart margin={{ top: 10, right: 20, bottom: 30, left: 20 }}>
          <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" />
          <XAxis
            type="number"
            dataKey="effort_required"
            domain={[0, 100]}
            name="Effort"
            tick={{ fill: '#475569', fontSize: 11 }}
          >
            <Label
              value="Effort Required →"
              position="insideBottom"
              offset={-15}
              style={{ fill: '#475569', fontSize: 12 }}
            />
          </XAxis>
          <YAxis
            type="number"
            dataKey="gain_potential"
            domain={[0, 100]}
            name="Gain"
            tick={{ fill: '#475569', fontSize: 11 }}
          >
            <Label
              value="Gain Potential →"
              angle={-90}
              position="insideLeft"
              offset={0}
              style={{ fill: '#475569', fontSize: 12 }}
            />
          </YAxis>
          <ReferenceLine x={50} stroke="#cbd5e1" strokeDasharray="4 4" />
          <ReferenceLine y={50} stroke="#cbd5e1" strokeDasharray="4 4" />
          <Tooltip
            contentStyle={{
              background: '#ffffff',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              color: '#1e293b',
              boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
            }}
            formatter={(val: any, name: string) => [
              typeof val === 'number' ? val.toFixed(1) : val,
              name,
            ]}
            labelFormatter={() => ''}
            content={({ payload }) => {
              if (!payload || !payload.length) return null;
              const item = payload[0]?.payload as OpportunityItem;
              if (!item) return null;
              return (
                <div className="bg-white border border-slate-200 rounded-lg p-2 text-xs shadow-lg">
                  <p className="font-bold text-slate-800">{item.area_name}</p>
                  <p className="text-slate-600">Effort: {item.effort_required.toFixed(1)}</p>
                  <p className="text-slate-600">Gain: {item.gain_potential.toFixed(1)}</p>
                  <p className="text-blue-600">{item.quadrant}</p>
                </div>
              );
            }}
          />
          <Scatter data={matrix}>
            {matrix.map((item, idx) => (
              <Cell
                key={idx}
                fill={QUADRANT_COLORS[item.quadrant] || '#9ca3af'}
                r={7}
              />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
