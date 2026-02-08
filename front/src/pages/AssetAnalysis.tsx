import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { 
  TrendingUp, 
  AlertTriangle, 
  Brain, 
  Newspaper,
  BarChart3,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Slider } from '@/components/ui/slider';
import { LineChart } from '@/components/charts/LineChart';
import { ChangeBadge } from '@/components/ui-custom/ChangeBadge';
import { LiquidityBadge } from '@/components/ui-custom/LiquidityBadge';
import { SentimentBadge } from '@/components/ui-custom/SentimentBadge';
import { SeverityBadge } from '@/components/ui-custom/SeverityBadge';
import { RecommendationBadge } from '@/components/ui-custom/RecommendationBadge';
import { stocks, forecastData, newsArticles, anomalyEvents, decision } from '@/data/mockData';
import { cn, formatNumber, formatCurrency } from '@/lib/utils';

export function AssetAnalysis() {
  const [searchParams] = useSearchParams();
  const ticker = searchParams.get('ticker') || 'BIAT';
  const stock = stocks.find(s => s.ticker === ticker) || stocks[0];
  
  const [riskAppetite, setRiskAppetite] = useState(50);
  const [timeHorizon, setTimeHorizon] = useState(30);

  // Filter data for this stock
  const stockNews = newsArticles.filter(n => n.tickers.includes(ticker));
  const stockAnomalies = anomalyEvents.filter(a => a.ticker === ticker);

  // Generate chart data
  const chartData = stock.sparkline.map((v, i) => ({
    date: `J-${stock.sparkline.length - i}`,
    value: v,
  }));

  // Forecast chart data
  const forecastChartData = [
    ...chartData.slice(-5),
    ...forecastData.map((f) => ({
      date: f.day,
      value: f.predictedClose,
      upper: f.upperBound,
      lower: f.lowerBound,
    })),
  ];

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-light tracking-tight">{stock.ticker}</h1>
            <LiquidityBadge level={stock.liquidity} />
          </div>
          <p className="text-muted-foreground mt-1">{stock.name}</p>
        </div>
        
        <div className="flex items-center gap-6">
          <div className="text-right">
            <p className="text-3xl font-semibold tabular-nums">
              {formatNumber(stock.lastPrice, 2)} TND
            </p>
            <div className="flex items-center justify-end gap-2 mt-1">
              <ChangeBadge value={stock.changePercent} />
              <span className="text-sm text-muted-foreground">
                {formatCurrency(stock.change, 2)}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase tracking-wide">Bid</p>
          <p className="text-lg font-medium tabular-nums">{formatNumber(stock.bid, 2)}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase tracking-wide">Ask</p>
          <p className="text-lg font-medium tabular-nums">{formatNumber(stock.ask, 2)}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase tracking-wide">Spread</p>
          <p className="text-lg font-medium tabular-nums">{formatNumber(stock.spread, 2)}%</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase tracking-wide">Volume</p>
          <p className="text-lg font-medium tabular-nums">{(stock.volume / 1000).toFixed(0)}K</p>
        </Card>
      </div>

      {/* Main Tabs */}
      <Tabs defaultValue="chart" className="w-full">
        <TabsList className="grid w-full grid-cols-5 lg:w-auto lg:inline-flex">
          <TabsTrigger value="chart" className="gap-2">
            <BarChart3 className="w-4 h-4" />
            <span className="hidden sm:inline">Graphique</span>
          </TabsTrigger>
          <TabsTrigger value="forecast" className="gap-2">
            <TrendingUp className="w-4 h-4" />
            <span className="hidden sm:inline">Prévisions</span>
          </TabsTrigger>
          <TabsTrigger value="sentiment" className="gap-2">
            <Newspaper className="w-4 h-4" />
            <span className="hidden sm:inline">Sentiment</span>
          </TabsTrigger>
          <TabsTrigger value="anomalies" className="gap-2">
            <AlertTriangle className="w-4 h-4" />
            <span className="hidden sm:inline">Anomalies</span>
          </TabsTrigger>
          <TabsTrigger value="decision" className="gap-2">
            <Brain className="w-4 h-4" />
            <span className="hidden sm:inline">Décision</span>
          </TabsTrigger>
        </TabsList>

        {/* Chart Tab */}
        <TabsContent value="chart" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Historique des prix</CardTitle>
              <CardDescription>
                Évolution du cours sur les 7 derniers jours
              </CardDescription>
            </CardHeader>
            <CardContent>
              <LineChart
                data={chartData}
                height={400}
                strokeColor={stock.changePercent >= 0 ? '#2F8E92' : '#D14E5A'}
                showArea
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Forecast Tab */}
        <TabsContent value="forecast" className="mt-6 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Prévision sur 5 jours</CardTitle>
              <CardDescription>
                Prédiction du prix de clôture avec intervalles de confiance
              </CardDescription>
            </CardHeader>
            <CardContent>
              <LineChart
                data={forecastChartData}
                height={350}
                strokeColor="#2F8E92"
                showArea
              />
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
            {forecastData.map((day) => (
              <Card key={day.day} className="p-4">
                <p className="text-sm text-muted-foreground">{day.day}</p>
                <p className="text-xl font-semibold tabular-nums mt-1">
                  {formatNumber(day.predictedClose, 2)}
                </p>
                <div className="flex items-center gap-2 mt-2">
                  <Badge variant="secondary" className="text-xs">
                    {day.confidence}% confiance
                  </Badge>
                </div>
                <p className="text-xs text-muted-foreground mt-2">
                  Vol: {(day.predictedVolume / 1000000).toFixed(2)}M
                </p>
              </Card>
            ))}
          </div>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Métriques du modèle</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div>
                  <p className="text-xs text-muted-foreground">RMSE</p>
                  <p className="text-lg font-medium tabular-nums">12.4</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">MAE</p>
                  <p className="text-lg font-medium tabular-nums">8.7</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Précision directionnelle</p>
                  <p className="text-lg font-medium tabular-nums">62%</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Dernière mise à jour</p>
                  <p className="text-lg font-medium">Aujourd'hui</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Sentiment Tab */}
        <TabsContent value="sentiment" className="mt-6 space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle>Actualités récentes</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {stockNews.length > 0 ? (
                    stockNews.map((news) => (
                      <div 
                        key={news.id} 
                        className="flex items-start justify-between p-4 bg-secondary/50 rounded-xl"
                      >
                        <div className="flex-1">
                          <h4 className="font-medium">{news.title}</h4>
                          <p className="text-sm text-muted-foreground mt-1">
                            {news.summary}
                          </p>
                          <div className="flex items-center gap-3 mt-2">
                            <span className="text-xs text-muted-foreground">
                              {news.source}
                            </span>
                            <span className="text-xs text-muted-foreground">
                              {new Date(news.date).toLocaleDateString('fr-FR')}
                            </span>
                          </div>
                        </div>
                        <SentimentBadge sentiment={news.sentiment} />
                      </div>
                    ))
                  ) : (
                    <p className="text-muted-foreground text-center py-8">
                      Aucune actualité récente pour cette valeur
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Score de sentiment</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-6">
                  <div className="inline-flex items-center justify-center w-24 h-24 rounded-full bg-teal-100 dark:bg-teal-900/30 mb-4">
                    <span className="text-3xl font-bold text-teal-700 dark:text-teal-300">
                      +0.72
                    </span>
                  </div>
                  <p className="text-muted-foreground">Sentiment positif</p>
                </div>
                <div className="space-y-3 mt-4">
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Positif</span>
                    <span className="text-sm font-medium">65%</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div className="bg-teal-500 h-2 rounded-full" style={{ width: '65%' }} />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Neutre</span>
                    <span className="text-sm font-medium">25%</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div className="bg-gray-400 h-2 rounded-full" style={{ width: '25%' }} />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Négatif</span>
                    <span className="text-sm font-medium">10%</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div className="bg-rose-500 h-2 rounded-full" style={{ width: '10%' }} />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* Anomalies Tab */}
        <TabsContent value="anomalies" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Événements détectés</CardTitle>
              <CardDescription>
                Anomalies et signaux de surveillance pour {stock.ticker}
              </CardDescription>
            </CardHeader>
            <CardContent>
              {stockAnomalies.length > 0 ? (
                <div className="space-y-4">
                  {stockAnomalies.map((anomaly) => (
                    <div 
                      key={anomaly.id}
                      className="flex items-start justify-between p-4 border border-border/50 rounded-xl"
                    >
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <SeverityBadge severity={anomaly.severity} />
                          <span className="text-xs text-muted-foreground">
                            {new Date(anomaly.timestamp).toLocaleString('fr-FR')}
                          </span>
                        </div>
                        <h4 className="font-medium mt-2">{anomaly.description}</h4>
                        <p className="text-sm text-muted-foreground mt-1">
                          Valeur: {anomaly.value} | Seuil: {anomaly.threshold}
                        </p>
                        <div className="mt-3 p-3 bg-secondary/50 rounded-lg">
                          <p className="text-sm">
                            <span className="font-medium">Action recommandée:</span>{' '}
                            {anomaly.recommendedAction}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-12">
                  <AlertTriangle className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground">Aucune anomalie détectée récemment</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Decision Tab */}
        <TabsContent value="decision" className="mt-6 space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle>Recommandation IA</CardTitle>
                <CardDescription>
                  Basée sur l'analyse technique, le sentiment et la liquidité
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between mb-6">
                  <div>
                    <RecommendationBadge 
                      recommendation={decision.recommendation} 
                      size="lg"
                    />
                    <p className="text-sm text-muted-foreground mt-2">
                      Confiance: {decision.confidence}%
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-3xl font-bold tabular-nums">{decision.confidence}%</p>
                    <p className="text-sm text-muted-foreground">Score de confiance</p>
                  </div>
                </div>

                <div className="p-4 bg-secondary/50 rounded-xl">
                  <h4 className="font-medium mb-2">Explication</h4>
                  <p className="text-sm text-muted-foreground">{decision.rationale}</p>
                </div>

                <div className="mt-6">
                  <h4 className="font-medium mb-4">Facteurs clés</h4>
                  <div className="space-y-3">
                    {decision.keyDrivers.map((driver, index) => (
                      <div key={index}>
                        <div className="flex items-center justify-between mb-1">
                          <span className="text-sm">{driver.factor}</span>
                          <span className="text-sm font-medium">
                            {(driver.weight * 100).toFixed(0)}%
                          </span>
                        </div>
                        <div className="w-full bg-secondary rounded-full h-2">
                          <div 
                            className={cn(
                              "h-2 rounded-full transition-all",
                              driver.contribution > 0 ? "bg-teal-500" : "bg-rose-500"
                            )}
                            style={{ width: `${driver.weight * 100}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Paramètres</CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <label className="text-sm font-medium mb-2 block">
                    Appétit pour le risque
                  </label>
                  <Slider
                    value={[riskAppetite]}
                    onValueChange={(v) => setRiskAppetite(v[0])}
                    max={100}
                    step={10}
                  />
                  <div className="flex justify-between text-xs text-muted-foreground mt-1">
                    <span>Conservateur</span>
                    <span>Agressif</span>
                  </div>
                </div>

                <div>
                  <label className="text-sm font-medium mb-2 block">
                    Horizon temporel (jours)
                  </label>
                  <Slider
                    value={[timeHorizon]}
                    onValueChange={(v) => setTimeHorizon(v[0])}
                    min={1}
                    max={90}
                    step={1}
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    {timeHorizon} jours
                  </p>
                </div>

                <div className="pt-4 border-t border-border/50">
                  <h4 className="text-sm font-medium mb-3">Guardrails</h4>
                  <div className="space-y-2">
                    {Object.entries(decision.guardrails).map(([key, value]) => (
                      <div key={key} className="flex items-center justify-between">
                        <span className="text-sm text-muted-foreground">
                          {key === 'liquidityCheck' && 'Liquidité suffisante'}
                          {key === 'confidenceCheck' && 'Confiance acceptable'}
                          {key === 'volatilityCheck' && 'Volatilité normale'}
                        </span>
                        <Badge 
                          variant={value ? 'default' : 'destructive'}
                          className="text-xs"
                        >
                          {value ? 'OK' : 'Alerte'}
                        </Badge>
                      </div>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
