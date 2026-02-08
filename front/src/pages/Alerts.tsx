import { useState } from 'react';
import { Bell, Plus, Filter, Check, Trash2, AlertTriangle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Switch } from '@/components/ui/switch';
import { SeverityBadge } from '@/components/ui-custom/SeverityBadge';
import { alerts, alertRules, anomalyEvents } from '@/data/mockData';
import { cn, formatTime } from '@/lib/utils';

export function AlertsPage() {
  const [activeTab, setActiveTab] = useState('feed');
  const [rules, setRules] = useState(alertRules);

  const toggleRule = (ruleId: string) => {
    setRules(rules.map(rule => 
      rule.id === ruleId ? { ...rule, enabled: !rule.enabled } : rule
    ));
  };

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">Surveillance & Alertes</h1>
          <p className="text-muted-foreground mt-1">
            Détection d'anomalies et configuration des alertes
          </p>
        </div>
        
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" className="gap-2">
            <Filter className="w-4 h-4" />
            <span className="hidden sm:inline">Filtrer</span>
          </Button>
          <Button size="sm" className="gap-2 bg-teal-600 hover:bg-teal-700">
            <Plus className="w-4 h-4" />
            <span className="hidden sm:inline">Nouvelle alerte</span>
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Alertes actives</p>
          <p className="text-2xl font-semibold tabular-nums">{alerts.filter(a => !a.read).length}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Aujourd'hui</p>
          <p className="text-2xl font-semibold tabular-nums">{alerts.length}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Règles configurées</p>
          <p className="text-2xl font-semibold tabular-nums">{rules.length}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Anomalies détectées</p>
          <p className="text-2xl font-semibold tabular-nums">{anomalyEvents.length}</p>
        </Card>
      </div>

      {/* Main Content */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-3 lg:w-auto lg:inline-flex">
          <TabsTrigger value="feed" className="gap-2">
            <Bell className="w-4 h-4" />
            <span>Flux en temps réel</span>
          </TabsTrigger>
          <TabsTrigger value="rules" className="gap-2">
            <Filter className="w-4 h-4" />
            <span>Règles</span>
          </TabsTrigger>
          <TabsTrigger value="anomalies" className="gap-2">
            <AlertTriangle className="w-4 h-4" />
            <span>Anomalies</span>
          </TabsTrigger>
        </TabsList>

        {/* Feed Tab */}
        <TabsContent value="feed" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Alertes récentes</CardTitle>
              <CardDescription>
                Notifications et alertes du système de surveillance
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {alerts.map((alert) => (
                  <div 
                    key={alert.id}
                    className={cn(
                      "flex items-start justify-between p-4 rounded-xl border",
                      alert.read 
                        ? "bg-secondary/30 border-border/50" 
                        : "bg-card border-teal-200 dark:border-teal-800"
                    )}
                  >
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <SeverityBadge severity={alert.severity} size="sm" />
                        <span className="text-xs text-muted-foreground">
                          {alert.ticker}
                        </span>
                        <span className="text-xs text-muted-foreground">
                          {formatTime(alert.timestamp)}
                        </span>
                      </div>
                      <p className="font-medium mt-2">{alert.message}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      {!alert.read && (
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <Check className="w-4 h-4" />
                        </Button>
                      )}
                      <Button variant="ghost" size="icon" className="h-8 w-8 text-muted-foreground">
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Rules Tab */}
        <TabsContent value="rules" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Règles d'alerte</CardTitle>
              <CardDescription>
                Configurez les seuils et canaux de notification
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {rules.map((rule) => (
                  <div 
                    key={rule.id}
                    className="flex items-center justify-between p-4 border border-border/50 rounded-xl"
                  >
                    <div className="flex-1">
                      <div className="flex items-center gap-3">
                        <h4 className="font-medium">{rule.name}</h4>
                        <Badge variant="secondary" className="text-xs">
                          {rule.tickers.includes('ALL') ? 'Toutes les valeurs' : rule.tickers.join(', ')}
                        </Badge>
                      </div>
                      <p className="text-sm text-muted-foreground mt-1">
                        Seuil: {rule.threshold} | Canaux: {rule.channels.join(', ')}
                      </p>
                    </div>
                    <div className="flex items-center gap-4">
                      <div className="flex items-center gap-2">
                        <Switch 
                          checked={rule.enabled}
                          onCheckedChange={() => toggleRule(rule.id)}
                        />
                        <span className="text-sm text-muted-foreground">
                          {rule.enabled ? 'Activé' : 'Désactivé'}
                        </span>
                      </div>
                      <Button variant="ghost" size="icon" className="h-8 w-8">
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Anomalies Tab */}
        <TabsContent value="anomalies" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle>Événements détectés</CardTitle>
              <CardDescription>
                Anomalies et patterns suspects identifiés par l'IA
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {anomalyEvents.map((event) => (
                  <div 
                    key={event.id}
                    className="p-4 border border-border/50 rounded-xl"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <SeverityBadge severity={event.severity} />
                        <Badge variant="outline" className="text-xs">
                          {event.type === 'volume_spike' && 'Volume'}
                          {event.type === 'price_jump' && 'Prix'}
                          {event.type === 'no_news_move' && 'Sans news'}
                          {event.type === 'suspicious_pattern' && 'Pattern'}
                        </Badge>
                        <span className="text-sm font-medium">{event.ticker}</span>
                      </div>
                      <span className="text-xs text-muted-foreground">
                        {formatTime(event.timestamp)}
                      </span>
                    </div>
                    <p className="mt-2">{event.description}</p>
                    <div className="mt-3 p-3 bg-secondary/50 rounded-lg">
                      <p className="text-sm">
                        <span className="font-medium">Action recommandée:</span>{' '}
                        {event.recommendedAction}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
