import { useEffect, useState } from 'react';
import { CheckCircle, Lock, Eye, Users, Database, Loader2, AlertTriangle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';

const auditLogs = [
  { id: '1', timestamp: '2024-01-15T14:23:00Z', action: 'RECOMMENDATION_GENERATED', user: 'system', details: 'Buy recommendation for BIAT' },
  { id: '2', timestamp: '2024-01-15T13:45:00Z', action: 'ALERT_TRIGGERED', user: 'system', details: 'Volume spike on ONE TECH' },
  { id: '3', timestamp: '2024-01-15T10:30:00Z', action: 'USER_LOGIN', user: 'john.doe@example.com', details: 'Successful login' },
  { id: '4', timestamp: '2024-01-14T16:15:00Z', action: 'MODEL_TRAINED', user: 'system', details: 'LSTM model retrained' },
  { id: '5', timestamp: '2024-01-14T09:00:00Z', action: 'PORTFOLIO_UPDATED', user: 'jane.doe@example.com', details: 'Added position in ATTIJARI' },
];

const complianceItems = [
  { 
    icon: Lock, 
    title: 'Chiffrement des données', 
    description: 'Toutes les données sont chiffrées en transit et au repos',
    status: 'active'
  },
  { 
    icon: Eye, 
    title: 'Traçabilité complète', 
    description: 'Journal d\'audit de toutes les actions et recommandations',
    status: 'active'
  },
  { 
    icon: Users, 
    title: 'Contrôle d\'accès', 
    description: 'Gestion des rôles et permissions granulaires',
    status: 'active'
  },
  { 
    icon: Database, 
    title: 'Rétention des données', 
    description: 'Politique de conservation conforme aux réglementations',
    status: 'active'
  },
];

export function CompliancePage() {
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
  const [items, setItems] = useState(complianceItems);
  const [logs, setLogs] = useState(auditLogs);
  const [transparency, setTransparency] = useState({
    methodology:
      "Nos recommandations sont basées sur des modèles de machine learning entraînés sur des données historiques du marché tunisien.",
    limitations:
      "Les prévisions ne constituent pas des conseils en investissement. Le passé ne garantit pas les résultats futurs.",
    data_sources: "BVMT, sources d'actualités tunisiennes, rapports financiers.",
  });
  const [certifications, setCertifications] = useState(["ISO 27001", "RGPD conforme", "CMF compliant"]);
  const [governance, setGovernance] = useState({
    sources: ["BVMT (temps réel)", "La Presse", "Leaders", "Tunisie Numérique"],
    update_frequency: ["Prix: Temps réel", "Sentiment: Toutes les heures", "Modèles: Quotidien", "Backtests: Hebdomadaire"],
    retention: ["Données de marché: 5 ans", "Logs: 2 ans", "Recommandations: 3 ans", "Données utilisateur: Sur demande"],
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadCompliance() {
      try {
        const response = await fetch(`${API_BASE_URL}/api/compliance/overview`);
        if (!response.ok) {
          throw new Error('Failed to load compliance data');
        }
        const data = await response.json();
        if (Array.isArray(data.compliance_items)) {
          setItems(
            data.compliance_items.map((item: any, index: number) => ({
              icon: [Lock, Eye, Users, Database][index] || Lock,
              title: item.title,
              description: item.description,
              status: item.status || 'active',
            }))
          );
        }
        if (Array.isArray(data.audit_logs)) {
          setLogs(data.audit_logs);
        }
        if (data.transparency) {
          setTransparency(data.transparency);
        }
        if (Array.isArray(data.certifications)) {
          setCertifications(data.certifications);
        }
        if (data.governance) {
          setGovernance(data.governance);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load compliance data');
      } finally {
        setLoading(false);
      }
    }

    loadCompliance();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <Loader2 className="w-12 h-12 animate-spin text-teal-600 mx-auto mb-4" />
          <p className="text-muted-foreground">Chargement des données de conformité...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 p-6">
      {error && (
        <Card className="border-amber-200 bg-amber-50">
          <CardContent className="py-3">
            <div className="flex items-center gap-2 text-sm text-amber-800">
              <AlertTriangle className="w-4 h-4" />
              {error}
            </div>
          </CardContent>
        </Card>
      )}
      {/* Header */}
      <div>
        <h1 className="text-3xl font-light tracking-tight">Sécurité & Conformité</h1>
        <p className="text-muted-foreground mt-1">
          Audit, traçabilité et gouvernance des données
        </p>
      </div>

      {/* Compliance Status */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {items.map((item, index) => {
          const Icon = item.icon;
          return (
            <Card key={index} className="p-4">
              <div className="flex items-start gap-3">
                <div className="p-2 bg-teal-100 dark:bg-teal-900/30 rounded-lg">
                  <Icon className="w-5 h-5 text-teal-600 dark:text-teal-400" />
                </div>
                <div>
                  <h4 className="font-medium text-sm">{item.title}</h4>
                  <p className="text-xs text-muted-foreground mt-1">{item.description}</p>
                  <Badge className="mt-2 bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300 text-xs">
                    Actif
                  </Badge>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Audit Trail */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Journal d'audit</CardTitle>
            <CardDescription>
              Historique des actions et recommandations
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Date</TableHead>
                  <TableHead>Action</TableHead>
                  <TableHead>Utilisateur</TableHead>
                  <TableHead>Détails</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {logs.map((log) => (
                  <TableRow key={log.id}>
                    <TableCell className="text-xs">
                      {new Date(log.timestamp).toLocaleString('fr-FR')}
                    </TableCell>
                    <TableCell>
                      <Badge variant="secondary" className="text-xs">
                        {log.action}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-sm">{log.user}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {log.details}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>

        {/* Transparency Center */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Centre de transparence</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="p-3 bg-secondary/50 rounded-lg">
                  <h4 className="font-medium text-sm mb-1">Méthodologie</h4>
                  <p className="text-xs text-muted-foreground">
                    {transparency.methodology}
                  </p>
                </div>
                <div className="p-3 bg-secondary/50 rounded-lg">
                  <h4 className="font-medium text-sm mb-1">Limitations</h4>
                  <p className="text-xs text-muted-foreground">
                    {transparency.limitations}
                  </p>
                </div>
                <div className="p-3 bg-secondary/50 rounded-lg">
                  <h4 className="font-medium text-sm mb-1">Sources de données</h4>
                  <p className="text-xs text-muted-foreground">
                    {transparency.data_sources}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Certifications</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {certifications.map((cert) => (
                  <div key={cert} className="flex items-center gap-3">
                    <CheckCircle className="w-5 h-5 text-teal-600" />
                    <span className="text-sm">{cert}</span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Data Governance */}
      <Card>
        <CardHeader>
          <CardTitle>Gouvernance des données</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            <div>
              <h4 className="font-medium text-sm mb-2">Sources</h4>
              <ul className="space-y-1 text-sm text-muted-foreground">
                {governance.sources.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-sm mb-2">Fréquence de mise à jour</h4>
              <ul className="space-y-1 text-sm text-muted-foreground">
                {governance.update_frequency.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
            <div>
              <h4 className="font-medium text-sm mb-2">Conservation</h4>
              <ul className="space-y-1 text-sm text-muted-foreground">
                {governance.retention.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
