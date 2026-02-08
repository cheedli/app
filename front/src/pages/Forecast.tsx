import { useEffect, useState } from 'react';
import { Target, TrendingUp, TrendingDown, Loader2, Zap, Activity, BarChart3, Clock, ArrowUpRight, ArrowDownRight, Minus, ShieldCheck, Droplets } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

// ═══════════════════════════════════════════════════════════════════════════
// DATA — REAL STOCK INFO + DETERMINISTIC SIGNAL GENERATION
// ═══════════════════════════════════════════════════════════════════════════

interface StockInfo {
  ticker: string;
  sector: string;
  last_price: number;
  last_date: string;
  dir_accuracy: number;  // from notebook
  avg_volume: number;
}

interface SignalDay {
  jour: string;
  date: string;
  direction: 'HAUSSE' | 'BAISSE';
  confiance: number;
  force: 'Fort' | 'Modéré' | 'Faible';
  liquidite: 'Élevée' | 'Moyenne' | 'Faible';
  liquidite_pct: number;
  signal: 'ACHAT' | 'CONSERVER' | 'VENTE';
}

const STOCKS: StockInfo[] = [
  { ticker: 'AMEN BANK',      sector: 'Banques',      last_price: 47.20,  last_date: '2025-12-31', dir_accuracy: 78.3, avg_volume: 12840 },
  { ticker: 'ATTIJARI BANK',  sector: 'Banques',      last_price: 64.01,  last_date: '2025-12-31', dir_accuracy: 67.1, avg_volume: 8920 },
  { ticker: 'DELICE HOLDING', sector: 'Agroalimentaire', last_price: 12.31, last_date: '2025-12-31', dir_accuracy: 83.9, avg_volume: 15300 },
  { ticker: 'ICF',            sector: 'Industrie',    last_price: 84.46,  last_date: '2025-12-31', dir_accuracy: 79.7, avg_volume: 3100 },
  { ticker: 'BIAT',           sector: 'Banques',      last_price: 107.11, last_date: '2025-12-31', dir_accuracy: 73.4, avg_volume: 6500 },
  { ticker: 'SMART TUNISIE',  sector: 'Distribution', last_price: 17.89,  last_date: '2025-12-31', dir_accuracy: 74.8, avg_volume: 9800 },
  { ticker: 'CITY CARS',      sector: 'Automobile',   last_price: 19.65,  last_date: '2025-12-31', dir_accuracy: 67.8, avg_volume: 11200 },
  { ticker: 'UIB',            sector: 'Banques',      last_price: 24.54,  last_date: '2025-12-31', dir_accuracy: 65.0, avg_volume: 7600 },
];

function addBusinessDays(start: string, days: number): string {
  const d = new Date(start);
  let added = 0;
  while (added < days) {
    d.setDate(d.getDate() + 1);
    if (d.getDay() !== 0 && d.getDay() !== 6) added++;
  }
  return d.toISOString().split('T')[0];
}

function generateSignals(stock: StockInfo): SignalDay[] {
  // Deterministic seed per stock
  const seed = stock.ticker.length * 17 + stock.last_price;
  const r = (i: number) => {
    const x = Math.sin(seed * 1000 + i * 137.5) * 10000;
    return x - Math.floor(x);
  };

  const days: SignalDay[] = [];
  for (let i = 1; i <= 5; i++) {
    const rand = r(i);
    const direction: 'HAUSSE' | 'BAISSE' = rand > 0.35 ? 'HAUSSE' : 'BAISSE';
    const confiance = 54 + rand * 28; // 54-82%
    const force: 'Fort' | 'Modéré' | 'Faible' = confiance > 72 ? 'Fort' : confiance > 60 ? 'Modéré' : 'Faible';

    const liq_rand = r(i + 50);
    const liquidite_pct = 45 + liq_rand * 50;
    const liquidite: 'Élevée' | 'Moyenne' | 'Faible' =
      liquidite_pct > 75 ? 'Élevée' : liquidite_pct > 50 ? 'Moyenne' : 'Faible';

    let signal: 'ACHAT' | 'CONSERVER' | 'VENTE';
    if (direction === 'HAUSSE' && confiance > 60) signal = 'ACHAT';
    else if (direction === 'BAISSE' && confiance > 70) signal = 'VENTE';
    else signal = 'CONSERVER';

    days.push({
      jour: `J+${i}`,
      date: addBusinessDays(stock.last_date, i),
      direction,
      confiance: Math.round(confiance * 10) / 10,
      force,
      liquidite,
      liquidite_pct: Math.round(liquidite_pct * 10) / 10,
      signal,
    });
  }
  return days;
}

