import { Shield } from 'lucide-react';

export default function Header() {
  return (
    <header className="bg-white border-b border-slate-200 px-6 py-4 shadow-sm">
      <div className="flex items-center gap-3 max-w-[1600px] mx-auto">
        <Shield className="w-8 h-8 text-blue-600" />
        <div>
          <h1 className="text-xl font-bold text-slate-800 tracking-wider">
            POLITICAL ANALYSER
          </h1>
          <p className="text-xs text-slate-500 tracking-widest uppercase">
            Deep Intelligence Platform
          </p>
        </div>
      </div>
    </header>
  );
}
