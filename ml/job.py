"""The Order features job's entry point (the image's ENTRYPOINT). Each run scores what has no score yet:
- trade defence risk (`trade_risk/order_features.py`): orders' pairs (`--unscored-pairs`), named pairs
  (`--pair`), or every pair monthly (no argument);
- harshness, the severity model (`harshness/scoring.py`): the trade measures the news scan saved
  (`--unscored-measures`), or one article's (`--measure-article`)."""

import sys

from harshness import scoring as harshness_scoring
from trade_risk import order_features

HARSHNESS_ARGUMENTS = ("--unscored-measures", "--measure-article")


def main() -> None:
    if any(arg.split("=")[0] in HARSHNESS_ARGUMENTS for arg in sys.argv[1:]):
        harshness_scoring.main()
    else:
        order_features.main()


if __name__ == "__main__":
    main()
