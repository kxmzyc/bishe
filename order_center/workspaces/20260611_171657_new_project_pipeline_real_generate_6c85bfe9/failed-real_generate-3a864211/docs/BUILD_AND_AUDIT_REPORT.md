# Build And Audit Report

        本文件汇总交付包中可读取的构建和审计信息，方便客户或交付方判断包是否完整。

        ## 包状态

        - 可运行源码包：否
        - 失败/不完整原因：订单状态为 failed；流水线状态为 failed: factory output generation failed；backend/ 目录；backend/src/main/resources/application.yml；backend/src/main/resources/db/init-db.sql；frontend/ 目录

        ## 关键文件检测

        - manifest.json: `未找到`
        - build_log.json: `未找到`
        - backend application.yml: `未找到`
        - database init SQL: `未找到`
        - database seed/demo SQL: `未找到`
        - frontend package.json: `未找到`

        ## build_log 摘要

        未找到 `build_log.json`，本包没有可读取的自动构建记录。

        ## pipeline 摘要

        ```json
        {
  "topic": "cs2电竞管理系统",
  "status": "failed",
  "pipeline_mode": "real_generate",
  "output_slug": "failed-real_generate-3a864211",
  "output_dir": "pipeline_projects\\failed-real_generate-3a864211",
  "created_at": "2026-06-11T17:16:57+08:00",
  "statuses": [
    {
      "key": "topic_received",
      "label": "Topic received",
      "status": "completed",
      "detail": "cs2电竞管理系统",
      "started_at": "2026-06-11T17:16:37+08:00",
      "finished_at": "2026-06-11T17:16:37+08:00"
    },
    {
      "key": "generation_mode",
      "label": "Generation mode selected",
      "status": "completed",
      "detail": "real_generate",
      "started_at": "2026-06-11T17:16:37+08:00",
      "finished_at": "2026-06-11T17:16:37+08:00"
    },
    {
      "key": "factory_output",
      "label": "SQL and schema generated",
      "status": "failed",
      "detail": "[\"backend: HTTP 403: {\\\"code\\\":\\\"GROUP_DISABLED\\\",\\\"message\\\":\\\"API Key 所属分组已停用\\\"}\", \"database: HTTP 403: {\\\"code\\\":\\\"GROUP_DISABLED\\\",\\\"message\\\":\\\"API Key 所属分组已停用\\\"}\"]",
      "started_at": "2026-06-11T17:16:37+08:00",
      "finished_at": "2026-06-11T17:16:57+08:00"
    },
    {
      "key": "backend_scaffold",
      "label": "Backend scaffold generated",
      "status": "pending",
      "detail": "",
      "started_at": "",
      "finished_at": ""
    },
    {
      "key": "backend_compile",
      "label": "Backend compile",
      "status": "pending",
      "detail": "",
      "started_at": "",
      "finished_at": ""
    },
    {
      "key": "frontend_scaffold",
      "label": "Frontend scaffold generated",
      "status": "pending",
      "detail": "",
      "started_at": "",
      "finished_at": ""
    },
    {
      "key": "frontend_build",
      "label": "Frontend build",
      "status": "pending",
      "detail": "",
      "started_at": "",
      "finished_at": ""
    },
    {
      "key": "project_packaged",
      "label": "Project copied to pipeline workspace",
      "status": "pending",
      "detail": "",
      "started_at": "",
      "finished_at": ""
    },
    {
      "key": "delivery_summary",
      "label": "Delivery summary written",
      "status": "pending",
      "detail": "",
      "started_at": "",
      "finished_at": ""
    }
  ],
  "error": "factory output generation failed",
  "metadata": {
    "factory_result": {
      "id": "7b2ac81945e9",
      "status": "completed",
      "started_at": 1781169397897,
      "finished_at": 1781169417374,
      "config": {
        "base_url": "https://xunsuan.online",
        "model": "gpt-5.5",
        "concurrency": 3,
        "request_timeout": 300,
        "max_retries": 4,
        "port": 8766,
        "has_api_key": true
      },
      "totals": {
        "topics": 1,
        "completed": 0,
        "failed": 1,
        "running": 0
      },
      "tasks": [
        {
          "name": "cs2电竞管理系统",
          "dir_name": "cs2电竞管理系统",
          "status": "failed",
          "database_status": "failed",
          "backend_status": "failed",
          "database_warnings": [],
          "backend_warnings": [],
          "errors": [
            "backend: HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "database: HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}"
          ],
          "files": {
            "prompt": "output\\cs2电竞管理系统\\prompt.txt",
            "metadata": "output\\cs2电竞管理系统\\metadata.json"
          }
        }
      ],
      "events": [
        {
          "ts": 1781169397897,
          "level": "info",
          "message": "批量任务启动，并发数 3，主题数 1。",
          "topic": null
        },
        {
          "ts": 1781169397902,
          "level": "info",
          "message": "开始生成数据库与核心后端。",
          "topic": "cs2电竞管理系统"
        },
        {
          "ts": 1781169397902,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / database，第 1 次。",
          "topic": null
        },
        {
          "ts": 1781169397903,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / backend，第 1 次。",
          "topic": null
        },
        {
          "ts": 1781169398225,
          "level": "warn",
          "message": "cs2电竞管理系统 / database 请求失败，1.7s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169398896,
          "level": "warn",
          "message": "cs2电竞管理系统 / backend 请求失败，1.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169399966,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / database，第 2 次。",
          "topic": null
        },
        {
          "ts": 1781169400049,
          "level": "warn",
          "message": "cs2电竞管理系统 / database 请求失败，2.6s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169400337,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / backend，第 2 次。",
          "topic": null
        },
        {
          "ts": 1781169400428,
          "level": "warn",
          "message": "cs2电竞管理系统 / backend 请求失败，2.9s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169402670,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / database，第 3 次。",
          "topic": null
        },
        {
          "ts": 1781169402756,
          "level": "warn",
          "message": "cs2电竞管理系统 / database 请求失败，4.8s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169403309,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / backend，第 3 次。",
          "topic": null
        },
        {
          "ts": 1781169403396,
          "level": "warn",
          "message": "cs2电竞管理系统 / backend 请求失败，4.7s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169407593,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / database，第 4 次。",
          "topic": null
        },
        {
          "ts": 1781169407677,
          "level": "warn",
          "message": "cs2电竞管理系统 / database 请求失败，8.6s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169408150,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / backend，第 4 次。",
          "topic": null
        },
        {
          "ts": 1781169408253,
          "level": "warn",
          "message": "cs2电竞管理系统 / backend 请求失败，8.7s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781169416244,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / database，第 5 次。",
          "topic": null
        },
        {
          "ts": 1781169416989,
          "level": "info",
          "message": "请求 API：cs2电竞管理系统 / backend，第 5 次。",
          "topic": null
        },
        {
          "ts": 1781169417373,
          "level": "error",
          "message": "生成完成但存在错误：2 个。",
          "topic": "cs2电竞管理系统"
        },
        {
          "ts": 1781169417374,
          "level": "info",
          "message": "批量任务结束：completed。",
          "topic": null
        }
      ]
    }
  }
}
        ```
