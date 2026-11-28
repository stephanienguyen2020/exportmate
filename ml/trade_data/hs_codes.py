"""HS codes across editions: the one a company or an article writes (HS 2022 today) -> the HS 2012 code
the trade data and the models use."""

from trade_data.cases import read_concordance, read_hs2012_codes


class ModelProducts:
    """The order's HS code (HS 2022, as companies write them today) -> the HS 2012 code the model
    and the case list use."""

    def __init__(self):
        self.hs2012 = read_hs2012_codes()
        # WITS lists one HS 2012 code for each newer code.
        self.tables = {}
        for edition in ("H6", "H5"):
            table = read_concordance(f"Concordance_{edition}_to_H4.zip")
            self.tables[edition] = dict(zip(table.iloc[:, 0], table.iloc[:, 1]))

    def model_code(self, hs6: str) -> str | None:
        """HS 2022 first, then HS 2017; a code already in HS 2012 stays as it is."""
        for edition in ("H6", "H5"):
            if hs6 in self.tables[edition]:
                return self.tables[edition][hs6]
        return hs6 if hs6 in self.hs2012 else None
