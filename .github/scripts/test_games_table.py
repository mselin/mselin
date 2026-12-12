"""Tests for games_table.py, without the network: python3 -m unittest discover -s .github/scripts"""

import unittest

import games_table

G = [
    {"name": "Game", "summary": "A game.", "play": "https://p/", "source": "https://s/", "tags": []},
    {"name": "Other", "summary": "Another.", "play": "https://q/", "source": "https://t/", "tags": []},
]
README = "\n".join([
    "| What | Details |",
    "|---|---|",
    "| **SID** | A chip |",
    "| **[Game](https://p/)** | Old words. [Play it](https://p/) |",
    "",
    "After the table.",
])


class GamesTable(unittest.TestCase):
    def test_a_row_is_rewritten_and_a_missing_game_added_after_it(self):
        out = games_table.rewrite(README, G).split("\n")
        self.assertEqual(out[3], "| **[Game](https://p/)** | A game. [Play it](https://p/) · [Source](https://s/) |")
        self.assertEqual(out[4], "| **[Other](https://q/)** | Another. [Play it](https://q/) · [Source](https://t/) |")
        self.assertEqual(out[2], "| **SID** | A chip |", "other rows are left alone")
        self.assertEqual(out[6], "After the table.")

    def test_rewriting_twice_changes_nothing(self):
        once = games_table.rewrite(README, G)
        self.assertEqual(once, games_table.rewrite(once, G))

    def test_a_game_without_play_links_to_its_source(self):
        app = {"name": "App", "summary": "An app.", "source": "https://u/", "tags": []}
        want = "| **[App](https://u/)** | An app. [Source](https://u/) |"
        added = games_table.rewrite(README, G + [app])
        self.assertEqual(added.split("\n")[5], want, "added after the other games")
        self.assertEqual(added, games_table.rewrite(added, G + [app]), "and found again by its source link")
        stale = added.replace("An app.", "Old words.")
        self.assertEqual(games_table.rewrite(stale, G + [app]), added)

    def test_a_game_to_download_links_to_its_page(self):
        disk = {"name": "Disk", "summary": "A disk.", "download": "https://d/", "source": "https://s/", "tags": []}
        want = "| **[Disk](https://d/)** | A disk. [Download it](https://d/) · [Source](https://s/) |"
        added = games_table.rewrite(README, G + [disk])
        self.assertEqual(added.split("\n")[5], want, "added after the other games")
        self.assertEqual(added, games_table.rewrite(added, G + [disk]), "and found again by its page")

    def test_a_new_game_goes_in_the_table_of_its_section(self):
        tune = {"name": "Tune", "summary": "A tune.", "source": "https://v/", "tags": [], "section": "music"}
        game = {"name": "Late", "summary": "A game.", "play": "https://w/", "source": "https://x/", "tags": [], "section": "games"}
        placed = [dict(G[0], section="music"), dict(G[1], section="games")]
        readme = "\n".join([
            "| **[Game](https://p/)** | A game. [Play it](https://p/) · [Source](https://s/) |",
            "",
            "## Games",
            "| **[Other](https://q/)** | Another. [Play it](https://q/) · [Source](https://t/) |",
            "",
        ])
        out = games_table.rewrite(readme, placed + [tune, game]).split("\n")
        self.assertEqual(out[1], "| **[Tune](https://v/)** | A tune. [Source](https://v/) |", "with the music")
        self.assertEqual(out[5], "| **[Late](https://w/)** | A game. [Play it](https://w/) · [Source](https://x/) |", "with the games")
        self.assertEqual(len(out), 7)
        self.assertEqual("\n".join(out), games_table.rewrite("\n".join(out), placed + [tune, game]))

    def test_a_utility_is_kept_in_its_own_table(self):
        tool = {"name": "Tool", "summary": "A tool.", "source": "https://z/", "tags": [], "section": "utilities"}
        more = {"name": "More", "summary": "One more.", "source": "https://m/", "tags": [], "section": "utilities"}
        readme = README + "\n\n## Utilities\n| **[Tool](https://z/)** | Old words. [Source](https://z/) |\n"
        out = games_table.rewrite(readme, [dict(g, section="games") for g in G] + [tool, more]).split("\n")
        self.assertEqual(out[9], "| **[Tool](https://z/)** | A tool. [Source](https://z/) |")
        self.assertEqual(out[10], "| **[More](https://m/)** | One more. [Source](https://m/) |", "with the utilities")

    def test_a_section_without_a_table_adds_after_the_last_game(self):
        first = {"name": "First", "summary": "One.", "source": "https://y/", "tags": [], "section": "games"}
        out = games_table.rewrite(README, [dict(g, section="music") for g in G] + [first]).split("\n")
        self.assertEqual(out[5], "| **[First](https://y/)** | One. [Source](https://y/) |")

    def test_no_table_to_add_to_is_an_error(self):
        with self.assertRaises(ValueError):
            games_table.rewrite("Just words.", G)


if __name__ == "__main__":
    unittest.main()
