import io
import os
import sys
from datetime import date, timedelta

import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from utils import helpers, validators  # noqa: E402
from utils.images import prepare_image  # noqa: E402


def good(**kw):
    base = dict(title="Buku Fisika", description="Bagus", category_id=1, condition="GOOD",
                listing_type="SALE", sale_price=10000, rent_price=None, contact="WA 08")
    base.update(kw)
    return validators.validate_listing(**base)


def test_listing_valid():
    assert good() == []
    assert good(listing_type="LEND", sale_price=None) == []
    assert good(listing_type="BOTH", rent_price=5000) == []


@pytest.mark.parametrize("kw", [
    dict(title=""), dict(title="  "), dict(description=""), dict(category_id=None),
    dict(sale_price=-1), dict(sale_price=0), dict(sale_price="abc"), dict(listing_type="XXX"),
    dict(listing_type="RENT", rent_price=None), dict(listing_type="BOTH", rent_price=None),
    dict(contact=""), dict(condition="BROKEN"),
])
def test_listing_invalid(kw):
    assert good(**kw) != []


def test_request_dates():
    t = date(2026, 1, 10)
    assert validators.validate_request_dates(t, t + timedelta(days=3), today=t) == []
    assert validators.validate_request_dates(t - timedelta(days=1), t, today=t)
    assert validators.validate_request_dates(t, t, today=t)
    assert validators.validate_request_dates(t, t + timedelta(days=400), today=t)
    assert validators.validate_request_dates(None, t, today=t)


def test_registration():
    assert validators.validate_registration("a@b.id", "password1", "Ani") == []
    assert len(validators.validate_registration("bad", "123", "")) == 3


def png_bytes(size=(50, 50)):
    b = io.BytesIO(); Image.new("RGB", size, "red").save(b, "PNG"); return b.getvalue()


def test_image_ok_and_resized():
    out = prepare_image("a.png", png_bytes((3000, 2000)))
    img = Image.open(io.BytesIO(out))
    assert img.format == "JPEG" and max(img.size) <= 1280


def test_image_rejects():
    with pytest.raises(ValueError):
        prepare_image("a.gif", png_bytes())
    with pytest.raises(ValueError):
        prepare_image("a.png", b"not an image")
    with pytest.raises(ValueError):
        prepare_image("a.png", b"\0" * (3 * 1024 * 1024))
    with pytest.raises(ValueError):
        prepare_image("evil.php.png", b"<?php echo 1;?>")


def test_helpers():
    assert helpers.rupiah(1250000) == "Rp 1.250.000"
    assert helpers.rupiah(None) == "-"
    assert helpers.days_left("2026-01-12", today=date(2026, 1, 10)) == 2
    assert helpers.days_left("2026-01-08", today=date(2026, 1, 10)) == -2
    items = [{"sale_price": 90, "created_at": "1"}, {"sale_price": None, "created_at": "3"}, {"sale_price": 10, "created_at": "2"}]
    assert [i["created_at"] for i in helpers.sort_items(items, "Harga jual terendah")] == ["2", "1", "3"]
    assert [i["created_at"] for i in helpers.sort_items(items, "Terbaru")] == ["3", "2", "1"]
    assert helpers.price_text({"listing_type": "LEND"}) == "Gratis dipinjam"
