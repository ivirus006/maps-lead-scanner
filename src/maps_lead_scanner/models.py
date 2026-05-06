"""Data models for the maps lead scanner."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, ClassVar


class SiteStatus(StrEnum):
    """Classification of a business's website status."""

    NO_WEBSITE = "no_website"
    FREE_SUBDOMAIN = "free_subdomain"       # e.g. *.clients.site, *.tilda.ws
    BUILDER_PLATFORM = "builder_platform"   # e.g. "Made on Tilda" in footer
    POOR_QUALITY = "poor_quality"           # slow, outdated, broken design
    MODERN = "modern"                       # clean, fast, custom domain


class LeadPriority(StrEnum):
    """Lead priority based on website status and business signals."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


# Known free-builder subdomain patterns
FREE_BUILDER_PATTERNS: frozenset[str] = frozenset({
    "clients.site",
    "tilda.ws",
    "wixsite.com",
    "business.site",
    "ucoz.net",
    "umi.ru",
})

# Footer signatures suggesting a builder was used
BUILDER_FOOTER_SIGNATURES: frozenset[str] = frozenset({
    "сделано на tilda",
    "made on tilda",
    "создано на tilda",
    "powered by wix",
    "сделано на wix",
    "создано с помощью",
    "создано на платформе",
})


@dataclass
class Business:
    """A business discovered on Yandex Maps."""

    name: str
    city: str
    address: str = ""
    phone: str = ""
    website_url: str = ""
    rating: float = 0.0
    review_count: int = 0
    category: str = ""
    yandex_url: str = ""
    has_website: bool = False

    SITE_SIGNALS_JSON: ClassVar[str] = (
        "Array.from(document.querySelectorAll('a[href^=\"http\"]'))"
        ".map(a => ({text: (a.innerText||'').trim().slice(0,80), href: a.href}))"
        ".filter(l => !l.href.includes('yandex') && !l.href.includes('yandex.ru'))"
        ".slice(0, 20)"
    )
    PHONE_SIGNALS_JSON: ClassVar[str] = (
        "(function(){"
        " var t=document.body.innerText;"
        " var m=t.match(/\\+7[\\s\\d()\\-]{8,18}/);"
        " return m ? m[0].slice(0,20) : '';"
        "})()"
    )


@dataclass
class Lead:
    """A classified lead ready for outreach."""

    business: Business
    site_status: SiteStatus
    priority: LeadPriority
    notes: str = ""


@dataclass
class ScanResult:
    """Results of scanning a city+niche combination."""

    city: str
    niche: str
    businesses: list[Business] = field(default_factory=list)
    leads: list[Lead] = field(default_factory=list)
    scanned_at: str = ""

    @property
    def total(self) -> int:
        return len(self.businesses)

    @property
    def high_priority(self) -> list[Lead]:
        return [lead for lead in self.leads if lead.priority == LeadPriority.HIGH]

    @property
    def medium_priority(self) -> list[Lead]:
        return [lead for lead in self.leads if lead.priority == LeadPriority.MEDIUM]

    @property
    def low_priority(self) -> list[Lead]:
        return [lead for lead in self.leads if lead.priority == LeadPriority.LOW]

    def summary(self) -> dict[str, Any]:
        return {
            "city": self.city,
            "niche": self.niche,
            "total_businesses": self.total,
            "high_priority": len(self.high_priority),
            "medium_priority": len(self.medium_priority),
            "low_priority": len(self.leads) - len(self.high_priority) - len(self.medium_priority),
        }
