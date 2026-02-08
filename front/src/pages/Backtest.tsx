import { useEffect, useMemo, useState } from 'react';
import { Play, RotateCcw, Download } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Input } from '@/components/ui/input';
// import { Switch } from '@/components/ui/switch';
import { LineChart } from '@/components/charts/LineChart';
import { BarChart } from '@/components/charts/BarChart';
import { cn, formatCurrency } from '@/lib/utils';
import {
  getStrategies,
  getBacktestStocks,
  runBacktest,
  type BacktestResult,
  type BacktestStrategy,
  type StockInfo,
  type BacktestRequest,
} from '@/services/backtestApi';

export function BacktestPage() {
  const [strategies, setStrategies] = useState<BacktestStrategy[]>([]);
  const [stocks, setStocks] = useState<StockInfo[]>([]);
  const [selectedStrategy, setSelectedStrategy] = useState('');
  const [selectedStock, setSelectedStock] = useState('');
  const [strategyParams, setStrategyParams] = useState<Record<string, number>>({});
  const [startDate, setStartDate] = useState('2024-01-01');
  const [endDate, setEndDate] = useState('2024-12-31');
  const [initialCapital, setInitialCapital] = useState(10000);
  const [commission, setCommission] = useState(0.001);
  const [slippage, setSlippage] = useState(0.0005);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<BacktestResult | null>(null);

  useEffect(() => {
    const loadMetadata = async () => {
      try {
        const [strategyData, stockData] = await Promise.all([
          getStrategies(),
          getBacktestStocks(),
        ]);
        setStrategies(strategyData);
        setStocks(stockData);
        if (strategyData.length > 0) {
          setSelectedStrategy(strategyData[0].id);
          // Convert strategy parameters to key-value object
          const params: Record<string, number> = {};
          Object.entries(strategyData[0].parameters).forEach(([key, config]) => {
            params[key] = config.default;
          });
          setStrategyParams(params);
        }
        if (stockData.length > 0) {
          setSelectedStock(stockData[0].code);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load backtest metadata');
      }
    };

    loadMetadata();
  }, []);

  useEffect(() => {
    const strategy = strategies.find((s) => s.id === selectedStrategy);
    if (strategy) {
      const params: Record<string, number> = {};
      Object.entries(strategy.parameters).forEach(([key, config]) => {
        params[key] = config.default;
      });
      setStrategyParams(params);
    }
  }, [selectedStrategy, strategies]);

  const runSelectedBacktest = async () => {
    if (!selectedStrategy || !selectedStock) {
      setError('Sélectionnez un symbole et une stratégie');
      return;
    }

    setIsRunning(true);
    setError(null);

    try {
      const request: BacktestRequest = {
        stock_code: selectedStock,
        strategy: selectedStrategy,
        start_date: startDate,
        end_date: endDate,
        initial_capital: initialCapital,
        commission: commission,
        slippage: slippage,
        ...strategyParams,
      };

      const response = await runBacktest(request);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Backtest failed');
    } finally {
      setIsRunning(false);
    }
  };

  const handleExport = () => {
    if (!result) {
      setError("Lancez un backtest avant d'exporter.");
      return;
    }

    const payload = {
      exported_at: new Date().toISOString(),
      ...result,
    };

    const blob = new Blob([JSON.stringify(payload, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    const symbol = result.stock_code || 'backtest';
    const strategy = result.strategy || 'strategy';
    link.href = url;
    link.download = `backtest_${symbol}_${strategy}_${startDate}_${endDate}.json`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  const performance = result?.performance || {
    initial_capital: 0,
    final_capital: 0,
    total_return: 0,
    total_return_pct: 0,
    sharpe_ratio: 0,
    max_drawdown: 0,
    max_drawdown_pct: 0,
  };

  const tradeStats = result?.trades || {
    total: 0,
    win_rate: 0,
  };

  const equitySeries = useMemo(() => {
    if (!result?.equity_curve) return [];
    return result.equity_curve.map((point) => ({
      date: point.date,
      value: typeof point.equity === 'number' ? point.equity : (point as any).value || 0,
    }));
  }, [result]);

  const returnDistribution = useMemo(() => {
    if (equitySeries.length < 2) {
      return [
        { name: '< -5%', value: 0 },
        { name: '-5% à -2%', value: 0 },
        { name: '-2% à 0%', value: 0 },
        { name: '0% à 2%', value: 0 },
        { name: '2% à 5%', value: 0 },
        { name: '> 5%', value: 0 },
      ];
    }

    const returns = equitySeries
      .slice(1)
      .map((point, index) => (point.value / equitySeries[index].value - 1) * 100);

    const bins = [
      { name: '< -5%', min: -Infinity, max: -5, value: 0 },
      { name: '-5% à -2%', min: -5, max: -2, value: 0 },
      { name: '-2% à 0%', min: -2, max: 0, value: 0 },
      { name: '0% à 2%', min: 0, max: 2, value: 0 },
      { name: '2% à 5%', min: 2, max: 5, value: 0 },
      { name: '> 5%', min: 5, max: Infinity, value: 0 },
    ];

    returns.forEach((value) => {
      const bin = bins.find((b) => value >= b.min && value < b.max);
      if (bin) bin.value += 1;
    });

    return bins.map(({ name, value }) => ({ name, value }));
  }, [equitySeries]);

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">Backtesting & Stratégies</h1>
          <p className="text-muted-foreground mt-1">
            Testez et optimisez vos stratégies sur données historiques
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button variant="outline" className="gap-2" onClick={handleExport}>
            <Download className="w-4 h-4" />
            <span className="hidden sm:inline">Exporter</span>
          </Button>
          <Button
            className="gap-2 bg-teal-600 hover:bg-teal-700"
            onClick={runSelectedBacktest}
            disabled={isRunning}
          >
            {isRunning ? (
              <RotateCcw className="w-4 h-4 animate-spin" />
            ) : (
              <Play className="w-4 h-4" />
            )}
            <span>Lancer le backtest</span>
          </Button>
        </div>
      </div>

      {error && (
        <Card className="border-rose-500/40">
          <CardContent className="p-4 text-sm text-rose-600">
            {error}
          </CardContent>
        </Card>
      )}

      {/* Strategy Selection */}
      <Card>
        <CardContent className="p-4 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Action</label>
              <Select value={selectedStock} onValueChange={setSelectedStock}>
                <SelectTrigger>
                  <SelectValue placeholder="Sélectionner une action" />
                </SelectTrigger>
                <SelectContent>
                  {stocks.map((s) => (
                    <SelectItem key={s.code} value={s.code}>
                      {s.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Stratégie</label>
              <Select value={selectedStrategy} onValueChange={setSelectedStrategy}>
                <SelectTrigger>
                  <SelectValue placeholder="Sélectionner une stratégie" />
                </SelectTrigger>
                <SelectContent>
                  {strategies.map((s) => (
                    <SelectItem key={s.id} value={s.id}>
                      {s.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Date début</label>
              <Input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Date fin</label>
              <Input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Capital initial (TND)</label>
              <Input
                type="number"
                min={1000}
                step={1000}
                value={initialCapital}
                onChange={(e) => setInitialCapital(Number(e.target.value))}
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Commission (%)</label>
              <Input
                type="number"
                min={0}
                step={0.001}
                value={commission * 100}
                onChange={(e) => setCommission(Number(e.target.value) / 100)}
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Slippage (%)</label>
              <Input
                type="number"
                min={0}
                step={0.001}
                value={slippage * 100}
                onChange={(e) => setSlippage(Number(e.target.value) / 100)}
              />
            </div>
          </div>

          {Object.keys(strategyParams).length > 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              {Object.entries(strategyParams).map(([key, value]) => {
                const strategy = strategies.find((s) => s.id === selectedStrategy);
                const paramConfig = strategy?.parameters[key];
                return (
                  <div key={key}>
                    <label className="text-sm font-medium mb-2 block capitalize">
                      {key.replace(/_/g, ' ')}
                    </label>
                    <Input
                      type="number"
                      min={paramConfig?.min}
                      max={paramConfig?.max}
                      value={value}
                      onChange={(e) =>
                        setStrategyParams((prev) => ({
                          ...prev,
                          [key]: Number(e.target.value),
                        }))
                      }
                    />
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Results */}
      <Tabs defaultValue="performance" className="w-full">
        <TabsList className="grid w-full grid-cols-4 lg:w-auto lg:inline-flex">
          <TabsTrigger value="performance">Performance</TabsTrigger>
          <TabsTrigger value="trades">Trades</TabsTrigger>
          <TabsTrigger value="metrics">Métriques</TabsTrigger>
          <TabsTrigger value="comparison">Comparaison</TabsTrigger>
        </TabsList>

        <TabsContent value="performance" className="mt-6 space-y-6">
          {/* Key Metrics */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Rendement total</p>
              <p
                className={cn(
                  'text-2xl font-semibold tabular-nums',
                  performance.total_return_pct >= 0 ? 'text-teal-600' : 'text-rose-600'
                )}
              >
                {performance.total_return_pct >= 0 ? '+' : ''}
                {performance.total_return_pct.toFixed(2)}%
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Ratio de Sharpe</p>
              <p className="text-2xl font-semibold tabular-nums">{performance.sharpe_ratio.toFixed(2)}</p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Max Drawdown</p>
              <p className="text-2xl font-semibold tabular-nums text-rose-600">
                {performance.max_drawdown_pct.toFixed(2)}%
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Win Rate</p>
              <p className="text-2xl font-semibold tabular-nums">{(tradeStats.win_rate * 100).toFixed(2)}%</p>
            </Card>
          </div>

          {/* Equity Curve */}
          <Card>
            <CardHeader>
              <CardTitle>Courbe de capital</CardTitle>
              <CardDescription>
                Évolution du capital au cours de la période de test
              </CardDescription>
            </CardHeader>
            <CardContent>
              <LineChart
                data={equitySeries}
                height={400}
                strokeColor="#2F8E92"
                showArea
                yAxisFormatter={(v) => `${(v / 1000).toFixed(0)}K`}
              />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="trades" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Liste des trades</CardTitle>
              <CardDescription>
                {tradeStats.total} trades exécutés sur la période
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {(result?.trade_list || []).length === 0 && (
                  <p className="text-sm text-muted-foreground">Aucun trade généré.</p>
                )}
                {(result?.trade_list || []).map((trade, index) => {
                  const shares = typeof trade.shares === 'number' ? trade.shares : 0;
                  const entryPrice = typeof trade.entry_price === 'number' ? trade.entry_price : 0;
                  const exitPrice = typeof trade.exit_price === 'number' ? trade.exit_price : null;
                  const pnlPct = typeof trade.pnl_pct === 'number' ? trade.pnl_pct : 0;
                  const isWin = pnlPct >= 0;
                  const exitLabel = exitPrice !== null ? exitPrice.toFixed(2) : '—';

                  return (
                    <div
                      key={index}
                      className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 p-3 border border-border/50 rounded-lg"
                    >
                      <div className="flex items-center gap-4">
                        <Badge
                          variant={isWin ? 'default' : 'secondary'}
                          className={isWin ? 'bg-teal-600' : 'bg-rose-600'}
                        >
                          {isWin ? 'Gain' : 'Perte'}
                        </Badge>
                        <span className="text-sm text-muted-foreground">
                          {trade.entry_date} → {trade.exit_date || '—'}
                        </span>
                      </div>
                      <div className="flex items-center gap-4">
                        <span className="tabular-nums">{shares.toFixed(2)} u.</span>
                        <span className="tabular-nums">
                          {entryPrice.toFixed(2)} → {exitLabel} TND
                        </span>
                        <span className="tabular-nums font-medium">
                          {pnlPct >= 0 ? '+' : ''}
                          {pnlPct.toFixed(2)}%
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="metrics" className="mt-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Métriques détaillées</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {[
                    { label: 'Rendement total', value: `${Number(performance.total_return_pct || 0).toFixed(2)}%` },
                    { label: 'Rendement absolu', value: formatCurrency(performance.total_return || 0, 0) },
                    { label: 'Ratio de Sharpe', value: Number(performance.sharpe_ratio || 0).toFixed(2) },
                    { label: 'Max Drawdown', value: `${Number(performance.max_drawdown_pct || 0).toFixed(2)}%` },
                    { label: 'Max Drawdown (TND)', value: formatCurrency(performance.max_drawdown || 0, 0) },
                    { label: 'Win Rate', value: `${(tradeStats.win_rate * 100).toFixed(2)}%` },
                    { label: 'Nombre de trades', value: tradeStats.total },
                    { label: 'Trades gagnants', value: 'winning' in tradeStats ? tradeStats.winning : 0 },
                    { label: 'Trades perdants', value: 'losing' in tradeStats ? tradeStats.losing : 0 },
                    { label: 'Gain moyen', value: formatCurrency('avg_win' in tradeStats ? tradeStats.avg_win || 0 : 0, 0) },
                    { label: 'Perte moyenne', value: formatCurrency('avg_loss' in tradeStats ? tradeStats.avg_loss || 0 : 0, 0) },
                    { label: 'Profit Factor', value: ('profit_factor' in tradeStats ? tradeStats.profit_factor || 0 : 0).toFixed(2) },
                    { label: 'Capital initial', value: formatCurrency(performance.initial_capital || 0, 0) },
                    { label: 'Capital final', value: formatCurrency(performance.final_capital || 0, 0) },
                    { label: 'Période', value: result?.period ? `${result.period.days} jours` : '-' },
                  ].map((metric, index) => (
                    <div
                      key={index}
                      className="flex items-center justify-between py-2 border-b border-border/50 last:border-0"
                    >
                      <span className="text-sm text-muted-foreground">{metric.label}</span>
                      <span className="font-medium tabular-nums">{metric.value}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Distribution des rendements</CardTitle>
              </CardHeader>
              <CardContent>
                <BarChart data={returnDistribution} height={300} yAxisFormatter={(v) => `${v}`} />
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="comparison" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Détails de la stratégie</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between p-4 border border-border/50 rounded-xl">
                  <div>
                    <h4 className="font-medium">
                      {strategies.find(s => s.id === selectedStrategy)?.name || 'Stratégie sélectionnée'}
                    </h4>
                    <p className="text-sm text-muted-foreground">
                      {strategies.find(s => s.id === selectedStrategy)?.description}
                    </p>
                    {result && (
                      <div className="mt-2 flex flex-wrap gap-2">
                        {Object.entries(result.parameters).map(([key, value]) => (
                          <Badge key={key} variant="outline">
                            {key}: {value}
                          </Badge>
                        ))}
                      </div>
                    )}
                  </div>
                  <div className="text-right">
                    <p className="text-lg font-semibold tabular-nums text-teal-600">
                      {performance.total_return_pct >= 0 ? '+' : ''}
                      {performance.total_return_pct.toFixed(2)}%
                    </p>
                    <p className="text-xs text-muted-foreground">Rendement</p>
                  </div>
                </div>

                {result && (
                  <div className="p-4 border border-border/50 rounded-xl">
                    <h4 className="font-medium mb-2">Période de test</h4>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <p className="text-muted-foreground">Début</p>
                        <p className="font-medium">{result.period.start}</p>
                      </div>
                      <div>
                        <p className="text-muted-foreground">Fin</p>
                        <p className="font-medium">{result.period.end}</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
