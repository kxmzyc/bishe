from __future__ import annotations

import asyncio

from bishe_factory.asset_engine import AssetEngine
from bishe_factory.config import load_config


async def main() -> None:
    config = load_config()
    engine = AssetEngine(config)
    run = await engine.start()
    await engine.current_task
    result = run.to_dict()
    print(result["status"])
    print(result["totals"])


if __name__ == "__main__":
    asyncio.run(main())
