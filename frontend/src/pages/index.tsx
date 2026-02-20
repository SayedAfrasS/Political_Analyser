import { useState } from 'react';
import toast from 'react-hot-toast';
import Header from '@/components/Header';
import FileUpload from '@/components/FileUpload';
import AnalysisMetrics from '@/components/AnalysisMetrics';
import PoliticalHealthMap from '@/components/PoliticalHealthMap';
import RadarScoreChart from '@/components/RadarScoreChart';
import RiskAlertPanel from '@/components/RiskAlertPanel';
import OpportunityMatrix from '@/components/OpportunityMatrix';
import TacticalPanel from '@/components/TacticalPanel';
import ExportPanel from '@/components/ExportPanel';
import {
  AnalysisResults,
  uploadFile,
  uploadDemo,
} from '@/lib/api';

export default function WarRoom() {
  const [results, setResults] = useState<AnalysisResults | null>(null);
  const [selectedArea, setSelectedArea] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  /* ---- handlers ---- */

  const handleUpload = async (file: File, partyName: string) => {
    setLoading(true);
    try {
      const res = await uploadFile(file, partyName);
      setResults(res.data);
      setSelectedArea(null);
      toast.success('Analysis complete');
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleDemo = async (partyName: string) => {
    setLoading(true);
    try {
      const res = await uploadDemo(partyName);
      setResults(res.data);
      setSelectedArea(null);
      toast.success('Demo dataset loaded — intelligence ready');
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Demo failed');
    } finally {
      setLoading(false);
    }
  };

  /* ---- derived ---- */

  const scores = results?.political_scores;
  const patterns = results?.strategic_patterns;
  const strategy = results?.strategy;
  const selectedAreaData =
    scores?.area_scores?.find((a) => a.area_name === selectedArea) || null;

  /* ---- render ---- */

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      <Header />

      <main className="max-w-[1600px] mx-auto p-4 space-y-4">
        {!results ? (
          <FileUpload
            onUpload={handleUpload}
            onDemo={handleDemo}
            loading={loading}
          />
        ) : (
          <>
            {/* Top bar */}
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-lg font-bold text-slate-800">
                  {results.metadata.party_name && (
                    <span className="text-blue-600 mr-2">{results.metadata.party_name} —</span>
                  )}
                  {results.metadata.filename}
                  <span className="text-sm text-slate-500 font-normal ml-3">
                    {results.metadata.row_count} records &bull;{' '}
                    {scores?.total_areas} zones &bull;{' '}
                    {scores?.available_scores?.length} dimensions
                  </span>
                </h2>
                {scores?.warnings?.map((w, i) => (
                  <p key={i} className="text-xs text-amber-600">
                    ⚠ {w}
                  </p>
                ))}
              </div>
              <div className="flex items-center gap-3">
                <ExportPanel sessionId={results.session_id} />
                <button
                  onClick={() => {
                    setResults(null);
                    setSelectedArea(null);
                  }}
                  className="px-3 py-2 text-sm text-slate-500 hover:text-slate-800 border border-slate-300 rounded-lg transition hover:bg-slate-100"
                >
                  New Analysis
                </button>
              </div>
            </div>

            {/* Analysis Metrics */}
            {scores && patterns && (
              <AnalysisMetrics scores={scores} patterns={patterns} />
            )}

            {/* Health map + Radar */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              <div className="lg:col-span-2">
                <PoliticalHealthMap
                  areas={scores?.area_scores || []}
                  selectedArea={selectedArea}
                  onSelectArea={setSelectedArea}
                />
              </div>
              <div>
                <RadarScoreChart
                  area={selectedAreaData}
                  availableScores={scores?.available_scores || []}
                />
              </div>
            </div>

            {/* Risk + Opportunity */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <RiskAlertPanel risks={patterns?.all_risks || []} />
              <OpportunityMatrix matrix={patterns?.opportunity_matrix || []} />
            </div>

            {/* AI Tactical */}
            {strategy && <TacticalPanel strategy={strategy} />}
          </>
        )}
      </main>
    </div>
  );
}
