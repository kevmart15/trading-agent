import finnhub
from datetime import datetime, timedelta
from config.settings import FINNHUB_API_KEY


class NewsFetcher:
    def __init__(self):
        self.client = finnhub.Client(api_key=FINNHUB_API_KEY)

    def get_company_news(self, symbol: str, days_back: int = 1) -> list[dict]:
        end = datetime.now()
        start = end - timedelta(days=days_back)
        articles = self.client.company_news(
            symbol,
            _from=start.strftime("%Y-%m-%d"),
            to=end.strftime("%Y-%m-%d"),
        )
        return [
            {
                "headline": a.get("headline", ""),
                "summary": a.get("summary", ""),
                "source": a.get("source", ""),
                "url": a.get("url", ""),
                "datetime": datetime.fromtimestamp(a.get("datetime", 0)).isoformat(),
            }
            for a in articles[:10]
        ]

    def get_market_news(self, category: str = "general") -> list[dict]:
        articles = self.client.general_news(category, min_id=0)
        return [
            {
                "headline": a.get("headline", ""),
                "summary": a.get("summary", ""),
                "source": a.get("source", ""),
                "url": a.get("url", ""),
                "datetime": datetime.fromtimestamp(a.get("datetime", 0)).isoformat(),
            }
            for a in articles[:10]
        ]
