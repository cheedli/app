import React, { useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Sidebar } from '@/components/layout/Sidebar';
import { Header } from '@/components/layout/Header';
import { CommandPalette } from '@/components/layout/CommandPalette';
import { ThemeProvider } from '@/contexts/ThemeContext';
import { LanguageProvider } from '@/contexts/LanguageContext';
import { MarketOverview } from '@/pages/MarketOverview';
import { AssetAnalysis } from '@/pages/AssetAnalysis';
import { PortfolioPage } from '@/pages/Portfolio';
import { AlertsPage } from '@/pages/Alerts';
import { AILab } from '@/pages/AILab';
import { NewsPage } from '@/pages/News';
import { SentimentAnalysisPage } from '@/pages/SentimentAnalysis';
import { BacktestPage } from '@/pages/Backtest';
import { ForecastPage } from '@/pages/Forecast';
import { CompliancePage } from '@/pages/Compliance';
import { AnomalyDetectionPage } from '@/pages/AnomalyDetection';
import { SettingsPage } from '@/pages/Settings';
import { Toaster } from '@/components/ui/sonner';

function Layout({ children }: { children: React.ReactNode }) {
  const [commandOpen, setCommandOpen] = useState(false);

  return (
    <div className="min-h-screen bg-background">
      {/* Sidebar */}
      <Sidebar className="hidden lg:block" />
      
      {/* Main Content */}
      <div className="lg:ml-64 min-h-screen flex flex-col">
        <Header onSearch={() => setCommandOpen(true)} />
        <main className="flex-1 overflow-auto">
          {children}
        </main>
      </div>

      {/* Command Palette */}
      <CommandPalette open={commandOpen} onOpenChange={setCommandOpen} />
    </div>
  );
}

function App() {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <BrowserRouter>
          <Layout>
            <Routes>
              <Route path="/" element={<MarketOverview />} />
              <Route path="/analysis" element={<AssetAnalysis />} />
              <Route path="/portfolio" element={<PortfolioPage />} />
              <Route path="/alerts" element={<AlertsPage />} />
              <Route path="/lab" element={<AILab />} />
              <Route path="/news" element={<NewsPage />} />
              <Route path="/sentiment" element={<SentimentAnalysisPage />} />
              <Route path="/backtest" element={<BacktestPage />} />
              <Route path="/forecast" element={<ForecastPage />} />
              <Route path="/anomaly" element={<AnomalyDetectionPage />} />
              <Route path="/compliance" element={<CompliancePage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Layout>
          <Toaster />
        </BrowserRouter>
      </LanguageProvider>
    </ThemeProvider>
  );
}

export default App;
