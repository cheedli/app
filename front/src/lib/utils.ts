import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

// Format number with locale
export function formatNumber(num: number, decimals: number = 2): string {
  return num.toLocaleString('fr-FR', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

// Format currency in TND
export function formatCurrency(num: number, decimals: number = 2): string {
  return `${formatNumber(num, decimals)} TND`;
}

// Format percentage
export function formatPercent(num: number, decimals: number = 2): string {
  const sign = num >= 0 ? '+' : '';
  return `${sign}${formatNumber(num, decimals)}%`;
}

// Format volume
export function formatVolume(num: number): string {
  if (num >= 1000000) {
    return `${(num / 1000000).toFixed(1)}M`;
  }
  if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}K`;
  }
  return num.toString();
}

// Format date
export function formatDate(date: string | Date): string {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleDateString('fr-FR', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  });
}

// Format time
export function formatTime(date: string | Date): string {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleTimeString('fr-FR', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

// Get color for change value
export function getChangeColor(change: number): string {
  if (change > 0) return 'text-teal-600 dark:text-teal-400';
  if (change < 0) return 'text-rose-600 dark:text-rose-400';
  return 'text-gray-600 dark:text-gray-400';
}

// Get background color for change value
export function getChangeBgColor(change: number): string {
  if (change > 0) return 'bg-teal-100 dark:bg-teal-900/30 text-teal-700 dark:text-teal-300';
  if (change < 0) return 'bg-rose-100 dark:bg-rose-900/30 text-rose-700 dark:text-rose-300';
  return 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300';
}

// Get sentiment color
export function getSentimentColor(sentiment: string): string {
  switch (sentiment) {
    case 'positive':
      return 'text-teal-600 dark:text-teal-400';
    case 'negative':
      return 'text-rose-600 dark:text-rose-400';
    default:
      return 'text-gray-600 dark:text-gray-400';
  }
}

// Get sentiment background color
export function getSentimentBgColor(sentiment: string): string {
  switch (sentiment) {
    case 'positive':
      return 'bg-teal-100 dark:bg-teal-900/30 text-teal-700 dark:text-teal-300';
    case 'negative':
      return 'bg-rose-100 dark:bg-rose-900/30 text-rose-700 dark:text-rose-300';
    default:
      return 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300';
  }
}

// Get severity color
export function getSeverityColor(severity: string): string {
  switch (severity) {
    case 'critical':
      return 'text-red-600 dark:text-red-400';
    case 'high':
      return 'text-orange-600 dark:text-orange-400';
    case 'medium':
      return 'text-yellow-600 dark:text-yellow-400';
    default:
      return 'text-blue-600 dark:text-blue-400';
  }
}

// Get severity background color
export function getSeverityBgColor(severity: string): string {
  switch (severity) {
    case 'critical':
      return 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300';
    case 'high':
      return 'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-300';
    case 'medium':
      return 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-300';
    default:
      return 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300';
  }
}

// Get recommendation color
export function getRecommendationColor(recommendation: string): string {
  switch (recommendation) {
    case 'buy':
      return 'text-teal-600 dark:text-teal-400';
    case 'sell':
      return 'text-rose-600 dark:text-rose-400';
    default:
      return 'text-amber-600 dark:text-amber-400';
  }
}

// Get recommendation background color
export function getRecommendationBgColor(recommendation: string): string {
  switch (recommendation) {
    case 'buy':
      return 'bg-teal-100 dark:bg-teal-900/30 text-teal-700 dark:text-teal-300';
    case 'sell':
      return 'bg-rose-100 dark:bg-rose-900/30 text-rose-700 dark:text-rose-300';
    default:
      return 'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300';
  }
}

// Get liquidity badge color
export function getLiquidityColor(liquidity: string): string {
  switch (liquidity) {
    case 'high':
      return 'bg-teal-100 dark:bg-teal-900/30 text-teal-700 dark:text-teal-300';
    case 'medium':
      return 'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300';
    default:
      return 'bg-rose-100 dark:bg-rose-900/30 text-rose-700 dark:text-rose-300';
  }
}

// Get model status color
export function getModelStatusColor(status: string): string {
  switch (status) {
    case 'active':
      return 'bg-teal-100 dark:bg-teal-900/30 text-teal-700 dark:text-teal-300';
    case 'training':
      return 'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300';
    default:
      return 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300';
  }
}

// Get drift status color
export function getDriftStatusColor(status: string): string {
  switch (status) {
    case 'stable':
      return 'text-teal-600 dark:text-teal-400';
    case 'warning':
      return 'text-amber-600 dark:text-amber-400';
    default:
      return 'text-rose-600 dark:text-rose-400';
  }
}

// Truncate text
export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}

// Generate random ID
export function generateId(): string {
  return Math.random().toString(36).substring(2, 9);
}

// Debounce function
export function debounce<T extends (...args: unknown[]) => unknown>(
  func: T,
  wait: number
): (...args: Parameters<T>) => void {
  let timeout: ReturnType<typeof setTimeout>;
  return (...args: Parameters<T>) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
}

// Throttle function
export function throttle<T extends (...args: unknown[]) => unknown>(
  func: T,
  limit: number
): (...args: Parameters<T>) => void {
  let inThrottle = false;
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      func(...args);
      inThrottle = true;
      setTimeout(() => (inThrottle = false), limit);
    }
  };
}
