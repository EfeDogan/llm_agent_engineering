import re
import unicodedata


JARGON_TERMS = [
    "anomali", "vektör", "embedding", "inferans", "tokenizasyon",
    "nöral", "parametre", "hiperparametre", "batch", "epoch"
]


def remove_turkish_chars(text: str) -> str:
    replacements = {
        "ç": "c", "Ç": "C",
        "ğ": "g", "Ğ": "G",
        "ı": "i", "İ": "I",
        "ö": "o", "Ö": "O",
        "ş": "s", "Ş": "S",
        "ü": "u", "Ü": "U",
    }
    for turkish, ascii_char in replacements.items():
        text = text.replace(turkish, ascii_char)
    return text


def validate_summary(summary: str, max_words: int = 50) -> dict:
    issues = []

    if not summary or not summary.strip():
        issues.append("Özet boş")
        return {"valid": False, "word_count": 0, "issues": issues}

    words = summary.split()
    word_count = len(words)

    if word_count > max_words:
        issues.append(f"Özet çok uzun: {word_count} kelime (max {max_words})")

    found_jargon = [t for t in JARGON_TERMS if t.lower() in summary.lower()]
    if found_jargon:
        issues.append(f"Teknik jargon tespit edildi: {', '.join(found_jargon)}")

    return {
        "valid": len(issues) == 0,
        "word_count": word_count,
        "issues": issues
    }


def validate_risk_factors(risk_factors: list) -> dict:
    issues = []

    for factor in risk_factors:
        if any(c in factor for c in "çğıöşüÇĞİÖŞÜ"):
            issues.append(f"Türkçe karakter: '{factor}' -> '{remove_turkish_chars(factor)}'")

        if " " in factor:
            issues.append(f"Boşluk içeriyor: '{factor}' (snake_case olmalı)")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "corrected": [remove_turkish_chars(f).replace(" ", "_") for f in risk_factors]
    }


def validate_event_id(event_id: str, timestamp: str = "") -> dict:
    issues = []

    if event_id in ["benzersiz_olay_kimligi", "N/A", ""]:
        issues.append("event_id placeholder veya boş")

    if not event_id.startswith("OLAY-"):
        issues.append("event_id 'OLAY-' ile başlamalı")

    return {
        "valid": len(issues) == 0,
        "issues": issues
    }


def generate_event_id(timestamp: str) -> str:
    cleaned = timestamp.replace("-", "").replace(":", "").replace("T", "-")
    return f"OLAY-{cleaned[:15]}"
