import io
import unittest
from unittest.mock import patch

from extranatapi.wrapper import Wrapper


class GetNageurFromCompetitionTests(unittest.TestCase):
    @patch("extranatapi.wrapper.urllib.request.urlopen")
    def test_extracts_swimmer_when_header_starts_with_empty_span(self, urlopen):
        html = b"""
        <table>
          <thead>
            <tr><td>
              <span id="1573168"></span>
              <span>RENARD Francis (1965/61 ans) <i class="fa fa-mars"></i> FRA</span>
              <span class="italic">[1573168]</span>
            </td></tr>
          </thead>
          <tr>
            <td>14e</td><td>400 Nage Libre Messieurs</td><td>Series</td>
            <td></td><td>05:57.89</td><td></td><td>723 pts</td>
          </tr>
        </table>
        """
        urlopen.return_value = io.BytesIO(html)

        swimmers = Wrapper().get_nageur_from_competition("94627", "448")

        self.assertEqual(len(swimmers), 1)
        swimmer = swimmers[0]
        self.assertEqual(swimmer.name, "RENARD Francis")
        self.assertEqual(swimmer.iuf, "1573168")
        self.assertEqual(swimmer.yearofbirth, "1965")
        self.assertEqual(swimmer.sexe, "M")
        self.assertEqual(len(swimmer.nages), 1)


class SearchSwimmersTests(unittest.TestCase):
    @patch("extranatapi.wrapper.urllib.request.urlopen")
    def test_sends_ajax_headers_to_ffn_search(self, urlopen):
        response = b'[{"iuf":"4400146","ind":"RENARD Adrien (2009) H FRA - CLUB","sex":"#1e90ff","clb":"CLUB"}]'
        urlopen.return_value = io.BytesIO(response)

        swimmers = Wrapper().search_swimmers("RENARD")

        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
        self.assertEqual(request.get_header("X-requested-with"), "XMLHttpRequest")
        self.assertEqual(request.get_header("Referer"), "https://ffn.extranat.fr/webffn/")
        self.assertEqual(len(swimmers), 1)
        self.assertEqual(swimmers[0].name, "RENARD Adrien")


class SearchClubsTests(unittest.TestCase):
    @patch("extranatapi.wrapper.urllib.request.urlopen")
    def test_returns_empty_list_when_ffn_reports_no_club(self, urlopen):
        response = '[{"label":"club non trouvé !","id":null}]'.encode("utf-8")
        urlopen.return_value = io.BytesIO(response)

        clubs = Wrapper().search_clubs("saint-germain")

        self.assertEqual(len(clubs), 0)


class GetCompetitionsMetadataTests(unittest.TestCase):
    @patch("extranatapi.wrapper.urllib.request.urlopen")
    def test_sets_pool_and_competition_date_on_performances(self, urlopen):
        competitions_page = b"""
        <div class="border-b pb-2 mt-4">
          <div><div class="text-blue-600 text-xs uppercase">
            Mardi 18/08 - Lundi 24/08/2026
          </div></div>
          <div><div><a href="resultats.php?idact=nat&idcpt=94627">Meeting</a></div>
            <div><span>POOL CITY</span></div>
          </div>
        </div>
        """
        results_page = """
        <div>Bassin de 50 mètres</div>
        <table>
          <thead>
            <tr><td>
              <span id="1573168"></span>
              <span>RENARD Francis (1965/61 ans) <i class="fa fa-mars"></i> FRA</span>
              <span class="italic">[1573168]</span>
            </td></tr>
          </thead>
          <tr>
            <td>14e</td><td>400 Nage Libre Messieurs</td><td>Series</td>
            <td></td><td>05:57.89</td><td></td><td>723 pts</td>
          </tr>
        </table>
        """.encode("utf-8")
        urlopen.side_effect = [io.BytesIO(competitions_page), io.BytesIO(results_page)]

        competitions = Wrapper().get_competitions("448", "2026")

        competition = competitions[0]
        performance = competition.nageurs[0].nages[0]
        self.assertEqual(competition.date, "Mardi 18/08 - Lundi 24/08/2026")
        self.assertEqual(performance.bassin, "50")
        self.assertEqual(performance.date, competition.date)


if __name__ == "__main__":
    unittest.main()
