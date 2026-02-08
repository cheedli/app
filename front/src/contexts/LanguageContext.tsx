import React, { createContext, useContext, useEffect, useState } from 'react';

type Language = 'fr' | 'ar' | 'en';

interface LanguageContextType {
  language: Language;
  setLanguage: (language: Language) => void;
  dir: 'ltr' | 'rtl';
  t: (key: string) => string;
}

const translations: Record<Language, Record<string, string>> = {
  fr: {
    'app.name': 'InvestIQ',
    'app.tagline': 'Prévisions de marché, clarifiées.',
    'nav.overview': 'Vue d\'ensemble',
    'nav.analysis': 'Analyse',
    'nav.alerts': 'Alertes',
    'nav.portfolio': 'Portefeuille',
    'nav.lab': 'AI Lab',
    'nav.settings': 'Paramètres',
    'nav.login': 'Connexion',
    'nav.start': 'Démarrer',
    'market.tunindex': 'TUNINDEX',
    'market.search': 'Rechercher une valeur...',
    'market.gainers': 'Top Gainers',
    'market.losers': 'Top Losers',
    'market.sentiment': 'Sentiment du marché',
    'market.volume': 'Volume',
    'market.change': 'Variation',
    'market.price': 'Prix',
    'forecast.title': 'Prévisions',
    'forecast.confidence': 'Confiance',
    'sentiment.title': 'Sentiment',
    'sentiment.positive': 'Positif',
    'sentiment.neutral': 'Neutre',
    'sentiment.negative': 'Négatif',
    'anomaly.title': 'Surveillance',
    'anomaly.detected': 'Anomalies détectées',
    'portfolio.total': 'Valeur totale',
    'portfolio.pnl': 'PnL',
    'portfolio.roi': 'ROI',
    'portfolio.sharpe': 'Sharpe',
    'portfolio.drawdown': 'Max Drawdown',
    'portfolio.allocation': 'Allocation',
    'portfolio.positions': 'Positions',
    'action.buy': 'Acheter',
    'action.sell': 'Vendre',
    'action.hold': 'Conserver',
    'action.explore': 'Explorer',
    'action.demo': 'Voir la démo',
    'action.create': 'Créer',
    'action.save': 'Sauvegarder',
    'action.cancel': 'Annuler',
    'action.close': 'Fermer',
    'common.loading': 'Chargement...',
    'common.error': 'Erreur',
    'common.success': 'Succès',
    'common.warning': 'Attention',
    'common.info': 'Information',
  },
  ar: {
    'app.name': 'مساعد التداول بالذكاء الاصطناعي',
    'app.tagline': 'توقعات السوق، موضحة بوضوح.',
    'nav.overview': 'نظرة عامة',
    'nav.analysis': 'تحليل',
    'nav.alerts': 'تنبيهات',
    'nav.portfolio': 'محفظة',
    'nav.lab': 'مختبر الذكاء الاصطناعي',
    'nav.settings': 'إعدادات',
    'nav.login': 'تسجيل الدخول',
    'nav.start': 'ابدأ',
    'market.tunindex': 'مؤشر توناندكس',
    'market.search': 'البحث عن سهم...',
    'market.gainers': 'الأكثر ارتفاعاً',
    'market.losers': 'الأكثر انخفاضاً',
    'market.sentiment': 'مشاعر السوق',
    'market.volume': 'الحجم',
    'market.change': 'التغيير',
    'market.price': 'السعر',
    'forecast.title': 'التوقعات',
    'forecast.confidence': 'الثقة',
    'sentiment.title': 'المشاعر',
    'sentiment.positive': 'إيجابي',
    'sentiment.neutral': 'محايد',
    'sentiment.negative': 'سلبي',
    'anomaly.title': 'المراقبة',
    'anomaly.detected': 'الشذوذ المكتشف',
    'portfolio.total': 'القيمة الإجمالية',
    'portfolio.pnl': 'الربح/الخسارة',
    'portfolio.roi': 'العائد',
    'portfolio.sharpe': 'نسبة شارب',
    'portfolio.drawdown': 'أقصى تراجع',
    'portfolio.allocation': 'التخصيص',
    'portfolio.positions': 'المراكز',
    'action.buy': 'شراء',
    'action.sell': 'بيع',
    'action.hold': 'احتفظ',
    'action.explore': 'استكشف',
    'action.demo': 'شاهد العرض',
    'action.create': 'إنشاء',
    'action.save': 'حفظ',
    'action.cancel': 'إلغاء',
    'action.close': 'إغلاق',
    'common.loading': 'جاري التحميل...',
    'common.error': 'خطأ',
    'common.success': 'نجاح',
    'common.warning': 'تحذير',
    'common.info': 'معلومات',
  },
  en: {
    'app.name': 'InvestIQ',
    'app.tagline': 'Market forecasts, clarified.',
    'nav.overview': 'Overview',
    'nav.analysis': 'Analysis',
    'nav.alerts': 'Alerts',
    'nav.portfolio': 'Portfolio',
    'nav.lab': 'AI Lab',
    'nav.settings': 'Settings',
    'nav.login': 'Login',
    'nav.start': 'Get Started',
    'market.tunindex': 'TUNINDEX',
    'market.search': 'Search ticker...',
    'market.gainers': 'Top Gainers',
    'market.losers': 'Top Losers',
    'market.sentiment': 'Market Sentiment',
    'market.volume': 'Volume',
    'market.change': 'Change',
    'market.price': 'Price',
    'forecast.title': 'Forecast',
    'forecast.confidence': 'Confidence',
    'sentiment.title': 'Sentiment',
    'sentiment.positive': 'Positive',
    'sentiment.neutral': 'Neutral',
    'sentiment.negative': 'Negative',
    'anomaly.title': 'Surveillance',
    'anomaly.detected': 'Anomalies Detected',
    'portfolio.total': 'Total Value',
    'portfolio.pnl': 'PnL',
    'portfolio.roi': 'ROI',
    'portfolio.sharpe': 'Sharpe',
    'portfolio.drawdown': 'Max Drawdown',
    'portfolio.allocation': 'Allocation',
    'portfolio.positions': 'Positions',
    'action.buy': 'Buy',
    'action.sell': 'Sell',
    'action.hold': 'Hold',
    'action.explore': 'Explore',
    'action.demo': 'Watch Demo',
    'action.create': 'Create',
    'action.save': 'Save',
    'action.cancel': 'Cancel',
    'action.close': 'Close',
    'common.loading': 'Loading...',
    'common.error': 'Error',
    'common.success': 'Success',
    'common.warning': 'Warning',
    'common.info': 'Information',
  },
};

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguage] = useState<Language>(() => {
    if (typeof window !== 'undefined') {
      return (localStorage.getItem('language') as Language) || 'fr';
    }
    return 'fr';
  });

  const dir = language === 'ar' ? 'rtl' : 'ltr';

  useEffect(() => {
    localStorage.setItem('language', language);
    document.documentElement.dir = dir;
    document.documentElement.lang = language;
  }, [language, dir]);

  const t = (key: string): string => {
    return translations[language][key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, dir, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
}
