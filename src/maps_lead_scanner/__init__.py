"""Maps Lead Scanner — automated discovery of businesses with no or weak web presence.

Uses Playwright to scan Yandex Maps for local businesses and classifies them
as potential leads for website creation/redesign services.
"""

from .classifiers import LeadPriority, classify
from .export import to_csv, to_json, to_markdown_table
from .models import Business, Lead, ScanResult, SiteStatus
from .website_checker import check_website


# Lazy import — Playwright is heavy and may not be installed in all contexts
def _get_scanner() -> type:
    from .scanner import YandexMapsScanner

    return YandexMapsScanner


def __getattr__(name: str) -> type:
    if name == "YandexMapsScanner":
        return _get_scanner()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "YandexMapsScanner",
    "Business",
    "Lead",
    "ScanResult",
    "SiteStatus",
    "LeadPriority",
    "classify",
    "check_website",
    "to_csv",
    "to_json",
    "to_markdown_table",
]
__version__ = "0.1.0"
