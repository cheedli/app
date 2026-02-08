"""
Decision Engine with User Profile and Explainability
Implements rule-based trading decisions with full transparency
"""
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random


class RiskProfile(str, Enum):
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


class Action(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


class DecisionEngine:
    """Rule-based decision engine with explainability"""

    # Risk profile configurations
    RISK_PROFILES = {
        RiskProfile.CONSERVATIVE: {
            "max_position_size": 0.10,  # 10% max per position
            "stop_loss": 0.05,           # 5% stop loss
            "take_profit": 0.10,         # 10% take profit
            "max_drawdown": 0.10,        # 10% max drawdown
            "min_liquidity": "high",
            "preferred_sectors": ["Banking", "Healthcare", "Consumer Goods"],
            "volatility_threshold": 0.15,  # Max 15% volatility
        },
        RiskProfile.MODERATE: {
            "max_position_size": 0.20,  # 20% max per position
            "stop_loss": 0.08,           # 8% stop loss
            "take_profit": 0.15,         # 15% take profit
            "max_drawdown": 0.15,        # 15% max drawdown
            "min_liquidity": "medium",
            "preferred_sectors": ["Technology", "Banking", "Finance"],
            "volatility_threshold": 0.25,  # Max 25% volatility
        },
        RiskProfile.AGGRESSIVE: {
            "max_position_size": 0.30,  # 30% max per position
            "stop_loss": 0.12,           # 12% stop loss
            "take_profit": 0.25,         # 25% take profit
            "max_drawdown": 0.25,        # 25% max drawdown
            "min_liquidity": "low",
            "preferred_sectors": ["Technology", "E-commerce", "Automotive"],
            "volatility_threshold": 0.40,  # Max 40% volatility
        }
    }

    def __init__(self, risk_profile: RiskProfile):
        self.risk_profile = risk_profile
        self.config = self.RISK_PROFILES[risk_profile]

    def analyze_stock(self, stock_data: Dict) -> Tuple[Action, float, Dict]:
        """
        Analyze stock and make decision with explainability

        Returns:
            - action: BUY, SELL, or HOLD
            - confidence: 0-100
            - explanation: Detailed reasoning
        """
        rules_applied = []
        score = 0
        max_score = 0

        # Rule 1: Price Momentum (weight: 30%)
        change_percent = stock_data.get("changePercent", 0)
        max_score += 30

        if change_percent > 2:
            score += 30
            rules_applied.append({
                "rule": "Strong Positive Momentum",
                "value": f"+{change_percent}%",
                "weight": 30,
                "impact": "positive",
                "reasoning": "Stock showing strong upward momentum"
            })
        elif change_percent > 0.5:
            score += 20
            rules_applied.append({
                "rule": "Moderate Positive Momentum",
                "value": f"+{change_percent}%",
                "weight": 20,
                "impact": "positive",
                "reasoning": "Stock showing moderate upward momentum"
            })
        elif change_percent < -2:
            score += 5
            rules_applied.append({
                "rule": "Strong Negative Momentum",
                "value": f"{change_percent}%",
                "weight": 5,
                "impact": "negative",
                "reasoning": "Stock showing strong downward momentum"
            })
        else:
            score += 15
            rules_applied.append({
                "rule": "Neutral Momentum",
                "value": f"{change_percent}%",
                "weight": 15,
                "impact": "neutral",
                "reasoning": "Stock price relatively stable"
            })

        # Rule 2: Sector Alignment (weight: 20%)
        max_score += 20
        sector = stock_data.get("sector", "Unknown")

        if sector in self.config["preferred_sectors"]:
            score += 20
            rules_applied.append({
                "rule": "Preferred Sector",
                "value": sector,
                "weight": 20,
                "impact": "positive",
                "reasoning": f"{sector} aligns with {self.risk_profile} profile"
            })
        else:
            score += 10
            rules_applied.append({
                "rule": "Non-Preferred Sector",
                "value": sector,
                "weight": 10,
                "impact": "neutral",
                "reasoning": f"{sector} not in preferred sectors"
            })

        # Rule 3: Liquidity Check (weight: 25%)
        max_score += 25
        liquidity = stock_data.get("liquidity", "medium")
        min_liquidity = self.config["min_liquidity"]

        liquidity_rank = {"high": 3, "medium": 2, "low": 1}
        if liquidity_rank.get(liquidity, 2) >= liquidity_rank.get(min_liquidity, 2):
            score += 25
            rules_applied.append({
                "rule": "Sufficient Liquidity",
                "value": liquidity,
                "weight": 25,
                "impact": "positive",
                "reasoning": f"{liquidity.title()} liquidity meets {min_liquidity} requirement"
            })
        else:
            score += 10
            rules_applied.append({
                "rule": "Low Liquidity Warning",
                "value": liquidity,
                "weight": 10,
                "impact": "negative",
                "reasoning": f"{liquidity.title()} liquidity below {min_liquidity} requirement"
            })

        # Rule 4: Volatility Check (weight: 25%)
        max_score += 25
        # Estimate volatility from price range
        current_price = stock_data.get("lastPrice", stock_data.get("current_price", 100))
        high = stock_data.get("high", current_price * 1.02)
        low = stock_data.get("low", current_price * 0.98)

        estimated_volatility = (high - low) / current_price
        volatility_threshold = self.config["volatility_threshold"]

        if estimated_volatility <= volatility_threshold:
            score += 25
            rules_applied.append({
                "rule": "Acceptable Volatility",
                "value": f"{estimated_volatility:.2%}",
                "weight": 25,
                "impact": "positive",
                "reasoning": f"Volatility {estimated_volatility:.2%} within {volatility_threshold:.0%} threshold"
            })
        else:
            score += 10
            rules_applied.append({
                "rule": "High Volatility Warning",
                "value": f"{estimated_volatility:.2%}",
                "weight": 10,
                "impact": "negative",
                "reasoning": f"Volatility {estimated_volatility:.2%} exceeds {volatility_threshold:.0%} threshold"
            })

        # Calculate confidence (0-100)
        confidence = int((score / max_score) * 100)

        # Determine action based on confidence and risk profile
        if confidence >= 75:
            action = Action.BUY
            action_reasoning = f"High confidence ({confidence}%) indicates strong buy signal"
        elif confidence >= 50:
            action = Action.HOLD
            action_reasoning = f"Moderate confidence ({confidence}%) suggests holding position"
        else:
            action = Action.SELL
            action_reasoning = f"Low confidence ({confidence}%) indicates sell/avoid signal"

        # Build comprehensive explanation
        explanation = {
            "action": action.value,
            "confidence": confidence,
            "risk_profile": self.risk_profile.value,
            "summary": action_reasoning,
            "rules_applied": rules_applied,
            "risk_parameters": {
                "max_position_size": f"{self.config['max_position_size']:.1%}",
                "stop_loss": f"{self.config['stop_loss']:.1%}",
                "take_profit": f"{self.config['take_profit']:.1%}",
            },
            "guardrails": {
                "liquidity_check": liquidity_rank.get(liquidity, 2) >= liquidity_rank.get(min_liquidity, 2),
                "volatility_check": estimated_volatility <= volatility_threshold,
                "sector_alignment": sector in self.config["preferred_sectors"],
            },
            "recommendation": self._generate_recommendation(action, stock_data, confidence)
        }

        return action, confidence, explanation

    def _generate_recommendation(self, action: Action, stock_data: Dict, confidence: int) -> str:
        """Generate human-readable recommendation"""
        ticker = stock_data.get("ticker", stock_data.get("symbol", "STOCK"))
        price = stock_data.get("lastPrice", stock_data.get("current_price", 0))

        if action == Action.BUY:
            stop_loss_price = price * (1 - self.config["stop_loss"])
            take_profit_price = price * (1 + self.config["take_profit"])
            return (
                f"BUY {ticker} at ${price:.2f} with {confidence}% confidence. "
                f"Set stop-loss at ${stop_loss_price:.2f} (-{self.config['stop_loss']:.1%}) "
                f"and take-profit at ${take_profit_price:.2f} (+{self.config['take_profit']:.1%}). "
                f"Maximum position size: {self.config['max_position_size']:.1%} of portfolio."
            )
        elif action == Action.HOLD:
            return (
                f"HOLD {ticker} at ${price:.2f}. "
                f"Current signals are mixed with {confidence}% confidence. "
                f"Monitor for stronger buy/sell signals."
            )
        else:
            return (
                f"SELL/AVOID {ticker} at ${price:.2f}. "
                f"Low confidence ({confidence}%) and unfavorable risk/reward profile "
                f"for {self.risk_profile.value} investors."
            )

    def validate_position_size(
        self,
        position_value: float,
        portfolio_value: float
    ) -> Tuple[bool, str]:
        """Validate if position size is within risk limits"""
        position_percentage = position_value / portfolio_value
        max_size = self.config["max_position_size"]

        if position_percentage <= max_size:
            return True, f"Position size {position_percentage:.1%} within {max_size:.1%} limit"
        else:
            return False, f"Position size {position_percentage:.1%} exceeds {max_size:.1%} limit"

    def calculate_position_size(
        self,
        portfolio_value: float,
        stock_price: float,
        confidence: int
    ) -> Dict:
        """Calculate optimal position size based on confidence and risk profile"""
        # Base position size on risk profile
        base_size = self.config["max_position_size"]

        # Adjust by confidence (50-100% confidence scale)
        confidence_factor = max(0.5, confidence / 100)
        recommended_size = base_size * confidence_factor

        # Calculate quantities
        position_value = portfolio_value * recommended_size
        quantity = int(position_value / stock_price)
        actual_value = quantity * stock_price
        actual_percentage = actual_value / portfolio_value

        return {
            "recommended_percentage": f"{recommended_size:.2%}",
            "quantity": quantity,
            "investment_amount": actual_value,
            "actual_percentage": f"{actual_percentage:.2%}",
            "remaining_capital": portfolio_value - actual_value
        }


# Singleton instances for each profile
decision_engines = {
    RiskProfile.CONSERVATIVE: DecisionEngine(RiskProfile.CONSERVATIVE),
    RiskProfile.MODERATE: DecisionEngine(RiskProfile.MODERATE),
    RiskProfile.AGGRESSIVE: DecisionEngine(RiskProfile.AGGRESSIVE),
}
