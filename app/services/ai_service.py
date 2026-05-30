"""
AI/ML health analysis service.

Primary path  : OpenAI GPT API  (requires OPENAI_API_KEY in .env)
Fallback path : Rule-based analysis using standard clinical reference ranges
"""
from ..config import settings


def analyze_health(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    """Return an AI-generated health remark for the given blood-test values."""
    if settings.openai_api_key:
        result = _openai_analysis(glucose, haemoglobin, cholesterol)
        if result:
            return result
    return _rule_based_analysis(glucose, haemoglobin, cholesterol)


# ─────────────────────────────────────────────────────────────────────────────
# OpenAI path
# ─────────────────────────────────────────────────────────────────────────────

def _openai_analysis(glucose: float, haemoglobin: float, cholesterol: float) -> str | None:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)

        prompt = (
            f"Analyze the following blood-test results and provide a concise health assessment "
            f"(2-3 sentences):\n\n"
            f"  • Glucose      : {glucose} mg/dL  (normal fasting: 70–100 mg/dL)\n"
            f"  • Haemoglobin  : {haemoglobin} g/dL  (normal: 12–17.5 g/dL)\n"
            f"  • Cholesterol  : {cholesterol} mg/dL  (desirable: <200 mg/dL)\n\n"
            f"Include: overall status, any health risks indicated, and one actionable recommendation. "
            f"End with a reminder to consult a qualified healthcare professional."
        )

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a medical AI assistant that provides brief, clear health insights "
                        "based on blood-test results. Always recommend consulting a doctor."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=220,
            temperature=0.3,
        )

        return response.choices[0].message.content.strip()

    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Rule-based fallback
# ─────────────────────────────────────────────────────────────────────────────

def _rule_based_analysis(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    issues = []
    recommendations = []

    # Glucose  ────────────────────────────────────────────────────
    if glucose < 70:
        issues.append("low blood sugar (hypoglycaemia)")
        recommendations.append("increase complex-carbohydrate intake and monitor frequently")
    elif 100 <= glucose < 126:
        issues.append("pre-diabetic glucose level")
        recommendations.append("adopt a low-glycaemic diet and increase physical activity")
    elif glucose >= 126:
        issues.append("significantly elevated blood sugar indicating possible diabetes")
        recommendations.append("seek medical evaluation promptly")

    # Haemoglobin  ────────────────────────────────────────────────
    if haemoglobin < 12:
        issues.append("low haemoglobin suggesting anaemia")
        recommendations.append("consider iron-rich foods and ask your doctor about supplementation")
    elif haemoglobin > 17.5:
        issues.append("elevated haemoglobin which may require further investigation")
        recommendations.append("consult a haematologist for evaluation")

    # Cholesterol  ────────────────────────────────────────────────
    if 200 <= cholesterol < 240:
        issues.append("borderline-high cholesterol")
        recommendations.append("adopt a heart-healthy diet low in saturated fats")
    elif cholesterol >= 240:
        issues.append("high cholesterol increasing cardiovascular risk")
        recommendations.append("discuss cholesterol-lowering therapy with your physician")

    # ─── compose remark ──────────────────────────────────────────
    if not issues:
        return (
            "All three blood-test values fall within normal reference ranges. "
            "Glucose, haemoglobin, and cholesterol levels indicate good overall metabolic health. "
            "Continue maintaining a balanced diet and regular physical activity. "
            "Please consult a qualified healthcare professional for a comprehensive evaluation."
        )

    issue_str = ", ".join(issues)
    rec_str = "; ".join(recommendations)

    return (
        f"Blood-test results indicate {issue_str}. "
        f"Recommendations: {rec_str}. "
        f"Please consult a qualified healthcare professional for proper diagnosis and personalised treatment."
    )
