"""Export utilities — CSV, JSON, Markdown tables."""

from __future__ import annotations

import csv
import io
import json

from .models import Lead, ScanResult


def to_csv(results: list[Lead]) -> str:
    """Export leads as a CSV string.

    Columns: priority, company, city, category, website_url, site_status,
             phone, rating, review_count, notes.
    """
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "Priority",
        "Company",
        "City",
        "Category",
        "Website",
        "Site Status",
        "Phone",
        "Rating",
        "Review Count",
        "Notes",
    ])
    for lead in results:
        b = lead.business
        writer.writerow([
            lead.priority.value,
            b.name,
            b.city,
            b.category,
            b.website_url or "(none)",
            lead.site_status.value,
            b.phone,
            f"{b.rating:.1f}",
            str(b.review_count),
            lead.notes,
        ])
    return buf.getvalue()


def to_json(results: list[Lead] | ScanResult, indent: int = 2) -> str:
    """Export leads as a formatted JSON string."""
    data: dict[str, object] | list[object]
    if isinstance(results, ScanResult):
        data = {
            "city": results.city,
            "niche": results.niche,
            "scanned_at": results.scanned_at,
            "summary": results.summary(),
            "leads": [
                {
                    "priority": lead.priority.value,
                    "company": lead.business.name,
                    "city": lead.business.city,
                    "category": lead.business.category,
                    "website": lead.business.website_url or None,
                    "site_status": lead.site_status.value,
                    "phone": lead.business.phone or None,
                    "rating": lead.business.rating,
                    "review_count": lead.business.review_count,
                    "notes": lead.notes,
                }
                for lead in results.leads
            ],
        }
    else:
        data = [
            {
                "priority": lead.priority.value,
                "company": lead.business.name,
                "city": lead.business.city,
                "category": lead.business.category,
                "website": lead.business.website_url or None,
                "site_status": lead.site_status.value,
                "phone": lead.business.phone or None,
                "rating": lead.business.rating,
                "review_count": lead.business.review_count,
                "notes": lead.notes,
            }
            for lead in results
        ]
    return json.dumps(data, ensure_ascii=False, indent=indent)


def to_markdown_table(results: list[Lead]) -> str:
    """Export leads as a Markdown table string."""
    header = (
        "| Priority | Company | City | Category | Website | Site Status | "
        "Phone | Rating | Reviews | Notes |"
    )
    sep = (
        "|----------|---------|------|----------|---------|-------------|"
        "-------|--------|---------|-------|"
    )
    rows = [header, sep]
    for lead in results:
        b = lead.business
        website = b.website_url or "(none)"
        # Truncate long fields for readability
        name = b.name[:60]
        notes = lead.notes[:120].replace("|", "\\|")
        rows.append(
            f"| {lead.priority.value} | {name} | {b.city} | {b.category} | "
            f"{website} | {lead.site_status.value} | {b.phone} | "
            f"{b.rating:.1f} | {b.review_count} | {notes} |"
        )
    return "\n".join(rows)


def print_summary(result: ScanResult) -> str:
    """Print a human-readable scan summary."""
    s = result.summary()
    return (
        f"Scan: {s['niche']} in {s['city']}\n"
        f"Total businesses found: {s['total_businesses']}\n"
        f"  🔴 HIGH priority: {s['high_priority']} — no website or free subdomain\n"
        f"  🟠 MEDIUM priority: {s['medium_priority']} — poor/builder site\n"
        f"  ⚪ LOW priority: {s['low_priority']} — modern site, not a lead\n"
    )
