"""
Allergen Detection Module
Detects common allergens in ingredient text extracted from food labels.
"""

import re
from typing import List, Dict, Set
from dataclasses import dataclass


@dataclass
class AllergenMatch:
    """Represents a detected allergen match"""
    allergen: str
    matched_text: str
    category: str
    position: int


class AllergenDetector:
    """Detects allergens in ingredient text"""

    # Comprehensive allergen database
    ALLERGEN_DATABASE = {
        "milk": {
            "category": "Dairy",
            "keywords": [
                "milk", "butter", "cream", "cheese", "yogurt", "whey", "casein",
                "lactose", "curds", "ghee", "buttermilk", "half and half",
                "sour cream", "ice cream", "custard", "pudding", "dairy"
            ],
            "patterns": [
                r"\bmilk\b", r"\bbutter\b", r"\bcream\b", r"\bcheese\b",
                r"\bwhey\b", r"\bcasein\b", r"\blactose\b", r"\bdairy\b"
            ]
        },
        "eggs": {
            "category": "Eggs",
            "keywords": [
                "egg", "eggs", "albumin", "mayonnaise", "meringue",
                "egg white", "egg yolk", "ovomucin", "lysozyme"
            ],
            "patterns": [
                r"\begg\b", r"\beggs\b", r"\balbumin\b", r"\bmayonnaise\b"
            ]
        },
        "fish": {
            "category": "Fish",
            "keywords": [
                "fish", "salmon", "tuna", "cod", "bass", "anchovy",
                "catfish", "pollock", "tilapia", "fish sauce", "worcestershire"
            ],
            "patterns": [
                r"\bfish\b", r"\bsalmon\b", r"\btuna\b", r"\banchovies?\b"
            ]
        },
        "shellfish": {
            "category": "Shellfish",
            "keywords": [
                "shellfish", "crab", "lobster", "shrimp", "prawn", "crawfish",
                "crayfish", "oyster", "clam", "mussel", "scallop"
            ],
            "patterns": [
                r"\bshellfish\b", r"\bcrab\b", r"\blobster\b", r"\bshrimp\b",
                r"\bprawn\b", r"\boyster\b"
            ]
        },
        "tree_nuts": {
            "category": "Tree Nuts",
            "keywords": [
                "almond", "cashew", "walnut", "pecan", "pistachio",
                "hazelnut", "macadamia", "brazil nut", "pine nut",
                "chestnut", "nut", "nuts"
            ],
            "patterns": [
                r"\balmond\b", r"\bcashew\b", r"\bwalnut\b", r"\bpecan\b",
                r"\bpistachio\b", r"\bhazelnut\b", r"\bnut\b", r"\bnuts\b"
            ]
        },
        "peanuts": {
            "category": "Peanuts",
            "keywords": [
                "peanut", "peanuts", "groundnut", "peanut butter",
                "peanut oil", "arachis oil"
            ],
            "patterns": [
                r"\bpeanut\b", r"\bpeanuts\b", r"\bgroundnut\b"
            ]
        },
        "wheat": {
            "category": "Wheat/Gluten",
            "keywords": [
                "wheat", "flour", "bread", "pasta", "gluten", "semolina",
                "durum", "farina", "graham", "spelt", "triticale",
                "wheat bran", "wheat germ"
            ],
            "patterns": [
                r"\bwheat\b", r"\bflour\b", r"\bgluten\b", r"\bsemolina\b",
                r"\bspelt\b"
            ]
        },
        "soy": {
            "category": "Soy",
            "keywords": [
                "soy", "soya", "soybean", "tofu", "edamame", "miso",
                "tempeh", "soy sauce", "soy protein", "lecithin",
                "textured vegetable protein", "tvp"
            ],
            "patterns": [
                r"\bsoy\b", r"\bsoya\b", r"\bsoybean\b", r"\btofu\b",
                r"\bedamame\b", r"\bmiso\b"
            ]
        },
        "sesame": {
            "category": "Sesame",
            "keywords": [
                "sesame", "tahini", "sesame seed", "sesame oil",
                "sesamol", "sesamolina"
            ],
            "patterns": [
                r"\bsesame\b", r"\btahini\b"
            ]
        },
        "sulfites": {
            "category": "Sulfites",
            "keywords": [
                "sulfite", "sulfur dioxide", "sodium sulfite",
                "sodium bisulfite", "potassium bisulfite",
                "sodium metabisulfite", "potassium metabisulfite"
            ],
            "patterns": [
                r"\bsulfite\b", r"\bsulphite\b", r"\bsulfur dioxide\b"
            ]
        },
        "mustard": {
            "category": "Mustard",
            "keywords": [
                "mustard", "mustard seed", "mustard flour"
            ],
            "patterns": [
                r"\bmustard\b"
            ]
        },
        "celery": {
            "category": "Celery",
            "keywords": [
                "celery", "celeriac", "celery seed"
            ],
            "patterns": [
                r"\bcelery\b", r"\bceleriac\b"
            ]
        },
        "lupin": {
            "category": "Lupin",
            "keywords": [
                "lupin", "lupine", "lupin flour"
            ],
            "patterns": [
                r"\blupin\b", r"\blupine\b"
            ]
        },
        "molluscs": {
            "category": "Molluscs",
            "keywords": [
                "mollusk", "mollusc", "squid", "octopus", "cuttlefish",
                "snail", "abalone"
            ],
            "patterns": [
                r"\bmollus[ck]\b", r"\bsquid\b", r"\boctopus\b"
            ]
        }
    }

    def __init__(self, user_allergens: List[str] = None):
        """
        Initialize the allergen detector

        Args:
            user_allergens: List of allergen keys the user is allergic to
                          If None, checks for all allergens
        """
        self.user_allergens = user_allergens or list(self.ALLERGEN_DATABASE.keys())

    def clean_text(self, text: str) -> str:
        """
        Clean extracted text for better allergen detection

        Args:
            text: Raw text extracted from OCR

        Returns:
            Cleaned text
        """
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s,.\-()]', '', text)

        return text.strip()

    def detect_allergens(self, text: str) -> Dict[str, List[AllergenMatch]]:
        """
        Detect allergens in the given text

        Args:
            text: Ingredient text to analyze

        Returns:
            Dictionary mapping allergen names to list of matches
        """
        if not text:
            return {}

        cleaned_text = self.clean_text(text)
        detected = {}

        for allergen_key in self.user_allergens:
            if allergen_key not in self.ALLERGEN_DATABASE:
                continue

            allergen_data = self.ALLERGEN_DATABASE[allergen_key]
            matches = []

            # Check keywords
            for keyword in allergen_data["keywords"]:
                if keyword in cleaned_text:
                    # Find all positions of this keyword
                    start = 0
                    while True:
                        pos = cleaned_text.find(keyword, start)
                        if pos == -1:
                            break

                        matches.append(AllergenMatch(
                            allergen=allergen_key,
                            matched_text=keyword,
                            category=allergen_data["category"],
                            position=pos
                        ))
                        start = pos + 1

            # Check regex patterns for more precise matching
            for pattern in allergen_data["patterns"]:
                for match in re.finditer(pattern, cleaned_text, re.IGNORECASE):
                    matches.append(AllergenMatch(
                        allergen=allergen_key,
                        matched_text=match.group(0),
                        category=allergen_data["category"],
                        position=match.start()
                    ))

            if matches:
                # Remove duplicate matches
                unique_matches = []
                seen_positions = set()
                for match in matches:
                    if match.position not in seen_positions:
                        unique_matches.append(match)
                        seen_positions.add(match.position)

                detected[allergen_key] = unique_matches

        return detected

    def get_allergen_summary(self, detected: Dict[str, List[AllergenMatch]]) -> Dict:
        """
        Generate a summary of detected allergens

        Args:
            detected: Dictionary of detected allergens from detect_allergens()

        Returns:
            Summary dictionary with counts and categories
        """
        if not detected:
            return {
                "is_safe": True,
                "total_allergens_found": 0,
                "allergens": [],
                "message": "No allergens detected! This product appears safe."
            }

        allergen_summary = []
        categories = set()

        for allergen_key, matches in detected.items():
            allergen_info = self.ALLERGEN_DATABASE[allergen_key]
            categories.add(allergen_info["category"])

            allergen_summary.append({
                "allergen": allergen_key,
                "category": allergen_info["category"],
                "match_count": len(matches),
                "matched_terms": list(set(m.matched_text for m in matches))
            })

        return {
            "is_safe": False,
            "total_allergens_found": len(detected),
            "categories": list(categories),
            "allergens": allergen_summary,
            "message": f"⚠️ Warning: {len(detected)} allergen(s) detected!"
        }

    def analyze_ingredients(self, text: str) -> Dict:
        """
        Full analysis pipeline: detect allergens and generate summary

        Args:
            text: Raw ingredient text

        Returns:
            Complete analysis result
        """
        detected = self.detect_allergens(text)
        summary = self.get_allergen_summary(detected)

        return {
            "original_text": text,
            "cleaned_text": self.clean_text(text),
            "detected_allergens": detected,
            "summary": summary
        }

    @classmethod
    def get_available_allergens(cls) -> List[Dict]:
        """
        Get list of all available allergens in the database

        Returns:
            List of allergen information dictionaries
        """
        allergens = []
        for key, data in cls.ALLERGEN_DATABASE.items():
            allergens.append({
                "id": key,
                "name": key.replace("_", " ").title(),
                "category": data["category"],
                "keywords_count": len(data["keywords"])
            })
        return allergens