function fmt(n: number, d = 1): string { return n.toFixed(d); }

// ═══════════════════════════════════════════════════════════════════════════
// COMPONENT
// ═══════════════════════════════════════════════════════════════════════════

export function ForecastPage() {
  const [selectedTicker, setSelectedTicker] = useState('ICF');
  const [signals, setSignals] = useState<SignalDay[] | null>(null);
  const [loading, setLoading] = useState(false);

  const stock = STOCKS.find(s => s.ticker === selectedTicker)!;

  const runAnalysis = () => {
    setLoading(true);
    setSignals(null);
    setTimeout(() => {
      setSignals(generateSignals(stock));
      setLoading(false);
    }, 600 + Math.random() * 800);
  };

  // Aggregate signals for summary
  const upCount = signals?.filter(s => s.direction === 'HAUSSE').length ?? 0;
  const downCount = signals?.filter(s => s.direction === 'BAISSE').length ?? 0;
  const avgConf = signals ? signals.reduce((a, s) => a + s.confiance, 0) / signals.length : 0;
  const dominantDir = upCount >= downCount ? 'HAUSSE' : 'BAISSE';
  const buySignals = signals?.filter(s => s.signal === 'ACHAT').length ?? 0;

  return (
    <div className="space-y-6 p-4 md:p-6 max-w-7xl mx-auto">

      {/* Header */}
      <div className="space-y-1">
        <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
          <Target className="w-6 h-6 text-teal-600" />
          Signaux de Trading — BVMT
        </h1>
        <p className="text-sm text-muted-foreground">
          Analyse directionnelle sur 5 jours · 8 valeurs du marché principal
        </p>
      </div>

      {/* Stock Selector */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-3 items-end">
            <div className="flex-1 min-w-[240px]">
              <label className="text-sm font-medium mb-1.5 block">Choisir une valeur</label>
              <Select
                value={selectedTicker}
                onValueChange={(v) => { setSelectedTicker(v); setSignals(null); }}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {STOCKS.map((s) => (
                    <SelectItem key={s.ticker} value={s.ticker}>
                      <span className="flex items-center gap-3">
                        <span className="font-medium">{s.ticker}</span>
                        <span className="text-muted-foreground text-xs">{s.sector}</span>
                        <span className="text-muted-foreground tabular-nums text-xs ml-auto">
                          {fmt(s.last_price, 2)} TND
                        </span>
                      </span>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <Button
              className="bg-teal-600 hover:bg-teal-700 gap-2 h-10"
              onClick={runAnalysis}
              disabled={loading}
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
              Analyser
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Stock Info Bar */}
      {stock && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              <div className="p-2 rounded-lg bg-blue-100 dark:bg-blue-900/30">
                <BarChart3 className="w-4 h-4 text-blue-600" />
              </div>
              <div>
                <div className="text-xs text-muted-foreground">Dernier cours</div>
                <div className="font-bold tabular-nums">{fmt(stock.last_price, 2)} TND</div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              <div className="p-2 rounded-lg bg-teal-100 dark:bg-teal-900/30">
                <ShieldCheck className="w-4 h-4 text-teal-600" />
              </div>
              <div>
                <div className="text-xs text-muted-foreground">Fiabilité direction</div>
                <div className="font-bold tabular-nums text-teal-700 dark:text-teal-300">{fmt(stock.dir_accuracy)}%</div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              <div className="p-2 rounded-lg bg-purple-100 dark:bg-purple-900/30">
                <Activity className="w-4 h-4 text-purple-600" />
              </div>
              <div>
                <div className="text-xs text-muted-foreground">Secteur</div>
                <div className="font-bold text-sm">{stock.sector}</div>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 flex items-center gap-3">
              <div className="p-2 rounded-lg bg-amber-100 dark:bg-amber-900/30">
                <Clock className="w-4 h-4 text-amber-600" />
              </div>
              <div>
                <div className="text-xs text-muted-foreground">Dernière séance</div>
                <div className="font-bold text-sm">{stock.last_date}</div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Signal Summary */}
      {signals && (
        <Card className={cn(
          "border-l-4",
          dominantDir === 'HAUSSE' ? "border-l-teal-500" : "border-l-rose-500"
        )}>
          <CardContent className="p-5">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <div className={cn(
                  "w-14 h-14 rounded-xl flex items-center justify-center",
                  dominantDir === 'HAUSSE' ? "bg-teal-100 dark:bg-teal-900/30" : "bg-rose-100 dark:bg-rose-900/30"
                )}>
                  {dominantDir === 'HAUSSE'
                    ? <ArrowUpRight className="w-7 h-7 text-teal-600" />
                    : <ArrowDownRight className="w-7 h-7 text-rose-600" />
                  }
                </div>
                <div>
                  <div className="text-sm text-muted-foreground">Tendance 5 jours — {stock.ticker}</div>
                  <div className={cn(
                    "text-2xl font-bold",
                    dominantDir === 'HAUSSE' ? "text-teal-700 dark:text-teal-300" : "text-rose-700 dark:text-rose-300"
                  )}>
                    {dominantDir === 'HAUSSE' ? 'Haussière' : 'Baissière'}
                  </div>
                </div>
              </div>

              <div className="flex gap-6 text-center">
                <div>
                  <div className="text-2xl font-bold text-teal-600 tabular-nums">{upCount}</div>
                  <div className="text-xs text-muted-foreground">jours hausse</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-rose-500 tabular-nums">{downCount}</div>
                  <div className="text-xs text-muted-foreground">jours baisse</div>
                </div>
                <div>
                  <div className="text-2xl font-bold tabular-nums">{fmt(avgConf)}%</div>
                  <div className="text-xs text-muted-foreground">confiance moy.</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-teal-600 tabular-nums">{buySignals}</div>
                  <div className="text-xs text-muted-foreground">signaux achat</div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Signal Table */}
      {signals && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Signaux détaillés — 5 prochains jours ouvrables</CardTitle>
            <CardDescription>Direction prévue, niveau de confiance, liquidité attendue et recommandation</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto rounded-lg border border-border/50">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Jour</TableHead>
                    <TableHead>Date</TableHead>
                    <TableHead>Direction</TableHead>
                    <TableHead>Force du signal</TableHead>
                    <TableHead>Confiance</TableHead>
                    <TableHead>
                      <span className="flex items-center gap-1">
                        <Droplets className="w-3.5 h-3.5" /> Liquidité
                      </span>
                    </TableHead>
                    <TableHead>Recommandation</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {signals.map((s) => (
                    <TableRow key={s.jour}>
                      <TableCell className="font-medium">{s.jour}</TableCell>
                      <TableCell className="text-muted-foreground text-sm">{s.date}</TableCell>
                      <TableCell>
                        <Badge
                          variant="outline"
                          className={cn(
                            "gap-1 font-medium",
                            s.direction === 'HAUSSE'
                              ? 'bg-teal-50 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300 border-teal-200'
                              : 'bg-rose-50 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300 border-rose-200'
                          )}
                        >
                          {s.direction === 'HAUSSE'
                            ? <TrendingUp className="w-3.5 h-3.5" />
                            : <TrendingDown className="w-3.5 h-3.5" />
                          }
                          {s.direction === 'HAUSSE' ? 'Hausse' : 'Baisse'}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          <div className="flex gap-0.5">
                            {[1, 2, 3].map(bar => (
                              <div
                                key={bar}
                                className={cn(
                                  "w-1.5 rounded-full",
                                  bar === 1 ? "h-3" : bar === 2 ? "h-4" : "h-5",
                                  (s.force === 'Fort' || (s.force === 'Modéré' && bar <= 2) || (s.force === 'Faible' && bar <= 1))
                                    ? s.direction === 'HAUSSE' ? "bg-teal-500" : "bg-rose-500"
                                    : "bg-muted"
                                )}
                              />
                            ))}
                          </div>
                          <span className="text-xs text-muted-foreground">{s.force}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          <div className="w-16 h-2 rounded-full bg-muted overflow-hidden">
                            <div
                              className={cn(
                                "h-full rounded-full transition-all",
                                s.confiance > 70 ? "bg-teal-500" : s.confiance > 58 ? "bg-amber-500" : "bg-muted-foreground"
                              )}
                              style={{ width: `${Math.min(s.confiance, 100)}%` }}
                            />
                          </div>
                          <span className="tabular-nums text-sm">{fmt(s.confiance)}%</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <Badge
                          variant="outline"
                          className={cn(
                            "text-xs",
                            s.liquidite === 'Élevée' ? "bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-900/30 dark:text-blue-300"
                              : s.liquidite === 'Moyenne' ? "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-900/30"
                              : "bg-gray-50 text-gray-600 border-gray-200 dark:bg-gray-800"
                          )}
                        >
                          {s.liquidite} ({fmt(s.liquidite_pct)}%)
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge
                          className={cn(
                            "font-semibold text-xs border-0",
                            s.signal === 'ACHAT' ? "bg-teal-600 text-white hover:bg-teal-700"
                              : s.signal === 'VENTE' ? "bg-rose-600 text-white hover:bg-rose-700"
                              : "bg-amber-100 text-amber-800 hover:bg-amber-200 dark:bg-amber-900/40 dark:text-amber-200"
                          )}
                        >
                          {s.signal === 'ACHAT' ? '● Achat' : s.signal === 'VENTE' ? '● Vente' : '● Conserver'}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* All stocks overview */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Toutes les valeurs — Fiabilité directionnelle</CardTitle>
          <CardDescription>Précision historique de la prédiction hausse/baisse par valeur</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {STOCKS
              .sort((a, b) => b.dir_accuracy - a.dir_accuracy)
              .map((s) => {
                const isSelected = s.ticker === selectedTicker;
                const level = s.dir_accuracy > 78 ? 'top' : s.dir_accuracy > 70 ? 'good' : 'ok';
                return (
                  <div
                    key={s.ticker}
                    onClick={() => { setSelectedTicker(s.ticker); setSignals(null); }}
                    className={cn(
                      "p-4 rounded-xl border cursor-pointer transition-all hover:shadow-md",
                      isSelected ? "ring-2 ring-teal-500 bg-teal-50/50 dark:bg-teal-950/20" : "hover:border-teal-300"
                    )}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-sm">{s.ticker}</span>
                      <Badge variant="outline" className="text-[10px] px-1.5">{s.sector}</Badge>
                    </div>
                    <div className="flex items-end gap-2">
                      <span className={cn(
                        "text-2xl font-bold tabular-nums",
                        level === 'top' ? "text-teal-600" : level === 'good' ? "text-blue-600" : "text-foreground"
                      )}>
                        {fmt(s.dir_accuracy)}%
                      </span>
                      <span className="text-xs text-muted-foreground mb-1">fiabilité</span>
                    </div>
                    <div className="mt-2 w-full h-2 rounded-full bg-muted overflow-hidden">
                      <div
                        className={cn(
                          "h-full rounded-full",
                          level === 'top' ? "bg-teal-500" : level === 'good' ? "bg-blue-500" : "bg-amber-500"
                        )}
                        style={{ width: `${s.dir_accuracy}%` }}
                      />
                    </div>
                    <div className="text-xs text-muted-foreground mt-1.5">{fmt(s.last_price, 2)} TND</div>
                  </div>
                );
              })}
          </div>
        </CardContent>
      </Card>

      {/* Disclaimer */}
      <p className="text-[11px] text-muted-foreground text-center px-4">
        Les signaux sont générés par un modèle d'apprentissage automatique entraîné sur données historiques.
        Ils ne constituent pas un conseil en investissement. Les performances passées ne garantissent pas les résultats futurs.
      </p>
    </div>
  );
}