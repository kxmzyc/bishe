from __future__ import annotations


SYSTEM_PERSONA = (
    "你是一个资深 Spring Boot 3 架构师，正在沉淀可复用的本科毕设项目组件库。"
    "输出必须具体、完整、可复制进项目使用。不要写空泛说明。"
)


COMPONENT_SPECS = [
    {
        "slug": "s3_r2_file_storage",
        "name": "S3/R2 通用文件上传组件",
        "filename": "s3_r2_file_storage.md",
        "requirements": ["FileStorageService", "S3", "MultipartFile", "Controller"],
        "prompt": """
基于 Spring Boot 3 开发一个高度解耦的通用文件上传服务。

技术要求：
1. 兼容 Amazon S3 协议，能对接 Cloudflare R2。
2. 使用策略模式，预留本地存储和 S3 存储切换接口。
3. 提供 pom.xml 依赖片段。
4. 提供 application.yml 配置模板。
5. 提供 FileStorageService 接口、Local 实现、S3 实现。
6. 提供 FileUploadController，包含单文件上传和批量上传。
7. 提供统一异常类和异常处理器。
8. 输出 Markdown，Java/YAML/XML 分别放入对应代码块。
""".strip(),
    },
    {
        "slug": "jwt_auth_interceptor",
        "name": "JWT 全局鉴权模块",
        "filename": "jwt_auth_interceptor.md",
        "requirements": ["Jwt", "Interceptor", "ThreadLocal", "WebMvcConfigurer"],
        "prompt": """
为 Spring Boot 3 + MyBatis-Plus 项目编写即插即用的 JWT 全局鉴权模块。

输出要求：
1. 使用 jjwt 0.12.x。
2. 包含 Token 生成、解析、刷新、过期校验工具类。
3. 包含 CurrentUser、UserContext ThreadLocal 工具。
4. 包含 HandlerInterceptor，从 Authorization 请求头读取 Bearer Token。
5. 包含 WebMvcConfigurer 注册拦截器，并支持白名单路径。
6. 包含统一异常处理片段。
7. 给出 pom.xml 和 application.yml 配置片段。
8. 输出 Markdown，代码必须完整。
""".strip(),
    },
    {
        "slug": "redis_cache_aspect",
        "name": "Redis 分布式缓存切面",
        "filename": "redis_cache_aspect.md",
        "requirements": ["CacheResult", "Aspect", "RedisTemplate", "expire"],
        "prompt": """
为 Spring Boot 3 项目编写一个轻量级 Redis 分布式缓存切面。

输出要求：
1. 自定义注解 @CacheResult，支持 key、prefix、expire、timeUnit。
2. 使用 Spring AOP 拦截方法返回值。
3. 使用 RedisTemplate 或 StringRedisTemplate 存取 JSON。
4. 支持 SpEL 表达式构建缓存 key。
5. 缓存空值策略要说明并在代码中体现。
6. 包含 pom.xml 依赖片段、Redis 配置、注解、切面类、序列化配置。
7. 输出 Markdown，代码必须高内聚、低冗余。
""".strip(),
    },
    {
        "slug": "common_web_starter",
        "name": "统一返回与异常分页组件",
        "filename": "common_web_starter.md",
        "requirements": ["Result", "PageResult", "GlobalExceptionHandler", "BusinessException"],
        "prompt": """
为 Spring Boot 3 + MyBatis-Plus 毕设项目生成一个通用 Web Starter 组件。

输出要求：
1. 统一返回 Result<T>。
2. 分页返回 PageResult<T>，适配 MyBatis-Plus Page。
3. 业务异常 BusinessException、错误码 ErrorCode。
4. 全局异常处理 GlobalExceptionHandler。
5. 参数校验错误处理，适配 jakarta.validation。
6. Controller 示例必须简短但可运行。
7. 输出 Markdown，Java 代码必须完整。
""".strip(),
    },
    {
        "slug": "rbac_permission_module",
        "name": "RBAC 权限模块",
        "filename": "rbac_permission_module.md",
        "requirements": ["role", "permission", "menu", "RequirePermission", "PermissionService"],
        "prompt": """
为 Spring Boot 3 + MyBatis-Plus 项目生成一个通用 RBAC 权限模块。

输出要求：
1. 给出 sys_user、sys_role、sys_permission、sys_menu、用户角色关联、角色权限关联表 SQL。
2. 给出权限注解 @RequirePermission。
3. 给出权限拦截器或 AOP 切面。
4. 给出 PermissionService 核心实现，支持加载用户权限码、缓存权限、校验权限。
5. 兼容前端动态菜单。
6. 输出 Markdown，SQL 和 Java 分代码块。
""".strip(),
    },
    {
        "slug": "excel_import_export",
        "name": "Excel 导入导出组件",
        "filename": "excel_import_export.md",
        "requirements": ["EasyExcel", "import", "export", "Controller"],
        "prompt": """
为 Spring Boot 3 项目生成一个通用 Excel 导入导出组件。

输出要求：
1. 使用 EasyExcel。
2. 提供依赖片段。
3. 提供导入结果 ImportResult，包含成功数、失败数、错误行。
4. 提供通用导入监听器，支持批量入库和错误收集。
5. 提供导出工具类，正确设置响应头。
6. 提供 Controller 示例。
7. 输出 Markdown，代码必须完整。
""".strip(),
    },
    {
        "slug": "faker_test_data_generator",
        "name": "测试数据生成器",
        "filename": "faker_test_data_generator.md",
        "requirements": ["INSERT", "foreign key", "BCrypt", "tables.json"],
        "prompt": """
生成一个通用的 Python 测试数据生成器方案，用于给毕设项目批量生成逼真的 MySQL INSERT 数据。

输出要求：
1. 使用 Python 3 标准库为主，可选 faker、bcrypt。
2. 支持读取 tables.json 配置描述表、字段、外键关系。
3. 生成 user 表 50 条真实中文姓名、手机号、头像 URL、BCrypt 假 hash。
4. 生成业务主表 500 条关联数据，外键必须可控。
5. 时间字段分布在 2025-01-01 到当前日期之间，update_time 晚于 create_time。
6. 输出 generator.py、tables.json 示例、生成 SQL 示例。
7. 输出 Markdown，代码块完整。
""".strip(),
    },
    {
        "slug": "thesis_document_pack",
        "name": "毕设论文文档生成包",
        "filename": "thesis_document_pack.md",
        "requirements": ["需求分析", "系统设计", "数据库设计", "测试"],
        "prompt": """
生成一个可复用的计算机本科毕设论文文档生成包。

输出要求：
1. 给出论文目录模板，适合 Spring Boot + Vue3 + MySQL 系统。
2. 给出每一章的写作 Prompt：摘要、需求分析、可行性分析、系统设计、数据库设计、详细设计、系统测试、总结。
3. 给出答辩 PPT 大纲。
4. 给出图表清单：用例图、ER 图、流程图、时序图、系统架构图。
5. 给出一份 docs/ 目录结构建议。
6. 输出 Markdown，可直接保存为文档生产手册。
""".strip(),
    },
]


def component_messages(spec: dict[str, object]) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PERSONA},
        {"role": "user", "content": str(spec["prompt"])},
    ]


def get_component_specs() -> list[dict[str, object]]:
    return COMPONENT_SPECS


def find_component_spec(slug: str) -> dict[str, object] | None:
    for spec in COMPONENT_SPECS:
        if spec["slug"] == slug:
            return spec
    return None
