"""Tes modul users (model dan service).

TUGAS TAMBAHAN HAFIZH. Acuan gaya: tests/test_role_guard.py dan tests/conftest.py.
Fixture yang boleh dipakai: db_session, make_user (lihat conftest.py).
Jalankan:  python -m pytest tests/test_users.py -q
"""
import pytest
from sqlalchemy.exc import IntegrityError

from app.modules.users import service
from app.modules.users.models import User
from app.modules.users.schemas import UserBrief


# CONTOH (sudah diisi): user baru otomatis CUSTOMER dan INACTIVE
def test_default_role_dan_availability(db_session):
    user = User(name="Budi", email="budi@mail.ugm.ac.id", password_hash="hash-palsu")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    assert user.role == "CUSTOMER"
    assert user.availability_status == "INACTIVE"
    assert user.is_active is True


def test_user_brief_dari_orm(make_user):
    user = make_user()
    brief = UserBrief.model_validate(user)
    assert brief.id == user.id
    assert brief.name == user.name
    assert set(brief.model_dump().keys()) == {"id", "name"}


def test_get_user_by_id_ada(make_user, db_session):
    user = make_user()
    found = service.get_user_by_id(db_session, user.id)
    assert found is not None
    assert found.id == user.id


def test_get_user_by_id_tidak_ada(db_session):
    assert service.get_user_by_id(db_session, 999999) is None


def test_get_user_by_email_case_insensitive(make_user, db_session):
    user = make_user()
    found = service.get_user_by_email(db_session, f"  {user.email.upper()} ")
    assert found is not None
    assert found.id == user.id
    assert service.get_user_by_email(db_session, "tidakada@mail.ugm.ac.id") is None


def test_is_active_driver(make_user, db_session):
    active_driver = make_user(role="DRIVER", is_active=True)
    inactive_driver = make_user(role="DRIVER", is_active=False)
    customer = make_user(role="CUSTOMER", is_active=True)

    assert service.is_active_driver(db_session, active_driver.id) is True
    assert service.is_active_driver(db_session, inactive_driver.id) is False
    assert service.is_active_driver(db_session, customer.id) is False
    assert service.is_active_driver(db_session, 999999) is False


def test_email_unik_tidak_peduli_huruf_besar(db_session):
    db_session.add(User(name="A", email="a@mail.ugm.ac.id", password_hash="hash-palsu"))
    db_session.commit()

    db_session.add(User(name="A2", email="A@mail.ugm.ac.id", password_hash="hash-palsu"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_role_tidak_valid_ditolak(db_session):
    db_session.add(
        User(
            name="Salah Role",
            email="salahrole@mail.ugm.ac.id",
            password_hash="hash-palsu",
            role="SUPERADMIN",
        )
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
