from datetime import datetime, timezone

from app.modules.drivers.models import DriverApplication
from tests.helpers import auth_header

URL = "/api/v1/drivers/active-count"


def _driver(db_session, make_user, application_status, availability, **kwargs):
    user = make_user(role="DRIVER", **kwargs)
    user.availability_status = availability
    reviewed = application_status != "PENDING"
    db_session.add(
        DriverApplication(
            user_id=user.id,
            status=application_status,
            reviewed_by=user.id if reviewed else None,
            reviewed_at=datetime.now(timezone.utc) if reviewed else None,
        )
    )
    db_session.commit()
    return user


def test_active_count_requires_login(client):
    assert client.get(URL).status_code == 401


def test_active_count_is_zero_without_drivers(client, make_user):
    customer = make_user()
    res = client.get(URL, headers=auth_header(customer.id, "CUSTOMER"))
    assert res.status_code == 200
    assert res.json()["success"] is True
    assert res.json()["data"] == {"active_driver_count": 0}


def test_active_count_only_counts_approved_and_active(client, db_session, make_user):
    customer = make_user()
    _driver(db_session, make_user, "APPROVED", "ACTIVE")
    _driver(db_session, make_user, "APPROVED", "ACTIVE")
    _driver(db_session, make_user, "APPROVED", "INACTIVE")
    _driver(db_session, make_user, "PENDING", "ACTIVE")
    _driver(db_session, make_user, "REJECTED", "ACTIVE")
    _driver(db_session, make_user, "APPROVED", "ACTIVE", is_active=False)

    res = client.get(URL, headers=auth_header(customer.id, "CUSTOMER"))
    assert res.status_code == 200
    assert res.json()["data"] == {"active_driver_count": 2}


def test_active_count_forbidden_for_admin(client, make_user):
    admin = make_user(role="ADMIN")
    res = client.get(URL, headers=auth_header(admin.id, "ADMIN"))
    assert res.status_code == 403

    