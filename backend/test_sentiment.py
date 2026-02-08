"""
Quick test script to verify sentiment analysis setup
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")

    try:
        from services.sentiment_analyzer import SentimentAnalyzer
        print("✅ SentimentAnalyzer imported successfully")
    except Exception as e:
        print(f"❌ Failed to import SentimentAnalyzer: {e}")
        return False

    try:
        from services.company_matcher import CompanyMatcher
        print("✅ CompanyMatcher imported successfully")
    except Exception as e:
        print(f"❌ Failed to import CompanyMatcher: {e}")
        return False

    try:
        from services.news_loader import NewsDataLoader
        print("✅ NewsDataLoader imported successfully")
    except Exception as e:
        print(f"❌ Failed to import NewsDataLoader: {e}")
        return False

    return True


def test_data_files():
    """Test that data files exist"""
    print("\nTesting data files...")

    data_dir = Path(__file__).parent.parent / "data"

    files_to_check = [
        data_dir / "companies.csv",
        data_dir / "ilboursa_full_2025_2026.csv",
        data_dir / "tustex_bourse_tunis.csv"
    ]

    all_exist = True
    for file_path in files_to_check:
        if file_path.exists():
            print(f"✅ Found: {file_path.name}")
        else:
            print(f"❌ Missing: {file_path.name}")
            all_exist = False

    return all_exist


def test_company_matcher():
    """Test company matching functionality"""
    print("\nTesting company matcher...")

    try:
        from services.company_matcher import CompanyMatcher

        data_dir = Path(__file__).parent.parent / "data"
        companies_csv = data_dir / "companies.csv"

        matcher = CompanyMatcher(str(companies_csv))
        print(f"✅ Loaded {len(matcher.companies_df)} companies")

        # Test matching
        test_text = "La BIAT a annoncé ses résultats financiers"
        matches = matcher.find_matching_companies(test_text)

        if matches:
            print(f"✅ Found {len(matches)} company match(es) in test text")
            for company_id in matches:
                print(f"   - {matcher.get_company_name(company_id)}")
        else:
            print("⚠️  No matches found (this is OK if BIAT is not in companies.csv)")

        return True

    except Exception as e:
        print(f"❌ Company matcher test failed: {e}")
        return False


def test_news_loader():
    """Test news loading functionality"""
    print("\nTesting news loader...")

    try:
        from services.news_loader import NewsDataLoader

        data_dir = Path(__file__).parent.parent / "data"
        loader = NewsDataLoader(data_dir)

        # Load a small sample
        articles = loader.load_all_news()
        print(f"✅ Loaded {len(articles)} total articles")

        if articles:
            sample = articles[0]
            print(f"✅ Sample article: {sample['title'][:50]}...")

        return True

    except Exception as e:
        print(f"❌ News loader test failed: {e}")
        return False


def test_sentiment_model():
    """Test sentiment analysis model (requires internet for first download)"""
    print("\nTesting sentiment model...")
    print("⚠️  This will download the model (~500MB) on first run")

    try:
        from services.sentiment_analyzer import SentimentAnalyzer

        print("Loading model (this may take a minute)...")
        analyzer = SentimentAnalyzer()
        print("✅ Model loaded successfully")

        # Test analysis
        test_text = "Cette entreprise a réalisé d'excellents résultats financiers."
        result = analyzer.analyze_text(test_text)

        print(f"✅ Sentiment analysis working!")
        print(f"   Label: {result['label']}")
        print(f"   Score: {result['score']:.2f}")

        return True

    except Exception as e:
        print(f"❌ Sentiment model test failed: {e}")
        print(f"   Note: Make sure you have internet connection for first download")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Sentiment Analysis System - Test Suite")
    print("=" * 60)

    results = {
        "Imports": test_imports(),
        "Data Files": test_data_files(),
        "Company Matcher": test_company_matcher(),
        "News Loader": test_news_loader(),
    }

    # Only test model if previous tests passed
    if all(results.values()):
        print("\n" + "=" * 60)
        print("All basic tests passed! Testing sentiment model...")
        print("=" * 60)
        results["Sentiment Model"] = test_sentiment_model()

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:.<40} {status}")

    print("=" * 60)

    if all(results.values()):
        print("\n🎉 All tests passed! System is ready to use.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
