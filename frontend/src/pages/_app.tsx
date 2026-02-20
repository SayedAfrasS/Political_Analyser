import '@/styles/globals.css';
import type { AppProps } from 'next/app';
import { Toaster } from 'react-hot-toast';

export default function App({ Component, pageProps }: AppProps) {
  return (
    <>
      <Toaster position="top-right" toastOptions={{
        style: { background: '#1f2937', color: '#f9fafb', borderRadius: '10px' },
        success: { iconTheme: { primary: '#22c55e', secondary: '#f9fafb' } },
        error: { iconTheme: { primary: '#ef4444', secondary: '#f9fafb' } },
      }} />
      <Component {...pageProps} />
    </>
  );
}
