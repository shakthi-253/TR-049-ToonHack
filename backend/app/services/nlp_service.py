from __future__ import annotations


class NLPService:
    def detect_intent(self, query: str) -> str:
        q = query.lower()

        if any(word in q for word in ["exercise", "run", "workout", "jog"]):
            return "exercise"
        if any(word in q for word in ["safe", "outside", "go out", "outdoor"]):
            return "outdoor_safety"
        if "mask" in q:
            return "mask"
        if any(word in q for word in ["school", "child", "kids"]):
            return "school"
        if any(word in q for word in ["commute", "travel", "ride"]):
            return "commute"

        return "general"

    def generate(self, intent: str, advisory: dict, profile: dict) -> dict:
        aqi = advisory["aqi_score"]
        risk = advisory["risk_level"]
        age = profile["age_group"]
        condition = profile["health_condition"]

        if intent == "exercise":
            answer = "Yes, light activity is okay." if aqi <= 80 else "It is better to avoid strenuous exercise outside today."
            follow_up = "Try early morning or the lowest-AQI hour shown in the forecast chart."
        elif intent == "outdoor_safety":
            answer = "Going outside is generally fine for short periods." if aqi <= 70 else "Keep outdoor time short and avoid traffic-heavy roads."
            follow_up = "If symptoms start, move indoors and recheck conditions."
        elif intent == "mask":
            answer = "A well-fitted N95-style mask is useful today." if aqi > 100 else "A mask is optional unless you are especially sensitive or near traffic."
            follow_up = "Masks help most when PM2.5 is the dominant pollutant."
        elif intent == "school":
            answer = "School drop-off is okay, but outdoor play should be limited." if aqi <= 100 else "Consider reducing outdoor playtime and sending a mask if the child is sensitive."
            follow_up = "Children inhale more air relative to body size, so they can be affected faster."
        elif intent == "commute":
            answer = "Commute is manageable, but choose less congested routes if possible." if aqi <= 100 else "Traffic exposure may worsen symptoms during commute."
            follow_up = "Keep car windows closed in dense traffic if the vehicle has cabin filtration."
        else:
            answer = f"Current risk is {risk} with AQI {aqi}."
            follow_up = f"This advice is tuned for a {age} with {condition.replace('_', ' ')}."

        return {"answer": answer, "follow_up": follow_up}