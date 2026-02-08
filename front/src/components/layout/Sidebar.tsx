import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  TrendingUp,
  Briefcase,
  Settings,
  LineChart,
  Shield,
  BarChart3,
  Target,
  AlertTriangle,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useLanguage } from '@/contexts/LanguageContext';

interface NavItem {
  id: string;
  label: string;
  labelAr: string;
  icon: React.ElementType;
  path: string;
}

const navItems: NavItem[] = [
  { id: 'overview', label: 'Vue d\'ensemble', labelAr: 'نظرة عامة', icon: LayoutDashboard, path: '/' },
  { id: 'portfolio', label: 'Portefeuille', labelAr: 'محفظة', icon: Briefcase, path: '/portfolio' },
  { id: 'forecast', label: 'Prédiction (M1)', labelAr: 'التنبؤ', icon: Target, path: '/forecast' },
  { id: 'anomaly', label: 'Anomalies (M2)', labelAr: 'الشذوذ', icon: AlertTriangle, path: '/anomaly' },
  { id: 'sentiment', label: 'Sentiment AI', labelAr: 'تحليل المشاعر', icon: BarChart3, path: '/sentiment' },
  { id: 'backtest', label: 'Backtest', labelAr: 'اختبار', icon: LineChart, path: '/backtest' },
  { id: 'compliance', label: 'Conformité', labelAr: 'امتثال', icon: Shield, path: '/compliance' },
];

interface SidebarProps {
  className?: string;
}

interface NavLinkRenderProps {
  isActive: boolean;
}

export function Sidebar({ className }: SidebarProps) {
  const { language, dir } = useLanguage();

  return (
    <aside
      className={cn(
        "fixed top-0 left-0 z-40 h-screen w-64 bg-card border-r border-border/50",
        "flex flex-col transition-transform duration-300",
        className
      )}
      dir={dir}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 p-6 border-b border-border/50">
        <div className="w-10 h-10 bg-teal-500 rounded-xl flex items-center justify-center">
          <TrendingUp className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="font-semibold text-sm tracking-tight">InvestIQ</h1>
          <p className="text-xs text-muted-foreground">Trading Assistant</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-4 px-3">
        <ul className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const label = language === 'ar' ? item.labelAr : item.label;
            
            return (
              <li key={item.id}>
                <NavLink
                  to={item.path}
                  className={({ isActive }: NavLinkRenderProps) =>
                    cn(
                      "flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors",
                      "hover:bg-secondary",
                      isActive 
                        ? "bg-teal-50 text-teal-700 dark:bg-teal-900/20 dark:text-teal-300" 
                        : "text-muted-foreground"
                    )
                  }
                >
                  <Icon size={18} />
                  <span>{label}</span>
                </NavLink>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* Bottom Actions */}
      <div className="p-4 border-t border-border/50">
        <NavLink
          to="/settings"
          className={({ isActive }: NavLinkRenderProps) =>
            cn(
              "flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors",
              "hover:bg-secondary",
              isActive 
                ? "bg-teal-50 text-teal-700 dark:bg-teal-900/20 dark:text-teal-300" 
                : "text-muted-foreground"
            )
          }
        >
          <Settings size={18} />
          <span>{language === 'ar' ? 'إعدادات' : 'Paramètres'}</span>
        </NavLink>
      </div>
    </aside>
  );
}
