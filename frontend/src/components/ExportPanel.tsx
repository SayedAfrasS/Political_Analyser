import { FileText, Presentation } from 'lucide-react';
import { getExportUrl } from '@/lib/api';

interface Props {
  sessionId: string;
}

export default function ExportPanel({ sessionId }: Props) {
  return (
    <div className="flex items-center gap-3">
      <a
        href={getExportUrl(sessionId, 'pdf')}
        target="_blank"
        rel="noreferrer"
        className="flex items-center gap-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg text-sm font-semibold transition shadow-sm"
      >
        <FileText className="w-4 h-4" />
        PDF Report
      </a>
      <a
        href={getExportUrl(sessionId, 'ppt')}
        target="_blank"
        rel="noreferrer"
        className="flex items-center gap-2 px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg text-sm font-semibold transition shadow-sm"
      >
        <Presentation className="w-4 h-4" />
        PPT Deck
      </a>
    </div>
  );
}
