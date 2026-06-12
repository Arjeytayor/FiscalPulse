"""Quick test of NewsAPI + sentiment pipeline."""

from src.data_fetchers.newsapi_client import NewsAPIClient
from src.nim.sentiment import SentimentAnalyzer

# Test 1: Fetch headlines
print("=" * 60)
print("NewsAPI Test - Fetching headlines for AAPL")
print("=" * 60)

client = NewsAPIClient()
headlines = client.get_headlines("AAPL", days=3)

if not headlines:
    print("ERROR: No headlines returned. Check your NEWSAPI_KEY in .env")
    exit(1)

print(f"\n[OK] Fetched {len(headlines)} headlines:\n")
for i, h in enumerate(headlines[:5], 1):
    print(f"  {i}. {h['title'][:80]}...")
    print(f"     Source: {h['source']}")
    print()

# Test 2: Run AI sentiment on them
print("=" * 60)
print("Sentiment Analysis Test")
print("=" * 60)

analyzer = SentimentAnalyzer()
result = analyzer._batch_score(headlines)

print(f"\n[OK] Sentiment Analysis Complete:")
print(f"   Average Sentiment: {result['average_sentiment']} (range: -1 to +1)")
print(f"   Articles Analyzed: {result['article_count']}")
print(f"   Positive: {result['positive_count']}")
print(f"   Negative: {result['negative_count']}")

print("\n" + "=" * 60)
print("All NewsAPI + Sentiment tests PASSED!")
print("=" * 60)
