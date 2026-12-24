import unittest
from unittest.mock import patch

import pandas as pd

from src.api.services.ranking_service import compute_rankings


class WeekdayGameRankingTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame(
            [
                ("2026-12-07", "Alice", "Zip", "0:30", 80),
                ("2026-12-07", "Bob", "Zip", "0:30", 60),
                ("2026-12-08", "Alice", "Zip", "1:00", 50),
                ("2026-12-08", "Bob", "Zip", "0:20", 90),
                ("2026-12-14", "Alice", "Zip", "0:10", 100),
                ("2026-12-07", "Bob", "Tango", "0:15", 70),
            ],
            columns=["date", "sender", "game", "play_time", "ceo_percent"],
        )
        self.games = patch("src.api.services.ranking_service.GAMES", ["Zip", "Tango"])
        self.games.start()
        self.addCleanup(self.games.stop)

    def test_weekday_stats_use_only_matching_games_and_dates(self):
        result = compute_rankings(self.data)
        monday = result["per_game_rankings_by_weekday"]["Zip"]["Monday"]
        self.assertEqual(
            monday,
            [
                {
                    "Player": "Alice",
                    "Total Score": 9.0,
                    "Games Played": 2,
                    "Average Time": "0:20",
                    "Minimum Time": "0:10",
                    "Average CEO %": 90.0,
                    "Times N°1": 2,
                },
                {
                    "Player": "Bob",
                    "Total Score": 4.0,
                    "Games Played": 1,
                    "Average Time": "0:30",
                    "Minimum Time": "0:30",
                    "Average CEO %": 60.0,
                    "Times N°1": 1,
                },
            ],
        )
        self.assertEqual(
            result["per_game_rankings_by_weekday"]["Zip"]["Tuesday"][0]["Player"], "Bob"
        )
        self.assertNotIn("Tuesday", result["per_game_rankings_by_weekday"]["Tango"])
        self.assertEqual(result["per_game_rankings"]["Zip"][0]["Total Score"], 12.0)

    def test_date_range_and_single_date_apply_to_weekday_rankings(self):
        ranged = compute_rankings(self.data, day_from="2026-12-08", day_to="2026-12-08")
        self.assertEqual(
            set(ranged["per_game_rankings_by_weekday"]["Zip"]), {"Tuesday"}
        )
        self.assertEqual(
            ranged["per_game_rankings_by_weekday"]["Zip"]["Tuesday"],
            ranged["per_game_rankings"]["Zip"],
        )
        single = compute_rankings(self.data, day_filter="2026-12-07")
        self.assertEqual(
            single["per_game_rankings_by_weekday"]["Zip"]["Monday"],
            single["per_game_rankings"]["Zip"],
        )
        self.assertEqual(single["per_game_rankings"]["Zip"][0]["Score"], 4.0)


if __name__ == "__main__":
    unittest.main()
