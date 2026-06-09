from __future__ import annotations


CLASSIC_TOPICS = [
    "基于Vue3和Spring Boot的在线考试系统",
    "基于Vue3和Spring Boot的外卖点餐系统",
    "基于Vue3和Spring Boot的高校失物招领平台",
    "基于Vue3和Spring Boot的宿舍管理系统",
    "基于Vue3和Spring Boot的二手书交易系统",
    "基于Vue3和Spring Boot的校园论坛系统",
    "基于Vue3和Spring Boot的图书借阅管理系统",
    "基于Vue3和Spring Boot的学生成绩管理系统",
    "基于Vue3和Spring Boot的校园招聘管理系统",
    "基于Vue3和Spring Boot的医院预约挂号系统",
]


SYSTEM_PERSONA = (
    "你是一个拥有10年经验的Java架构师，正在为本科计算机毕业设计生成可落地的核心资产。"
    "输出必须严谨、具体、可运行，避免空泛解释。所有命名保持一致，中文注释要服务于理解和答辩。"
)


def database_messages(topic: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PERSONA},
        {
            "role": "user",
            "content": f"""
请为《{topic}》生成完整 MySQL 8 数据库建表脚本。

硬性要求：
1. 只输出 SQL，不要输出 Markdown 解释，不要输出代码块围栏。
2. 至少 8-10 张业务表，符合第三范式，表之间要有清晰外键或业务关联字段。
3. 每张表必须包含 id 主键、create_time、update_time、is_deleted 字段。
4. 每张表和每个字段必须有详尽中文 COMMENT。
5. 字段类型、索引、唯一约束要合理，避免只有 varchar 和 text。
6. 表名使用小写下划线风格，字段名保持一致。
7. 使用 InnoDB、utf8mb4、utf8mb4_general_ci。
8. 生成的 SQL 应该可以直接保存为 database.sql 并导入 MySQL。
""".strip(),
        },
    ]


def backend_messages(topic: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM_PERSONA},
        {
            "role": "user",
            "content": f"""
请为《{topic}》生成 Spring Boot 3 + MyBatis-Plus 的核心业务流程代码。

输出要求：
1. 用 Markdown 输出。
2. 只给最核心、最复杂的两个 Service 层完整实现类。
3. 每个 Service 必须包含 @Service、@RequiredArgsConstructor、@Transactional。
4. 业务逻辑必须体现真实项目复杂度，例如库存扣减、订单状态机、审核流、预约冲突校验、考试交卷计分、权限边界等。
5. 使用 MyBatis-Plus 的 BaseMapper 或 ServiceImpl 风格均可，但代码里的实体、Mapper、DTO 命名必须自洽。
6. 包含必要的异常处理、并发控制思路、状态校验和中文注释。
7. 不要输出 Controller、Entity、Mapper XML，不要写泛泛说明。
""".strip(),
        },
    ]


def save_prompt_text(topic: str) -> str:
    return f"""# {topic}

## Database Prompt
{database_messages(topic)[1]["content"]}

## Backend Prompt
{backend_messages(topic)[1]["content"]}
"""
