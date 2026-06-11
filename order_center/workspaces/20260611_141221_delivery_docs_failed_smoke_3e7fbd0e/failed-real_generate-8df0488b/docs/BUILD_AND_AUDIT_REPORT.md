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
  "topic": "基于Vue3和Spring Boot的社团活动真实生成验收系统",
  "status": "failed",
  "pipeline_mode": "real_generate",
  "output_slug": "failed-real_generate-8df0488b",
  "output_dir": "pipeline_projects\\failed-real_generate-8df0488b",
  "created_at": "2026-06-10T22:34:19+08:00",
  "statuses": [
    {
      "key": "topic_received",
      "label": "Topic received",
      "status": "completed",
      "detail": "基于Vue3和Spring Boot的社团活动真实生成验收系统",
      "started_at": "2026-06-10T22:33:56+08:00",
      "finished_at": "2026-06-10T22:33:56+08:00"
    },
    {
      "key": "generation_mode",
      "label": "Generation mode selected",
      "status": "completed",
      "detail": "real_generate",
      "started_at": "2026-06-10T22:33:56+08:00",
      "finished_at": "2026-06-10T22:33:56+08:00"
    },
    {
      "key": "factory_output",
      "label": "SQL and schema generated",
      "status": "failed",
      "detail": "[\"database: HTTP 403: {\\\"code\\\":\\\"GROUP_DISABLED\\\",\\\"message\\\":\\\"API Key 所属分组已停用\\\"}\", \"backend: HTTP 403: {\\\"code\\\":\\\"GROUP_DISABLED\\\",\\\"message\\\":\\\"API Key 所属分组已停用\\\"}\"]",
      "started_at": "2026-06-10T22:33:56+08:00",
      "finished_at": "2026-06-10T22:34:19+08:00"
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
      "id": "41fc13dbf315",
      "status": "completed",
      "started_at": 1781102036442,
      "finished_at": 1781102059731,
      "config": {
        "base_url": "https://xunsuan.online",
        "model": "gpt-5.5",
        "concurrency": 3,
        "request_timeout": 300,
        "max_retries": 4,
        "port": 8765,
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
          "name": "基于Vue3和Spring Boot的社团活动真实生成验收系统",
          "dir_name": "基于Vue3和SpringBoot的社团活动真实生成验收系统",
          "status": "failed",
          "database_status": "failed",
          "backend_status": "failed",
          "database_warnings": [],
          "backend_warnings": [],
          "errors": [
            "database: HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "backend: HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}"
          ],
          "files": {
            "prompt": "output\\基于Vue3和SpringBoot的社团活动真实生成验收系统\\prompt.txt",
            "metadata": "output\\基于Vue3和SpringBoot的社团活动真实生成验收系统\\metadata.json"
          }
        }
      ],
      "events": [
        {
          "ts": 1781102036443,
          "level": "info",
          "message": "批量任务启动，并发数 3，主题数 1。",
          "topic": null
        },
        {
          "ts": 1781102036443,
          "level": "info",
          "message": "开始生成数据库与核心后端。",
          "topic": "基于Vue3和Spring Boot的社团活动真实生成验收系统"
        },
        {
          "ts": 1781102036443,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 1 次。",
          "topic": null
        },
        {
          "ts": 1781102036447,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 1 次。",
          "topic": null
        },
        {
          "ts": 1781102037079,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，1.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102038472,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 2 次。",
          "topic": null
        },
        {
          "ts": 1781102038558,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，2.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102040238,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，1.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102040916,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 3 次。",
          "topic": null
        },
        {
          "ts": 1781102041296,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，4.9s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102041600,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 2 次。",
          "topic": null
        },
        {
          "ts": 1781102043542,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，2.9s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102046242,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 4 次。",
          "topic": null
        },
        {
          "ts": 1781102046328,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，8.1s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102046446,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 3 次。",
          "topic": null
        },
        {
          "ts": 1781102046698,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，4.2s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102050888,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 4 次。",
          "topic": null
        },
        {
          "ts": 1781102050972,
          "level": "warn",
          "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，8.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
          "topic": null
        },
        {
          "ts": 1781102054439,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 5 次。",
          "topic": null
        },
        {
          "ts": 1781102059333,
          "level": "info",
          "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 5 次。",
          "topic": null
        },
        {
          "ts": 1781102059730,
          "level": "error",
          "message": "生成完成但存在错误：2 个。",
          "topic": "基于Vue3和Spring Boot的社团活动真实生成验收系统"
        },
        {
          "ts": 1781102059731,
          "level": "info",
          "message": "批量任务结束：completed。",
          "topic": null
        }
      ]
    }
  },
  "order_id": "20260610_223419_new_project_pipeline_real_generate_55769cac",
  "order_download_url": "/api/orders/20260610_223419_new_project_pipeline_real_generate_55769cac/download",
  "order": {
    "order_id": "20260610_223419_new_project_pipeline_real_generate_55769cac",
    "kind": "new_project_pipeline_real_generate",
    "title": "Failed New Project Pipeline 基于Vue3和Spring Boot的社团活动真实生成验收系统",
    "status": "failed",
    "customer_name": "",
    "project_name": "基于Vue3和Spring Boot的社团活动真实生成验收系统",
    "source_project_slug": "",
    "notes": "",
    "source_dir": "pipeline_projects\\failed-real_generate-8df0488b",
    "package_name": "failed-real_generate-8df0488b",
    "zip_name": "20260610_223419_new_project_pipeline_real_generate_55769cac.zip",
    "download_url": "/api/orders/20260610_223419_new_project_pipeline_real_generate_55769cac/download",
    "created_at": "2026-06-10T22:34:19+08:00",
    "updated_at": "2026-06-10T22:34:19+08:00",
    "metadata": {
      "pipeline_mode": "real_generate",
      "status_count": 9,
      "error": "factory output generation failed",
      "factory_result": {
        "id": "41fc13dbf315",
        "status": "completed",
        "started_at": 1781102036442,
        "finished_at": 1781102059731,
        "config": {
          "base_url": "https://xunsuan.online",
          "model": "gpt-5.5",
          "concurrency": 3,
          "request_timeout": 300,
          "max_retries": 4,
          "port": 8765,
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
            "name": "基于Vue3和Spring Boot的社团活动真实生成验收系统",
            "dir_name": "基于Vue3和SpringBoot的社团活动真实生成验收系统",
            "status": "failed",
            "database_status": "failed",
            "backend_status": "failed",
            "database_warnings": [],
            "backend_warnings": [],
            "errors": [
              "database: HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
              "backend: HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}"
            ],
            "files": {
              "prompt": "output\\基于Vue3和SpringBoot的社团活动真实生成验收系统\\prompt.txt",
              "metadata": "output\\基于Vue3和SpringBoot的社团活动真实生成验收系统\\metadata.json"
            }
          }
        ],
        "events": [
          {
            "ts": 1781102036443,
            "level": "info",
            "message": "批量任务启动，并发数 3，主题数 1。",
            "topic": null
          },
          {
            "ts": 1781102036443,
            "level": "info",
            "message": "开始生成数据库与核心后端。",
            "topic": "基于Vue3和Spring Boot的社团活动真实生成验收系统"
          },
          {
            "ts": 1781102036443,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 1 次。",
            "topic": null
          },
          {
            "ts": 1781102036447,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 1 次。",
            "topic": null
          },
          {
            "ts": 1781102037079,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，1.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102038472,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 2 次。",
            "topic": null
          },
          {
            "ts": 1781102038558,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，2.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102040238,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，1.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102040916,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 3 次。",
            "topic": null
          },
          {
            "ts": 1781102041296,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，4.9s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102041600,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 2 次。",
            "topic": null
          },
          {
            "ts": 1781102043542,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，2.9s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102046242,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 4 次。",
            "topic": null
          },
          {
            "ts": 1781102046328,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / database 请求失败，8.1s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102046446,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 3 次。",
            "topic": null
          },
          {
            "ts": 1781102046698,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，4.2s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102050888,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 4 次。",
            "topic": null
          },
          {
            "ts": 1781102050972,
            "level": "warn",
            "message": "基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend 请求失败，8.4s 后重试：HTTP 403: {\"code\":\"GROUP_DISABLED\",\"message\":\"API Key 所属分组已停用\"}",
            "topic": null
          },
          {
            "ts": 1781102054439,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / database，第 5 次。",
            "topic": null
          },
          {
            "ts": 1781102059333,
            "level": "info",
            "message": "请求 API：基于Vue3和Spring Boot的社团活动真实生成验收系统 / backend，第 5 次。",
            "topic": null
          },
          {
            "ts": 1781102059730,
            "level": "error",
            "message": "生成完成但存在错误：2 个。",
            "topic": "基于Vue3和Spring Boot的社团活动真实生成验收系统"
          },
          {
            "ts": 1781102059731,
            "level": "info",
            "message": "批量任务结束：completed。",
            "topic": null
          }
        ]
      }
    },
    "packaged_file_count": 4,
    "zip_size": 3971
  }
}
        ```
