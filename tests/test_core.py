"""Tests for maps-lead-scanner."""

from __future__ import annotations

import pytest

from maps_lead_scanner.classifiers import classify
from maps_lead_scanner.export import to_csv, to_json, to_markdown_table
from maps_lead_scanner.models import Business, LeadPriority, SiteStatus


@pytest.fixture
def shoe_repair_biz() -> Business:
    return Business(
        name="Ремонт Обуви",
        city="Калуга",
        address="ул. Ленина, 10",
        phone="+7 (910) 123-45-67",
        rating=4.5,
        review_count=42,
        category="ремонт обуви",
        yandex_url="https://yandex.com/maps/?text=ремонт обуви Калуга",
        has_website=False,
    )


@pytest.fixture
def tilda_biz() -> Business:
    return Business(
        name="Пекарня Уют",
        city="Тула",
        website_url="https://cozy-bakery.tilda.ws",
        rating=3.8,
        review_count=12,
        category="пекарни",
        has_website=True,
    )


@pytest.fixture
def modern_biz() -> Business:
    return Business(
        name="МедЦентр Здоровье",
        city="Москва",
        website_url="https://medcenter-zdorovie.ru",
        rating=4.9,
        review_count=256,
        category="медицина",
        has_website=True,
    )


class TestClassifier:
    def test_no_website_is_high_priority(self, shoe_repair_biz: Business) -> None:
        lead = classify(shoe_repair_biz, SiteStatus.NO_WEBSITE)
        assert lead.priority == LeadPriority.HIGH
        assert "No website" in lead.notes
        assert lead.business.phone in lead.notes

    def test_free_subdomain_is_high_priority(self, tilda_biz: Business) -> None:
        lead = classify(tilda_biz, SiteStatus.FREE_SUBDOMAIN)
        assert lead.priority == LeadPriority.HIGH
        assert "Free subdomain" in lead.notes

    def test_modern_site_is_low_priority(self, modern_biz: Business) -> None:
        lead = classify(modern_biz, SiteStatus.MODERN)
        assert lead.priority == LeadPriority.LOW
        assert "modern" in lead.notes.lower()

    def test_builder_platform_is_medium_priority(self, shoe_repair_biz: Business) -> None:
        shoe_repair_biz.website_url = "https://some-site.tilda.ws"
        lead = classify(shoe_repair_biz, SiteStatus.BUILDER_PLATFORM)
        assert lead.priority == LeadPriority.MEDIUM

    def test_poor_quality_is_medium_priority(self, tilda_biz: Business) -> None:
        lead = classify(tilda_biz, SiteStatus.POOR_QUALITY)
        assert lead.priority == LeadPriority.MEDIUM


class TestExport:
    def test_to_csv(self, shoe_repair_biz: Business, tilda_biz: Business) -> None:
        lead1 = classify(shoe_repair_biz, SiteStatus.NO_WEBSITE)
        lead2 = classify(tilda_biz, SiteStatus.FREE_SUBDOMAIN)
        csv_out = to_csv([lead1, lead2])
        lines = csv_out.strip().split("\r\n" if "\r\n" in csv_out else "\n")
        assert lines[0].startswith("Priority")
        assert "HIGH" in csv_out
        assert "Ремонт Обуви" in csv_out
        assert "Пекарня Уют" in csv_out

    def test_to_json(self, shoe_repair_biz: Business) -> None:
        lead = classify(shoe_repair_biz, SiteStatus.NO_WEBSITE)
        json_out = to_json([lead])
        assert "HIGH" in json_out
        assert "Ремонт Обуви" in json_out

    def test_to_markdown_table(self, shoe_repair_biz: Business, modern_biz: Business) -> None:
        lead1 = classify(shoe_repair_biz, SiteStatus.NO_WEBSITE)
        lead2 = classify(modern_biz, SiteStatus.MODERN)
        md = to_markdown_table([lead1, lead2])
        assert "| Priority |" in md
        assert "HIGH" in md
        assert "LOW" in md


class TestBusiness:
    def test_business_defaults(self) -> None:
        b = Business(name="Test", city="TestCity")
        assert b.name == "Test"
        assert b.city == "TestCity"
        assert b.address == ""
        assert b.phone == ""
        assert b.website_url == ""
        assert b.rating == 0.0
        assert b.review_count == 0
        assert not b.has_website

    def test_business_with_website(self) -> None:
        b = Business(
            name="Test",
            city="TestCity",
            website_url="https://example.com",
            has_website=True,
        )
        assert b.has_website
        assert b.website_url == "https://example.com"
