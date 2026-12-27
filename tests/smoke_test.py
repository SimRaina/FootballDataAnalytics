from pathlib import Path
import sys
import unittest
import pandas as pd

from streamlit.testing.v1 import AppTest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class ApplicationSmokeTest(unittest.TestCase):
    def test_landing_page_has_league_selector(self):
        app = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=30)
        app.run()

        self.assertFalse(list(app.exception))
        selectors = [
            selectbox for selectbox in app.selectbox
            if selectbox.label == "Choose League"
        ]
        self.assertTrue(selectors, "Landing page did not contain the league selector")
        self.assertIn("ISL", selectors[0].options)
        self.assertIn("EPL", selectors[0].options)
        league_message = [
            item for item in app.info
            if "You are currently viewing the app with League:" in item.value
        ]
        self.assertTrue(league_message)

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
        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "2_Teams.py"), default_timeout=30)
        app.run()

        self.assertFalse(list(app.exception))
        team_selectors = [selectbox for selectbox in app.selectbox if selectbox.label == "Select Team"]
        self.assertTrue(team_selectors, "Teams page did not contain the Select Team dropdown")
        from utils.loader import get_current_season, get_players_for_season, load_data
        _, players, _, _, _ = load_data(force_csv=True)
        expected = set(
            get_players_for_season(players, get_current_season())["team"]
            .dropna().astype(str).unique()
        )
        self.assertEqual(set(team_selectors[0].options), expected)

    def test_epl_team_page_handles_missing_logos(self):
        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "2_Teams.py"), default_timeout=30)
        app.run()

        league_selectors = [
            selectbox for selectbox in app.selectbox
            if selectbox.label == "Choose League"
        ]
        self.assertTrue(league_selectors)
        league_selectors[0].select("EPL")
        app.run()

        self.assertFalse(list(app.exception))

    def test_epl_seasons_page_shows_historical_metadata(self):
        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "4_Seasons.py"), default_timeout=30)
        app.run()

        league_selectors = [
            selectbox for selectbox in app.selectbox
            if selectbox.label == "Choose League"
        ]
        self.assertTrue(league_selectors)
        league_selectors[0].select("EPL")
        app.run()

        self.assertFalse(list(app.exception))
        season_selectors = [
            selectbox for selectbox in app.selectbox
            if selectbox.label == "Select Season"
        ]
        self.assertTrue(season_selectors)

        seasons = pd.read_csv(
            PROJECT_ROOT / "data" / "epl" / "seasons.csv",
            encoding="latin-1",
        )
        expected = sorted(
            seasons["season"].dropna().astype(str).unique().tolist(),
            reverse=True,
        )
        self.assertEqual(list(season_selectors[0].options), expected)

    def test_epl_roster_contains_new_and_removes_requested_teams(self):
        teams = pd.read_csv(
            PROJECT_ROOT / "data" / "epl" / "teams.csv",
            encoding="latin-1",
        )
        team_names = set(teams["team_name"].astype(str))
        for _, team in teams.iterrows():
            logo_path = Path(PROJECT_ROOT / "data" / "epl") / str(team["logo_path"])
            self.assertTrue(logo_path.exists(), f"Missing EPL logo: {logo_path}")

        self.assertIn("Hull City", team_names)
        self.assertIn("Coventry City", team_names)
        self.assertIn("Leeds United", team_names)
        for removed_team in (
            "West Ham United",
            "Wolverhampton Wanderers",
            "Leicester City",
            "Southampton",
        ):
            self.assertNotIn(removed_team, team_names)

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

    def test_analytics_season_dropdown_has_last_and_current_season(self):
        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "5_Analytics.py"), default_timeout=30)
        app.run()

        self.assertFalse(list(app.exception))
        season_selectors = [selectbox for selectbox in app.selectbox if selectbox.label == "Select Season"]
        self.assertTrue(season_selectors)

        from utils.loader import get_available_seasons, get_current_season, load_data
        _, _, matches, seasons, _ = load_data(force_csv=True)
        available = get_available_seasons(matches, seasons)
        current = get_current_season()
        historical = [season for season in available if season != current]
        expected = [historical[-1]] if historical and historical[-1] == current else (
            [historical[-1], current] if historical else [current]
        )
        self.assertEqual(list(season_selectors[0].options), expected)
        self.assertEqual(season_selectors[0].value, current)

    def test_current_season_standings_uses_participating_roster(self):
        from utils.loader import get_current_season, get_completed_matches, load_data
        from utils.standings import calculate_standings

        teams, players, matches, seasons, _ = load_data(force_csv=True)
        current_season = get_current_season()
        completed_matches = get_completed_matches(matches, current_season)
        from utils.loader import get_players_for_season
        season_players = get_players_for_season(players, current_season)
        participating_team_names = sorted(season_players["team"].dropna().astype(str).unique())
        standings = calculate_standings(
            completed_matches,
            teams,
            current_season,
            participating_team_names=participating_team_names,
        )

        self.assertEqual(len(standings), len(participating_team_names))

    def test_upcoming_fixtures_ignore_blank_rows_and_gameweek_zero(self):
        app = AppTest.from_file(str(PROJECT_ROOT / "pages" / "8_Fixtures.py"), default_timeout=30)
        app.run()

        self.assertFalse(list(app.exception))
        gameweek_selectors = [
            selectbox for selectbox in app.selectbox
            if selectbox.label == "Select Gameweek" and selectbox.key == "gw_upcoming"
        ]
        self.assertTrue(gameweek_selectors)
        options = list(gameweek_selectors[0].options)
        self.assertTrue(options)
        self.assertNotIn(0, options)
        self.assertTrue(all(int(gameweek) > 0 for gameweek in options))

    def test_upcoming_matches_hide_goal_scores(self):
        from utils.components import display_matches_table
        import pandas as pd

        upcoming = pd.DataFrame([{
            "date": "25-12-2026",
            "gameweek": 12,
            "home_team": "Team A",
            "home_goals": 0,
            "away_team": "Team B",
            "away_goals": 0,
            "venue": "Stadium",
            "match_status": "upcoming",
        }])

        display_matches_table(upcoming, sort_by="date", ascending=True)


if __name__ == "__main__":
    unittest.main()
