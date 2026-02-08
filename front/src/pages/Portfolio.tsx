import { useState } from 'react';
import { 
  TrendingUp, 
  TrendingDown, 
  Download, 
  Share2, 
  Plus,
  RefreshCw,
  AlertTriangle
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { PieChart } from '@/components/charts/PieChart';
import { BarChart } from '@/components/charts/BarChart';
import { LineChart } from '@/components/charts/LineChart';
import { MetricCard } from '@/components/ui-custom/MetricCard';
import { LiquidityBadge } from '@/components/ui-custom/LiquidityBadge';
import { portfolio, backtestResults } from '@/data/mockData';
import { cn, formatCurrency } from '@/lib/utils';

export function PortfolioPage() {
  const [activeTab, setActiveTab] = useState('overview');

  // Allocation data for charts
  const sectorAllocation = Object.entries(portfolio.allocation.sector).map(
    ([name, value]) => ({ name, value })
  );

  const assetAllocation = Object.entries(portfolio.allocation.asset).map(
    ([name, value]) => ({ name, value })
  );

  // Performance data
  const performanceData = backtestResults.equityCurve.map(d => ({
    date: d.date,
    value: d.value,
  }));

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">Mon portefeuille</h1>
          <p className="text-muted-foreground mt-1">
            Vue d'ensemble et analyse de performance
          </p>
        </div>
        
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" className="gap-2">
            <Download className="w-4 h-4" />
            <span className="hidden sm:inline">Exporter</span>
          </Button>
          <Button variant="outline" size="sm" className="gap-2">
            <Share2 className="w-4 h-4" />
            <span className="hidden sm:inline">Partager</span>
          </Button>
          <Button size="sm" className="gap-2 bg-teal-600 hover:bg-teal-700">
            <Plus className="w-4 h-4" />
            <span className="hidden sm:inline">Ajouter</span>
          </Button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Valeur totale"
          value={portfolio.totalValue}
          format="currency"
          decimals={0}
          icon={<TrendingUp className="w-5 h-5 text-teal-600" />}
        />
        <MetricCard
          title="Profit/Perte"
          value={portfolio.totalPnl}
          format="currency"
          decimals={0}
          change={portfolio.totalPnlPercent}
          icon={portfolio.totalPnl >= 0 ? 
            <TrendingUp className="w-5 h-5 text-teal-600" /> : 
            <TrendingDown className="w-5 h-5 text-rose-600" />
          }
        />
        <MetricCard
          title="Ratio de Sharpe"
          value={portfolio.sharpeRatio}
          format="number"
          subtitle="Rendement ajusté au risque"
          icon={<RefreshCw className="w-5 h-5 text-blue-600" />}
        />
        <MetricCard
          title="Max Drawdown"
          value={portfolio.maxDrawdown}
          format="percent"
          subtitle="Perte maximale"
          icon={<AlertTriangle className="w-5 h-5 text-amber-600" />}
        />
      </div>

      {/* Main Content */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-4 lg:w-auto lg:inline-flex">
          <TabsTrigger value="overview">Vue d'ensemble</TabsTrigger>
          <TabsTrigger value="positions">Positions</TabsTrigger>
          <TabsTrigger value="allocation">Allocation</TabsTrigger>
          <TabsTrigger value="simulation">Simulation</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="mt-6 space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Performance Chart */}
            <Card>
              <CardHeader>
                <CardTitle>Performance historique</CardTitle>
                <CardDescription>
                  Évolution de la valeur du portefeuille
                </CardDescription>
              </CardHeader>
              <CardContent>
                <LineChart
                  data={performanceData}
                  height={300}
                  strokeColor="#2F8E92"
                  showArea
                  yAxisFormatter={(v) => `${(v / 1000).toFixed(0)}K`}
                />
              </CardContent>
            </Card>

            {/* Sector Allocation */}
            <Card>
              <CardHeader>
                <CardTitle>Répartition sectorielle</CardTitle>
              </CardHeader>
              <CardContent>
                <PieChart
                  data={sectorAllocation}
                  height={250}
                  showLegend
                />
              </CardContent>
            </Card>
          </div>

          {/* Suggestions */}
          <Card>
            <CardHeader>
              <CardTitle>Suggestions d'optimisation</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="p-4 bg-teal-50 dark:bg-teal-900/20 rounded-xl">
                  <h4 className="font-medium text-teal-700 dark:text-teal-300 mb-2">
                    Diversification
                  </h4>
                  <p className="text-sm text-muted-foreground">
                    Votre portefeuille est concentré à 45% dans le secteur bancaire. 
                    Envisagez d'ajouter des expositions technologiques.
                  </p>
                </div>
                <div className="p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl">
                  <h4 className="font-medium text-amber-700 dark:text-amber-300 mb-2">
                    Réduction du risque
                  </h4>
                  <p className="text-sm text-muted-foreground">
                    ONE TECH présente un score de risque élevé (65). 
                    Surveillez cette position de près.
                  </p>
                </div>
                <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl">
                  <h4 className="font-medium text-blue-700 dark:text-blue-300 mb-2">
                    Timing d'entrée
                  </h4>
                  <p className="text-sm text-muted-foreground">
                    Le signal IA suggère une opportunité d'achat sur CARTHAGE 
                    dans les prochains jours.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Positions Tab */}
        <TabsContent value="positions" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Positions détaillées</CardTitle>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Valeur</TableHead>
                    <TableHead>Quantité</TableHead>
                    <TableHead>Prix moyen</TableHead>
                    <TableHead>Dernier</TableHead>
                    <TableHead>Valeur</TableHead>
                    <TableHead>PnL</TableHead>
                    <TableHead>Risque</TableHead>
                    <TableHead>Liquidité</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {portfolio.positions.map((position) => (
                    <TableRow key={position.ticker}>
                      <TableCell>
                        <div>
                          <p className="font-medium">{position.ticker}</p>
                          <p className="text-xs text-muted-foreground">
                            {position.name}
                          </p>
                        </div>
                      </TableCell>
                      <TableCell className="tabular-nums">
                        {position.quantity}
                      </TableCell>
                      <TableCell className="tabular-nums">
                        {position.avgPrice.toFixed(2)}
                      </TableCell>
                      <TableCell className="tabular-nums">
                        {position.lastPrice.toFixed(2)}
                      </TableCell>
                      <TableCell className="tabular-nums">
                        {formatCurrency(position.marketValue, 0)}
                      </TableCell>
                      <TableCell>
                        <div className="flex flex-col">
                          <span className={cn(
                            "tabular-nums font-medium",
                            position.pnl >= 0 ? "text-teal-600" : "text-rose-600"
                          )}>
                            {formatCurrency(position.pnl, 0)}
                          </span>
                          <span className={cn(
                            "text-xs tabular-nums",
                            position.pnl >= 0 ? "text-teal-600" : "text-rose-600"
                          )}>
                            {position.pnlPercent >= 0 ? '+' : ''}{position.pnlPercent.toFixed(2)}%
                          </span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          <div className="w-16 bg-secondary rounded-full h-2">
                            <div 
                              className={cn(
                                "h-2 rounded-full",
                                position.riskScore > 60 ? "bg-rose-500" :
                                position.riskScore > 40 ? "bg-amber-500" : "bg-teal-500"
                              )}
                              style={{ width: `${position.riskScore}%` }}
                            />
                          </div>
                          <span className="text-xs tabular-nums">{position.riskScore}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <LiquidityBadge 
                          level={
                            position.liquidityScore > 85 ? 'high' :
                            position.liquidityScore > 60 ? 'medium' : 'low'
                          } 
                          size="sm"
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Allocation Tab */}
        <TabsContent value="allocation" className="mt-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Par secteur</CardTitle>
              </CardHeader>
              <CardContent>
                <PieChart
                  data={sectorAllocation}
                  height={300}
                  showLegend
                />
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Par valeur</CardTitle>
              </CardHeader>
              <CardContent>
                <BarChart
                  data={assetAllocation}
                  height={300}
                  yAxisFormatter={(v) => `${v}%`}
                />
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        {/* Simulation Tab */}
        <TabsContent value="simulation" className="mt-6 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Résultats du backtest</CardTitle>
              <CardDescription>
                Stratégie: RSI Momentum | Période: 2023
              </CardDescription>
            </CardHeader>
            <CardContent>
              <LineChart
                data={performanceData}
                height={350}
                strokeColor="#2F8E92"
                showArea
                yAxisFormatter={(v) => `${(v / 1000).toFixed(0)}K`}
              />
            </CardContent>
          </Card>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Rendement total</p>
              <p className="text-2xl font-semibold tabular-nums text-teal-600">
                +{backtestResults.totalReturn}%
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Volatilité</p>
              <p className="text-2xl font-semibold tabular-nums">
                {backtestResults.volatility}%
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Win Rate</p>
              <p className="text-2xl font-semibold tabular-nums">
                {backtestResults.winRate}%
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-muted-foreground uppercase">Nombre de trades</p>
              <p className="text-2xl font-semibold tabular-nums">
                {backtestResults.trades}
              </p>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
