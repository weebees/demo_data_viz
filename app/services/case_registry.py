"""Case study dashboard handlers."""
from app.services.cases import (
    bike_share,
    housing,
    insurance,
    labor_market,
    talent_market,
)

HANDLERS = {
    "talent_market": talent_market,
    "bike_share": bike_share,
    "insurance": insurance,
    "labor_market": labor_market,
    "housing": housing,
}


def get_handler(case_key: str):
    return HANDLERS.get(case_key)
