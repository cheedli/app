"""
Decision & Portfolio endpoints with full explainability
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from pydantic import BaseModel
from api.services.decision_engine import decision_engines, RiskProfile, DecisionEngine
from api.services.portfolio_simulator import PortfolioSimulator
from api.services.stock_aggregator import stock_aggregator

router = APIRouter()

# In-memory portfolio storage (should be database in production)
portfolios = {}


class UserProfile(BaseModel):
    risk_profile: str  # conservative, moderate, aggressive
    capital: float
    goals: Optional[dict] = None


class TradeRequest(BaseModel):
    ticker: str
    action: str  # buy, sell
    quantity: Optional[int] = None
    portfolio_id: str


@router.post("/analyze")
async def analyze_stock_decision(
    ticker: str,
    risk_profile: str = Query("moderate", description="conservative, moderate, or aggressive")
):
    """
    Analyze a stock and get trading decision with full explainability

    Returns detailed reasoning for BUY/SELL/HOLD decision
    """
    try:
        # Validate risk profile
        try:
            profile = RiskProfile(risk_profile.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid risk profile. Must be: conservative, moderate, or aggressive"
            )

        # Get stock data
        stock_data = await stock_aggregator.get_stock_details(ticker.upper())

        if not stock_data:
            raise HTTPException(
                status_code=404,
                detail=f"Stock {ticker} not found"
            )

        # Get decision engine for this profile
        engine = decision_engines[profile]

        # Analyze stock
        action, confidence, explanation = engine.analyze_stock(stock_data)

        return {
            "ticker": ticker.upper(),
            "stock_info": {
                "name": stock_data.get("name"),
                "price": stock_data.get("lastPrice"),
                "change_percent": stock_data.get("changePercent"),
                "sector": stock_data.get("sector"),
            },
            "decision": {
                "action": action.value,
                "confidence": confidence,
                "risk_profile": risk_profile,
            },
            "explainability": explanation,
            "timestamp": stock_data.get("timestamp")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/portfolio/create")
async def create_portfolio(profile: UserProfile):
    """Create a new portfolio simulation"""
    try:
        # Validate risk profile
        if profile.risk_profile.lower() not in ["conservative", "moderate", "aggressive"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid risk profile"
            )

        # Create portfolio simulator
        simulator = PortfolioSimulator(initial_capital=profile.capital)

        # Generate portfolio ID
        portfolio_id = f"portfolio_{len(portfolios) + 1}"

        # Store portfolio
        portfolios[portfolio_id] = {
            "simulator": simulator,
            "risk_profile": profile.risk_profile.lower(),
            "goals": profile.goals or {},
            "created_at": simulator.equity_curve[0]["date"] if simulator.equity_curve else None
        }

        return {
            "portfolio_id": portfolio_id,
            "initial_capital": profile.capital,
            "risk_profile": profile.risk_profile,
            "status": "active",
            "message": "Portfolio created successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/portfolio/trade")
async def execute_trade(trade: TradeRequest):
    """Execute a trade (buy/sell) in portfolio simulation"""
    try:
        # Get portfolio
        if trade.portfolio_id not in portfolios:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        portfolio_data = portfolios[trade.portfolio_id]
        simulator = portfolio_data["simulator"]

        # Get stock data
        stock_data = await stock_aggregator.get_stock_details(trade.ticker.upper())

        if not stock_data:
            raise HTTPException(status_code=404, detail=f"Stock {trade.ticker} not found")

        price = stock_data.get("lastPrice", stock_data.get("current_price"))

        if trade.action.lower() == "buy":
            # Calculate position size if not specified
            if trade.quantity is None:
                profile = RiskProfile(portfolio_data["risk_profile"])
                engine = decision_engines[profile]

                # Get recommended position size
                _, confidence, _ = engine.analyze_stock(stock_data)
                position_sizing = engine.calculate_position_size(
                    simulator.get_portfolio_value(),
                    price,
                    confidence
                )
                quantity = position_sizing["quantity"]
            else:
                quantity = trade.quantity

            # Add position
            position = simulator.add_position(
                ticker=trade.ticker.upper(),
                name=stock_data.get("name", trade.ticker),
                quantity=quantity,
                entry_price=price,
                sector=stock_data.get("sector", "Unknown")
            )

            return {
                "status": "success",
                "trade_type": "BUY",
                "ticker": trade.ticker.upper(),
                "quantity": quantity,
                "price": price,
                "total_cost": quantity * price,
                "position": position,
                "portfolio_value": simulator.get_portfolio_value()
            }

        elif trade.action.lower() == "sell":
            # Close position
            closed_position = simulator.close_position(
                ticker=trade.ticker.upper(),
                exit_price=price
            )

            if not closed_position:
                raise HTTPException(
                    status_code=404,
                    detail=f"No open position for {trade.ticker}"
                )

            return {
                "status": "success",
                "trade_type": "SELL",
                "ticker": trade.ticker.upper(),
                "quantity": closed_position["quantity"],
                "entry_price": closed_position["entry_price"],
                "exit_price": price,
                "realized_pnl": closed_position["realized_pnl"],
                "realized_pnl_percent": f"{closed_position['realized_pnl_percent']:.2f}%",
                "portfolio_value": simulator.get_portfolio_value()
            }

        else:
            raise HTTPException(status_code=400, detail="Invalid action. Use 'buy' or 'sell'")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/portfolio/{portfolio_id}")
async def get_portfolio_status(portfolio_id: str):
    """Get current portfolio status and metrics"""
    try:
        if portfolio_id not in portfolios:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        portfolio_data = portfolios[portfolio_id]
        simulator = portfolio_data["simulator"]

        # Get detailed report
        report = simulator.get_detailed_report()

        return {
            "portfolio_id": portfolio_id,
            "risk_profile": portfolio_data["risk_profile"],
            **report
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/portfolio/{portfolio_id}/update-prices")
async def update_portfolio_prices(portfolio_id: str):
    """Update all position prices with current market data"""
    try:
        if portfolio_id not in portfolios:
            raise HTTPException(status_code=404, detail="Portfolio not found")

        simulator = portfolios[portfolio_id]["simulator"]

        updated_positions = []
        for position in simulator.positions:
            ticker = position["ticker"]

            # Get current price
            stock_data = await stock_aggregator.get_stock_details(ticker)

            if stock_data:
                price = stock_data.get("lastPrice", stock_data.get("current_price"))
                updated = simulator.update_position_price(ticker, price)

                if updated:
                    updated_positions.append({
                        "ticker": ticker,
                        "old_price": position["current_price"],
                        "new_price": price,
                        "unrealized_pnl": updated["unrealized_pnl"],
                        "unrealized_pnl_percent": f"{updated['unrealized_pnl_percent']:.2f}%"
                    })

        # Record daily snapshot
        simulator.record_daily_snapshot()

        return {
            "portfolio_id": portfolio_id,
            "updated_positions": updated_positions,
            "portfolio_value": simulator.get_portfolio_value(),
            "metrics": simulator.calculate_metrics()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/risk-profiles")
async def get_risk_profiles():
    """Get detailed information about all risk profiles"""
    return {
        "profiles": {
            "conservative": {
                "description": "Low risk, stable returns, capital preservation",
                "characteristics": DecisionEngine.RISK_PROFILES[RiskProfile.CONSERVATIVE],
                "ideal_for": "Investors prioritizing capital preservation and steady income"
            },
            "moderate": {
                "description": "Balanced risk/reward, diversified approach",
                "characteristics": DecisionEngine.RISK_PROFILES[RiskProfile.MODERATE],
                "ideal_for": "Investors seeking growth with moderate risk tolerance"
            },
            "aggressive": {
                "description": "High risk, high reward potential, growth-focused",
                "characteristics": DecisionEngine.RISK_PROFILES[RiskProfile.AGGRESSIVE],
                "ideal_for": "Investors with high risk tolerance seeking maximum returns"
            }
        }
    }
