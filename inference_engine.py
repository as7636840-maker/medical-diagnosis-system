# ============================================================
# MEDICAL EXPERT SYSTEM — INFERENCE ENGINE
# ============================================================
# Implements a forward-chaining inference engine.
# Accepts a set of known facts (symptoms) and fires rules
# from the knowledge base to produce ranked conclusions.
# ============================================================

from knowledge_base import SYMPTOMS, DISEASES


class InferenceEngine:
    """
    Forward-chaining inference engine for medical diagnosis.

    Workflow:
      1. receive_facts()   — load confirmed symptom keys
      2. run()             — fire all matching rules
      3. get_results()     — return ranked list of conclusions
    """

    def __init__(self):
        self.facts: set = set()          # confirmed symptom keys
        self.conclusions: list = []      # list of result dicts

    # ----------------------------------------------------------
    # PUBLIC API
    # ----------------------------------------------------------

    def receive_facts(self, symptom_keys: list[str]) -> None:
        """Load a list of confirmed symptom keys into working memory."""
        self.facts = set(symptom_keys)
        self.conclusions = []

    def run(self) -> None:
        """Fire rules against working memory and populate conclusions."""
        if not self.facts:
            return

        self.conclusions = []
        total_score = 0

        for disease_id, rule in DISEASES.items():
            score = self._evaluate_rule(rule)
            if score >= rule["threshold"]:
                self.conclusions.append({
                    "id":          disease_id,
                    "label":       rule["label"],
                    "description": rule["description"],
                    "score":       score,
                    "risk":        rule["risk"],
                    "tests":       rule["tests"],
                    "advice":      rule["advice"],
                    "matched_symptoms": self._matched_symptoms(rule),
                    "probability": 0.0,   # filled in after normalisation
                })
                total_score += score

        # Normalise to probabilities
        if total_score > 0:
            for c in self.conclusions:
                c["probability"] = round((c["score"] / total_score) * 100, 1)

        # Sort by score descending
        self.conclusions.sort(key=lambda x: x["score"], reverse=True)

    def get_results(self, top_n: int = 3) -> list[dict]:
        """Return the top N conclusions after running the engine."""
        return self.conclusions[:top_n]

    def get_all_results(self) -> list[dict]:
        """Return every conclusion that passed its threshold."""
        return self.conclusions

    # ----------------------------------------------------------
    # NLP HELPER — detect symptoms from free text
    # ----------------------------------------------------------

    @staticmethod
    def extract_symptoms_from_text(text: str) -> set[str]:
        """
        Simple keyword matching to extract symptom keys from
        a free-text description entered by the user.
        Returns a set of symptom keys.
        """
        t = text.lower()
        found = set()
        for key, (label, desc, keywords) in SYMPTOMS.items():
            if any(kw in t for kw in keywords):
                found.add(key)
        return found

    # ----------------------------------------------------------
    # INTERNAL HELPERS
    # ----------------------------------------------------------

    def _evaluate_rule(self, rule: dict) -> int:
        """Sum the weights of every symptom that matches working memory."""
        return sum(
            weight
            for symptom, weight in rule["weights"].items()
            if symptom in self.facts
        )

    def _matched_symptoms(self, rule: dict) -> list[str]:
        """Return labels of symptoms that fired this rule."""
        return [
            SYMPTOMS[sym][0]
            for sym in rule["weights"]
            if sym in self.facts and sym in SYMPTOMS
        ]

    # ----------------------------------------------------------
    # EXPLANATION (why did the engine reach this conclusion?)
    # ----------------------------------------------------------

    def explain(self, disease_id: str) -> str:
        """
        Generate a human-readable explanation for a conclusion.
        Shows which symptoms contributed and their weights.
        """
        rule = DISEASES.get(disease_id)
        if not rule:
            return "No explanation available."

        lines = [f"Explanation for: {rule['label']}", "─" * 40]
        fired = []
        for sym, weight in rule["weights"].items():
            if sym in self.facts:
                label = SYMPTOMS[sym][0] if sym in SYMPTOMS else sym
                fired.append((label, weight))

        if not fired:
            return "No matching symptoms found for this condition."

        lines.append("Symptoms that activated this rule:")
        for label, weight in sorted(fired, key=lambda x: -x[1]):
            lines.append(f"  ✔  {label:<30} weight: {weight}")

        total = sum(w for _, w in fired)
        lines.append(f"\nTotal activation score: {total}  "
                     f"(threshold: {rule['threshold']})")
        lines.append(f"Risk level: {rule['risk']}")
        return "\n".join(lines)
