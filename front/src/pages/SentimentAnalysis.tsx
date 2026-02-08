import { useMemo, useState, useEffect } from 'react';
import { Search, ExternalLink, Calendar } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { SentimentBadge } from '@/components/ui-custom/SentimentBadge';
import { cn } from '@/lib/utils';
import { LineChart } from '@/components/charts/LineChart';
import { sentimentData as mockSentimentData } from '@/data/mockData';
import {
  getCompanies,
  getNews,
  getDailySentimentScores,
  type Company,
  type Article,
  type DailySentimentScore,
} from '@/services/sentimentApi';

export function SentimentAnalysisPage() {
  // State
  const [companies, setCompanies] = useState<Company[]>([]);
  const [articles, setArticles] = useState<Article[]>([]);
  const [dailyScores, setDailyScores] = useState<DailySentimentScore[]>([]);
  const [selectedCompany, setSelectedCompany] = useState<number | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [expandedArticle, setExpandedArticle] = useState<string | null>(null);
  const [range, setRange] = useState<'1w' | '1m' | '3m' | '1y' | 'max'>('1m');

  // Load companies on mount
  useEffect(() => {
    loadCompanies();
  }, []);

  // Load data when company selection changes
  useEffect(() => {
    loadData();
  }, [selectedCompany]);

  const loadCompanies = async () => {
    try {
      const companiesData = await getCompanies();
      setCompanies(companiesData);
    } catch (error) {
      console.error('Failed to load companies:', error);
    }
  };

  const loadData = async () => {
    setLoading(true);

    try {
      // Load articles WITH sentiment (transformer model)
      const newsData = await getNews({
        company_id: selectedCompany || undefined,
        limit: 30,
        with_sentiment: true, // Enabled - transformer sentiment
      });
      setArticles(newsData.articles);

      // Load daily sentiment scores
      const scoresData = await getDailySentimentScores({
        company_id: selectedCompany || undefined,
      });

      if (scoresData.daily_scores) {
        setDailyScores(scoresData.daily_scores);
      } else {
        setDailyScores([]);
      }
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Filter articles by search query
  const filteredArticles = articles.filter(
    (article) =>
      article.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      article.description?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      article.snippet?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // Calculate overall stats
  const sentimentStats = {
    total: articles.length,
    positive: articles.filter((a) => a.sentiment?.overall_sentiment.label === 'positive').length,
    neutral: articles.filter((a) => a.sentiment?.overall_sentiment.label === 'neutral').length,
    negative: articles.filter((a) => a.sentiment?.overall_sentiment.label === 'negative').length,
  };

  // Average sentiment score
  const avgSentiment =
    articles.length > 0
      ? articles.reduce((sum, a) => sum + (a.sentiment?.overall_sentiment.weighted_score || 0), 0) /
        articles.length
      : 0;

  // Format date
  const formatDate = (dateStr: string) => {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    return date.toLocaleDateString('fr-FR', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
    });
  };

  // Get sentiment color
  const getSentimentColor = (score: number) => {
    if (score > 0.2) return 'text-teal-600';
    if (score < -0.2) return 'text-rose-600';
    return 'text-gray-600';
  };

  const getRangeStart = () => {
    if (range === 'max') return null;
    const now = new Date();
    const start = new Date(now);
    if (range === '1w') start.setDate(now.getDate() - 7);
    if (range === '1m') start.setMonth(now.getMonth() - 1);
    if (range === '3m') start.setMonth(now.getMonth() - 3);
    if (range === '1y') start.setFullYear(now.getFullYear() - 1);
    return start;
  };

  const fallbackScores = mockSentimentData.map((item) => ({
    date: item.date,
    article_count: 0,
    average_sentiment: item.overall,
    sentiment_distribution: {
      positive: item.positive,
      neutral: item.neutral,
      negative: item.negative,
    },
  }));

  const derivedScores = useMemo(() => {
    if (dailyScores.length > 0) return [];

    const bucket = new Map<
      string,
      { total: number; count: number; positive: number; neutral: number; negative: number }
    >();

    const getArticleDate = (article: Article) => {
      const raw = article.published_at || article.datetime || article.date;
      if (!raw) return null;
      const parsed = new Date(raw);
      if (Number.isNaN(parsed.getTime())) return null;
      return parsed.toISOString().slice(0, 10);
    };

    articles.forEach((article) => {
      const date = getArticleDate(article);
      if (!date) return;

      const sentimentScore = article.sentiment?.overall_sentiment?.weighted_score ?? 0;
      const sentimentLabel = article.sentiment?.overall_sentiment?.label;

      const entry = bucket.get(date) || {
        total: 0,
        count: 0,
        positive: 0,
        neutral: 0,
        negative: 0,
      };

      entry.total += sentimentScore;
      entry.count += 1;

      if (sentimentLabel === 'positive') entry.positive += 1;
      else if (sentimentLabel === 'negative') entry.negative += 1;
      else entry.neutral += 1;

      bucket.set(date, entry);
    });

    return Array.from(bucket.entries())
      .map(([date, entry]) => ({
        date,
        article_count: entry.count,
        average_sentiment: entry.count > 0 ? entry.total / entry.count : 0,
        sentiment_distribution: {
          positive: entry.positive,
          neutral: entry.neutral,
          negative: entry.negative,
        },
      }))
      .sort((a, b) => a.date.localeCompare(b.date));
  }, [articles, dailyScores.length]);

  const scoresForDisplay =
    dailyScores.length > 0
      ? dailyScores
      : derivedScores.length > 0
        ? derivedScores
        : fallbackScores;

  const filteredScores = scoresForDisplay.filter((score) => {
    const start = getRangeStart();
    if (!start) return true;
    const date = new Date(score.date);
    return date >= start;
  });

  const sentimentSeries = filteredScores.map((score) => ({
    date: score.date,
    value: score.average_sentiment,
  }));

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">Analyse de Sentiment</h1>
          <p className="text-muted-foreground mt-1">
            Analyse phrase par phrase avec modèle AI français
          </p>
        </div>

        {/* Company Filter */}
        <div className="flex gap-2 items-center">
          <Select
            value={selectedCompany?.toString() || 'all'}
            onValueChange={(value) => setSelectedCompany(value === 'all' ? null : parseInt(value))}
          >
            <SelectTrigger className="w-[280px]">
              <SelectValue placeholder="Toutes les entreprises" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">Toutes les entreprises</SelectItem>
              {companies.map((company) => (
                <SelectItem key={company.company_id} value={company.company_id.toString()}>
                  {company.company_name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Articles</p>
          <p className="text-2xl font-semibold tabular-nums">{sentimentStats.total}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Positif</p>
          <p className="text-2xl font-semibold tabular-nums text-teal-600">
            {sentimentStats.positive}
          </p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Négatif</p>
          <p className="text-2xl font-semibold tabular-nums text-rose-600">
            {sentimentStats.negative}
          </p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Score Moyen</p>
          <p className={cn('text-2xl font-semibold tabular-nums', getSentimentColor(avgSentiment))}>
            {avgSentiment > 0 ? '+' : ''}
            {avgSentiment.toFixed(2)}
          </p>
        </Card>
      </div>

      {/* Daily Sentiment Trend */}
      {selectedCompany !== null && scoresForDisplay.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Calendar className="w-4 h-4" />
              Tendance Quotidienne du Sentiment
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2 mb-4 flex-wrap">
              {[
                { id: '1w', label: '1S' },
                { id: '1m', label: '1M' },
                { id: '3m', label: '3M' },
                { id: '1y', label: '1A' },
                { id: 'max', label: 'Max' },
              ].map((item) => (
                <Button
                  key={item.id}
                  size="sm"
                  variant={range === item.id ? 'default' : 'outline'}
                  onClick={() => setRange(item.id as typeof range)}
                >
                  {item.label}
                </Button>
              ))}
            </div>

            <LineChart
              data={sentimentSeries}
              height={260}
              strokeColor="#2F8E92"
              showArea
              yAxisFormatter={(v) => v.toFixed(2)}
              xAxisFormatter={(v) => formatDate(v)}
            />

            <div className="mt-4 space-y-2">
              {filteredScores.slice(-8).reverse().map((score) => (
                <div key={score.date} className="flex items-center justify-between p-2 rounded-lg hover:bg-secondary/50">
                  <div className="flex items-center gap-4">
                    <span className="text-sm font-medium w-24">{formatDate(score.date)}</span>
                    <Badge variant="outline" className="text-xs">
                      {score.article_count} articles
                    </Badge>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="flex gap-1">
                      <span className="text-xs text-teal-600">+{score.sentiment_distribution.positive}</span>
                      <span className="text-xs text-gray-600">{score.sentiment_distribution.neutral}</span>
                      <span className="text-xs text-rose-600">-{score.sentiment_distribution.negative}</span>
                    </div>
                    <div className={cn('text-sm font-semibold w-16 text-right', getSentimentColor(score.average_sentiment))}>
                      {score.average_sentiment > 0 ? '+' : ''}
                      {score.average_sentiment.toFixed(2)}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Search */}
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Rechercher dans les articles..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>

          {/* Articles List */}
          {loading ? (
            <div className="text-center py-12">
              <p className="text-muted-foreground">Chargement...</p>
            </div>
          ) : filteredArticles.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-muted-foreground">Aucun article trouvé</p>
            </div>
          ) : (
            <div className="space-y-4">
              {filteredArticles.map((article) => (
                <Card key={article.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          {article.sentiment && (
                            <SentimentBadge
                              sentiment={article.sentiment.overall_sentiment.label}
                              size="sm"
                            />
                          )}
                          <span className="text-xs text-muted-foreground">{article.source}</span>
                          <span className="text-xs text-muted-foreground">
                            {formatDate(article.date)}
                          </span>
                          {article.sentiment && (
                            <span
                              className={cn(
                                'text-xs font-semibold',
                                getSentimentColor(article.sentiment.overall_sentiment.weighted_score)
                              )}
                            >
                              {article.sentiment.overall_sentiment.weighted_score > 0 ? '+' : ''}
                              {article.sentiment.overall_sentiment.weighted_score.toFixed(2)}
                            </span>
                          )}
                        </div>
                        <h3 className="font-medium text-lg mb-2">{article.title}</h3>
                        {article.description && (
                          <p className="text-sm text-muted-foreground mb-3 line-clamp-2">
                            {article.description}
                          </p>
                        )}

                        {/* Phrase Analysis */}
                        {article.sentiment && expandedArticle === article.id && (
                          <div className="mt-4 p-4 bg-secondary/30 rounded-lg space-y-2">
                            <p className="text-xs font-semibold uppercase text-muted-foreground mb-2">
                              Analyse phrase par phrase
                            </p>
                            {article.sentiment.phrases.map((phrase, idx) => (
                              <div key={idx} className="flex items-start gap-2 text-sm">
                                <SentimentBadge sentiment={phrase.sentiment} size="sm" />
                                <span className="flex-1">{phrase.phrase}</span>
                                <span className={cn('text-xs font-medium', getSentimentColor(phrase.scores.positive - phrase.scores.negative))}>
                                  {(phrase.scores.positive - phrase.scores.negative).toFixed(2)}
                                </span>
                              </div>
                            ))}
                            <div className="pt-2 border-t mt-3">
                              <p className="text-xs text-muted-foreground">
                                Phrases: {article.sentiment.metadata.total_phrases} |
                                Positif: {article.sentiment.metadata.positive_phrases} |
                                Neutre: {article.sentiment.metadata.neutral_phrases} |
                                Négatif: {article.sentiment.metadata.negative_phrases}
                              </p>
                            </div>
                          </div>
                        )}

                        <div className="flex items-center gap-2 mt-3">
                          {article.matched_company_name && (
                            <Badge variant="secondary">{article.matched_company_name}</Badge>
                          )}
                          {article.sentiment && (
                            <Button
                              variant="ghost"
                              size="sm"
                              className="text-xs h-7"
                              onClick={() =>
                                setExpandedArticle(expandedArticle === article.id ? null : article.id)
                              }
                            >
                              {expandedArticle === article.id ? 'Masquer' : 'Voir'} analyse détaillée
                            </Button>
                          )}
                        </div>
                      </div>
                      {article.url && (
                        <Button
                          variant="ghost"
                          size="icon"
                          className="shrink-0"
                          onClick={() => window.open(article.url, '_blank')}
                        >
                          <ExternalLink className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Sentiment Distribution */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Distribution du Sentiment</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm">Positif</span>
                    <span className="text-sm font-medium">{sentimentStats.positive}</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div
                      className="bg-teal-500 h-2 rounded-full"
                      style={{
                        width: `${sentimentStats.total > 0 ? (sentimentStats.positive / sentimentStats.total) * 100 : 0}%`,
                      }}
                    />
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm">Neutre</span>
                    <span className="text-sm font-medium">{sentimentStats.neutral}</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div
                      className="bg-gray-400 h-2 rounded-full"
                      style={{
                        width: `${sentimentStats.total > 0 ? (sentimentStats.neutral / sentimentStats.total) * 100 : 0}%`,
                      }}
                    />
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm">Négatif</span>
                    <span className="text-sm font-medium">{sentimentStats.negative}</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div
                      className="bg-rose-500 h-2 rounded-full"
                      style={{
                        width: `${sentimentStats.total > 0 ? (sentimentStats.negative / sentimentStats.total) * 100 : 0}%`,
                      }}
                    />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Sources */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Sources de Données</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm">ilboursa</span>
                  <Badge variant="outline" className="text-xs">FR</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">tustex</span>
                  <Badge variant="outline" className="text-xs">FR</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">BVMT</span>
                  <Badge variant="outline" className="text-xs">FR</Badge>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Model Info */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Modèle AI</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                <p className="font-medium">bardsai/finance-sentiment-fr-base</p>
                <p className="text-xs text-muted-foreground">
                  Modèle de sentiment financier français entraîné sur données financières
                </p>
                <div className="pt-2 border-t">
                  <p className="text-xs">
                    <span className="font-medium">Analyse:</span> Phrase par phrase + Global
                  </p>
                  <p className="text-xs">
                    <span className="font-medium">Score:</span> -1 (négatif) à +1 (positif)
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
