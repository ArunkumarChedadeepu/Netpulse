import asyncio

import httpx

from app.main import app


def test_frontend_origin_is_allowed_for_preflight_requests():
    async def request():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:
            return await client.options(
                "/devices",
                headers={
                    "Origin": "http://localhost:5173",
                    "Access-Control-Request-Method": "GET",
                },
            )

    response = asyncio.run(request())
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_loopback_ip_origin_is_allowed():
    async def request():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:
            return await client.get(
                "/health",
                headers={"Origin": "http://127.0.0.1:5173"},
            )

    response = asyncio.run(request())
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"


def test_unconfigured_origin_is_not_allowed():
    async def request():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:
            return await client.get(
                "/health",
                headers={"Origin": "http://localhost:3000"},
            )

    response = asyncio.run(request())
    assert "access-control-allow-origin" not in response.headers
