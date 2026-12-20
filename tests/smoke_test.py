from pathlib import Path
import sys
import unittest
import pandas as pd

from streamlit.testing.v1 import AppTest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class ApplicationSmokeTest(unittest.TestCase):
    def test_all_app_pages_load_without_errors(self):
        page_files = [PROJECT_ROOT / "app.py"]
        page_files.extend(sorted((PROJECT_ROOT / "pages").glob("*.py")))

        failures = []
        for page_file in page_files:
            with self.subTest(page=page_file.name):
                app = AppTest.from_file(str(page_file), default_timeout=30)
                app.run()

                exceptions = list(app.exception)
                if exceptions:
                    failures.append(
                        f"{page_file.relative_to(PROJECT_ROOT)}: "
                        + "; ".join(str(item.value) for item in exceptions)
                    )

        self.assertFalse(
            failures,
            "Pages failed to load:\n" + "\n".join(f"- {failure}" for failure in failures),
        )

    def test_teams_dropdown_contains_every_team_csv_entry(self):
        teams_csv = PROJECT_ROOT / "data" / "isl" / "teams.csv"
        team_names = set(
            pd.read_csv(teams_csv, encoding="latin-1")["team_name"].astype(str).tolist()
        )

        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "2_Teams.py"), default_timeout=30)
        app.run()

        self.assertFalse(list(app.exception))
        team_selectors = [selectbox for selectbox in app.selectbox if selectbox.label == "Select Team"]
        self.assertTrue(team_selectors, "Teams page did not contain the Select Team dropdown")

        dropdown_team_names = set(team_selectors[0].options)
        self.assertEqual(team_names, dropdown_team_names)

    def test_mohammedan_sc_selection_is_blocked_on_latest_season(self):
        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "2_Teams.py"), default_timeout=30)
        app.run()

        team_selectors = [selectbox for selectbox in app.selectbox if selectbox.label == "Select Team"]
        self.assertTrue(team_selectors)

        team_selectors[0].select("Mohammedan SC")
        app.run()

        self.assertFalse(list(app.exception))
        updated_team_selectors = [selectbox for selectbox in app.selectbox if selectbox.label == "Select Team"]
        self.assertEqual(updated_team_selectors[0].value, updated_team_selectors[0].options[0])
        self.assertTrue(any("not available for the latest season" in str(info.value) for info in app.info))

    def test_churchill_brothers_players_match_team_name_and_season(self):
        from utils.loader import get_current_season, get_players_for_season, load_data

        teams, players, matches, seasons, _ = load_data(force_csv=True)
        current_season = get_current_season()
        season_players = get_players_for_season(players, current_season)

        churchill_team = teams[
            teams["team_name"].astype(str).str.contains("Churchill", case=False, na=False)
        ].iloc[0]["team_name"]
        churchill_players = season_players[
            season_players["team"].astype(str) == str(churchill_team)
        ]

        self.assertGreater(len(churchill_players), 0)


if __name__ == "__main__":
    unittest.main()
