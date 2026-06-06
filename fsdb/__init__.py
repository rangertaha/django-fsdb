"""django-fsdb: a reusable Django app for cataloging filesystem files."""

__version_info__ = {
    "major": 0,
    "minor": 0,
    "micro": 1,
    "releaselevel": "final",
    "serial": 1,
}


def get_version(short=False):
    info = __version_info__
    assert info["releaselevel"] in ("alpha", "beta", "final")
    vers = [f"{info['major']}.{info['minor']}"]
    if info["micro"]:
        vers.append(f".{info['micro']}")
    if info["releaselevel"] != "final" and not short:
        vers.append(f"{info['releaselevel'][0]}{info['serial']}")
    return "".join(vers)


__version__ = get_version()
