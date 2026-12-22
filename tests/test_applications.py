import pytest
from uuid import UUID

@pytest.mark.asyncio
async def test_create_application(client):
    payload = {
        "applicant_name": "Jane Doe",
        "applicant_email": "jane@example.com",
        "assistance_type": "Educational Support",
        "description": (
            "I need financial assistance to complete "
            "my university education."
        ),
    }

    response  = await client.post("/api/v1/applications/", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["applicant_name"] == "Jane Doe"
    assert data["applicant_email"] == "jane@example.com"
    assert data["assistance_type"] == "Educational Support"
    assert data["status"] == "submitted"

    assert UUID(data["id"])
    assert data["reference"].startswith("ADB-")

@pytest.mark.asyncio
async def test_get_application(client):
    payload = {
        "applicant_name": "Jane Doe",
        "applicant_email": "jane@example.com",
        "assistance_type": "Educational Support",
        "description": "I need help paying my university fees.",
    }

    create_response = await client.post("/api/v1/applications/", json=payload)

    app_id = create_response.json()["id"]

    response = await client.get(f"/api/v1/applications/{app_id}")

    assert response.status_code == 200
    assert response.json()["id"] == app_id

@pytest.mark.asyncio
async def test_get_nonexistent_appplication(client):
    app_id = "00000000-0000-0000-0000-000000000001"

    response = await client.get(f"/api/v1/applications/{app_id}")

    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_application_with_invalid_email(client):
    payload = {
        "applicant_name": "Jane Doe",
        "applicant_email": "not-an-email",
        "assistance_type": "Educational Support",
        "description": "I need help paying my university fees.",
    }

    response = await client.post(
        "/api/v1/applications/",
        json=payload,
    )

    assert response.status_code == 422