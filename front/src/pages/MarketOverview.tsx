import { useState, useEffect } from 'react';
import { TrendingUp, TrendingDown, Activity, BarChart3, AlertTriangle, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { MarketTape } from '@/components/ui-custom/MarketTape';
import { MetricCard } from '@/components/ui-custom/MetricCard';
import { StockRow } from '@/components/ui-custom/StockRow';
import { ChangeBadge } from '@/components/ui-custom/ChangeBadge';
import { SentimentBadge } from '@/components/ui-custom/SentimentBadge';
import { LineChart } from '@/components/charts/LineChart';
import { tunindex as mockTunindex, stocks as mockStocks, marketTape as mockMarketTape, sentimentData } from '@/data/mockData';
import { formatNumber } from '@/lib/utils';
// import { apiClient } from '@/services/api';
import { getTunindex, getLatestPrices, getMarketSummary } from '@/services/marketDataApi';
import type { Stock, MarketIndex } from '@/types';

export function MarketOverview() {
  const FORCE_MOCK_MARKET_DATA = true;
  const [selectedStock, setSelectedStock] = useState<Stock>(mockStocks[0]);
  const [stocks, setStocks] = useState<Stock[]>(mockStocks);
  const [tunindex, setTunindex] = useState<MarketIndex>(mockTunindex);
  const [marketTape, setMarketTape] = useState(mockMarketTape);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const hashString = (value: string) => {
    let hash = 0;
    for (let i = 0; i < value.length; i += 1) {
      hash = (hash * 31 + value.charCodeAt(i)) >>> 0;
    }
    return hash;
  };

  const generateSparkline = (base: number, changePercent: number, key: string, points = 12) => {
    if (!Number.isFinite(base) || base <= 0) return [0];
    const hash = hashString(key || 'seed');
    const phase = (hash % 360) * (Math.PI / 180);
    const volatility = Math.max(Math.abs(changePercent) / 100, 0.006);
    const amplitude = Math.max(base * 0.004, base * volatility * (0.6 + (hash % 40) / 100));
    const trend = base * (changePercent / 100) * 0.4;

    const series = Array.from({ length: points }, (_, i) => {
      const t = i / (points - 1);
      const wave = Math.sin(t * Math.PI * 2.5 + phase) * amplitude;
      const drift = (t - 0.5) * trend;
      const value = base + wave + drift;
      return Number(Math.max(value, 0.01).toFixed(2));
    });

    series[series.length - 1] = Number(base.toFixed(2));
    return series;
  };

  // Fetch market data from API
  useEffect(() => {
    async function fetchMarketData() {
      try {
        setIsLoading(true);
        setError(null);

        if (FORCE_MOCK_MARKET_DATA) {
          const enrichedStocks = mockStocks.map((stock) => ({
            ...stock,
            sparkline: generateSparkline(stock.lastPrice, stock.changePercent, stock.ticker),
          }));
          setStocks(enrichedStocks);
          setSelectedStock(enrichedStocks[0]);
          setTunindex(mockTunindex);
          setMarketTape(mockMarketTape);
          setError('Backend désactivé: données de démonstration');
          setIsLoading(false);
          return;
        }

        // Fetch real market data
        const [tunindexData, latestPrices, summary] = await Promise.all([
          getTunindex(),
          getLatestPrices(50),
          getMarketSummary()
        ]);

        // Transform real stock data to frontend format
        const transformedStocks: Stock[] = latestPrices.map((stock) => ({
          ticker: stock.code,
          name: stock.name,
          sector: stock.group || 'Unknown',
          lastPrice: stock.close,
          change: stock.change,
          changePercent: stock.change_pct,
          volume: stock.volume,
          bid: stock.low,
          ask: stock.high,
          spread: stock.high - stock.low,
          liquidity: stock.volume > 1000 ? 'high' : stock.volume > 100 ? 'medium' : 'low',
          sparkline: generateSparkline(stock.close, stock.change_pct, stock.code),
        }));

        setStocks(transformedStocks);

        // Set first stock as selected
        if (transformedStocks.length > 0) {
          setSelectedStock(transformedStocks[0]);
        }

        // Update market tape
        const tape = transformedStocks.slice(0, 10).map(stock => ({
          ticker: stock.ticker,
          price: stock.lastPrice,
          change: stock.changePercent,
        }));
        setMarketTape(tape);

        // Update TUNINDEX with real data
        setTunindex({
          name: 'TUNINDEX',
          value: tunindexData.value,
          change: tunindexData.change,
          changePercent: tunindexData.change_pct,
          advanceDecline: {
            advancing: summary.advancing,
            declining: summary.declining,
            unchanged: summary.unchanged,
          },
          high: tunindexData.value + Math.abs(tunindexData.change),
          low: tunindexData.value - Math.abs(tunindexData.change),
          volume: summary.total_volume,
          marketCap: summary.total_capital,
          timestamp: tunindexData.date,
        });

        setIsLoading(false);
      } catch (err) {
        console.error('Failed to fetch market data:', err);
        setError(err instanceof Error ? err.message : 'Failed to fetch market data');

        // Fallback to mock data on error
        setStocks(mockStocks);
        setSelectedStock(mockStocks[0]);
        setIsLoading(false);
      }
    }

    fetchMarketData();

    // Refresh data every 15 seconds
    const interval = setInterval(fetchMarketData, 15000);

    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Sort stocks for different categories
  const topGainers = [...stocks].sort((a, b) => b.changePercent - a.changePercent).slice(0, 3);
  const topLosers = [...stocks].sort((a, b) => a.changePercent - b.changePercent).slice(0, 3);
  const mostActive = [...stocks].sort((a, b) => b.volume - a.volume).slice(0, 3);

  // Show loading state
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <Loader2 className="w-12 h-12 animate-spin text-teal-600 mx-auto mb-4" />
          <p className="text-muted-foreground">Chargement des données du marché...</p>
        </div>
      </div>
    );
  }

  // Show error state with fallback to mock data
  if (error && stocks.length === 0) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center max-w-md">
          <AlertTriangle className="w-12 h-12 text-amber-600 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">Erreur de chargement</h2>
          <p className="text-muted-foreground mb-4">{error}</p>
          <p className="text-sm text-muted-foreground">
            Vérifiez que le serveur backend est démarré sur http://localhost:8000
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header Section */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">Vue d'ensemble du marché</h1>
          <p className="text-muted-foreground mt-1">
            Bourse des Valeurs Mobilières de Tunis — {new Date().toLocaleDateString('fr-FR', { 
              weekday: 'long', 
              year: 'numeric', 
              month: 'long', 
              day: 'numeric' 
            })}
          </p>
        </div>
        
        {/* TUNINDEX Card */}
        <Card className="w-full lg:w-auto">
          <CardContent className="flex items-center gap-6 py-4">
            <div>
              <p className="text-sm text-muted-foreground">TUNINDEX</p>
              <p className="text-2xl font-semibold tabular-nums">
                {formatNumber(tunindex.value, 2)}
              </p>
            </div>
            <ChangeBadge value={tunindex.changePercent} size="lg" />
            <div className="hidden sm:block text-right">
              <p className="text-xs text-muted-foreground">Volume</p>
              <p className="text-sm tabular-nums">{(tunindex.volume / 1000000).toFixed(2)}M</p>
            </div>
            <div className="hidden sm:block">
              <div className="flex items-center gap-2 text-xs">
                <span className="text-teal-600 dark:text-teal-400">{tunindex.advanceDecline.advancing}</span>
                <span className="text-muted-foreground">/</span>
                <span className="text-rose-600 dark:text-rose-400">{tunindex.advanceDecline.declining}</span>
              </div>
              <p className="text-xs text-muted-foreground">Hausses/Baisses</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Market Tape */}
      <MarketTape items={marketTape} />

      {/* Key Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Valeurs en hausse"
          value={tunindex.advanceDecline.advancing}
          icon={<TrendingUp className="w-5 h-5 text-teal-600" />}
        />
        <MetricCard
          title="Valeurs en baisse"
          value={tunindex.advanceDecline.declining}
          icon={<TrendingDown className="w-5 h-5 text-rose-600" />}
        />
        <MetricCard
          title="Volume total"
          value={tunindex.volume}
          format="number"
          subtitle="actions échangées"
          icon={<Activity className="w-5 h-5 text-blue-600" />}
        />
        <MetricCard
          title="Sentiment global"
          value={0.34}
          format="percent"
          change={12.5}
          icon={<BarChart3 className="w-5 h-5 text-amber-600" />}
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Stock List */}
        <Card className="lg:col-span-1">
          <CardHeader>
            <CardTitle className="text-lg font-medium">Valeurs du marché</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <div className="max-h-[500px] overflow-y-auto scrollbar-thin">
              {stocks.length > 0 ? (
                stocks.map((stock) => (
                  <StockRow
                    key={stock.ticker}
                    stock={stock}
                    isSelected={selectedStock.ticker === stock.ticker}
                    onClick={() => setSelectedStock(stock)}
                    className="mx-2"
                  />
                ))
              ) : (
                <div className="p-8 text-center text-muted-foreground">
                  <p>Aucune donnée disponible</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Center/Right Column: Chart and Details */}
        <div className="lg:col-span-2 space-y-6">
          {/* Main Chart */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle className="text-lg font-medium">
                  {selectedStock.ticker} — {selectedStock.name}
                </CardTitle>
                <div className="flex items-center gap-3 mt-1">
                  <span className="text-2xl font-semibold tabular-nums">
                    {formatNumber(selectedStock.lastPrice, 2)} USD
                  </span>
                  <ChangeBadge value={selectedStock.changePercent} />
                </div>
              </div>
              <div className="text-right text-sm">
                <p className="text-muted-foreground">Volume</p>
                <p className="tabular-nums font-medium">
                  {selectedStock.volume > 0
                    ? `${(selectedStock.volume / 1000).toFixed(0)}K`
                    : 'N/A'}
                </p>
              </div>
            </CardHeader>
            <CardContent>
              <LineChart
                data={selectedStock.sparkline.map((v, i) => ({
                  date: `J-${selectedStock.sparkline.length - i}`,
                  value: v
                }))}
                height={300}
                strokeColor={selectedStock.changePercent >= 0 ? '#2F8E92' : '#D14E5A'}
                showArea
              />
            </CardContent>
          </Card>

          {/* Top Lists */}
          <Tabs defaultValue="gainers" className="w-full">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="gainers">Top Gainers</TabsTrigger>
              <TabsTrigger value="losers">Top Losers</TabsTrigger>
              <TabsTrigger value="active">Plus actifs</TabsTrigger>
            </TabsList>
            
            <TabsContent value="gainers" className="mt-4">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {topGainers.map((stock) => (
                  <Card key={stock.ticker} className="p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-semibold">{stock.ticker}</p>
                        <p className="text-xs text-muted-foreground truncate max-w-[120px]">
                          {stock.name}
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="tabular-nums">{formatNumber(stock.lastPrice, 2)}</p>
                        <ChangeBadge value={stock.changePercent} size="sm" />
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            </TabsContent>
            
            <TabsContent value="losers" className="mt-4">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {topLosers.map((stock) => (
                  <Card key={stock.ticker} className="p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-semibold">{stock.ticker}</p>
                        <p className="text-xs text-muted-foreground truncate max-w-[120px]">
                          {stock.name}
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="tabular-nums">{formatNumber(stock.lastPrice, 2)}</p>
                        <ChangeBadge value={stock.changePercent} size="sm" />
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            </TabsContent>
            
            <TabsContent value="active" className="mt-4">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {mostActive.map((stock) => (
                  <Card key={stock.ticker} className="p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-semibold">{stock.ticker}</p>
                        <p className="text-xs text-muted-foreground truncate max-w-[120px]">
                          {stock.name}
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="tabular-nums">{(stock.volume / 1000).toFixed(0)}K</p>
                        <p className="text-xs text-muted-foreground">volume</p>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </div>

      {/* Bottom Section: Sentiment & Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Sentiment Chart */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-medium">Évolution du sentiment</CardTitle>
          </CardHeader>
          <CardContent>
            <LineChart
              data={sentimentData.map(d => ({ 
                date: d.date, 
                value: d.overall * 100 
              }))}
              height={200}
              strokeColor="#2F8E92"
              yAxisFormatter={(v) => `${v.toFixed(0)}%`}
            />
            <div className="flex items-center justify-center gap-6 mt-4">
              <SentimentBadge sentiment="positive" />
              <SentimentBadge sentiment="neutral" />
              <SentimentBadge sentiment="negative" />
            </div>
          </CardContent>
        </Card>

        {/* Alerts Preview */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg font-medium flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-500" />
              Alertes récentes
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 bg-rose-50 dark:bg-rose-900/20 rounded-xl">
                <div>
                  <p className="font-medium text-sm">Volume anormal sur ONE TECH</p>
                  <p className="text-xs text-muted-foreground">Il y a 15 minutes</p>
                </div>
                <ChangeBadge value={3.6} size="sm" />
              </div>
              <div className="flex items-center justify-between p-3 bg-amber-50 dark:bg-amber-900/20 rounded-xl">
                <div>
                  <p className="font-medium text-sm">Saut de prix sur ATTIJARI</p>
                  <p className="text-xs text-muted-foreground">Il y a 45 minutes</p>
                </div>
                <ChangeBadge value={2.05} size="sm" />
              </div>
              <div className="flex items-center justify-between p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl">
                <div>
                  <p className="font-medium text-sm">Changement de sentiment global</p>
                  <p className="text-xs text-muted-foreground">Il y a 2 heures</p>
                </div>
                <SentimentBadge sentiment="positive" size="sm" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
