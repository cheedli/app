import { useState } from 'react';
import { Search, Filter, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { SentimentBadge } from '@/components/ui-custom/SentimentBadge';
import { newsArticles } from '@/data/mockData';
import { cn, formatDate } from '@/lib/utils';

export function NewsPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTicker, setSelectedTicker] = useState<string | null>(null);

  const filteredNews = newsArticles.filter(article => {
    const matchesSearch = article.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         article.summary.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesTicker = selectedTicker ? article.tickers.includes(selectedTicker) : true;
    return matchesSearch && matchesTicker;
  });

  // Calculate sentiment distribution
  const sentimentCounts = {
    positive: newsArticles.filter(n => n.sentiment === 'positive').length,
    neutral: newsArticles.filter(n => n.sentiment === 'neutral').length,
    negative: newsArticles.filter(n => n.sentiment === 'negative').length,
  };

  // Most mentioned tickers
  const tickerMentions: Record<string, number> = {};
  newsArticles.forEach(article => {
    article.tickers.forEach(ticker => {
      tickerMentions[ticker] = (tickerMentions[ticker] || 0) + 1;
    });
  });
  const topMentioned = Object.entries(tickerMentions)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-light tracking-tight">Actualités & Recherche</h1>
          <p className="text-muted-foreground mt-1">
            Agrégation et analyse de sentiment des sources tunisiennes
          </p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Articles aujourd'hui</p>
          <p className="text-2xl font-semibold tabular-nums">{newsArticles.length}</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Sentiment positif</p>
          <p className="text-2xl font-semibold tabular-nums text-teal-600">
            {sentimentCounts.positive}
          </p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Sources actives</p>
          <p className="text-2xl font-semibold tabular-nums">3</p>
        </Card>
        <Card className="p-4">
          <p className="text-xs text-muted-foreground uppercase">Valeurs mentionnées</p>
          <p className="text-2xl font-semibold tabular-nums">{Object.keys(tickerMentions).length}</p>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Search & Filter */}
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Rechercher dans les actualités..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
            <Button variant="outline" className="gap-2">
              <Filter className="w-4 h-4" />
              Filtrer
            </Button>
          </div>

          {/* News List */}
          <div className="space-y-4">
            {filteredNews.map((article) => (
              <Card key={article.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-5">
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <SentimentBadge sentiment={article.sentiment} size="sm" />
                        <span className="text-xs text-muted-foreground">{article.source}</span>
                        <span className="text-xs text-muted-foreground">
                          {formatDate(article.date)}
                        </span>
                      </div>
                      <h3 className="font-medium text-lg mb-2">{article.title}</h3>
                      <p className="text-sm text-muted-foreground mb-3">
                        {article.summary}
                      </p>
                      <div className="flex items-center gap-2">
                        {article.tickers.map(ticker => (
                          <Badge 
                            key={ticker} 
                            variant="secondary"
                            className="cursor-pointer hover:bg-secondary/80"
                            onClick={() => setSelectedTicker(ticker === selectedTicker ? null : ticker)}
                          >
                            {ticker}
                          </Badge>
                        ))}
                      </div>
                    </div>
                    <Button variant="ghost" size="icon" className="shrink-0">
                      <ExternalLink className="w-4 h-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Sentiment Distribution */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Distribution du sentiment</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm">Positif</span>
                    <span className="text-sm font-medium">{sentimentCounts.positive}</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div 
                      className="bg-teal-500 h-2 rounded-full" 
                      style={{ width: `${(sentimentCounts.positive / newsArticles.length) * 100}%` }}
                    />
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm">Neutre</span>
                    <span className="text-sm font-medium">{sentimentCounts.neutral}</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div 
                      className="bg-gray-400 h-2 rounded-full" 
                      style={{ width: `${(sentimentCounts.neutral / newsArticles.length) * 100}%` }}
                    />
                  </div>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm">Négatif</span>
                    <span className="text-sm font-medium">{sentimentCounts.negative}</span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-2">
                    <div 
                      className="bg-rose-500 h-2 rounded-full" 
                      style={{ width: `${(sentimentCounts.negative / newsArticles.length) * 100}%` }}
                    />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Top Mentioned */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Valeurs les plus mentionnées</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {topMentioned.map(([ticker, count]) => (
                  <div 
                    key={ticker}
                    className={cn(
                      "flex items-center justify-between p-2 rounded-lg cursor-pointer",
                      selectedTicker === ticker ? "bg-teal-50 dark:bg-teal-900/20" : "hover:bg-secondary/50"
                    )}
                    onClick={() => setSelectedTicker(ticker === selectedTicker ? null : ticker)}
                  >
                    <span className="font-medium">{ticker}</span>
                    <Badge variant="secondary">{count}</Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Sources */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Sources</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm">La Presse</span>
                  <Badge variant="outline" className="text-xs">FR</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Leaders</span>
                  <Badge variant="outline" className="text-xs">FR</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Tunisie Numérique</span>
                  <Badge variant="outline" className="text-xs">FR/AR</Badge>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
