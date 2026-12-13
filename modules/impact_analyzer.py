"""Produce transparent scenario impact summaries."""


def summarize_impact(selected):
    if not selected:
        return {"sites": 0, "cost": 0.0, "priority": 0.0, "benefit": 0.0}
    return {
        "sites": len(selected),
        "cost": round(sum(float(item.get("cost", 0)) for item in selected), 1),
        "priority": round(sum(float(item.get("priority_score", 0)) for item in selected) / len(selected), 4),
        "benefit": round(sum(float(item.get("estimated_benefit", 0)) for item in selected) / len(selected), 4),
    }


def rank_recommendations(df, limit=8):
    if df is None or df.empty:
        return []
    return df.sort_values("priority_score", ascending=False).head(limit).to_dict("records")
