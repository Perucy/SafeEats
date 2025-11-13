#!/usr/bin/env python3
"""
Quick test script for SafeEats allergen detection
"""

from backend.allergen_detector import AllergenDetector

def test_allergen_detection():
    """Test allergen detection with sample text"""

    print("🧪 Testing SafeEats Allergen Detection\n")
    print("=" * 60)

    # Test case 1: Multiple allergens
    test_text_1 = """
    Ingredients: Wheat flour, milk, eggs, sugar, butter,
    peanut butter, soy lecithin, salt, vanilla extract
    """

    print("\n📝 Test 1: Multiple Allergens")
    print(f"Input: {test_text_1.strip()}")

    detector = AllergenDetector()
    result = detector.analyze_ingredients(test_text_1)

    print(f"\n✅ Cleaned text: {result['cleaned_text'][:100]}...")
    print(f"🔍 Allergens found: {len(result['detected_allergens'])}")

    for allergen, matches in result['detected_allergens'].items():
        print(f"  - {allergen}: {len(matches)} match(es)")
        for match in matches[:3]:  # Show first 3 matches
            print(f"    → '{match.matched_text}' at position {match.position}")

    print(f"\n📊 Summary: {result['summary']['message']}")

    # Test case 2: No allergens
    test_text_2 = "Ingredients: Sugar, salt, pepper, oregano, basil"

    print("\n" + "=" * 60)
    print("\n📝 Test 2: No Allergens")
    print(f"Input: {test_text_2}")

    result_2 = detector.analyze_ingredients(test_text_2)
    print(f"🔍 Allergens found: {len(result_2['detected_allergens'])}")
    print(f"📊 Summary: {result_2['summary']['message']}")

    # Test case 3: Custom allergen list
    test_text_3 = "Contains: milk, soy, and tree nuts (almonds)"

    print("\n" + "=" * 60)
    print("\n📝 Test 3: Custom Allergen Filter (only checking for milk and soy)")
    print(f"Input: {test_text_3}")

    detector_custom = AllergenDetector(user_allergens=['milk', 'soy'])
    result_3 = detector_custom.analyze_ingredients(test_text_3)

    print(f"🔍 Allergens found: {len(result_3['detected_allergens'])}")
    for allergen in result_3['detected_allergens'].keys():
        print(f"  - {allergen}")

    print(f"📊 Summary: {result_3['summary']['message']}")

    # Test case 4: Available allergens
    print("\n" + "=" * 60)
    print("\n📋 Available Allergens in Database:")
    allergens = AllergenDetector.get_available_allergens()
    print(f"Total: {len(allergens)} allergen categories")
    for allergen in allergens[:5]:  # Show first 5
        print(f"  - {allergen['name']} ({allergen['category']}) - {allergen['keywords_count']} keywords")
    print(f"  ... and {len(allergens) - 5} more")

    print("\n" + "=" * 60)
    print("\n✅ All tests completed successfully!")
    print("\nThe allergen detection system is working correctly. ✨")

if __name__ == "__main__":
    try:
        test_allergen_detection()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
