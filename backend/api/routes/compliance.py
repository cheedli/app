"""
Compliance & Security endpoints
"""
from fastapi import APIRouter
from datetime import datetime, timezone

router = APIRouter()


@router.get("/overview")
async def get_compliance_overview():
    """Return compliance overview data for the UI"""
    now = datetime.now(timezone.utc).isoformat()

    compliance_items = [
        {
            "title": "Chiffrement des données",
            "description": "Toutes les données sont chiffrées en transit et au repos",
            "status": "active",
        },
        {
            "title": "Traçabilité complète",
            "description": "Journal d'audit de toutes les actions et recommandations",
            "status": "active",
        },
        {
            "title": "Contrôle d'accès",
            "description": "Gestion des rôles et permissions granulaires",
            "status": "active",
        },
        {
            "title": "Rétention des données",
            "description": "Politique de conservation conforme aux réglementations",
            "status": "active",
        },
    ]

    audit_logs = [
        {
            "id": "1",
            "timestamp": "2024-01-15T14:23:00Z",
            "action": "RECOMMENDATION_GENERATED",
            "user": "system",
            "details": "Buy recommendation for BIAT",
        },
        {
            "id": "2",
            "timestamp": "2024-01-15T13:45:00Z",
            "action": "ALERT_TRIGGERED",
            "user": "system",
            "details": "Volume spike on ONE TECH",
        },
        {
            "id": "3",
            "timestamp": "2024-01-15T10:30:00Z",
            "action": "USER_LOGIN",
            "user": "john.doe@example.com",
            "details": "Successful login",
        },
        {
            "id": "4",
            "timestamp": "2024-01-14T16:15:00Z",
            "action": "MODEL_TRAINED",
            "user": "system",
            "details": "LSTM model retrained",
        },
        {
            "id": "5",
            "timestamp": "2024-01-14T09:00:00Z",
            "action": "PORTFOLIO_UPDATED",
            "user": "jane.doe@example.com",
            "details": "Added position in ATTIJARI",
        },
    ]

    transparency = {
        "methodology": "Nos recommandations sont basées sur des modèles de machine learning entraînés sur des données historiques du marché tunisien.",
        "limitations": "Les prévisions ne constituent pas des conseils en investissement. Le passé ne garantit pas les résultats futurs.",
        "data_sources": "BVMT, sources d'actualités tunisiennes, rapports financiers.",
    }

    certifications = ["ISO 27001", "RGPD conforme", "CMF compliant"]

    governance = {
        "sources": ["BVMT (temps réel)", "La Presse", "Leaders", "Tunisie Numérique"],
        "update_frequency": ["Prix: Temps réel", "Sentiment: Toutes les heures", "Modèles: Quotidien", "Backtests: Hebdomadaire"],
        "retention": ["Données de marché: 5 ans", "Logs: 2 ans", "Recommandations: 3 ans", "Données utilisateur: Sur demande"],
    }

    return {
        "updated_at": now,
        "compliance_items": compliance_items,
        "audit_logs": audit_logs,
        "transparency": transparency,
        "certifications": certifications,
        "governance": governance,
    }
