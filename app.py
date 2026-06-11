from __future__ import annotations

from aiohttp import web

from bishe_factory.asset_engine import AssetEngine, list_assets, read_asset_file
from bishe_factory.component_prompts import get_component_specs
from bishe_factory.config import ROOT_DIR, load_config, save_config_values
from bishe_factory.delivery_check import get_order_delivery_check
from bishe_factory.engine import FactoryEngine, list_outputs, read_output_file
from bishe_factory.job_manager import get_job, list_jobs, submit_job
from bishe_factory.new_project_pipeline import run_new_project_pipeline
from bishe_factory.order_manager import get_order, get_order_zip, list_orders
from bishe_factory.project_customizer import customize_basic, customize_ui_style
from bishe_factory.project_exporter import create_quick_export, get_export_zip, list_projects
from bishe_factory.prompts import CLASSIC_TOPICS


STATIC_DIR = ROOT_DIR / "web"


def json_response(data: dict | list, status: int = 200) -> web.Response:
    return web.json_response(data, status=status)


async def index(_: web.Request) -> web.FileResponse:
    return web.FileResponse(STATIC_DIR / "index.html")


async def api_config(request: web.Request) -> web.Response:
    engine: FactoryEngine = request.app["engine"]
    return json_response(engine.config.public_dict())


async def api_save_config(request: web.Request) -> web.Response:
    payload = await request.json() if request.can_read_body else {}
    if not isinstance(payload, dict):
        return json_response({"error": "请求体必须是 JSON 对象"}, status=400)

    engine: FactoryEngine = request.app["engine"]
    asset_engine: AssetEngine = request.app["asset_engine"]
    if engine.active() or asset_engine.active():
        return json_response({"error": "当前有生成任务正在运行，请停止或等待完成后再保存配置"}, status=409)

    try:
        config = save_config_values(payload)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)

    request.app["engine"] = FactoryEngine(config)
    request.app["asset_engine"] = AssetEngine(config)
    return json_response({"status": "saved", "config": config.public_dict()})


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


async def api_projects(_: web.Request) -> web.Response:
    return json_response({"projects": list_projects()})


async def api_quick_export(request: web.Request) -> web.Response:
    payload = await request.json() if request.can_read_body else {}
    if not isinstance(payload, dict):
        return json_response({"error": "request body must be a JSON object"}, status=400)
    try:
        result = create_quick_export(payload)
        return json_response(result)
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_quick_export_download(request: web.Request) -> web.StreamResponse:
    export_id = request.match_info.get("export_id", "")
    try:
        zip_path = get_export_zip(export_id)
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)
    return web.FileResponse(
        zip_path,
        headers={"Content-Disposition": f'attachment; filename="{zip_path.name}"'},
    )


async def api_basic_customize(request: web.Request) -> web.Response:
    payload = await request.json() if request.can_read_body else {}
    if not isinstance(payload, dict):
        return json_response({"error": "request body must be a JSON object"}, status=400)
    try:
        result = customize_basic(payload)
        return json_response(result)
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_ui_style_customize(request: web.Request) -> web.Response:
    payload = await request.json() if request.can_read_body else {}
    if not isinstance(payload, dict):
        return json_response({"error": "request body must be a JSON object"}, status=400)
    try:
        result = customize_ui_style(payload)
        return json_response(result)
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_new_project_pipeline(request: web.Request) -> web.Response:
    payload = await request.json() if request.can_read_body else {}
    if not isinstance(payload, dict):
        return json_response({"error": "request body must be a JSON object"}, status=400)
    try:
        result = run_new_project_pipeline(payload)
        return json_response(result)
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def _api_submit_job(request: web.Request, kind: str, worker) -> web.Response:
    payload = await request.json() if request.can_read_body else {}
    if not isinstance(payload, dict):
        return json_response({"error": "request body must be a JSON object"}, status=400)
    try:
        return json_response(submit_job(kind, payload, worker), status=202)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_job_quick_export(request: web.Request) -> web.Response:
    return await _api_submit_job(request, "quick_export", create_quick_export)


