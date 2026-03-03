from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from typing import Optional

app = FastAPI(title="$50k MRR Engine")
templates = Jinja2Templates(directory="templates")


def analyze(current_mrr, price, traffic, conversion_rate, fixed_costs):
    TARGET = 50_000

    # Core metrics
    current_customers = current_mrr / price if price > 0 else 0
    required_customers = TARGET / price if price > 0 else 0
    customers_needed = max(0, required_customers - current_customers)

    # Required traffic at current conversion
    conv_decimal = conversion_rate / 100
    required_traffic = (required_customers / conv_decimal) if conv_decimal > 0 else 0
    traffic_gap = max(0, required_traffic - traffic)

    # Required conversion at current traffic
    required_conversion = (required_customers / traffic * 100) if traffic > 0 else 0

    # Profit at $50k
    profit_at_target = TARGET - fixed_costs

    # Bottleneck analysis
    traffic_score = (traffic * conv_decimal) / required_customers if required_customers > 0 else 1
    conversion_score = conv_decimal / (required_customers / traffic) if traffic > 0 and required_customers > 0 else 1
    pricing_score = price / (TARGET / required_customers) if required_customers > 0 else 1

    scores = {
        "traffic": round(min(traffic_score * 100, 100), 1),
        "conversion": round(min(conversion_score * 100, 100), 1),
        "pricing": round(min(pricing_score * 100, 100), 1),
    }

    min_score = min(scores.values())

    if min_score >= 99:
        bottleneck = None
        strategy_text = (
            "Your current metrics can mathematically support $50k MRR.\n\n"
            "Your challenge is execution consistency — not structural leverage.\n"
            "Focus on maintaining performance and compounding your strongest channel."
        )

    else:
        bottleneck = min(scores, key=scores.get)

        if bottleneck == "traffic":
            strategy_text = (
                f"Your math supports $50k — but your reach doesn’t.\n\n"
                f"You need approximately {round(traffic_gap)} additional monthly visitors "
                f"to close the gap.\n\n"
                "Focus on:\n"
                "• One scalable acquisition channel (SEO, paid, partnerships)\n"
                "• Doubling down on your highest-performing source\n"
                "• Eliminating low-leverage traffic experiments"
            )

        elif bottleneck == "conversion":
            strategy_text = (
                f"You don’t need more traffic — you need better monetization.\n\n"
                f"To reach $50k at your current traffic, conversion must rise to "
                f"{round(required_conversion, 2)}%.\n\n"
                "Focus on:\n"
                "• Stronger value proposition above the fold\n"
                "• Clear pricing differentiation\n"
                "• Reducing friction in signup/onboarding"
            )

        elif bottleneck == "pricing":
            strategy_text = (
                "Your growth is constrained by ARPU.\n\n"
                "At your current traffic and conversion, reaching $50k requires "
                "higher revenue per customer.\n\n"
                "Consider:\n"
                "• Introducing tiered pricing\n"
                "• Annual plans with incentives\n"
                "• Premium positioning instead of volume play"
            )

    mrr_gap = max(0, TARGET - current_mrr)
    progress_pct = min(round((current_mrr / TARGET) * 100, 1), 100)

    return {
        "target": TARGET,
        "current_mrr": current_mrr,
        "mrr_gap": mrr_gap,
        "progress_pct": progress_pct,
        "current_customers": round(current_customers, 1),
        "required_customers": round(required_customers, 1),
        "customers_needed": round(customers_needed, 1),
        "required_traffic": round(required_traffic),
        "traffic_gap": round(traffic_gap),
        "required_conversion": round(required_conversion, 2),
        "profit_at_target": round(profit_at_target),
        "bottleneck": bottleneck,
        "bottleneck_message": strategy_text,
        "scores": scores,
    }


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "result": None})


@app.post("/", response_class=HTMLResponse)
async def calculate(
    request: Request,
    current_mrr: float = Form(...),
    price: float = Form(...),
    traffic: float = Form(...),
    conversion_rate: float = Form(...),
    fixed_costs: float = Form(...),
):
    result = analyze(current_mrr, price, traffic, conversion_rate, fixed_costs)
    inputs = {
        "current_mrr": current_mrr,
        "price": price,
        "traffic": int(traffic),
        "conversion_rate": conversion_rate,
        "fixed_costs": fixed_costs,
    }
    return templates.TemplateResponse("index.html", {"request": request, "result": result, "inputs": inputs})
