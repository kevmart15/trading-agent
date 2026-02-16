from data.news import NewsFetcher


class NewsSignalChecker:
    def __init__(self):
        self.fetcher = NewsFetcher()
        self.seen_headlines: set[str] = set()

    def check_symbol(self, symbol: str) -> list[dict]:
        signals = []
        try:
            articles = self.fetcher.get_company_news(symbol, days_back=1)
        except Exception:
            return []

        urgent_keywords = [
            "fda", "approval", "earnings", "beat", "miss", "guidance",
            "lawsuit", "sec", "investigation", "merger", "acquisition",
            "downgrade", "upgrade", "bankruptcy", "recall", "ceo",
        ]

        for article in articles:
            headline = article["headline"]
            if headline in self.seen_headlines:
                continue
            self.seen_headlines.add(headline)

            headline_lower = headline.lower()
            matches = [kw for kw in urgent_keywords if kw in headline_lower]
            if matches:
                signals.append({
                    "type": "news_event",
                    "symbol": symbol,
                    "severity": "high",
                    "detail": headline,
                    "keywords": matches,
                    "article": article,
                })

        return signals
