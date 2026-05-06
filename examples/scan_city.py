"""Example: scan businesses in a city and export results.

Usage:
    python examples/scan_city.py
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from maps_lead_scanner import (
    Lead,
    ScanResult,
    SiteStatus,
    YandexMapsScanner,
    check_website,
    classify,
    print_summary,
    to_json,
    to_markdown_table,
)


async def main() -> None:
    # Configuration
    niche = "ремонт обуви"
    city = "Калуга"

    print(f"🔍 Scanning: {niche} in {city}...\n")

    leads: list[Lead] = []
    businesses = []

    async with YandexMapsScanner(headless=True) as scanner:
        async for biz in scanner.search(niche, city, max_results=25):
            businesses.append(biz)

            if biz.website_url:
                site_status = await check_website(biz.website_url)
            else:
                site_status = SiteStatus.NO_WEBSITE

            lead = classify(biz, site_status)
            leads.append(lead)

            emoji = {"HIGH": "🔴", "MEDIUM": "🟠", "LOW": "⚪"}.get(lead.priority.value, "")
            print(f"  {emoji} [{lead.priority.value}] {biz.name} — {lead.site_status.value}")

    result = ScanResult(
        city=city,
        niche=niche,
        businesses=businesses,
        leads=leads,
        scanned_at=datetime.now(timezone.utc).isoformat(),
    )

    print()
    print(print_summary(result))

    # Save results
    json_path = f"leads_{city.lower()}_{niche.replace(' ', '_')}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(to_json(result))

    md_path = json_path.replace(".json", ".md")
    with open(md_path, "w", encoding="utf-8") as f:
        # Only include actionable leads (HIGH + MEDIUM)
        actionable = [l for l in leads if l.priority.value != "LOW"]
        f.write(f"# Lead Report: {niche} in {city}\n\n")
        f.write(print_summary(result))
        f.write("\n\n")
        f.write(to_markdown_table(actionable) if actionable else "(No actionable leads found)\n")

    print(f"\n✅ Results saved to: {json_path}, {md_path}")


if __name__ == "__main__":
    asyncio.run(main())
