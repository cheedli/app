import { 
  Brain, 
  TrendingUp, 
  MessageSquare, 
  AlertTriangle, 
  Target,
  Droplets,
  CheckCircle,
  AlertCircle,
  XCircle,
  Play,
  RotateCcw
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { aiModels } from '@/data/mockData';
import { cn } from '@/lib/utils';

const modelIcons: Record<string, React.ElementType> = {
  forecast: TrendingUp,
  sentiment: MessageSquare,
  anomaly: AlertTriangle,
  decision: Target,
  liquidity: Droplets,
};

const statusIcons: Record<string, React.ElementType> = {
  active: CheckCircle,
  training: RotateCcw,
  inactive: XCircle,
};

const driftIcons: Record<string, React.ElementType> = {
  stable: CheckCircle,
  warning: AlertCircle,
  critical: XCircle,
};

export function AILab() {
  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">AI Lab</h1>
          <p className="text-muted-foreground mt-1">
            Transparence des modèles et évaluation des performances
          </p>
        </div>
        
        <Button className="gap-2 bg-teal-600 hover:bg-teal-700">
          <Play className="w-4 h-4" />
          <span>Lancer une expérience</span>
        </Button>
      </div>

      {/* Model Registry */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {aiModels.map((model) => {
          const Icon = modelIcons[model.type] || Brain;
          const StatusIcon = statusIcons[model.status];
          const DriftIcon = driftIcons[model.driftStatus];
          
          return (
            <Card key={model.id} className="relative overflow-hidden">
              <CardHeader className="pb-2">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div className={cn(
                      "p-2 rounded-xl",
                      model.type === 'forecast' && "bg-blue-100 dark:bg-blue-900/30",
                      model.type === 'sentiment' && "bg-purple-100 dark:bg-purple-900/30",
                      model.type === 'anomaly' && "bg-amber-100 dark:bg-amber-900/30",
                      model.type === 'decision' && "bg-teal-100 dark:bg-teal-900/30",
                      model.type === 'liquidity' && "bg-cyan-100 dark:bg-cyan-900/30",
                    )}>
                      <Icon className={cn(
                        "w-5 h-5",
                        model.type === 'forecast' && "text-blue-600",
                        model.type === 'sentiment' && "text-purple-600",
                        model.type === 'anomaly' && "text-amber-600",
                        model.type === 'decision' && "text-teal-600",
                        model.type === 'liquidity' && "text-cyan-600",
                      )} />
                    </div>
                    <div>
                      <CardTitle className="text-base">{model.name}</CardTitle>
                      <CardDescription className="text-xs">
                        {model.description}
                      </CardDescription>
                    </div>
                  </div>
                  <Badge 
                    variant={model.status === 'active' ? 'default' : 'secondary'}
                    className="text-xs"
                  >
                    <StatusIcon className="w-3 h-3 mr-1" />
                    {model.status === 'active' && 'Actif'}
                    {model.status === 'training' && 'Entraînement'}
                    {model.status === 'inactive' && 'Inactif'}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Metrics */}
                  <div className="grid grid-cols-2 gap-3">
                    {model.metrics.accuracy !== undefined && (
                      <div className="p-2 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">Précision</p>
                        <p className="text-lg font-semibold tabular-nums">
                          {model.metrics.accuracy}%
                        </p>
                      </div>
                    )}
                    {model.metrics.directionalAccuracy !== undefined && (
                      <div className="p-2 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">Précision directionnelle</p>
                        <p className="text-lg font-semibold tabular-nums">
                          {model.metrics.directionalAccuracy}%
                        </p>
                      </div>
                    )}
                    {model.metrics.rmse !== undefined && (
                      <div className="p-2 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">RMSE</p>
                        <p className="text-lg font-semibold tabular-nums">
                          {model.metrics.rmse}
                        </p>
                      </div>
                    )}
                    {model.metrics.f1Score !== undefined && (
                      <div className="p-2 bg-secondary/50 rounded-lg">
                        <p className="text-xs text-muted-foreground">F1 Score</p>
                        <p className="text-lg font-semibold tabular-nums">
                          {model.metrics.f1Score}
                        </p>
                      </div>
                    )}
                  </div>

                  {/* Info */}
                  <div className="flex items-center justify-between text-xs text-muted-foreground">
                    <span>Dernière mise à jour: {model.lastTrained}</span>
                    <span>{model.datasetCoverage}</span>
                  </div>

                  {/* Drift Status */}
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Drift</span>
                    <div className={cn(
                      "flex items-center gap-1 text-sm",
                      model.driftStatus === 'stable' && "text-teal-600",
                      model.driftStatus === 'warning' && "text-amber-600",
                      model.driftStatus === 'critical' && "text-rose-600",
                    )}>
                      <DriftIcon className="w-4 h-4" />
                      {model.driftStatus === 'stable' && 'Stable'}
                      {model.driftStatus === 'warning' && 'Attention'}
                      {model.driftStatus === 'critical' && 'Critique'}
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Experiments Section */}
      <Card>
        <CardHeader>
          <CardTitle>Expériences récentes</CardTitle>
          <CardDescription>
            Tests et comparaisons de modèles
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 border border-border/50 rounded-xl">
              <div>
                <h4 className="font-medium">Comparaison LSTM vs Transformer</h4>
                <p className="text-sm text-muted-foreground">
                  Prévision de prix sur 5 jours | BIAT, ATTIJARI
                </p>
              </div>
              <div className="flex items-center gap-4">
                <Badge variant="secondary">Terminé</Badge>
                <Button variant="ghost" size="sm">Voir les résultats</Button>
              </div>
            </div>
            
            <div className="flex items-center justify-between p-4 border border-border/50 rounded-xl">
              <div>
                <h4 className="font-medium">Test de robustesse sentiment</h4>
                <p className="text-sm text-muted-foreground">
                  Analyse multilingue FR/AR | Actualités tunisiennes
                </p>
              </div>
              <div className="flex items-center gap-4">
                <Badge>En cours</Badge>
                <Progress value={65} className="w-24" />
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Model Selection */}
      <Card>
        <CardHeader>
          <CardTitle>Sélection de modèles</CardTitle>
          <CardDescription>
            Choisissez les modèles à utiliser pour chaque tâche
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <div className="p-4 border border-border/50 rounded-xl">
              <p className="text-sm font-medium mb-2">Prévision de prix</p>
              <div className="flex flex-wrap gap-2">
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">ARIMA</Badge>
                <Badge className="bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300 cursor-pointer">LSTM</Badge>
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">Transformer</Badge>
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">N-BEATS</Badge>
              </div>
            </div>
            
            <div className="p-4 border border-border/50 rounded-xl">
              <p className="text-sm font-medium mb-2">Analyse de sentiment</p>
              <div className="flex flex-wrap gap-2">
                <Badge className="bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300 cursor-pointer">FinBERT</Badge>
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">CamemBERT</Badge>
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">AraBERT</Badge>
              </div>
            </div>
            
            <div className="p-4 border border-border/50 rounded-xl">
              <p className="text-sm font-medium mb-2">Détection d'anomalies</p>
              <div className="flex flex-wrap gap-2">
                <Badge className="bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300 cursor-pointer">Isolation Forest</Badge>
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">Autoencoder</Badge>
                <Badge variant="outline" className="cursor-pointer hover:bg-secondary">z-score</Badge>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
