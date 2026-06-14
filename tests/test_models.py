"""Example tests for Pydantic models. Replace with your own."""

import pytest
from pydantic import ValidationError
from src.models import WeatherReading


def test_valid_reading():
    """A valid record should be accepted."""
    reading = WeatherReading(
        city="Amsterdam",
        temperature=18.5,
        humidity=65,  # تأكدنا أن الرطوبة عدد صحيح int
        timestamp="2026-06-11T12:00",
    )
    assert reading.city == "Amsterdam"
    assert reading.temperature == 18.5


def test_invalid_temperature_type():
    """String values for temperature should be rejected."""
    with pytest.raises(ValidationError):
        WeatherReading(
            city="Amsterdam",
            temperature="hot",  # خطأ عمداً: أرسلنا نص بدل رقم عشري float
            humidity=65,
            timestamp="2026-06-11T12:00",
        )


def test_missing_city():
    """Missing required field should be rejected."""
    with pytest.raises(ValidationError):
        # هنا لم نرسل الـ city عمداً لنرى هل يرفضها البرنامج أم لا
        WeatherReading(
            temperature=18.5,
            humidity=65,
            timestamp="2026-06-11T12:00",
        )