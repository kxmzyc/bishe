下面是一套可直接复制到毕设项目中使用的「通用 Python 测试数据生成器」方案。

特点：

- Python 3 标准库为主
- 可选支持 `bcrypt`
- 通过 `tables.json` 描述表、字段、外键关系
- 默认示例生成：
  - `user` 表 50 条
  - 业务主表 `second_hand_item` 表 500 条
- 外键从已生成表中取值，完全可控
- `create_time` 分布在 `2025-01-01` 到当前时间之间
- `update_time` 一定晚于 `create_time`
- 输出 MySQL `INSERT` SQL

---

# 一、项目结构

```text
data-generator/
├── generator.py
├── tables.json
└── output.sql
```

---

# 二、generator.py

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
通用 MySQL INSERT 测试数据生成器

用法：
    python generator.py --config tables.json --out output.sql

可选：
    pip install bcrypt
    python generator.py --config tables.json --out output.sql --real-bcrypt

说明：
    1. 默认使用 Python 3 标准库
    2. 如安装 bcrypt 且指定 --real-bcrypt，则生成真实 BCrypt hash
    3. 未安装 bcrypt 时，会生成格式正确的 BCrypt 假 hash
"""

import argparse
import json
import random
import string
import hashlib
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP


BCRYPT_ALPHABET = "./ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"


CHINESE_SURNAMES = [
    "赵", "钱", "孙", "李", "周", "吴", "郑", "王",
    "冯", "陈", "褚", "卫", "蒋", "沈", "韩", "杨",
    "朱", "秦", "尤", "许", "何", "吕", "施", "张",
    "孔", "曹", "严", "华", "金", "魏", "陶", "姜",
    "谢", "邹", "喻", "柏", "水", "窦", "章", "云",
    "苏", "潘", "葛", "奚", "范", "彭", "郎", "鲁",
    "韦", "昌", "马", "苗", "凤", "花", "方", "俞",
    "任", "袁", "柳", "鲍", "史", "唐", "费", "廉",
    "岑", "薛", "雷", "贺", "倪", "汤", "滕", "殷",
    "罗", "毕", "郝", "邬", "安", "常", "乐", "于",
    "时", "傅", "皮", "卞", "齐", "康", "伍", "余",
    "元", "卜", "顾", "孟", "平", "黄", "和", "穆",
    "萧", "尹"
]

GIVEN_NAME_CHARS = [
    "伟", "刚", "勇", "毅", "俊", "峰", "强", "军",
    "平", "保", "东", "文", "辉", "力", "明", "永",
    "健", "世", "广", "志", "义", "兴", "良", "海",
    "山", "仁", "波", "宁", "贵", "福", "生", "龙",
    "元", "全", "国", "胜", "学", "祥", "才", "发",
    "武", "新", "利", "清", "飞", "彬", "富", "顺",
    "信", "子", "杰", "涛", "昌", "成", "康", "星",
    "光", "天", "达", "安", "岩", "中", "茂", "进",
    "林", "有", "坚", "和", "彪", "博", "诚", "先",
    "敬", "震", "振", "壮", "会", "思", "群", "豪",
    "心", "邦", "承", "乐", "绍", "功", "松", "善",
    "厚", "庆", "磊", "民", "友", "裕", "河", "哲",
    "江", "超", "浩", "亮", "政", "谦", "亨", "奇",
    "固", "之", "轮", "翰", "朗", "伯", "宏", "言",
    "若", "鸣", "朋", "斌", "梁", "栋", "维", "启",
    "克", "伦", "翔", "旭", "鹏", "泽", "晨", "辰",
    "佳", "欣", "怡", "雅", "静", "雪", "婷", "娜",
    "敏", "丽", "娟", "英", "华", "慧", "巧", "美",
    "惠", "珠", "翠", "芬", "芳", "燕", "彩", "春",
    "菊", "兰", "凤", "洁", "梅", "琳", "素", "云",
    "莲", "真", "环", "荣", "爱", "妹", "霞", "香",
    "月", "莺", "媛", "艳", "瑞", "凡", "嘉", "琦",
    "晶", "妍", "茜", "秋", "珊", "莎", "锦", "黛",
    "青", "倩", "姣", "婉", "娴", "瑾", "颖", "露",
    "瑶", "梦", "岚", "苑", "婕", "馨", "瑗", "琰",
    "韵", "融", "园", "艺", "咏", "卿", "聪", "澜",
    "纯", "毓", "悦", "昭", "冰", "爽", "琬", "茗"
]

PHONE_PREFIXES = [
    "130", "131", "132", "133", "135", "136", "137", "138", "139",
    "150", "151", "152", "155", "156", "157", "158", "159",
    "166", "171", "172", "173", "175", "176", "177", "178",
    "180", "181", "182", "183", "185", "186", "187", "188",
    "191", "198", "199"
]

CHINESE_CITIES = [
    "北京市海淀区", "北京市朝阳区", "上海市浦东新区", "上海市徐汇区",
    "广州市天河区", "广州市越秀区", "深圳市南山区", "深圳市福田区",
    "杭州市西湖区", "杭州市滨江区", "南京市鼓楼区", "南京市建邺区",
    "成都市武侯区", "成都市锦江区", "武汉市洪山区", "武汉市江汉区",
    "西安市雁塔区", "重庆市渝北区", "天津市南开区", "长沙市岳麓区"
]

ITEM_CATEGORIES = [
    "手机", "笔记本电脑", "平板电脑", "显示器", "机械键盘", "蓝牙耳机",
    "电动车", "自行车", "课本教材", "考研资料", "宿舍小冰箱", "电饭煲",
    "书桌", "椅子", "台灯", "路由器", "相机", "游戏手柄", "行李箱", "球拍"
]

ITEM_ADJECTIVES = [
    "九成新", "几乎全新", "自用闲置", "低价转让", "毕业出清",
    "功能正常", "无拆无修", "成色很好", "急出", "同城可面交"
]

ITEM_DESCRIPTIONS = [
    "个人自用，功能正常，外观轻微使用痕迹。",
    "毕业搬宿舍处理，价格可小刀，诚心要可联系。",
    "购入后使用频率不高，配件齐全，支持当面验货。",
    "无明显磕碰，日常使用完全没有问题。",
    "适合学生党使用，同城交易优先。"
]


def parse_args():
    parser = argparse.ArgumentParser(description="MySQL INSERT 测试数据生成器")
    parser.add_argument("--config", default="tables.json", help="配置文件路径")
    parser.add_argument("--out", default="output.sql", help="输出 SQL 文件路径")
    parser.add_argument("--seed", type=int, default=2025, help="随机种子")
    parser.add_argument("--real-bcrypt", action="store_true", help="使用真实 bcrypt 生成密码 hash")
    return parser.parse_args()


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def sql_escape(value):
    if value is None:
        return "NULL"

    if isinstance(value, bool):
        return "1" if value else "0"

    if isinstance(value, int):
        return str(value)

    if isinstance(value, Decimal):
        return str(value)

    text = str(value)
    text = text.replace("\\", "\\\\")
    text = text.replace("'", "\\'")
    text = text.replace("\n", "\\n")
    text = text.replace("\r", "\\r")
    text = text.replace("\t", "\\t")
    return "'" + text + "'"


def random_datetime_between(start_dt, end_dt):
    if end_dt <= start_dt:
        return start_dt
    total_seconds = int((end_dt - start_dt).total_seconds())
    offset = random.randint(0, total_seconds)
    return start_dt + timedelta(seconds=offset)


def format_datetime(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def random_chinese_name():
    surname = random.choice(CHINESE_SURNAMES)
    given_len = random.choice([1, 2])
    given = "".join(random.choice(GIVEN_NAME_CHARS) for _ in range(given_len))
    return surname + given


def random_phone():
    return random.choice(PHONE_PREFIXES) + "".join(random.choice(string.digits) for _ in range(8))


def random_avatar_url(row):
    seed = row.get("id") or random.randint(1, 999999)
    return f"https://api.dicebear.com/7.x/initials/svg?seed=user-{seed}"


def fake_bcrypt_hash(raw_password="123456"):
    """
    生成格式正确的 BCrypt 假 hash。

    BCrypt 标准长度通常为 60：
        $2b$12$ + 53 个 bcrypt 字符
    """
    digest = hashlib.sha256(raw_password.encode("utf-8") + str(random.random()).encode("utf-8")).hexdigest()
    random.seed(digest)

    body = "".join(random.choice(BCRYPT_ALPHABET) for _ in range(53))

    # 恢复随机性，避免影响全局过大
    random.seed()

    return "$2b$12$" + body


def real_bcrypt_hash(raw_password="123456"):
    try:
        import bcrypt
    except ImportError:
        return fake_bcrypt_hash(raw_password)

    hashed = bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt(rounds=12))
    return hashed.decode("utf-8")


def generate_bcrypt_hash(raw_password, use_real_bcrypt=False):
    if use_real_bcrypt:
        return real_bcrypt_hash(raw_password)
    return fake_bcrypt_hash(raw_password)


def random_decimal(min_value, max_value, scale):
    min_d = Decimal(str(min_value))
    max_d = Decimal(str(max_value))
    rand = Decimal(str(random.random()))
    value = min_d + (max_d - min_d) * rand
    quant = Decimal("1." + ("0" * scale))
    return value.quantize(quant, rounding=ROUND_HALF_UP)


def generate_text_from_templates(field, row):
    templates = field.get("templates")
    if templates:
        template = random.choice(templates)
        return template.format(**row)

    values = field.get("values")
    if values:
        return random.choice(values)

    return random.choice([
        "这是一条测试数据。",
        "系统自动生成的数据，用于毕业设计演示。",
        "数据内容真实度较高，可用于开发、测试和演示。",
        "请根据业务需求调整 tables.json 配置。"
    ])


class DataGenerator:
    def __init__(self, config, use_real_bcrypt=False):
        self.config = config
        self.use_real_bcrypt = use_real_bcrypt

        global_config = config.get("global", {})
        self.start_time = datetime.strptime(
            global_config.get("start_time", "2025-01-01 00:00:00"),
            "%Y-%m-%d %H:%M:%S"
        )
        self.end_time = datetime.now()

        self.rows_by_table = {}
        self.ids_by_table = {}

    def generate(self):
        tables = self.config.get("tables", [])
        for table_config in tables:
            self.generate_table(table_config)
        return self.rows_by_table

    def generate_table(self, table_config):
        table_name = table_config["name"]
        count = int(table_config.get("count", 0))
        fields = table_config.get("fields", [])

        self.rows_by_table[table_name] = []
        self.ids_by_table[table_name] = {}

        start_id = int(table_config.get("start_id", 1))

        for index in range(count):
            row = {}

            # 保证 create_time 与 update_time 成对生成
            now = self.end_time
            min_update_gap_seconds = int(table_config.get("min_update_gap_seconds", 60))

            create_upper = now - timedelta(seconds=min_update_gap_seconds)
            if create_upper <= self.start_time:
                create_upper = self.start_time + timedelta(seconds=1)

            create_dt = random_datetime_between(self.start_time, create_upper)

            update_lower = create_dt + timedelta(seconds=min_update_gap_seconds)
            if update_lower > now:
                update_lower = create_dt + timedelta(seconds=1)

            update_dt = random_datetime_between(update_lower, now)

            row["_create_dt"] = create_dt
            row["_update_dt"] = update_dt
            row["_row_index"] = index

            for field in fields:
                name = field["name"]
                field_type = field.get("type", "string")
                row[name] = self.generate_field_value(
                    field=field,
                    row=row,
                    table_config=table_config,
                    index=index,
                    start_id=start_id
                )

            clean_row = {
                key: value
                for key, value in row.items()
                if not key.startswith("_")
            }

            self.rows_by_table[table_name].append(clean_row)

            for field in fields:
                if field.get("primary_key") is True or field.get("type") == "id":
                    pk_name = field["name"]
                    self.ids_by_table[table_name].setdefault(pk_name, [])
                    self.ids_by_table[table_name][pk_name].append(clean_row[pk_name])

    def generate_field_value(self, field, row, table_config, index, start_id):
        field_type = field.get("type", "string")
        nullable = field.get("nullable", False)
        null_rate = float(field.get("null_rate", 0))

        if nullable and random.random() < null_rate:
            return None

        if field_type == "id":
            return start_id + index

        if field_type == "fk":
            return self.generate_fk(field, index)

        if field_type == "chinese_name":
            return random_chinese_name()

        if field_type == "phone":
            return random_phone()

        if field_type == "avatar_url":
            return random_avatar_url(row)

        if field_type == "bcrypt_hash":
            raw_password = field.get("raw_password", "123456")
            return generate_bcrypt_hash(raw_password, self.use_real_bcrypt)

        if field_type == "username":
            prefix = field.get("prefix", "user")
            base_id = row.get("id", start_id + index)
            return f"{prefix}{base_id}"

        if field_type == "email":
            base_id = row.get("id", start_id + index)
            domains = field.get("domains", ["qq.com", "163.com", "example.com"])
            return f"user{base_id}@{random.choice(domains)}"

        if field_type == "enum":
            return random.choice(field.get("values", []))

        if field_type == "int":
            return random.randint(int(field.get("min", 0)), int(field.get("max", 100)))

        if field_type == "decimal":
            return random_decimal(
                field.get("min", 0),
                field.get("max", 100),
                int(field.get("scale", 2))
            )

        if field_type == "bool":
            true_rate = float(field.get("true_rate", 0.5))
            return 1 if random.random() < true_rate else 0

        if field_type == "datetime":
            dt = random_datetime_between(self.start_time, self.end_time)
            return format_datetime(dt)

        if field_type == "create_time":
            return format_datetime(row["_create_dt"])

        if field_type == "update_time":
            return format_datetime(row["_update_dt"])

        if field_type == "date":
            dt = random_datetime_between(self.start_time, self.end_time)
            return dt.strftime("%Y-%m-%d")

        if field_type == "item_title":
            adjective = random.choice(ITEM_ADJECTIVES)
            category = random.choice(ITEM_CATEGORIES)
            return f"{adjective}{category}"

        if field_type == "item_desc":
            return random.choice(ITEM_DESCRIPTIONS)

        if field_type == "address":
            city = random.choice(CHINESE_CITIES)
            number = random.randint(1, 999)
            return f"{city}学院路{number}号"

        if field_type == "image_url":
            width = field.get("width", 600)
            height = field.get("height", 400)
            seed = row.get("id", random.randint(1, 999999))
            return f"https://picsum.photos/seed/item-{seed}/{width}/{height}"

        if field_type == "text":
            return generate_text_from_templates(field, row)

        if field_type == "string":
            values = field.get("values")
            if values:
                return random.choice(values)

            prefix = field.get("prefix", "str")
            length = int(field.get("length", 8))
            suffix = "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(length))
            return f"{prefix}_{suffix}"

        raise ValueError(f"不支持的字段类型: {field_type}")

    def generate_fk(self, field, index):
        source = field.get("source")
        if not source or "." not in source:
            raise ValueError(f"外键字段 {field.get('name')} 必须配置 source，例如 user.id")

        source_table, source_field = source.split(".", 1)

        if source_table not in self.ids_by_table:
            raise ValueError(f"外键 source_table={source_table} 尚未生成，请调整 tables.json 中 tables 顺序")

        if source_field not in self.ids_by_table[source_table]:
            raise ValueError(f"外键 source_field={source_field} 不存在")

        candidates = self.ids_by_table[source_table][source_field]

        if not candidates:
            raise ValueError(f"外键候选值为空: {source}")

        mode = field.get("mode", "random")

        if mode == "random":
            return random.choice(candidates)

        if mode == "round_robin":
            return candidates[index % len(candidates)]

        if mode == "fixed":
            fixed_value = field.get("value")
            if fixed_value not in candidates:
                raise ValueError(f"fixed 外键值 {fixed_value} 不在候选值中: {source}")
            return fixed_value

        if mode == "range":
            min_value = field.get("min")
            max_value = field.get("max")
            filtered = [
                item for item in candidates
                if (min_value is None or item >= min_value)
                and (max_value is None or item <= max_value)
            ]
            if not filtered:
                raise ValueError(f"range 外键候选值为空: {source}, min={min_value}, max={max_value}")
            return random.choice(filtered)

        raise ValueError(f"不支持的外键 mode: {mode}")


def build_insert_sql(table_name, rows, batch_size=200):
    if not rows:
        return ""

    columns = list(rows[0].keys())
    chunks = []

    for start in range(0, len(rows), batch_size):
        batch = rows[start:start + batch_size]

        sql = []
        sql.append(
            "INSERT INTO `{}` ({}) VALUES".format(
                table_name,
                ", ".join(f"`{col}`" for col in columns)
            )
        )

        values_sql = []
        for row in batch:
            values = ", ".join(sql_escape(row.get(col)) for col in columns)
            values_sql.append(f"({values})")

        sql.append(",\n".join(values_sql))
        sql.append(";")
        chunks.append("\n".join(sql))

    return "\n\n".join(chunks)


def write_sql(config, rows_by_table, out_path):
    mysql_config = config.get("mysql", {})
    batch_size = int(mysql_config.get("batch_size", 200))
    disable_fk_checks = bool(mysql_config.get("disable_fk_checks", False))

    lines = []

    lines.append("-- 自动生成的测试数据 SQL")
    lines.append("-- Generator: generator.py")
    lines.append("-- Generated At: {}".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    lines.append("")

    if disable_fk_checks:
        lines.append("SET FOREIGN_KEY_CHECKS = 0;")
        lines.append("")

    for table_config in config.get("tables", []):
        table_name = table_config["name"]
        rows = rows_by_table.get(table_name, [])
        table_sql = build_insert_sql(table_name, rows, batch_size=batch_size)
        if table_sql:
            lines.append(table_sql)
            lines.append("")

    if disable_fk_checks:
        lines.append("SET FOREIGN_KEY_CHECKS = 1;")
        lines.append("")

    content = "\n".join(lines)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    args = parse_args()

    random.seed(args.seed)

    config = load_json(args.config)

    generator = DataGenerator(config, use_real_bcrypt=args.real_bcrypt)
    rows_by_table = generator.generate()

    write_sql(config, rows_by_table, args.out)

    print(f"SQL 已生成: {args.out}")

    for table_name, rows in rows_by_table.items():
        print(f"表 {table_name}: {len(rows)} 条")


if __name__ == "__main__":
    main()
```

---

# 三、tables.json 示例

该示例包含：

- `user` 表：50 条
- `second_hand_item` 业务主表：500 条
- `second_hand_item.user_id` 外键关联 `user.id`
- 外键模式使用 `round_robin`，保证 50 个用户均匀关联 500 条商品数据

```json
{
  "global": {
    "start_time": "2025-01-01 00:00:00"
  },
  "mysql": {
    "batch_size": 200,
    "disable_fk_checks": false
  },
  "tables": [
    {
      "name": "user",
      "count": 50,
      "start_id": 1,
      "min_update_gap_seconds": 60,
      "fields": [
        {
          "name": "id",
          "type": "id",
          "primary_key": true
        },
        {
          "name": "username",
          "type": "username",
          "prefix": "user"
        },
        {
          "name": "real_name",
          "type": "chinese_name"
        },
        {
          "name": "phone",
          "type": "phone"
        },
        {
          "name": "avatar",
          "type": "avatar_url"
        },
        {
          "name": "password",
          "type": "bcrypt_hash",
          "raw_password": "123456"
        },
        {
          "name": "gender",
          "type": "enum",
          "values": [
            "男",
            "女"
          ]
        },
        {
          "name": "status",
          "type": "enum",
          "values": [
            "NORMAL",
            "DISABLED"
          ]
        },
        {
          "name": "create_time",
          "type": "create_time"
        },
        {
          "name": "update_time",
          "type": "update_time"
        }
      ]
    },
    {
      "name": "second_hand_item",
      "count": 500,
      "start_id": 1,
      "min_update_gap_seconds": 120,
      "fields": [
        {
          "name": "id",
          "type": "id",
          "primary_key": true
        },
        {
          "name": "user_id",
          "type": "fk",
          "source": "user.id",
          "mode": "round_robin"
        },
        {
          "name": "title",
          "type": "item_title"
        },
        {
          "name": "description",
          "type": "item_desc"
        },
        {
          "name": "category",
          "type": "enum",
          "values": [
            "数码电子",
            "学习资料",
            "宿舍用品",
            "运动户外",
            "生活电器"
          ]
        },
        {
          "name": "price",
          "type": "decimal",
          "min": 9.9,
          "max": 5999.0,
          "scale": 2
        },
        {
          "name": "stock",
          "type": "int",
          "min": 1,
          "max": 5
        },
        {
          "name": "cover_image",
          "type": "image_url",
          "width": 600,
          "height": 400
        },
        {
          "name": "location",
          "type": "address"
        },
        {
          "name": "status",
          "type": "enum",
          "values": [
            "ON_SALE",
            "SOLD",
            "OFF_SHELF"
          ]
        },
        {
          "name": "view_count",
          "type": "int",
          "min": 0,
          "max": 3000
        },
        {
          "name": "create_time",
          "type": "create_time"
        },
        {
          "name": "update_time",
          "type": "update_time"
        }
      ]
    }
  ]
}
```

---

# 四、建议 MySQL 表结构示例

如果你还没有建表，可以使用下面的建表 SQL。

```sql
CREATE TABLE `user` (
  `id` BIGINT NOT NULL PRIMARY KEY,
  `username` VARCHAR(64) NOT NULL,
  `real_name` VARCHAR(32) NOT NULL,
  `phone` VARCHAR(20) NOT NULL,
  `avatar` VARCHAR(255) DEFAULT NULL,
  `password` VARCHAR(100) NOT NULL,
  `gender` VARCHAR(8) DEFAULT NULL,
  `status` VARCHAR(32) NOT NULL,
  `create_time` DATETIME NOT NULL,
  `update_time` DATETIME NOT NULL,
  UNIQUE KEY `uk_user_username` (`username`),
  UNIQUE KEY `uk_user_phone` (`phone`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE `second_hand_item` (
  `id` BIGINT NOT NULL PRIMARY KEY,
  `user_id` BIGINT NOT NULL,
  `title` VARCHAR(128) NOT NULL,
  `description` VARCHAR(1000) DEFAULT NULL,
  `category` VARCHAR(32) NOT NULL,
  `price` DECIMAL(10, 2) NOT NULL,
  `stock` INT NOT NULL,
  `cover_image` VARCHAR(255) DEFAULT NULL,
  `location` VARCHAR(128) DEFAULT NULL,
  `status` VARCHAR(32) NOT NULL,
  `view_count` INT NOT NULL DEFAULT 0,
  `create_time` DATETIME NOT NULL,
  `update_time` DATETIME NOT NULL,
  KEY `idx_item_user_id` (`user_id`),
  KEY `idx_item_status` (`status`),
  KEY `idx_item_create_time` (`create_time`),
  CONSTRAINT `fk_item_user` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

# 五、执行生成

```bash
python generator.py --config tables.json --out output.sql
```

输出：

```text
SQL 已生成: output.sql
表 user: 50 条
表 second_hand_item: 500 条
```

如果你希望生成真实 BCrypt：

```bash
pip install bcrypt
python generator.py --config tables.json --out output.sql --real-bcrypt
```

---

# 六、生成 SQL 示例

实际会生成 50 条 `user` 和 500 条 `second_hand_item`，下面只展示部分示例。

```sql
-- 自动生成的测试数据 SQL
-- Generator: generator.py
-- Generated At: 2026-06-09 10:30:12

INSERT INTO `user` (`id`, `username`, `real_name`, `phone`, `avatar`, `password`, `gender`, `status`, `create_time`, `update_time`) VALUES
(1, 'user1', '李明', '13872549613', 'https://api.dicebear.com/7.x/initials/svg?seed=user-1', '$2b$12$Vx9LsHEQJsdGZtxDhTu8v.MQ5SCtINugR7fCZzLGw2ifzvh5rAfKa', '男', 'NORMAL', '2025-04-22 13:21:47', '2025-09-16 18:40:13'),
(2, 'user2', '王雅婷', '18649382715', 'https://api.dicebear.com/7.x/initials/svg?seed=user-2', '$2b$12$FOYeIPrCKAPWcOaf4dzix.wULqzsu5uYZ8BS.PriKVwK5YoO4hNoa', '女', 'NORMAL', '2025-02-10 08:12:31', '2025-06-19 09:44:22'),
(3, 'user3', '张浩', '15938274651', 'https://api.dicebear.com/7.x/initials/svg?seed=user-3', '$2b$12$sVGPRKoA5ohN0hMbz.D9mOJLqlhHMjvkvmuycm0XHVgEmNOprqOZK', '男', 'DISABLED', '2025-08-01 21:36:09', '2025-11-03 10:15:59');

INSERT INTO `second_hand_item` (`id`, `user_id`, `title`, `description`, `category`, `price`, `stock`, `cover_image`, `location`, `status`, `view_count`, `create_time`, `update_time`) VALUES
(1, 1, '毕业出清笔记本电脑', '毕业搬宿舍处理，价格可小刀，诚心要可联系。', '数码电子', 2388.50, 1, 'https://picsum.photos/seed/item-1/600/400', '北京市海淀区学院路128号', 'ON_SALE', 682, '2025-03-15 11:22:18', '2025-07-09 16:41:33'),
(2, 2, '九成新考研资料', '购入后使用频率不高，配件齐全，支持当面验货。', '学习资料', 49.90, 2, 'https://picsum.photos/seed/item-2/600/400', '杭州市西湖区学院路76号', 'ON_SALE', 319, '2025-01-27 09:14:51', '2025-05-18 20:08:45'),
(3, 3, '同城可面交蓝牙耳机', '个人自用，功能正常，外观轻微使用痕迹。', '数码电子', 159.00, 1, 'https://picsum.photos/seed/item-3/600/400', '深圳市南山区学院路512号', 'SOLD', 1024, '2025-06-08 17:33:06', '2025-09-30 12:20:11');
```

---

# 七、外键控制方式说明

在 `tables.json` 中通过 `type=fk` 配置外键。

## 1. 随机外键

```json
{
  "name": "user_id",
  "type": "fk",
  "source": "user.id",
  "mode": "random"
}
```

效果：从已生成的 `user.id` 中随机取一个。

## 2. 轮询外键

```json
{
  "name": "user_id",
  "type": "fk",
  "source": "user.id",
  "mode": "round_robin"
}
```

效果：如果 `user` 有 50 条，业务表有 500 条，则每个用户大约关联 10 条数据。

## 3. 固定外键

```json
{
  "name": "user_id",
  "type": "fk",
  "source": "user.id",
  "mode": "fixed",
  "value": 1
}
```

效果：所有业务数据都绑定到 `user.id = 1`。

## 4. 范围外键

```json
{
  "name": "user_id",
  "type": "fk",
  "source": "user.id",
  "mode": "range",
  "min": 1,
  "max": 10
}
```

效果：只从 `user.id` 为 1 到 10 的用户中随机选择。

---

# 八、常用字段类型

当前 `generator.py` 已支持以下类型：

```text
id              自增 ID
fk              外键
chinese_name    中文姓名
phone           中国大陆手机号
avatar_url      头像 URL
bcrypt_hash     BCrypt hash
username        用户名
email           邮箱
enum            枚举
int             整数
decimal         小数
bool            布尔
datetime        普通时间
create_time     创建时间
update_time     更新时间，保证晚于 create_time
date            日期
item_title      二手商品标题
item_desc       二手商品描述
address         中文地址
image_url       图片 URL
text            文本
string          字符串
```

该方案可以直接扩展到论坛、商城、预约、图书管理、宿舍报修、校园二手交易等大部分本科毕设项目。
