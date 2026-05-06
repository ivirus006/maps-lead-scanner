"""Lead classification — assign priority to discovered businesses."""

from __future__ import annotations

from .models import Business, Lead, LeadPriority, SiteStatus

__all__ = [
    "classify",
    "LeadPriority",
]


def classify(business: Business, site_status: SiteStatus) -> Lead:
    """Classify a business as a lead with priority.

    Priority logic:
        HIGH   — no website at all, or using a free subdomain
                 (these businesses need a site from scratch or proper domain)
        MEDIUM — using a builder platform (Tilda/Wix), or poor quality site
                 (they have invested *something* but not enough)
        LOW    — modern site already in place (not a lead)

    Args:
        business: The discovered business.
        site_status: Website quality classification from `check_website`.

    Returns:
        A Lead with priority and notes for outreach.
    """
    notes: str

    if site_status == SiteStatus.NO_WEBSITE:
        notes = _build_notes_no_site(business)
        return Lead(
            business=business,
            site_status=site_status,
            priority=LeadPriority.HIGH,
            notes=notes,
        )

    if site_status == SiteStatus.FREE_SUBDOMAIN:
        notes = _build_notes_free_subdomain(business)
        return Lead(
            business=business,
            site_status=site_status,
            priority=LeadPriority.HIGH,
            notes=notes,
        )

    if site_status in (SiteStatus.BUILDER_PLATFORM, SiteStatus.POOR_QUALITY):
        notes = _build_notes_poor_site(business)
        return Lead(
            business=business,
            site_status=site_status,
            priority=LeadPriority.MEDIUM,
            notes=notes,
        )

    # Modern site — low priority
    notes = f"Has a modern website at {business.website_url} — not a lead for creation/redesign."
    return Lead(
        business=business,
        site_status=site_status,
        priority=LeadPriority.LOW,
        notes=notes,
    )


def _build_notes_no_site(business: Business) -> str:
    parts: list[str] = []
    parts.append(f"No website found for \"{business.name}\".")
    if business.phone:
        parts.append(f"Phone: {business.phone}")
    if business.rating:
        parts.append(
            f"Rating: {business.rating}★ ({business.review_count} reviews) "
            f"— established business with budget but no web presence."
        )
    parts.append("Pitch: \"Your competitors have websites — you're losing customers.\"")
    return " ".join(parts)


def _build_notes_free_subdomain(business: Business) -> str:
    parts: list[str] = []
    parts.append(
        f"Free subdomain: {business.website_url} — "
        "looks unprofessional, hard for customers to find."
    )
    if business.phone:
        parts.append(f"Phone: {business.phone}")
    parts.append("Pitch: \"A custom domain builds trust and improves search ranking.\"")
    return " ".join(parts)


def _build_notes_poor_site(business: Business) -> str:
    parts: list[str] = []
    parts.append(
        f"Website at {business.website_url} is slow, outdated, or on a limited builder platform."
    )
    if business.phone:
        parts.append(f"Phone: {business.phone}")
    parts.append("Pitch: \"Your site might be losing mobile customers — let's fix it.\"")
    return " ".join(parts)
