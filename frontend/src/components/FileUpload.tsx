import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, Zap } from 'lucide-react';

interface Props {
  onUpload: (file: File, partyName: string) => void;
  onDemo: (partyName: string) => void;
  loading: boolean;
}

export default function FileUpload({ onUpload, onDemo, loading }: Props) {
  const [partyName, setPartyName] = useState('');

  const onDrop = useCallback(
    (files: File[]) => {
      if (files.length > 0) onUpload(files[0], partyName);
    },
    [onUpload, partyName],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
    },
    maxFiles: 1,
    disabled: loading,
  });

  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] gap-6 animate-fade-in">
      {/* Party Name Input */}
      <div className="w-full max-w-lg">
        <label className="block text-sm font-semibold text-slate-700 mb-2">
          Party / Candidate Name
        </label>
        <input
          type="text"
          value={partyName}
          onChange={(e) => setPartyName(e.target.value)}
          placeholder="e.g. Democratic Alliance, BJP, Labour Party..."
          className="w-full px-4 py-3 border border-slate-300 rounded-xl bg-white text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 shadow-sm transition"
        />
      </div>

      <div
        {...getRootProps()}
        className={`w-full max-w-lg p-10 border-2 border-dashed rounded-2xl text-center cursor-pointer transition-all
          ${isDragActive
            ? 'border-blue-500 bg-blue-50'
            : 'border-slate-300 hover:border-blue-500 bg-white shadow-sm'
          }`}
      >
        <input {...getInputProps()} />
        <Upload className="w-12 h-12 mx-auto mb-4 text-slate-400" />
        <p className="text-lg text-slate-700 font-semibold">
          {loading ? 'Analyzing intelligence...' : 'Drop political dataset here'}
        </p>
        <p className="text-sm text-slate-400 mt-2">CSV or Excel &bull; Any political dataset</p>
      </div>

      <button
        onClick={() => onDemo(partyName)}
        disabled={loading}
        className="flex items-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-semibold transition shadow-md disabled:opacity-50"
      >
        <Zap className="w-5 h-5" />
        {loading ? 'Loading…' : 'Launch Demo Dataset'}
      </button>
    </div>
  );
}
