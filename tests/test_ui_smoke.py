"""Smoke test UI memakai klien Supabase palsu (tanpa jaringan): semua halaman harus dirender tanpa exception."""
import os
import sys
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)

UID = "a0000000-0000-0000-0000-00000000000a"
ITEM = {"id": "i1", "owner_id": "other", "category_id": 1, "title": "Kalkulator Casio", "description": "bagus",
        "specifications": "fx-991", "condition": "GOOD", "listing_type": "BOTH", "sale_price": 100000,
        "rent_price_per_day": 5000, "image_path": None, "status": "AVAILABLE", "contact_visibility": "AFTER_ACCEPT",
        "created_at": "2026-01-01T00:00:00", "categories": {"id": 1, "name": "Elektronik", "icon": "💻"},
        "users": {"full_name": "Budi", "university": "UI"}}
MINE = {**ITEM, "id": "i2", "owner_id": UID, "title": "Buku Saya"}
REQ = {"id": "r1", "item_id": "i2", "requester_id": "x", "owner_id": UID, "request_type": "RENT", "status": "PENDING",
       "message": "halo", "start_date": "2026-01-01", "due_date": "2026-01-05", "agreed_price": 20000,
       "created_at": "2026-01-01T00:00:00", "items": {"title": "Buku Saya"}, "requester": {"full_name": "Cici"}, "owner": {"full_name": "Aku"}}
BORROW = {"id": "b1", "item_id": "i2", "borrower_id": "x", "owner_id": UID, "start_date": "2020-01-01", "due_date": "2020-01-05",
          "status": "OVERDUE", "returned_at": None, "items": {"title": "Buku Saya"}, "borrower": {"full_name": "Cici"}, "owner": {"full_name": "Aku"}}
DATA = {"categories": [{"id": 1, "name": "Elektronik", "icon": "💻"}], "items": [ITEM, MINE], "requests": [REQ],
        "borrowings": [BORROW], "users": [{"id": UID, "full_name": "Aku"}], "wishlist": [], "item_contacts": []}


class Q:
    def __init__(self, rows): self.rows = rows
    def __getattr__(self, _): return lambda *a, **k: self
    def execute(self): return SimpleNamespace(data=self.rows)


class FakeClient:
    def __init__(self, empty): self.empty = empty
    def table(self, name): return Q([] if self.empty else DATA.get(name, []))
    def rpc(self, *a, **k): return Q(None)
    @property
    def auth(self): return SimpleNamespace(get_session=lambda: True, sign_out=lambda: None)
    @property
    def storage(self): return SimpleNamespace(from_=lambda b: SimpleNamespace(get_public_url=lambda p: "https://x/y.jpg"))


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://demo.supabase.co")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "anon")


def run(page, empty=False, user=True, **state):
    import database.supabase_client as sc
    sc.create_client = lambda url, key: FakeClient(empty)
    at = AppTest.from_file(os.path.join(ROOT, page), default_timeout=30)
    if user:
        at.session_state["user"] = {"id": UID, "email": "a@x.id"}
    for k, v in state.items():
        at.session_state[k] = v
    return at.run()


@pytest.mark.parametrize("empty", [True, False])
@pytest.mark.parametrize("page", ["pages/Home.py", "pages/Explore.py", "pages/Add_Listing.py", "pages/My_Listings.py",
                                  "pages/Requests.py", "pages/My_Borrowings.py", "pages/Profile.py"])
def test_pages_render(page, empty):
    at = run(page, empty=empty)
    assert not at.exception, [e.value for e in at.exception]


def test_login_page_renders():
    assert not run("pages/Login.py", user=False).exception


def test_item_detail_guest_and_user(monkeypatch):
    monkeypatch.setitem(DATA, "requests", [])      # user belum punya request aktif -> form tampil
    assert not run("pages/Explore.py", user=False, selected_item="i1").exception
    at = run("pages/Explore.py", selected_item="i1")
    assert not at.exception
    assert any("Ajukan" in b.label for b in at.button)


def test_owner_sees_accept_buttons_and_overdue_warning():
    at = run("pages/Requests.py")
    assert any("Terima" in b.label for b in at.button)
    at = run("pages/My_Borrowings.py")
    assert any("terlambat" in e.value for e in at.error)
    assert any("Konfirmasi" in b.label for b in at.button)


def test_add_listing_validation_blocks_empty_submit():
    at = run("pages/Add_Listing.py")
    next(b for b in at.button if "Terbitkan" in b.label).click()
    at.run()
    msgs = " ".join(e.value for e in at.error)
    assert "Nama barang wajib diisi" in msgs and "Kategori wajib dipilih" in msgs and "Deskripsi tidak boleh kosong" in msgs
