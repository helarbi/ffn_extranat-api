# -*- coding: utf-8 -*-
# NOTE: structures.php and recherche_structures.php are no longer available (404)
# Competition: https://ffn.extranat.fr/webffn/competitions.php?idact=nat
# Performance: https://ffn.extranat.fr/webffn/nat_recherche.php?idact=nat
# Search API: https://ffn.extranat.fr/webffn/_recherche.php
"""Wrapper."""

import json
import re
import urllib
import urllib.request
import sys
from bs4 import BeautifulSoup

from .base import ExtranatObjectCollection
from .competition import Competition
from .location import Region, Departement, Club
from .nageur import Nageur
from .saison import Saison


class Wrapper():
    """CLASS : Wrapper."""

    def __init__(self, showprogress=False):
        """Constructor."""
        self.__region_exception__ = {'25': '988', '26': '971', '27': '972', '28': '973', '29': '974', '30': '987'}
        self.__showprogress__ = showprogress

    @staticmethod
    def __get_parameter__(text, name, default=None):
        """Get parameter."""
        result = default

        start = text.find(name)
        if start >= 0:
            len_name = len(name) + 1
            tmp = text[start + len_name:]
            end = tmp.find("&")
            if end >= 0:
                tmp = tmp[:end]
            result = tmp.strip()

        return result

    @staticmethod
    def __filter_endchar__(text, sfilter):
        """Filter with a end char."""
        result = text

        start = text.find(sfilter)
        if start >= 0:
            result = text[:start]

        return result.strip()

    @staticmethod
    def __filter_beginchar__(text, sfilter):
        """Filter with a begin char."""
        result = text

        start = text.find(sfilter)
        if start >= 0:
            result = text[start + 1:]

        return result.strip()

    def __progress__(self, text):
        if self.__showprogress__:
            sys.stdout.write("\r\x1b[K" + text)
            sys.stdout.flush()

    @staticmethod
    def __search_request__(url):
        """Create a request for the FFN AJAX search endpoint."""
        return urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0',
                'Accept': 'application/json, text/javascript, */*; q=0.01',
                'Referer': 'https://ffn.extranat.fr/webffn/',
                'X-Requested-With': 'XMLHttpRequest',
            })

    def search_clubs(self, query):
        """Search clubs by name (minimum 4 characters).

        Uses the new FFN search API: _recherche.php?go=resultsClub
        Returns a list of clubs matching the query.
        """
        if len(query) < 4:
            raise ValueError("Search query must be at least 4 characters")

        results = ExtranatObjectCollection(Club())

        cmd = f'https://ffn.extranat.fr/webffn/_recherche.php?go=resultsClub&idrch={urllib.parse.quote(query)}'
        with urllib.request.urlopen(self.__search_request__(cmd)) as response:  # nosec
            data = json.loads(response.read().decode('utf-8'))
            for item in data:
                # item format: {"id": "str|1234", "label": "CLUB NAME (1234)"}
                club_id = item.get('id')
                label = item.get('label')
                if (
                    club_id is None
                    and isinstance(label, str)
                    and label.strip().casefold() == "club non trouvé !".casefold()
                ):
                    continue
                if not isinstance(club_id, str) or not isinstance(label, str):
                    raise RuntimeError("FFN returned an invalid club search result")
                club_id = club_id.replace('str|', '')
                # Extract name (remove the ID suffix in parentheses)
                name = self.__filter_endchar__(label, '(')
                results.append(Club(idclub=club_id, name=name, departement=None))

        return results

    def search_swimmers(self, query):
        """Search swimmers by name (minimum 4 characters).

        Uses the new FFN search API: _recherche.php?go=ind
        Returns a list of swimmers matching the query.
        """
        if len(query) < 4:
            raise ValueError("Search query must be at least 4 characters")

        results = ExtranatObjectCollection(Nageur())

        cmd = f'https://ffn.extranat.fr/webffn/_recherche.php?go=ind&idrch={urllib.parse.quote(query)}'
        with urllib.request.urlopen(self.__search_request__(cmd)) as response:  # nosec
            data = json.loads(response.read().decode('utf-8'))
            for item in data:
                # item format: {"iuf": "123456", "ind": "NAME (year) SEX COUNTRY - CLUB", "sex": "#color", "clb": "CLUB"}
                nageur = Nageur()
                nageur.__iuf__ = item['iuf']
                nageur.setnamewithinfo(item['ind'])
                nageur.__sexe__ = 'M' if item['sex'] == '#1e90ff' else 'F'
                results.append(nageur)

        return results

    def get_regions(self):
        """Get regions.

        DEPRECATED: The FFN structures.php endpoint is no longer available.
        Use search_clubs() instead to find clubs by name.
        """
        raise NotImplementedError(
            "The FFN structures.php endpoint is no longer available (HTTP 404). "
            "The hierarchical region/department/club listing has been removed from the FFN website. "
            "Use search_clubs(query) to search for clubs by name instead."
        )

    def get_departements(self):
        """Get Departements.

        DEPRECATED: The FFN structures.php endpoint is no longer available.
        Use search_clubs() instead to find clubs by name.
        """
        raise NotImplementedError(
            "The FFN structures.php endpoint is no longer available (HTTP 404). "
            "The hierarchical region/department/club listing has been removed from the FFN website. "
            "Use search_clubs(query) to search for clubs by name instead."
        )

    def get_clubs(self):
        """Get clubs.

        DEPRECATED: The FFN structures.php endpoint is no longer available.
        Use search_clubs() instead to find clubs by name.
        """
        raise NotImplementedError(
            "The FFN structures.php endpoint is no longer available (HTTP 404). "
            "The hierarchical region/department/club listing has been removed from the FFN website. "
            "Use search_clubs(query) to search for clubs by name instead."
        )

    def get_saison(self, idclub, annee):
        """Get saison (filtre: idclub / annee)."""
        result = Saison(idclub=idclub, saison=annee)

        result.__competitions__ = self.get_competitions(idclub, annee)

        return result

    def get_competitions(self, idclub, annee):
        """Get competitions (filtre: idclub / annee)."""
        # https://ffn.extranat.fr/webffn/competitions.php?idact=nat&idrch=str%7C{idclub}&idann={annee}
        results = ExtranatObjectCollection(Competition())

        cmd = f"https://ffn.extranat.fr/webffn/competitions.php?idact=nat&idrch=str%7C{idclub}&idann={annee}"

        with urllib.request.urlopen(cmd) as url2:  # nosec

            bsdata = BeautifulSoup(url2.read(), 'html.parser')
            items = bsdata.find_all('a')
            for item in items:
                if "href" in item.attrs:
                    val = item["href"]
                    if val.find("resultats.php") >= 0:
                        self.__progress__(item.text)
                        idcpt = val[val.find("idcpt") + 6:]
                        compet = Competition(idclub, idcpt, item.text)
                        event = item.find_parent("div", class_="border-b")
                        date_element = (
                            event.select_one("div.text-blue-600.text-xs.uppercase")
                            if event else None
                        )
                        if date_element:
                            compet.__date__ = date_element.get_text(" ", strip=True)
                        compet.nageurs = self.get_nageur_from_competition(
                            idcpt,
                            idclub,
                            competition_date=compet.date if compet.date != "na" else None
                        )
                        results.append(compet)

        self.__progress__('')

        return results

    def get_nageur_from_competition(self, idcpt, idclub, competition_date=None):
        """Get Nageur from a competition."""
        # https://ffn.extranat.fr/webffn/resultats.php?idact=nat&idcpt={idcpt}&go=res&idclb={idclub}
        cmd = f"https://ffn.extranat.fr/webffn/resultats.php?idact=nat&idcpt={idcpt}&go=res&idclb={idclub}"

        results = ExtranatObjectCollection(Nageur())

        with urllib.request.urlopen(cmd) as url2:  # nosec

            bsdata = BeautifulSoup(url2.read(), 'html.parser')
            pool_match = re.search(
                r'\bBassin de\s+(25|50)\s+m[eè]tres\b',
                bsdata.get_text(" ", strip=True),
                re.IGNORECASE
            )
            bassin = pool_match.group(1) if pool_match else None

            # All swimmers are in <thead> elements within a single table
            # Each swimmer has a <thead> with their info, followed by <tr> rows for their performances
            theads = bsdata.find_all('thead')
            
            for thead in theads:
                # Check if this thead contains swimmer info (has fa-mars or fa-venus icon)
                # Class is "fa fa-mars" or "fa fa-venus" - cls is a list like ['fa', 'fa-mars']
                icons = thead.find_all('i')
                gender_icon = None
                for icon in icons:
                    cls = icon.get('class', [])
                    if 'fa-mars' in cls or 'fa-venus' in cls:
                        gender_icon = icon
                        break
                
                if gender_icon:
                    # This thead contains swimmer info
                    nageur = self.__create_nageur_from_thead(thead)
                    if nageur and nageur.name and nageur.name != '[]':
                        self.__progress__(nageur.name)
                        
                        # Get performances from sibling <tr> elements after this thead
                        # Iterate through next siblings until we hit another thead or end
                        sibling = thead.find_next_sibling()
                        while sibling:
                            if sibling.name == 'thead':
                                break  # Next swimmer
                            if sibling.name == 'tr':
                                tditems = sibling.find_all('td')
                                if len(tditems) >= 7:
                                    nageur.addnage(
                                        nage=tditems[1].text.strip(),
                                        classement=tditems[0].text.strip(),
                                        temps=tditems[4].text.strip(),
                                        points=tditems[6].text.strip(),
                                        bassin=bassin,
                                        date=competition_date)
                            sibling = sibling.find_next_sibling()
                        
                        results.append(nageur)

        self.__progress__('')

        return results

    def __create_nageur_from_thead(self, thead):
        """Create a Nageur from a thead element containing swimmer info."""
        nageur = Nageur()
        
        # The first span may only contain an empty IUF anchor. Use all header
        # text so the swimmer's name, birth details, nationality, and IUF stay
        # together for setnamewithinfo().
        nageur.setnamewithinfo(thead.get_text(" ", strip=True))
        
        # Get gender from icon (class is "fa fa-venus" or "fa fa-mars")
        venus_icon = thead.find('i', class_=lambda x: x and 'fa-venus' in x)
        if venus_icon:
            nageur.__sexe__ = 'F'
        else:
            nageur.__sexe__ = 'M'
        
        # Try to find IUF in a separate span (usually has class "italic")
        iuf_span = thead.find('span', class_='italic')
        if iuf_span:
            iuf_text = iuf_span.text.strip()
            # Extract IUF from format like "[1234567]"
            if iuf_text.startswith('[') and iuf_text.endswith(']'):
                nageur.__iuf__ = iuf_text[1:-1]
        
        return nageur

    def __create_nageur_from_tr(self, item):

        nageur = Nageur()

        # name
        nageur.setnamewithinfo(item.text)
        # sexe (class is "fa fa-venus" or "fa fa-mars")
        venus_icon = item.find('i', class_=lambda x: x and 'fa-venus' in x)
        if venus_icon is None:
            nageur.__sexe__ = 'M'
        else:
            nageur.__sexe__ = 'F'

        return nageur

    def __get_nageur_bage_from_tr(self, tritems, nageur):

        # nages
        bassin = '0'
        for item in tritems:
            thitems = item.find_all('th')
            tditems = item.find_all('td')

            if len(tditems) <= 3:
                if "Bassin : 50" in thitems[0].text:
                    bassin = '50'
                elif "Bassin : 25" in thitems[0].text:
                    bassin = '25'
                else:
                    bassin = '0'
            else:
                nageur.addnage(
                    nage=thitems[0].text,
                    classement=None,
                    temps=tditems[0].text,
                    points=tditems[2].text,
                    bassin=bassin,
                    date=tditems[4].text)

    def get_nageur_mpp(self, iuf):
        """Get Nageur (Meilleures Performances Personnelles)."""
        # https://ffn.extranat.fr/webffn/nat_recherche.php?idrch_id={iuf}&idopt=mpp
        cmd = f"https://ffn.extranat.fr/webffn/nat_recherche.php?idrch_id={iuf}&idopt=mpp"

        self.__progress__(f'{iuf}')

        with urllib.request.urlopen(cmd) as url2:  # nosec

            bsdata = BeautifulSoup(url2.read(), 'html.parser')
            item = bsdata.find("h5")

            # nageur
            nageur = self.__create_nageur_from_tr(item)
            if nageur.name == '[]':
                self.__progress__('')
                return None
            self.__progress__(nageur.name)

            # nages
            self.__get_nageur_bage_from_tr(bsdata.find_all('tr'), nageur)

        self.__progress__('')

        return nageur

    def get_nageur_all(self, iuf):
        """Get Nageur (Meilleures Performances Personnelles)."""
        # https://ffn.extranat.fr/webffn/nat_recherche.php?idrch_id={iuf}&idopt=prf&idbas=25
        # https://ffn.extranat.fr/webffn/nat_recherche.php?idrch_id={iuf}&idopt=prf&idbas=50
        cmd = f"https://ffn.extranat.fr/webffn/nat_recherche.php?idrch_id={iuf}&idopt=prf&idbas=25"

        self.__progress__(f'{iuf}')

        nageur = Nageur()

        with urllib.request.urlopen(cmd) as url2:  # nosec

            bsdata = BeautifulSoup(url2.read(), 'html.parser')
            item = bsdata.find("h5")

            # nageur
            nageur = self.__create_nageur_from_tr(item)
            if nageur.name == '[]':
                self.__progress__('')
                return None
            self.__progress__(nageur.name)

            # nages - 25 m
            self.__get_nageur_bage_from_tr(bsdata.find_all('tr'), nageur)

        # nages - 50 m
        cmd = f"https://ffn.extranat.fr/webffn/nat_recherche.php?idrch_id={iuf}&idopt=prf&idbas=50"

        with urllib.request.urlopen(cmd) as url2:  # nosec

            bsdata = BeautifulSoup(url2.read(), 'html.parser')
            self.__get_nageur_bage_from_tr(bsdata.find_all('tr'), nageur)

        self.__progress__('')

        return nageur
