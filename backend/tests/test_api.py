import os
import uuid
import pytest
import httpx

BASE_URL = os.getenv(
    "TEST_API_URL",
    "http://127.0.0.1:8000"
)

CUSTOMER_EMAIL = "customer@example.com"
CUSTOMER_PASSWORD = "DemoPassword123!"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "AdminDemo123!"

SECOND_EMAIL = "customer2@example.com"
SECOND_PASSWORD = "CustomerTwo123!"


@pytest.fixture(scope="session")
def client():
    with httpx.Client(
        base_url=BASE_URL,
        timeout=30
    ) as c:
        yield c


def login(client, email, password):
    response = client.post(
        "/login",
        json={
            "email": email,
            "password": password
        }
    )

    assert response.status_code == 200, response.text

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture(scope="session")
def customer(client):
    return login(
        client,
        CUSTOMER_EMAIL,
        CUSTOMER_PASSWORD
    )


@pytest.fixture(scope="session")
def admin(client):
    return login(
        client,
        ADMIN_EMAIL,
        ADMIN_PASSWORD
    )


@pytest.fixture(scope="session")
def second_customer(client):
    return login(
        client,
        SECOND_EMAIL,
        SECOND_PASSWORD
    )


# HEALTH TESTS

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_database_health(client):
    response = client.get("/db-health")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"


# AUTHENTICATION TESTS

def test_customer_login(client, customer):
    response = client.get(
        "/me",
        headers=customer
    )
    assert response.status_code == 200
    assert response.json()["role"] == "customer"


def test_admin_login(client, admin):
    response = client.get(
        "/me",
        headers=admin
    )
    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_invalid_password(client):
    response = client.post(
        "/login",
        json={
            "email": CUSTOMER_EMAIL,
            "password": "incorrect-password"
        }
    )
    assert response.status_code == 401


def test_missing_token(client):
    response = client.get("/me")
    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )
    assert response.status_code == 401


def test_registration(client):
    email = f"test-{uuid.uuid4().hex}@example.com"

    data = {
        "name": "Automated Test User",
        "email": email,
        "password": "TestPassword123!"
    }

    response = client.post("/register", json=data)

    assert response.status_code == 201
    assert response.json()["role"] == "customer"
    assert "password" not in response.json()

    duplicate = client.post("/register", json=data)
    assert duplicate.status_code == 409


# ROLE BASED ACCESS TESTS

@pytest.mark.parametrize("endpoint", [
    "/admin/dashboard",
    "/admin/orders",
    "/admin/tickets",
    "/admin/refunds"
])
def test_customer_admin_access(
    client, customer, endpoint
):
    response = client.get(
        endpoint,
        headers=customer
    )
    assert response.status_code == 403


@pytest.mark.parametrize("endpoint", [
    "/admin/dashboard",
    "/admin/orders",
    "/admin/tickets",
    "/admin/refunds"
])
def test_admin_access(client, admin, endpoint):
    response = client.get(
        endpoint,
        headers=admin
    )
    assert response.status_code == 200


# ORDER AND TICKET HELPERS

def create_order(client, customer, admin, amount):
    response = client.post(
        "/orders",
        headers=customer,
        json={
            "product_name": "Automated Test Product",
            "amount": amount
        }
    )

    assert response.status_code == 201, response.text

    order_id = response.json()["id"]

    for status in ["confirmed", "shipped", "delivered"]:
        response = client.patch(
            f"/admin/orders/{order_id}",
            headers=admin,
            json={"status": status}
        )
        assert response.status_code == 200, response.text

    return order_id


def create_ticket(client, customer, order_id):
    response = client.post(
        "/tickets",
        headers=customer,
        json={
            "order_id": order_id,
            "subject": "Automated Test Ticket",
            "description": "Product received in defective condition.",
            "priority": "medium"
        }
    )

    assert response.status_code == 201, response.text

    return response.json()["id"]


@pytest.fixture(scope="session")
def test_records(client, customer, admin):
    order_id = create_order(
        client, customer, admin, "6000.00"
    )

    ticket_id = create_ticket(
        client, customer, order_id
    )

    return {
        "order_id": order_id,
        "ticket_id": ticket_id
    }


# ORDER AND TICKET TESTS

def test_order_details(client, customer, test_records):
    order_id = test_records["order_id"]

    response = client.get(
        f"/orders/{order_id}",
        headers=customer
    )

    assert response.status_code == 200
    assert response.json()["status"] == "delivered"


def test_order_privacy(
    client, second_customer, test_records
):
    order_id = test_records["order_id"]

    response = client.get(
        f"/orders/{order_id}",
        headers=second_customer
    )

    assert response.status_code == 404


def test_ticket_details(client, customer, test_records):
    ticket_id = test_records["ticket_id"]

    response = client.get(
        f"/tickets/{ticket_id}",
        headers=customer
    )

    assert response.status_code == 200


