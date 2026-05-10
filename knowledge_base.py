# ============================================================
# MEDICAL EXPERT SYSTEM — KNOWLEDGE BASE
# ============================================================
# Stores all diseases, symptoms, rules, and weights.
# This module is the ONLY place clinical data lives.
# The inference engine imports from here.
# ============================================================

# ------------------------------------------------------------------
# SYMPTOM DEFINITIONS
# All possible symptoms the system can reason about.
# Each entry: key -> (display_label, description, keywords_for_nlp)
# ------------------------------------------------------------------
SYMPTOMS = {
    "fever": (
        "Fever / Chills",
        "Body temperature above 38°C (100.4°F), often with shivering",
        ["fever", "hot", "temperature", "chills", "shivering", "feverish", "pyrexia"]
    ),
    "cough": (
        "Cough",
        "Persistent dry or productive cough",
        ["cough", "coughing", "dry cough", "wet cough"]
    ),
    "chest_pain": (
        "Chest Pain",
        "Pain, pressure, or tightness in the chest area",
        ["chest pain", "chest", "chest tightness", "tight chest", "pressure in chest"]
    ),
    "breathing_issue": (
        "Shortness of Breath",
        "Difficulty breathing or feeling breathless",
        ["breath", "breathing", "shortness", "dyspnoea", "dyspnea",
         "can't breathe", "breathless", "difficulty breathing"]
    ),
    "fatigue": (
        "Fatigue / Weakness",
        "Persistent tiredness, lack of energy, or muscle weakness",
        ["tired", "fatigue", "exhausted", "weak", "weakness", "lethargic", "no energy"]
    ),
    "body_pain": (
        "Body / Muscle Aches",
        "Generalised aching in muscles or joints",
        ["body pain", "muscle", "ache", "body ache", "myalgia", "sore all over", "joint pain"]
    ),
    "headache": (
        "Headache",
        "Pain or pressure in the head",
        ["headache", "head pain", "migraine", "head ache", "throbbing head"]
    ),
    "runny_nose": (
        "Runny / Blocked Nose",
        "Nasal discharge or congestion",
        ["runny", "nose", "nasal", "sneezing", "blocked nose", "stuffy", "congestion"]
    ),
    "sore_throat": (
        "Sore Throat",
        "Pain or scratchiness in the throat",
        ["throat", "sore throat", "pharyngitis", "strep", "painful swallowing"]
    ),
    "nausea": (
        "Nausea",
        "Feeling of wanting to vomit",
        ["nausea", "nauseated", "queasy", "sick to my stomach", "feel sick"]
    ),
    "vomiting": (
        "Vomiting",
        "Actually vomiting / throwing up",
        ["vomit", "vomiting", "threw up", "throwing up", "puking"]
    ),
    "diarrhea": (
        "Diarrhea",
        "Loose or watery stools",
        ["diarrhea", "diarrhoea", "loose stool", "watery stool", "runny stool"]
    ),
    "loss_of_taste": (
        "Loss of Taste / Smell",
        "Inability to taste food or detect odours",
        ["taste", "smell", "anosmia", "ageusia", "can't taste", "lost my taste", "no smell"]
    ),
    "wheezing": (
        "Wheezing",
        "High-pitched whistling sound when breathing",
        ["wheeze", "wheezing", "whistling breath"]
    ),
    "left_arm_pain": (
        "Left Arm / Jaw Pain",
        "Radiating pain to the left arm, shoulder, or jaw",
        ["left arm", "jaw", "left side", "arm pain", "radiating pain"]
    ),
    "light_sensitivity": (
        "Light Sensitivity",
        "Eye discomfort or pain caused by bright light",
        ["light sensitive", "photophobia", "bright light", "sensitivity to light", "eyes hurt"]
    ),
    "abdominal_pain": (
        "Abdominal Pain",
        "Pain or cramps in the stomach or abdomen",
        ["stomach", "abdominal", "belly", "abdomen", "cramps", "stomach pain", "tummy"]
    ),
    "swollen_lymph": (
        "Swollen Lymph Nodes",
        "Enlarged or tender lymph nodes in neck, armpits, or groin",
        ["lymph", "swollen glands", "glands", "swollen neck", "tender neck"]
    ),
    "skin_rash": (
        "Skin Rash",
        "Redness, spots, or eruptions on skin",
        ["rash", "spots", "skin", "eruption", "hives", "itchy skin"]
    ),
    "sweating": (
        "Excessive Sweating",
        "Unusual or night sweats",
        ["sweat", "sweating", "night sweat", "drenched", "perspiration"]
    ),
}


