"""
Portfolio Simulator with Performance Metrics
Calculates ROI, Sharpe Ratio, Max Drawdown, and other metrics
"""
from typing import Dict, List, Optional
import math
from datetime import datetime, timedelta


class PortfolioSimulator:
    """Simulates portfolio performance with realistic metrics"""

    def __init__(self, initial_capital: float):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions: List[Dict] = []
        self.transactions: List[Dict] = []
        self.equity_curve: List[Dict] = []
        self.daily_returns: List[float] = []

    def add_position(
        self,
        ticker: str,
        name: str,
        quantity: int,
        entry_price: float,
        sector: str,
        timestamp: Optional[str] = None
    ) -> Dict:
        """Add a new position to portfolio"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()

        position_value = quantity * entry_price
        self.current_capital -= position_value

        position = {
            "ticker": ticker,
            "name": name,
            "quantity": quantity,
            "entry_price": entry_price,
            "current_price": entry_price,
            "sector": sector,
            "entry_date": timestamp,
            "market_value": position_value,
            "cost_basis": position_value,
            "unrealized_pnl": 0,
            "unrealized_pnl_percent": 0,
        }

        self.positions.append(position)

        # Record transaction
        self.transactions.append({
            "type": "BUY",
            "ticker": ticker,
            "quantity": quantity,
            "price": entry_price,
            "value": position_value,
            "timestamp": timestamp
        })

        return position

    def update_position_price(self, ticker: str, new_price: float) -> Optional[Dict]:
        """Update current price for a position"""
        for position in self.positions:
            if position["ticker"] == ticker:
                position["current_price"] = new_price
                position["market_value"] = position["quantity"] * new_price
                position["unrealized_pnl"] = position["market_value"] - position["cost_basis"]
                position["unrealized_pnl_percent"] = (
                    (position["unrealized_pnl"] / position["cost_basis"]) * 100
                )
                return position
        return None

    def close_position(
        self,
        ticker: str,
        exit_price: float,
        timestamp: Optional[str] = None
    ) -> Optional[Dict]:
        """Close a position and realize P&L"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()

        for i, position in enumerate(self.positions):
            if position["ticker"] == ticker:
                exit_value = position["quantity"] * exit_price
                realized_pnl = exit_value - position["cost_basis"]
                realized_pnl_percent = (realized_pnl / position["cost_basis"]) * 100

                # Add proceeds to capital
                self.current_capital += exit_value

                # Record transaction
                self.transactions.append({
                    "type": "SELL",
                    "ticker": ticker,
                    "quantity": position["quantity"],
                    "price": exit_price,
                    "value": exit_value,
                    "realized_pnl": realized_pnl,
                    "realized_pnl_percent": realized_pnl_percent,
                    "timestamp": timestamp
                })

                # Remove position
                closed_position = self.positions.pop(i)
                closed_position["exit_price"] = exit_price
                closed_position["exit_date"] = timestamp
                closed_position["realized_pnl"] = realized_pnl
                closed_position["realized_pnl_percent"] = realized_pnl_percent

                return closed_position

        return None

    def get_portfolio_value(self) -> float:
        """Calculate total portfolio value (cash + positions)"""
        positions_value = sum(p["market_value"] for p in self.positions)
        return self.current_capital + positions_value

    def calculate_metrics(self) -> Dict:
        """Calculate comprehensive portfolio metrics"""
        total_value = self.get_portfolio_value()
        total_invested = sum(p["cost_basis"] for p in self.positions)
        positions_value = sum(p["market_value"] for p in self.positions)

        # ROI
        total_return = total_value - self.initial_capital
        roi = (total_return / self.initial_capital) * 100

        # Unrealized P&L
        unrealized_pnl = positions_value - total_invested

        # Realized P&L from closed trades
        realized_pnl = sum(
            t.get("realized_pnl", 0)
            for t in self.transactions
            if t["type"] == "SELL"
        )

        # Calculate Sharpe Ratio (simplified)
        sharpe_ratio = self._calculate_sharpe_ratio()

        # Calculate Max Drawdown
        max_drawdown = self._calculate_max_drawdown()

        # Win Rate
        win_rate = self._calculate_win_rate()

        # Sector allocation
        sector_allocation = self._calculate_sector_allocation()

        return {
            "summary": {
                "initial_capital": self.initial_capital,
                "current_value": total_value,
                "cash_available": self.current_capital,
                "positions_value": positions_value,
                "total_return": total_return,
                "total_return_percent": roi,
            },
            "performance": {
                "roi": f"{roi:.2f}%",
                "sharpe_ratio": sharpe_ratio,
                "max_drawdown": f"{max_drawdown:.2f}%",
                "win_rate": f"{win_rate:.1f}%",
                "total_trades": len([t for t in self.transactions if t["type"] == "SELL"]),
            },
            "pnl": {
                "realized": realized_pnl,
                "realized_percent": (realized_pnl / self.initial_capital * 100) if realized_pnl else 0,
                "unrealized": unrealized_pnl,
                "unrealized_percent": (unrealized_pnl / total_invested * 100) if total_invested else 0,
                "total": realized_pnl + unrealized_pnl,
            },
            "allocation": {
                "cash_percent": (self.current_capital / total_value * 100) if total_value else 100,
                "invested_percent": (positions_value / total_value * 100) if total_value else 0,
                "sector_allocation": sector_allocation,
            },
            "positions_count": len(self.positions),
        }

    def _calculate_sharpe_ratio(self, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe Ratio (annualized)"""
        if len(self.daily_returns) < 2:
            return 0.0

        mean_return = sum(self.daily_returns) / len(self.daily_returns)
        variance = sum((r - mean_return) ** 2 for r in self.daily_returns) / len(self.daily_returns)
        std_dev = math.sqrt(variance)

        if std_dev == 0:
            return 0.0

        # Annualize (assuming 252 trading days)
        annualized_return = mean_return * 252
        annualized_std = std_dev * math.sqrt(252)

        sharpe = (annualized_return - risk_free_rate) / annualized_std
        return round(sharpe, 2)

    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown from equity curve"""
        if not self.equity_curve:
            return 0.0

        peak = self.equity_curve[0]["value"]
        max_dd = 0.0

        for point in self.equity_curve:
            value = point["value"]
            if value > peak:
                peak = value
            drawdown = ((peak - value) / peak) * 100
            if drawdown > max_dd:
                max_dd = drawdown

        return round(max_dd, 2)

    def _calculate_win_rate(self) -> float:
        """Calculate win rate from closed trades"""
        closed_trades = [t for t in self.transactions if t["type"] == "SELL"]

        if not closed_trades:
            return 0.0

        winning_trades = sum(1 for t in closed_trades if t.get("realized_pnl", 0) > 0)
        return (winning_trades / len(closed_trades)) * 100

    def _calculate_sector_allocation(self) -> Dict[str, float]:
        """Calculate allocation by sector"""
        total_value = sum(p["market_value"] for p in self.positions)

        if total_value == 0:
            return {}

        sector_values = {}
        for position in self.positions:
            sector = position["sector"]
            sector_values[sector] = sector_values.get(sector, 0) + position["market_value"]

        return {
            sector: round((value / total_value) * 100, 2)
            for sector, value in sector_values.items()
        }

    def record_daily_snapshot(self):
        """Record current portfolio value for equity curve"""
        total_value = self.get_portfolio_value()
        daily_return = 0.0

        if self.equity_curve:
            previous_value = self.equity_curve[-1]["value"]
            daily_return = ((total_value - previous_value) / previous_value) * 100

        self.daily_returns.append(daily_return / 100)  # Store as decimal

        self.equity_curve.append({
            "date": datetime.now().isoformat(),
            "value": total_value,
            "return": daily_return,
            "cash": self.current_capital,
            "positions_value": sum(p["market_value"] for p in self.positions)
        })

    def get_detailed_report(self) -> Dict:
        """Generate detailed portfolio report"""
        metrics = self.calculate_metrics()

        return {
            **metrics,
            "positions": [
                {
                    "ticker": p["ticker"],
                    "name": p["name"],
                    "quantity": p["quantity"],
                    "entry_price": p["entry_price"],
                    "current_price": p["current_price"],
                    "market_value": p["market_value"],
                    "cost_basis": p["cost_basis"],
                    "unrealized_pnl": p["unrealized_pnl"],
                    "unrealized_pnl_percent": f"{p['unrealized_pnl_percent']:.2f}%",
                    "weight": f"{(p['market_value'] / self.get_portfolio_value() * 100):.2f}%",
                    "sector": p["sector"],
                }
                for p in self.positions
            ],
            "recent_transactions": self.transactions[-10:],  # Last 10 transactions
            "equity_curve": self.equity_curve[-30:],  # Last 30 days
        }
