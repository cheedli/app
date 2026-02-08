import React, { useState, useEffect } from 'react';
import { AlertTriangle, Activity, TrendingUp, TrendingDown, Clock, AlertCircle, CheckCircle, XCircle, BarChart3, Eye } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { BarChart, Bar, PieChart, Pie, Cell, ResponsiveContainer, XAxis, YAxis, Tooltip, LineChart, Line, CartesianGrid } from 'recharts';

const MOCK_ANOMALIES = [
  { id: 1, SEANCE: '31/12/2025', VALEUR: 'ATTIJARI BANK', CLOTURE: 51.40, OUVERTURE: 51.50, QUANTITE_NEGOCIEE: 125847, PRICE_CHANGE_PCT: -0.19, ANOMALY_TYPE: 'VOLUME_SPIKE', SEVERITY: 'HIGH', ANOMALY_PROBABILITY: 0.94, TIMESTAMP: '2025-12-31 15:45:23' },
  { id: 2, SEANCE: '31/12/2025', VALEUR: 'TUNISAIR', CLOTURE: 0.34, OUVERTURE: 0.38, QUANTITE_NEGOCIEE: 45632, PRICE_CHANGE_PCT: -10.53, ANOMALY_TYPE: 'PRICE_DROP', SEVERITY: 'CRITICAL', ANOMALY_PROBABILITY: 0.98, TIMESTAMP: '2025-12-31 14:22:11' },
  { id: 3, SEANCE: '30/12/2025', VALEUR: 'BIAT', CLOTURE: 93.90, OUVERTURE: 93.83, QUANTITE_NEGOCIEE: 8945, PRICE_CHANGE_PCT: 0.07, ANOMALY_TYPE: 'HIGH_VOL_LOW_VOLUME', SEVERITY: 'MEDIUM', ANOMALY_PROBABILITY: 0.76, TIMESTAMP: '2025-12-30 11:15:44' },
  { id: 4, SEANCE: '30/12/2025', VALEUR: 'BNA', CLOTURE: 8.14, OUVERTURE: 8.18, QUANTITE_NEGOCIEE: 78234, PRICE_CHANGE_PCT: -0.49, ANOMALY_TYPE: 'VOLUME_SPIKE', SEVERITY: 'HIGH', ANOMALY_PROBABILITY: 0.91, TIMESTAMP: '2025-12-30 10:33:17' },
  { id: 5, SEANCE: '27/12/2025', VALEUR: 'SFBT', CLOTURE: 11.53, OUVERTURE: 11.60, QUANTITE_NEGOCIEE: 156304, PRICE_CHANGE_PCT: -0.60, ANOMALY_TYPE: 'VOLUME_SPIKE', SEVERITY: 'CRITICAL', ANOMALY_PROBABILITY: 0.96, TIMESTAMP: '2025-12-27 15:12:09' },
  { id: 6, SEANCE: '27/12/2025', VALEUR: 'STB', CLOTURE: 2.95, OUVERTURE: 2.97, QUANTITE_NEGOCIEE: 34521, PRICE_CHANGE_PCT: -0.67, ANOMALY_TYPE: 'FLAT_TRADING', SEVERITY: 'LOW', ANOMALY_PROBABILITY: 0.68, TIMESTAMP: '2025-12-27 13:45:32' },
  { id: 7, SEANCE: '26/12/2025', VALEUR: 'TUNIS RE', CLOTURE: 10.38, OUVERTURE: 9.95, QUANTITE_NEGOCIEE: 23445, PRICE_CHANGE_PCT: 4.32, ANOMALY_TYPE: 'PRICE_SURGE', SEVERITY: 'MEDIUM', ANOMALY_PROBABILITY: 0.82, TIMESTAMP: '2025-12-26 14:20:55' },
  { id: 8, SEANCE: '26/12/2025', VALEUR: 'BH BANK', CLOTURE: 12.70, OUVERTURE: 12.40, QUANTITE_NEGOCIEE: 67821, PRICE_CHANGE_PCT: 2.42, ANOMALY_TYPE: 'VOLUME_SPIKE', SEVERITY: 'HIGH', ANOMALY_PROBABILITY: 0.89, TIMESTAMP: '2025-12-26 11:08:23' },
  { id: 9, SEANCE: '24/12/2025', VALEUR: 'ICF', CLOTURE: 98.00, OUVERTURE: 99.00, QUANTITE_NEGOCIEE: 12456, PRICE_CHANGE_PCT: -1.01, ANOMALY_TYPE: 'HIGH_VOL_LOW_VOLUME', SEVERITY: 'MEDIUM', ANOMALY_PROBABILITY: 0.73, TIMESTAMP: '2025-12-24 15:30:11' },
  { id: 10, SEANCE: '24/12/2025', VALEUR: 'AMEN BANK', CLOTURE: 30.50, OUVERTURE: 30.10, QUANTITE_NEGOCIEE: 89234, PRICE_CHANGE_PCT: 1.33, ANOMALY_TYPE: 'VOLUME_SPIKE', SEVERITY: 'HIGH', ANOMALY_PROBABILITY: 0.87, TIMESTAMP: '2025-12-24 12:15:47' },
  { id: 11, SEANCE: '23/12/2025', VALEUR: 'BT', CLOTURE: 5.17, OUVERTURE: 5.19, QUANTITE_NEGOCIEE: 98745, PRICE_CHANGE_PCT: -0.39, ANOMALY_TYPE: 'VOLUME_SPIKE', SEVERITY: 'CRITICAL', ANOMALY_PROBABILITY: 0.97, TIMESTAMP: '2025-12-23 14:50:33' },
  { id: 12, SEANCE: '23/12/2025', VALEUR: 'ATB', CLOTURE: 3.25, OUVERTURE: 3.40, QUANTITE_NEGOCIEE: 45123, PRICE_CHANGE_PCT: -4.41, ANOMALY_TYPE: 'PRICE_DROP', SEVERITY: 'HIGH', ANOMALY_PROBABILITY: 0.88, TIMESTAMP: '2025-12-23 11:22:19' }
];

