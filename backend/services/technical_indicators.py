"""
Technical Indicators for Trading Strategies
Implements common indicators: SMA, EMA, RSI, MACD, Bollinger Bands
"""

import pandas as pd
import numpy as np
from typing import List, Dict


class TechnicalIndicators:
    """
    Calculate technical indicators for stock data
    """

    @staticmethod
    def sma(prices: List[float], period: int) -> List[float]:
        """
        Simple Moving Average

        Args:
            prices: List of prices
            period: Number of periods

        Returns:
            List of SMA values (NaN for first period-1 values)
        """
        if len(prices) < period:
            return [np.nan] * len(prices)

        df = pd.DataFrame({'price': prices})
        sma = df['price'].rolling(window=period).mean()
        return sma.tolist()

    @staticmethod
    def ema(prices: List[float], period: int) -> List[float]:
        """
        Exponential Moving Average

        Args:
            prices: List of prices
            period: Number of periods

        Returns:
            List of EMA values
        """
        df = pd.DataFrame({'price': prices})
        ema = df['price'].ewm(span=period, adjust=False).mean()
        return ema.tolist()

    @staticmethod
    def rsi(prices: List[float], period: int = 14) -> List[float]:
        """
        Relative Strength Index

        Args:
            prices: List of prices
            period: RSI period (default 14)

        Returns:
            List of RSI values (0-100)
        """
        if len(prices) < period + 1:
            return [np.nan] * len(prices)

        df = pd.DataFrame({'price': prices})

        # Calculate price changes
        delta = df['price'].diff()

        # Separate gains and losses
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        # Calculate average gain and loss
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        # Calculate RS and RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return rsi.tolist()

    @staticmethod
    def macd(prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, List[float]]:
        """
        Moving Average Convergence Divergence

        Args:
            prices: List of prices
            fast: Fast EMA period (default 12)
            slow: Slow EMA period (default 26)
            signal: Signal line period (default 9)

        Returns:
            Dict with macd, signal, and histogram values
        """
        df = pd.DataFrame({'price': prices})

        # Calculate EMAs
        ema_fast = df['price'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['price'].ewm(span=slow, adjust=False).mean()

        # Calculate MACD line
        macd_line = ema_fast - ema_slow

        # Calculate signal line
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()

        # Calculate histogram
        histogram = macd_line - signal_line

        return {
            'macd': macd_line.tolist(),
            'signal': signal_line.tolist(),
            'histogram': histogram.tolist()
        }

    @staticmethod
    def bollinger_bands(prices: List[float], period: int = 20, std_dev: float = 2.0) -> Dict[str, List[float]]:
        """
        Bollinger Bands

        Args:
            prices: List of prices
            period: Moving average period (default 20)
            std_dev: Number of standard deviations (default 2)

        Returns:
            Dict with upper, middle, and lower bands
        """
        df = pd.DataFrame({'price': prices})

        # Calculate middle band (SMA)
        middle = df['price'].rolling(window=period).mean()

        # Calculate standard deviation
        std = df['price'].rolling(window=period).std()

        # Calculate upper and lower bands
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)

        return {
            'upper': upper.tolist(),
            'middle': middle.tolist(),
            'lower': lower.tolist()
        }

    @staticmethod
    def stochastic(high: List[float], low: List[float], close: List[float], period: int = 14) -> Dict[str, List[float]]:
        """
        Stochastic Oscillator

        Args:
            high: List of high prices
            low: List of low prices
            close: List of closing prices
            period: Period (default 14)

        Returns:
            Dict with %K and %D values
        """
        df = pd.DataFrame({'high': high, 'low': low, 'close': close})

        # Calculate %K
        lowest_low = df['low'].rolling(window=period).min()
        highest_high = df['high'].rolling(window=period).max()

        k = 100 * ((df['close'] - lowest_low) / (highest_high - lowest_low))

        # Calculate %D (3-period SMA of %K)
        d = k.rolling(window=3).mean()

        return {
            'k': k.tolist(),
            'd': d.tolist()
        }

    @staticmethod
    def atr(high: List[float], low: List[float], close: List[float], period: int = 14) -> List[float]:
        """
        Average True Range

        Args:
            high: List of high prices
            low: List of low prices
            close: List of closing prices
            period: Period (default 14)

        Returns:
            List of ATR values
        """
        df = pd.DataFrame({'high': high, 'low': low, 'close': close})

        # Calculate True Range
        df['hl'] = df['high'] - df['low']
        df['hc'] = abs(df['high'] - df['close'].shift())
        df['lc'] = abs(df['low'] - df['close'].shift())

        df['tr'] = df[['hl', 'hc', 'lc']].max(axis=1)

        # Calculate ATR
        atr = df['tr'].rolling(window=period).mean()

        return atr.tolist()

    @staticmethod
    def support_resistance(prices: List[float], window: int = 20) -> Dict[str, List[float]]:
        """
        Calculate support and resistance levels

        Args:
            prices: List of prices
            window: Window size for local min/max

        Returns:
            Dict with support and resistance levels
        """
        df = pd.DataFrame({'price': prices})

        # Find local minimums (support)
        support = df['price'].rolling(window=window, center=True).min()

        # Find local maximums (resistance)
        resistance = df['price'].rolling(window=window, center=True).max()

        return {
            'support': support.tolist(),
            'resistance': resistance.tolist()
        }
