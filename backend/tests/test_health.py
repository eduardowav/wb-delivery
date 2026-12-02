from httpx import ASGITransport, AsyncClient

from wb.main import create_app
from wb.platform.config import Environment, Settings


async def test_health_reports_ok_with_environment_and_version() -> None:
    settings = Settings(env=Environment.TESTE, app_version="9.9.9", _env_file=None)
    app = create_app(settings)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "teste", "version": "9.9.9"}


async def test_cors_allows_configured_panel_origin() -> None:
    settings = Settings(cors_origins=["https://painel.exemplo"], _env_file=None)
    app = create_app(settings)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health", headers={"Origin": "https://painel.exemplo"})

    assert response.headers["access-control-allow-origin"] == "https://painel.exemplo"