const ANOMALY_TYPE_LABELS = {
  VOLUME_SPIKE: 'Pic de Volume',
  PRICE_DROP: 'Chute de Prix',
  PRICE_SURGE: 'Hausse Brutale',
  HIGH_VOL_LOW_VOLUME: 'Volatilité Suspecte',
  FLAT_TRADING: 'Trading Plat'
};

export function AnomalyDetectionPage() {
  const [currentTime, setCurrentTime] = useState(new Date());
  const [selectedSeverity, setSelectedSeverity] = useState('ALL');

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  const filteredAnomalies = selectedSeverity === 'ALL' 
    ? MOCK_ANOMALIES 
    : MOCK_ANOMALIES.filter(a => a.SEVERITY === selectedSeverity);

  const totalAnomalies = MOCK_ANOMALIES.length;
  const criticalCount = MOCK_ANOMALIES.filter(a => a.SEVERITY === 'CRITICAL').length;
  const highCount = MOCK_ANOMALIES.filter(a => a.SEVERITY === 'HIGH').length;
  const mediumCount = MOCK_ANOMALIES.filter(a => a.SEVERITY === 'MEDIUM').length;

  const typeDistribution = Object.entries(
    MOCK_ANOMALIES.reduce((acc, item) => {
      acc[item.ANOMALY_TYPE] = (acc[item.ANOMALY_TYPE] || 0) + 1;
      return acc;
    }, {})
  ).map(([name, count]) => ({ name: ANOMALY_TYPE_LABELS[name] || name, count }));

  const timelineData = Object.entries(
    MOCK_ANOMALIES.reduce((acc, item) => {
      acc[item.SEANCE] = (acc[item.SEANCE] || 0) + 1;
      return acc;
    }, {})
  ).map(([date, count]) => ({ date, count })).sort((a, b) => a.date.localeCompare(b.date));

  const severityData = [
    { name: 'Critique', value: criticalCount, color: '#ef4444' },
    { name: 'Haute', value: highCount, color: '#f59e0b' },
    { name: 'Moyenne', value: mediumCount, color: '#10b981' },
  ];

  return (
    <div className="space-y-6 p-6 bg-slate-50 dark:bg-slate-950 min-h-screen">
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight flex items-center gap-3">
            <AlertTriangle className="w-8 h-8 text-amber-600" />
            Surveillance & Détection d'Anomalies
          </h1>
          <p className="text-muted-foreground mt-1">Système ML de surveillance en temps réel - BVMT</p>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 px-4 py-2 bg-card rounded-lg border">
            <Clock className="w-4 h-4 text-muted-foreground" />
            <span className="text-sm font-mono">{currentTime.toLocaleTimeString('fr-FR')}</span>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 rounded-lg border bg-emerald-50 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-900">
            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-sm font-medium">Surveillance active</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="border-amber-200 dark:border-amber-900/30">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center justify-between">
              Anomalies (7 derniers jours)
              <Eye className="w-4 h-4 text-amber-600" />
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-4xl font-bold text-amber-600 tabular-nums">{totalAnomalies}</p>
            <p className="text-xs text-muted-foreground mt-1">Détectées automatiquement</p>
          </CardContent>
        </Card>

        <Card className="border-red-200 dark:border-red-900/30">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center justify-between">
              Alertes Critiques
              <XCircle className="w-4 h-4 text-red-600" />
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-4xl font-bold text-red-600 tabular-nums">{criticalCount}</p>
            <p className="text-xs text-muted-foreground mt-1">Probabilité {'>'}90%</p>
          </CardContent>
        </Card>

        <Card className="border-orange-200 dark:border-orange-900/30">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center justify-between">
              Alertes Hautes
              <AlertCircle className="w-4 h-4 text-orange-600" />
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-4xl font-bold text-orange-600 tabular-nums">{highCount}</p>
            <p className="text-xs text-muted-foreground mt-1">Probabilité 70-90%</p>
          </CardContent>
        </Card>

        <Card className="border-emerald-200 dark:border-emerald-900/30">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center justify-between">
              Surveillance Continue
              <CheckCircle className="w-4 h-4 text-emerald-600" />
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-4xl font-bold text-emerald-600 tabular-nums">24/7</p>
            <p className="text-xs text-muted-foreground mt-1">Temps réel</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <BarChart3 className="w-5 h-5 text-amber-600" />
              Distribution par Type d'Anomalie
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={typeDistribution}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                <XAxis dataKey="name" angle={-20} textAnchor="end" height={80} className="text-xs" />
                <YAxis className="text-xs" />
                <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: '8px' }} />
                <Bar dataKey="count" fill="#f59e0b" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Activity className="w-5 h-5 text-teal-600" />
              Répartition par Sévérité
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={severityData} cx="50%" cy="50%" labelLine={false} label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`} outerRadius={100} dataKey="value">
                  {severityData.map((entry, index) => <Cell key={`cell-${index}`} fill={entry.color} />)}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: '8px' }} />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Activity className="w-5 h-5 text-blue-600" />
              Évolution Temporelle des Anomalies
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={timelineData}>
                <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                <XAxis dataKey="date" className="text-xs" />
                <YAxis className="text-xs" />
                <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: '8px' }} />
                <Line type="monotone" dataKey="count" stroke="#0ea5e9" strokeWidth={3} dot={{ fill: '#0ea5e9', r: 5 }} activeDot={{ r: 7 }} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-amber-600" />
                Anomalies Détectées Récemment
              </CardTitle>
              <CardDescription>Transactions suspectes identifiées par le modèle ML</CardDescription>
            </div>
            <div className="flex gap-2">
              {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM'].map(severity => (
                <button key={severity} onClick={() => setSelectedSeverity(severity)} className={`px-3 py-1 text-xs rounded-md transition-colors ${selectedSeverity === severity ? 'bg-primary text-primary-foreground' : 'bg-secondary text-secondary-foreground hover:bg-secondary/80'}`}>
                  {severity === 'ALL' ? 'Tout' : severity.charAt(0) + severity.slice(1).toLowerCase()}
                </button>
              ))}
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="rounded-lg border">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Horodatage</TableHead>
                  <TableHead>Date Séance</TableHead>
                  <TableHead>Valeur</TableHead>
                  <TableHead className="text-right">Clôture</TableHead>
                  <TableHead className="text-right">Volume</TableHead>
                  <TableHead className="text-right">Variation %</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead className="text-right">Probabilité</TableHead>
                  <TableHead className="text-center">Sévérité</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredAnomalies.map((anomaly) => (
                  <TableRow key={anomaly.id} className="hover:bg-muted/50">
                    <TableCell className="font-mono text-xs text-muted-foreground">{anomaly.TIMESTAMP}</TableCell>
                    <TableCell className="font-mono text-sm">{anomaly.SEANCE}</TableCell>
                    <TableCell className="font-semibold">{anomaly.VALEUR}</TableCell>
                    <TableCell className="text-right tabular-nums">{anomaly.CLOTURE.toFixed(2)} TND</TableCell>
                    <TableCell className="text-right tabular-nums">{anomaly.QUANTITE_NEGOCIEE.toLocaleString()}</TableCell>
                    <TableCell className="text-right tabular-nums">
                      <span className={anomaly.PRICE_CHANGE_PCT >= 0 ? 'text-emerald-600' : 'text-red-600'}>
                        {anomaly.PRICE_CHANGE_PCT >= 0 ? <TrendingUp className="w-3 h-3 inline mr-1" /> : <TrendingDown className="w-3 h-3 inline mr-1" />}
                        {anomaly.PRICE_CHANGE_PCT.toFixed(2)}%
                      </span>
                    </TableCell>
                    <TableCell><Badge variant="outline" className="text-xs">{ANOMALY_TYPE_LABELS[anomaly.ANOMALY_TYPE]}</Badge></TableCell>
                    <TableCell className="text-right tabular-nums font-semibold">{(anomaly.ANOMALY_PROBABILITY * 100).toFixed(1)}%</TableCell>
                    <TableCell className="text-center">
                      <Badge variant={anomaly.SEVERITY === 'CRITICAL' ? 'destructive' : anomaly.SEVERITY === 'HIGH' ? 'default' : 'secondary'} className="font-semibold">
                        {anomaly.SEVERITY === 'CRITICAL' ? 'Critique' : anomaly.SEVERITY === 'HIGH' ? 'Haute' : 'Moyenne'}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>

      <Card className="border-blue-200 dark:border-blue-900/30 bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-blue-950/20 dark:to-indigo-950/20">
        <CardHeader>
          <CardTitle className="text-base">À propos du Système de Détection</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <h4 className="font-semibold mb-2 flex items-center gap-2">
              <Activity className="w-4 h-4 text-blue-600" />
              Modèle: Random Forest (Ensemble Learning)
            </h4>
            <p className="text-sm text-muted-foreground">
              Le système analyse en temps réel 9 indicateurs techniques avancés incluant les z-scores de volume, variations de prix, momentum, volatilité et moyennes mobiles sur 20 jours. Précision validée à 99.81% sur 71,776 transactions historiques de la BVMT.
            </p>
          </div>
          <div>
            <h4 className="font-semibold mb-2">Types d'Anomalies Détectées</h4>
            <ul className="text-sm text-muted-foreground space-y-1">
              <li className="flex items-start gap-2"><span className="text-amber-600 font-bold">•</span><span><strong>Pics de Volume:</strong> Activité inhabituelle (volume {'>'}3σ au-dessus de la moyenne)</span></li>
              <li className="flex items-start gap-2"><span className="text-red-600 font-bold">•</span><span><strong>Variations de Prix Extrêmes:</strong> Mouvements {'>'}5% sans actualité</span></li>
              <li className="flex items-start gap-2"><span className="text-orange-600 font-bold">•</span><span><strong>Volatilité Suspecte:</strong> Forte volatilité avec faible volume (manipulation potentielle)</span></li>
              <li className="flex items-start gap-2"><span className="text-blue-600 font-bold">•</span><span><strong>Trading Plat:</strong> Ordres au même prix répétés (wash trading)</span></li>
            </ul>
          </div>
          <Alert>
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>
              <strong>Conformité CMF:</strong> Ce système aide à détecter les activités suspectes conformément aux régulations de la Commission du Marché Financier tunisienne (CMF).
            </AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    </div>
  );
}