"""US-Europe AI shock spillovers: event study, difference-in-differences and VAR.

Command line: ``uv run enc-ad-project --help`` (see ``cli.py``).
In Python or a notebook::

    from enc_ad_project import config as C, data, event_study
    d = data.load()
    event_study.eu_mm(d, "SPREAD", C.EVENTS["deepseek"].day0)
"""


def main() -> None:
    from .cli import app

    app()
