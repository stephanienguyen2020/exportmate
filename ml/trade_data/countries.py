"""Countries as the trade data and the app name them: ISO alpha-2 in Postgres, alpha-3 inside the models,
and the customs unions that open cases as one market (EU, EAEU, GCC)."""

import zipfile
from dataclasses import dataclass

import pandas as pd

from trade_data.common import BACI_CODE_FIXES, BACI_ZIP, CUSTOMS_UNIONS

UNION_NAMES = {"EU": "the EU", "EAEU": "the Eurasian Economic Union", "GCC": "the Gulf states"}
SHORT_NAMES = {"USA": "the US", "GBR": "the UK", "VNM": "Vietnam", "KOR": "South Korea", "TWN": "Taiwan",
               "RUS": "Russia", "CHN": "China", "IRN": "Iran", "TUR": "Türkiye", "CZE": "Czechia"}

@dataclass
class Countries:
    """Alpha-2, alpha-3 and Comtrade/BACI numeric codes, from BACI's country list."""

    iso3_of: dict[str, str]
    iso2_of: dict[str, str]
    numeric_of: dict[str, int]  # alpha-3 -> numeric
    iso3_of_numeric: dict[int, str]
    names: dict[str, str]  # alpha-3 -> display name

    @classmethod
    def load(cls) -> "Countries":
        archive = zipfile.ZipFile(BACI_ZIP)
        name = next(n for n in archive.namelist() if n.startswith("country_codes"))
        table = pd.read_csv(archive.open(name), keep_default_na=False)
        table["iso3"] = table["country_iso3"].replace(BACI_CODE_FIXES)
        table.loc[table["iso3"] == "TWN", "country_iso2"] = "TW"
        table = table[(table["iso3"] != "") & (table["country_iso2"] != "")]
        return cls(
            iso3_of=dict(zip(table["country_iso2"], table["iso3"])),
            iso2_of=dict(zip(table["iso3"], table["country_iso2"])),
            numeric_of=dict(zip(table["iso3"], table["country_code"].astype(int))),
            iso3_of_numeric=dict(zip(table["country_code"].astype(int), table["iso3"])),
            names={**dict(zip(table["iso3"], table["country_name"])), **SHORT_NAMES, **UNION_NAMES},
        )

    def model_market(self, alpha2: str) -> str | None:
        """The market as the model knows it: a customs union, or the country's alpha-3."""
        if alpha2 in CUSTOMS_UNIONS:
            return alpha2
        iso3 = self.iso3_of.get(alpha2)
        union = next((u for u, members in CUSTOMS_UNIONS.items() if iso3 in members), None)
        return union or iso3

    def app_code(self, model_code: str) -> str | None:
        return model_code if model_code in CUSTOMS_UNIONS else self.iso2_of.get(model_code)


def app_market(alpha2: str, countries: Countries) -> str | None:
    """Destination country -> the market stored in Postgres (a union, or the country)."""
    market = countries.model_market(alpha2.upper())
    return countries.app_code(market) if market else None
