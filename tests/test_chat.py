"""Tes Chat API sesuai API Reference v1.3 bagian 10."""
import pytest

from app.modules.chat.models import ChatMessage
from app.modules.orders.models import Order
from app.modules.services.models import ServiceType
from tests.helpers import auth_header


@pytest.fixture
def make_order(db_session):
    service = ServiceType(name="ANTAR_JEMPUT", code="ANTAR_JEMPUT", is_active=True)
    db_session.add(service)
    db_session.commit()

    def _make(customer, driver=None, status="ACCEPTED") -> Order:
        order = Order(
            customer_id=customer.id,
            driver_id=driver.id if driver else None,
            service_type_id=service.id,
            status=status,
            notes="Tes chat",
        )
        db_session.add(order)
        db_session.commit()
        db_session.refresh(order)
        return order

    return _make


def _url(order_id: int) -> str:
    return f"/api/v1/orders/{order_id}/messages"


def _count_messages(db_session) -> int:
    return db_session.query(ChatMessage).count()


# ---------- GET ----------


def test_get_messages_empty(client, make_user, make_order):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    order = make_order(customer, driver)
    res = client.get(_url(order.id), headers=auth_header(customer.id))
    assert res.status_code == 200
    assert res.json() == {"messages": []}


def test_get_messages_returns_oldest_first_for_both_parties(client, make_user, make_order):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    order = make_order(customer, driver)
    client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "Halo"})
    client.post(_url(order.id), headers=auth_header(driver.id, "DRIVER"), json={"message": "Siap"})

    for user, role in ((customer, "CUSTOMER"), (driver, "DRIVER")):
        res = client.get(_url(order.id), headers=auth_header(user.id, role))
        assert res.status_code == 200
        messages = res.json()["messages"]
        assert [m["message"] for m in messages] == ["Halo", "Siap"]
        assert [m["sender_id"] for m in messages] == [customer.id, driver.id]
        assert set(messages[0]) == {"id", "order_id", "sender_id", "message", "created_at"}


def test_get_messages_requires_login(client, make_user, make_order):
    order = make_order(make_user("CUSTOMER"), make_user("DRIVER"))
    res = client.get(_url(order.id))
    assert res.status_code == 401


def test_get_messages_unknown_order_returns_404(client, make_user):
    customer = make_user("CUSTOMER")
    res = client.get(_url(9999), headers=auth_header(customer.id))
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "ORDER_NOT_FOUND"


def test_get_messages_other_customer_is_forbidden(client, make_user, make_order):
    order = make_order(make_user("CUSTOMER"), make_user("DRIVER"))
    outsider = make_user("CUSTOMER")
    res = client.get(_url(order.id), headers=auth_header(outsider.id))
    assert res.status_code == 403
    assert res.json()["detail"]["code"] == "ORDER_ACCESS_DENIED"


def test_get_messages_unassigned_driver_is_forbidden(client, make_user, make_order):
    order = make_order(make_user("CUSTOMER"), make_user("DRIVER"))
    other_driver = make_user("DRIVER")
    res = client.get(_url(order.id), headers=auth_header(other_driver.id, "DRIVER"))
    assert res.status_code == 403
    assert res.json()["detail"]["code"] == "ORDER_ACCESS_DENIED"


def test_admin_is_not_a_chat_party(client, make_user, make_order):
    order = make_order(make_user("CUSTOMER"), make_user("DRIVER"))
    admin = make_user("ADMIN")
    res = client.get(_url(order.id), headers=auth_header(admin.id, "ADMIN"))
    assert res.status_code == 403


# ---------- POST ----------


def test_send_message_by_customer_and_driver(client, db_session, make_user, make_order):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    order = make_order(customer, driver)

    res = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "Saya di lobi"})
    assert res.status_code == 201
    body = res.json()
    assert body["message"] == "Pesan berhasil dikirim"
    assert body["data"]["order_id"] == order.id
    assert body["data"]["sender_id"] == customer.id
    assert body["data"]["message"] == "Saya di lobi"
    assert "created_at" in body["data"]

    res = client.post(_url(order.id), headers=auth_header(driver.id, "DRIVER"), json={"message": "Meluncur"})
    assert res.status_code == 201
    assert res.json()["data"]["sender_id"] == driver.id
    assert _count_messages(db_session) == 2


def test_send_message_is_trimmed(client, make_user, make_order):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    order = make_order(customer, driver)
    res = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "  halo  "})
    assert res.status_code == 201
    assert res.json()["data"]["message"] == "halo"


@pytest.mark.parametrize("text", ["", "   "])
def test_send_empty_message_is_rejected(client, db_session, make_user, make_order, text):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    order = make_order(customer, driver)
    res = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": text})
    assert res.status_code == 422
    assert res.json()["detail"]["code"] == "VALIDATION_ERROR"
    assert _count_messages(db_session) == 0


def test_send_message_length_limit(client, make_user, make_order):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    order = make_order(customer, driver)
    ok = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "a" * 2000})
    assert ok.status_code == 201
    too_long = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "a" * 2001})
    assert too_long.status_code == 422


def test_send_message_requires_login(client, make_user, make_order):
    order = make_order(make_user("CUSTOMER"), make_user("DRIVER"))
    res = client.post(_url(order.id), json={"message": "halo"})
    assert res.status_code == 401


def test_send_message_by_outsider_is_forbidden_and_not_saved(client, db_session, make_user, make_order):
    order = make_order(make_user("CUSTOMER"), make_user("DRIVER"))
    outsider = make_user("DRIVER")
    res = client.post(_url(order.id), headers=auth_header(outsider.id, "DRIVER"), json={"message": "nyelonong"})
    assert res.status_code == 403
    assert res.json()["detail"]["code"] == "ORDER_ACCESS_DENIED"
    assert _count_messages(db_session) == 0


def test_send_message_unknown_order_returns_404(client, make_user):
    customer = make_user("CUSTOMER")
    res = client.post(_url(9999), headers=auth_header(customer.id), json={"message": "halo"})
    assert res.status_code == 404


def test_send_message_on_open_order_is_rejected(client, make_user, make_order):
    customer = make_user("CUSTOMER")
    order = make_order(customer, driver=None, status="OPEN")
    res = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "halo"})
    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "CHAT_CLOSED"


# ---------- read-only setelah status akhir ----------


@pytest.mark.parametrize("final_status", ["COMPLETED", "CANCELLED"])
def test_chat_is_read_only_after_final_status(client, db_session, make_user, make_order, final_status):
    customer, driver = make_user("CUSTOMER"), make_user("DRIVER")
    # CANCELLED hanya terjadi dari OPEN, jadi tidak punya Driver (constraint chk_orders_driver_by_status).
    order = make_order(customer, driver if final_status == "COMPLETED" else None, status=final_status)
    db_session.add(ChatMessage(order_id=order.id, sender_id=customer.id, message="pesan lama"))
    db_session.commit()

    res = client.post(_url(order.id), headers=auth_header(customer.id), json={"message": "baru"})
    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "CHAT_CLOSED"
    assert _count_messages(db_session) == 1

    res = client.get(_url(order.id), headers=auth_header(customer.id))
    assert res.status_code == 200
    assert [m["message"] for m in res.json()["messages"]] == ["pesan lama"]