async def api_job_basic_customize(request: web.Request) -> web.Response:
    return await _api_submit_job(request, "basic_customize", customize_basic)


async def api_job_ui_style_customize(request: web.Request) -> web.Response:
    return await _api_submit_job(request, "ui_style_customize", customize_ui_style)


async def api_job_new_project_pipeline(request: web.Request) -> web.Response:
    return await _api_submit_job(request, "new_project_pipeline", run_new_project_pipeline)


async def api_jobs(request: web.Request) -> web.Response:
    raw_limit = request.query.get("limit", "50")
    try:
        limit = max(1, min(200, int(raw_limit)))
    except ValueError:
        limit = 50
    return json_response({"jobs": list_jobs(limit=limit)})


async def api_job_detail(request: web.Request) -> web.Response:
    job_id = request.match_info.get("job_id", "")
    try:
        return json_response(get_job(job_id))
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_orders(request: web.Request) -> web.Response:
    raw_limit = request.query.get("limit", "50")
    try:
        limit = max(1, min(200, int(raw_limit)))
    except ValueError:
        limit = 50
    return json_response({"orders": list_orders(limit=limit)})


async def api_order_detail(request: web.Request) -> web.Response:
    order_id = request.match_info.get("order_id", "")
    try:
        return json_response(get_order(order_id))
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_order_delivery_check(request: web.Request) -> web.Response:
    order_id = request.match_info.get("order_id", "")
    try:
        return json_response(get_order_delivery_check(order_id))
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)


async def api_order_download(request: web.Request) -> web.StreamResponse:
    order_id = request.match_info.get("order_id", "")
    try:
        zip_path = get_order_zip(order_id)
    except FileNotFoundError as exc:
        return json_response({"error": str(exc)}, status=404)
    except ValueError as exc:
        return json_response({"error": str(exc)}, status=400)
    return web.FileResponse(
        zip_path,
        headers={"Content-Disposition": f'attachment; filename="{zip_path.name}"'},
    )


def create_app() -> web.Application:
    app = web.Application()
    config = load_config()
    app["engine"] = FactoryEngine(config)
    app["asset_engine"] = AssetEngine(config)

    app.router.add_get("/", index)
    app.router.add_get("/api/config", api_config)
    app.router.add_post("/api/config", api_save_config)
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
    app.router.add_get("/api/projects", api_projects)
    app.router.add_post("/api/quick-export", api_quick_export)
    app.router.add_get("/api/quick-export/{export_id}/download", api_quick_export_download)
    app.router.add_post("/api/basic-customize", api_basic_customize)
    app.router.add_post("/api/ui-style-customize", api_ui_style_customize)
    app.router.add_post("/api/new-project-pipeline", api_new_project_pipeline)
    app.router.add_post("/api/jobs/quick-export", api_job_quick_export)
    app.router.add_post("/api/jobs/basic-customize", api_job_basic_customize)
    app.router.add_post("/api/jobs/ui-style-customize", api_job_ui_style_customize)
    app.router.add_post("/api/jobs/new-project-pipeline", api_job_new_project_pipeline)
    app.router.add_get("/api/jobs", api_jobs)
    app.router.add_get("/api/jobs/{job_id}", api_job_detail)
    app.router.add_get("/api/orders", api_orders)
    app.router.add_get("/api/orders/{order_id}/delivery-check", api_order_delivery_check)
    app.router.add_get("/api/orders/{order_id}", api_order_detail)
    app.router.add_get("/api/orders/{order_id}/download", api_order_download)
    app.router.add_static("/static", STATIC_DIR)
    return app


if __name__ == "__main__":
    cfg = load_config()
    web.run_app(create_app(), host="127.0.0.1", port=cfg.port)
