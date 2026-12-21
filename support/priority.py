
def predict_ticket_priority(description):
    text = description.lower()

    critical_keywords = [
        "server down",
        "server is down",
        "entire system down",
        "all users affected",
        "all users are unable",
        "security breach",
        "data loss",
        "production down",
        "production server"
    ]

    high_keywords = [
        "unable to work",
        "system not working",
        "network down",
        "cannot access",
        "multiple users",
        "urgent"
    ]

    low_keywords = [
        "minor issue",
        "cosmetic",
        "suggestion",
        "how to",
        "general question"
    ]

    if any(word in text for word in critical_keywords):
        return "Critical"

    if any(word in text for word in high_keywords):
        return "High"

    if any(word in text for word in low_keywords):
        return "Low"

    return "Medium"
