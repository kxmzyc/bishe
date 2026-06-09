from __future__ import annotations

from aiohttp import web

from bishe_factory.asset_engine import AssetEngine, list_assets, read_asset_file
from bishe_factory.component_prompts import get_component_specs
from bishe_factory.config import ROOT_DIR, load_config
from bishe_factory.engine import FactoryEngine, list_outputs, read_output_file
from bishe_factory.prompts import CLASSIC_TOPICS


STATIC_DIR = ROOT_DIR / "web"


def json_response(data: dict | list, status: int = 200) -> web.Response:
    return web.json_response(data, status=status)


async def index(_: web.Request) -> web.FileResponse:
    return web.FileResponse(STATIC_DIR / "index.html")


async def api_config(request: web.Request) -> web.Response:
    engine: FactoryEngine = request.app["engine"]
    return json_response(engine.config.public_dict())


async def api_topics(_: web.Request) -> web.Response:
    return json_response({"topics": CLASSIC_TOPICS})


async def api_asset_specs(_: web.Request) -> web.Response:
    specs = [
        {"slug": spec["slug"], "name": spec["name"], "filename": spec["filename"]}
        for spec in get_component_specs()
    ]
    return json_response({"assets": specs})


async def api_status(request: web.Request) -> web.Response:
    engine: FactoryEngine = request.app["engine"]
    if not engine.current_run:
        return json_response({"status": "idle", "tasks": [], "events": []})
    return json_response(engine.current_run.to_dict())


async def api_asset_status(request: web.Request) -> web.Response:
    engine: AssetEngine = request.app["asset_engine"]
    if not engine.current_run:
        return json_response({"status": "idle", "tasks": [], "events": []})
    return json_response(engine.current_run.to_dict())


async def api_start(request: web.Request) -> web.Response:
    engine: FactoryEngine = request.app["engine"]
    payload = await request.json() if request.can_read_body else {}
    topics = payload.get("topics") if isinstance(payload, dict) else None
    try:
        run = await engine.start(topics=topics or None)
        return json_response(run.to_dict())
    except RuntimeError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_asset_start(request: web.Request) -> web.Response:
    engine: AssetEngine = request.app["asset_engine"]
    payload = await request.json() if request.can_read_body else {}
    slugs = payload.get("slugs") if isinstance(payload, dict) else None
    try:
        run = await engine.start(slugs=slugs or None)
        return json_response(run.to_dict())
    except RuntimeError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_stop(request: web.Request) -> web.Response:
    engine: FactoryEngine = request.app["engine"]
    await engine.stop()
    return json_response({"ok": True})


async def api_asset_stop(request: web.Request) -> web.Response:
    engine: AssetEngine = request.app["asset_engine"]
    await engine.stop()
    return json_response({"ok": True})


async def api_outputs(_: web.Request) -> web.Response:
    return json_response({"outputs": list_outputs()})


async def api_asset_outputs(_: web.Request) -> web.Response:
    return json_response({"outputs": list_assets()})


async def api_file(request: web.Request) -> web.Response:
    topic = request.query.get("topic", "")
    filename = request.query.get("file", "")
    try:
        content = read_output_file(topic, filename)
        return web.Response(text=content, content_type="text/plain", charset="utf-8")
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)


async def api_asset_file(request: web.Request) -> web.Response:
    slug = request.query.get("slug", "")
    filename = request.query.get("file", "")
    try:
        content = read_asset_file(slug, filename)
        return web.Response(text=content, content_type="text/plain", charset="utf-8")
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)


def create_app() -> web.Application:
    app = web.Application()
    config = load_config()
    app["engine"] = FactoryEngine(config)
    app["asset_engine"] = AssetEngine(config)

    app.router.add_get("/", index)
    app.router.add_get("/api/config", api_config)
    app.router.add_get("/api/topics", api_topics)
    app.router.add_get("/api/assets/specs", api_asset_specs)
    app.router.add_get("/api/status", api_status)
    app.router.add_get("/api/assets/status", api_asset_status)
    app.router.add_post("/api/start", api_start)
    app.router.add_post("/api/assets/start", api_asset_start)
    app.router.add_post("/api/stop", api_stop)
    app.router.add_post("/api/assets/stop", api_asset_stop)
    app.router.add_get("/api/outputs", api_outputs)
    app.router.add_get("/api/assets/outputs", api_asset_outputs)
    app.router.add_get("/api/file", api_file)
    app.router.add_get("/api/assets/file", api_asset_file)
    app.router.add_static("/static", STATIC_DIR)
    return app


if __name__ == "__main__":
    cfg = load_config()
    web.run_app(create_app(), host="127.0.0.1", port=cfg.port)