def test_ticket_privacy(
    client, second_customer, test_records
):
    ticket_id = test_records["ticket_id"]

    response = client.get(
        f"/tickets/{ticket_id}",
        headers=second_customer
    )

    assert response.status_code == 404


# AI AGENT TESTS

def test_ai_order_status(
    client, customer, test_records
):
    ticket_id = test_records["ticket_id"]

    response = client.post(
        f"/tickets/{ticket_id}/ai-chat",
        headers=customer,
        json={
            "message": "What is my order status?"
        }
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert "delivered" in response.json()["response"].lower()


def test_ai_refund_policy(
    client, customer, test_records
):
    ticket_id = test_records["ticket_id"]

    response = client.post(
        f"/tickets/{ticket_id}/ai-chat",
        headers=customer,
        json={
            "message": "What is your refund policy?"
        }
    )

    assert response.status_code == 200
    assert response.json()["sources"]


def test_ai_chat_privacy(
    client, second_customer, test_records
):
    ticket_id = test_records["ticket_id"]

    response = client.post(
        f"/tickets/{ticket_id}/ai-chat",
        headers=second_customer,
        json={"message": "Show order status"}
    )

    assert response.status_code == 404


def test_admin_reply(
    client, admin, customer, test_records
):
    ticket_id = test_records["ticket_id"]

    message = "Automated support agent test reply."

    response = client.post(
        f"/admin/tickets/{ticket_id}/messages",
        headers=admin,
        json={"content": message}
    )

    assert response.status_code == 201

    history = client.get(
        f"/tickets/{ticket_id}/messages",
        headers=customer
    )

    assert history.status_code == 200

    assert any(
        m["content"] == message
        and m["sender_type"] == "admin"
        for m in history.json()
    )


# REFUND TESTS

def request_refund(
    client, customer, ticket_id,
    amount, confirm=True
):
    return client.post(
        f"/tickets/{ticket_id}/refund",
        headers=customer,
        json={
            "amount": amount,
            "reason": "Automated refund test request",
            "confirm": confirm
        }
    )


def test_refund_confirmation(
    client, customer, test_records
):
    response = request_refund(
        client,
        customer,
        test_records["ticket_id"],
        "1000.00",
        False
    )

    assert response.status_code == 400


def test_excess_refund(
    client, customer, test_records
):
    response = request_refund(
        client,
        customer,
        test_records["ticket_id"],
        "7000.00"
    )

    assert response.status_code == 400


@pytest.mark.parametrize("amount, expected, approval", [
    ("2499.00", "approved", False),
    ("5000.00", "approved", False),
    ("5000.01", "pending_approval", True)
])
def test_refund_boundary(
    client, customer, admin,
    amount, expected, approval
):
    order_id = create_order(
        client, customer, admin, amount
    )

    ticket_id = create_ticket(
        client, customer, order_id
    )

    response = request_refund(
        client, customer, ticket_id, amount
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["status"] == expected
    assert data["requires_approval"] == approval


def test_refund_approval(
    client, customer, admin
):
    order_id = create_order(
        client, customer, admin, "6000.00"
    )

    ticket_id = create_ticket(
        client, customer, order_id
    )

    response = request_refund(
        client, customer, ticket_id, "6000.00"
    )

    assert response.status_code == 201

    refund_id = response.json()["id"]

    response = client.patch(
        f"/admin/refunds/{refund_id}/decision",
        headers=admin,
        json={"decision": "approved"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"
    assert response.json()["approved_by"] is not None


def test_refund_rejection(
    client, customer, admin
):
    order_id = create_order(
        client, customer, admin, "6500.00"
    )

    ticket_id = create_ticket(
        client, customer, order_id
    )

    response = request_refund(
        client, customer, ticket_id, "6500.00"
    )

    assert response.status_code == 201

    refund_id = response.json()["id"]

    response = client.patch(
        f"/admin/refunds/{refund_id}/decision",
        headers=admin,
        json={"decision": "rejected"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rejected"


def test_duplicate_refund(
    client, customer, admin
):
    order_id = create_order(
        client, customer, admin, "2000.00"
    )

    ticket_id = create_ticket(
        client, customer, order_id
    )

    first = request_refund(
        client, customer, ticket_id, "2000.00"
    )

    assert first.status_code == 201

    second = request_refund(
        client, customer, ticket_id, "2000.00"
    )

    assert second.status_code == 400


def test_refund_privacy(
    client, customer, admin, second_customer
):
    order_id = create_order(
        client, customer, admin, "1500.00"
    )

    ticket_id = create_ticket(
        client, customer, order_id
    )

    response = request_refund(
        client, customer, ticket_id, "1500.00"
    )

    assert response.status_code == 201

    refund_id = response.json()["id"]

    response = client.get(
        f"/refunds/{refund_id}",
        headers=second_customer
    )

    assert response.status_code == 404