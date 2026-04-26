from app.config import settings

_reader = None


def _get_reader():
    global _reader
    if _reader is None and settings.geoip_db_path:
        try:
            import geoip2.database  # type: ignore

            _reader = geoip2.database.Reader(settings.geoip_db_path)
        except Exception:
            pass
    return _reader


def lookup(ip: str) -> tuple[str | None, str | None]:
    reader = _get_reader()
    if reader is None or not ip or ip in ("127.0.0.1", "::1"):
        return None, None
    try:
        r = reader.city(ip)
        country = r.country.name
        city = r.city.name
        return country, city
    except Exception:
        return None, None