# ------------------------------------------------------------------
# DISEASE RULES (Knowledge Base)
# Each disease is a dict with:
#   label       - human-readable name
#   weights     - symptom_key -> score contribution (0-25)
#   threshold   - minimum total score to consider this disease
#   risk        - LOW / MEDIUM / HIGH / CRITICAL
#   tests       - list of recommended diagnostic tests
#   advice      - clinical management advice string
#   description - brief explanation for the patient
# ------------------------------------------------------------------
DISEASES = {
    "COMMON_COLD": {
        "label": "Common Cold",
        "description": "A mild viral infection of the upper respiratory tract.",
        "weights": {
            "runny_nose": 15,
            "sore_throat": 10,
            "cough": 6,
            "headache": 4,
            "fatigue": 3,
        },
        "threshold": 10,
        "risk": "LOW",
        "tests": ["Clinical diagnosis (no lab tests usually needed)"],
        "advice": (
            "Rest, stay hydrated, and use over-the-counter symptom relief "
            "(paracetamol, decongestants). Usually resolves in 7–10 days."
        ),
    },

    "INFLUENZA": {
        "label": "Influenza (Flu)",
        "description": "A contagious respiratory illness caused by influenza viruses.",
        "weights": {
            "fever": 10,
            "body_pain": 12,
            "fatigue": 8,
            "headache": 6,
            "runny_nose": 5,
            "cough": 5,
        },
        "threshold": 15,
        "risk": "MEDIUM",
        "tests": ["Rapid influenza diagnostic test (RIDT)", "Clinical diagnosis"],
        "advice": (
            "Rest and stay hydrated. Antiviral therapy (oseltamivir / Tamiflu) "
            "is most effective when started within 48 hours of symptom onset. "
            "Consider vaccination next season."
        ),
    },

    "COVID_19": {
        "label": "COVID-19",
        "description": "Respiratory illness caused by the SARS-CoV-2 coronavirus.",
        "weights": {
            "fever": 8,
            "cough": 8,
            "breathing_issue": 12,
            "fatigue": 5,
            "loss_of_taste": 20,
            "body_pain": 5,
            "headache": 4,
        },
        "threshold": 15,
        "risk": "HIGH",
        "tests": ["PCR / Antigen test", "SpO2 monitoring", "Chest CT scan"],
        "advice": (
            "Isolate immediately. Arrange a PCR or rapid antigen test. "
            "Monitor oxygen saturation (SpO2). Seek hospital care if SpO2 drops below 94%."
        ),
    },

    "BRONCHITIS": {
        "label": "Bronchitis",
        "description": "Inflammation of the bronchial tubes lining the lungs.",
        "weights": {
            "cough": 15,
            "fatigue": 5,
            "chest_pain": 4,
            "fever": 3,
            "breathing_issue": 4,
        },
        "threshold": 12,
        "risk": "MEDIUM",
        "tests": ["Chest X-Ray", "Sputum culture"],
        "advice": (
            "Steam inhalation, adequate hydration, and rest. "
            "Avoid smoking or smoky environments. "
            "See a doctor if symptoms worsen or last beyond 3 weeks."
        ),
    },

    "PNEUMONIA": {
        "label": "Pneumonia",
        "description": "Infection that inflames air sacs in one or both lungs.",
        "weights": {
            "fever": 10,
            "cough": 8,
            "chest_pain": 10,
            "breathing_issue": 15,
            "fatigue": 5,
            "sweating": 4,
        },
        "threshold": 20,
        "risk": "HIGH",
        "tests": [
            "Chest X-Ray",
            "Complete Blood Count (CBC)",
            "C-Reactive Protein (CRP)",
            "SpO2 / Blood gas",
        ],
        "advice": (
            "Hospital evaluation is recommended. "
            "Antibiotics are likely needed if bacterial pneumonia is confirmed. "
            "Oxygen therapy may be required if saturation is low."
        ),
    },

    "SEVERE_PNEUMONIA": {
        "label": "Severe Pneumonia",
        "description": "Life-threatening pneumonia with respiratory failure.",
        "weights": {
            "fever": 10,
            "cough": 10,
            "breathing_issue": 20,
            "chest_pain": 10,
            "fatigue": 6,
            "sweating": 5,
        },
        "threshold": 30,
        "risk": "CRITICAL",
        "tests": [
            "Chest X-Ray / CT",
            "Arterial Blood Gas (ABG)",
            "CBC, CRP, Procalcitonin",
            "ICU monitoring",
        ],
        "advice": (
            "IMMEDIATE hospital admission required. "
            "Do not delay. Patient may require mechanical ventilation."
        ),
    },

    "ASTHMA": {
        "label": "Asthma Attack",
        "description": "Bronchospasm causing narrowing of the airways.",
        "weights": {
            "breathing_issue": 20,
            "cough": 10,
            "wheezing": 18,
            "chest_pain": 6,
        },
        "threshold": 20,
        "risk": "CRITICAL",
        "tests": [
            "Spirometry",
            "Peak expiratory flow meter",
            "Bronchodilator response test",
        ],
        "advice": (
            "Use your rescue inhaler (salbutamol) IMMEDIATELY. "
            "Sit upright and stay calm. "
            "Call emergency services if there is no improvement within 15 minutes."
        ),
    },

    "HEART_ATTACK": {
        "label": "Myocardial Infarction (Heart Attack)",
        "description": "Blockage of blood supply to the heart muscle.",
        "weights": {
            "chest_pain": 25,
            "breathing_issue": 15,
            "fatigue": 10,
            "left_arm_pain": 20,
            "sweating": 8,
            "nausea": 5,
        },
        "threshold": 25,
        "risk": "CRITICAL",
        "tests": [
            "12-lead ECG (stat)",
            "Troponin I / Troponin T",
            "Chest X-Ray",
            "Echocardiogram",
        ],
        "advice": (
            "*** CALL EMERGENCY SERVICES (911 / 112) NOW *** "
            "Chew 300mg aspirin if not allergic and not contraindicated. "
            "Do NOT drive yourself. Lie down and rest while waiting for help."
        ),
    },

    "GASTROENTERITIS": {
        "label": "Gastroenteritis",
        "description": "Inflammation of the stomach and intestines, usually viral or bacterial.",
        "weights": {
            "nausea": 12,
            "vomiting": 15,
            "diarrhea": 15,
            "abdominal_pain": 10,
            "fatigue": 5,
            "fever": 4,
        },
        "threshold": 15,
        "risk": "MEDIUM",
        "tests": [
            "Stool culture",
            "Electrolyte panel",
            "Abdominal ultrasound (if pain is severe)",
        ],
        "advice": (
            "Oral rehydration salts (ORS), bland BRAT diet (banana, rice, apple, toast). "
            "Seek care immediately if vomiting is severe, persistent, "
            "or signs of dehydration appear (dry mouth, no urination, dizziness)."
        ),
    },

    "MIGRAINE": {
        "label": "Migraine",
        "description": "Recurrent severe headache, often one-sided, with nausea or light sensitivity.",
        "weights": {
            "headache": 20,
            "nausea": 8,
            "light_sensitivity": 15,
            "fatigue": 4,
            "vomiting": 5,
        },
        "threshold": 15,
        "risk": "LOW",
        "tests": [
            "Clinical / neurological examination",
            "MRI (if first severe headache or unusual features)",
        ],
        "advice": (
            "Rest in a dark, quiet room. Apply a cold compress to the forehead. "
            "Use prescribed triptans or NSAIDs. "
            "Identify and avoid personal triggers (stress, certain foods, screen time)."
        ),
    },

    "TONSILLITIS": {
        "label": "Tonsillitis",
        "description": "Infection and inflammation of the tonsils.",
        "weights": {
            "sore_throat": 20,
            "fever": 8,
            "swollen_lymph": 12,
            "headache": 4,
            "fatigue": 4,
        },
        "threshold": 15,
        "risk": "MEDIUM",
        "tests": ["Throat swab culture", "Rapid strep test", "Blood count (CBC)"],
        "advice": (
            "Warm salt-water gargles, adequate fluids, rest. "
            "Antibiotics if streptococcal infection is confirmed. "
            "Consider ENT referral for recurrent episodes."
        ),
    },

    "ALLERGIC_RHINITIS": {
        "label": "Allergic Rhinitis (Hay Fever)",
        "description": "Allergic response causing cold-like symptoms triggered by allergens.",
        "weights": {
            "runny_nose": 15,
            "skin_rash": 6,
            "headache": 5,
            "fatigue": 4,
            "cough": 4,
        },
        "threshold": 12,
        "risk": "LOW",
        "tests": ["Skin prick allergy test", "IgE blood test"],
        "advice": (
            "Avoid known allergens. Use antihistamines (cetirizine, loratadine) "
            "and nasal corticosteroid sprays. "
            "Consider immunotherapy (allergy shots) for long-term management."
        ),
    },
}


# ------------------------------------------------------------------
# RISK LEVELS — colour codes for the GUI
# ------------------------------------------------------------------
RISK_COLORS = {
    "LOW":      "#1D9E75",   # teal-green
    "MEDIUM":   "#BA7517",   # amber
    "HIGH":     "#D85A30",   # orange-red
    "CRITICAL": "#E24B4A",   # red
}

RISK_BG = {
    "LOW":      "#EAF3DE",
    "MEDIUM":   "#FAEEDA",
    "HIGH":     "#FAECE7",
    "CRITICAL": "#FCEBEB",
}
