"""
Generate morning briefing via Claude.
Usage: python -m scripts.morning_briefing
"""
import sys
import json
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db.database import init_db
from ai.caller import ClaudeCaller
from ai.context_builder import ContextBuilder
from ai.prompts import morning_briefing_prompt
from ai.decision_parser import parse_morning_briefing

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    init_db()
    logger.info("Generating morning briefing...")

    context_builder = ContextBuilder()
    claude = ClaudeCaller()

    ctx = context_builder.build_morning_briefing_context()
    prompt = morning_briefing_prompt(ctx)
    response = claude.call(prompt, "morning_briefing")
    briefing = parse_morning_briefing(response)

    if briefing:
        print("\n=== MORNING BRIEFING ===\n")
        print(f"Market Outlook: {briefing.get('market_outlook', 'N/A').upper()}")
        print(f"Reasoning: {briefing.get('outlook_reasoning', '')}")
        print(f"\nRisk Level: {briefing.get('risk_level', 'N/A')}")
        print(f"Risk Factors: {', '.join(briefing.get('risk_factors', []))}")
        print(f"\nStrategy: {briefing.get('daily_strategy', '')}")

        reviews = briefing.get("position_reviews", [])
        if reviews:
            print("\nPosition Reviews:")
            for r in reviews:
                print(f"  {r['symbol']}: {r['action']} — {r.get('reasoning', '')}")

        adds = briefing.get("watchlist_add", [])
        removes = briefing.get("watchlist_remove", [])
        if adds or removes:
            print(f"\nWatchlist Changes:")
            if adds:
                print(f"  Add: {', '.join(adds)}")
            if removes:
                print(f"  Remove: {', '.join(removes)}")
            print(f"  Reason: {briefing.get('watchlist_reasoning', '')}")
    else:
        print("Failed to generate briefing. Check logs.")


if __name__ == "__main__":
    main()
