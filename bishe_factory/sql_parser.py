from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .config import ROOT_DIR
from .engine import OUTPUT_DIR, safe_dir_name


IDENT_RE = r"`?([A-Za-z_][A-Za-z0-9_]*)`?"
CREATE_TABLE_RE = re.compile(
    rf"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?{IDENT_RE}\s*\(",
    re.IGNORECASE,
)
TABLE_COMMENT_RE = re.compile(r"COMMENT\s*=\s*'((?:\\'|[^'])*)'", re.IGNORECASE)
FIELD_COMMENT_RE = re.compile(r"\bCOMMENT\s+'((?:\\'|[^'])*)'", re.IGNORECASE)
PRIMARY_KEY_RE = re.compile(rf"PRIMARY\s+KEY\s*\((.*?)\)", re.IGNORECASE | re.DOTALL)
FOREIGN_KEY_RE = re.compile(
    rf"(?:CONSTRAINT\s+{IDENT_RE}\s+)?FOREIGN\s+KEY\s*\((.*?)\)\s+"
    rf"REFERENCES\s+{IDENT_RE}\s*\((.*?)\)",
    re.IGNORECASE | re.DOTALL,
)
ALTER_FOREIGN_KEY_RE = re.compile(
    rf"ALTER\s+TABLE\s+{IDENT_RE}\s+ADD\s+CONSTRAINT\s+{IDENT_RE}\s+"
    rf"FOREIGN\s+KEY\s*\((.*?)\)\s+REFERENCES\s+{IDENT_RE}\s*\((.*?)\)",
    re.IGNORECASE | re.DOTALL,
)


@dataclass
class FieldSchema:
    name: str
    type: str
    java_type: str
    comment: str = ""
    is_primary: bool = False
    nullable: bool = True
    auto_increment: bool = False
    default: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "type": self.type,
            "java_type": self.java_type,
            "comment": self.comment,
            "is_primary": self.is_primary,
            "nullable": self.nullable,
            "auto_increment": self.auto_increment,
            "default": self.default,
        }


@dataclass
class ForeignKeySchema:
    field: str
    ref_table: str
    ref_field: str
    name: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "field": self.field,
            "ref_table": self.ref_table,
            "ref_field": self.ref_field,
        }
        if self.name:
            payload["name"] = self.name
        return payload


@dataclass
class TableSchema:
    table_name: str
    comment: str = ""
    fields: list[FieldSchema] = field(default_factory=list)
    foreign_keys: list[ForeignKeySchema] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "table_name": self.table_name,
            "comment": self.comment,
            "fields": [item.to_dict() for item in self.fields],
            "foreign_keys": [item.to_dict() for item in self.foreign_keys],
        }


def split_sql_statements(sql: str) -> list[str]:
    statements: list[str] = []
    current: list[str] = []
    quote: str | None = None
    escape = False

    for char in sql:
        current.append(char)
        if quote:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote:
                quote = None
            continue
        if char in {"'", '"', "`"}:
            quote = char
        elif char == ";":
            text = "".join(current).strip()
            if text:
                statements.append(text[:-1].strip())
            current = []

    tail = "".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def find_matching_paren(text: str, open_index: int) -> int:
    depth = 0
    quote: str | None = None
    escape = False
    for index in range(open_index, len(text)):
        char = text[index]
        if quote:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote:
                quote = None
            continue
        if char in {"'", '"', "`"}:
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError("未找到匹配的右括号")


def split_top_level_csv(text: str) -> list[str]:
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    quote: str | None = None
    escape = False

    for char in text:
        if quote:
            current.append(char)
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote:
                quote = None
            continue
        if char in {"'", '"', "`"}:
            quote = char
            current.append(char)
        elif char == "(":
            depth += 1
            current.append(char)
        elif char == ")":
            depth -= 1
            current.append(char)
        elif char == "," and depth == 0:
            item = "".join(current).strip()
            if item:
                parts.append(item)
            current = []
        else:
            current.append(char)

    item = "".join(current).strip()
    if item:
        parts.append(item)
    return parts


def normalize_identifier(value: str) -> str:
    return value.strip().strip("`").strip()


def first_identifier(value: str) -> str:
    match = re.search(IDENT_RE, value)
    return normalize_identifier(match.group(1) if match else value)


def parse_identifier_list(value: str) -> list[str]:
    return [first_identifier(part) for part in split_top_level_csv(value)]


def unescape_comment(value: str) -> str:
    return value.replace("\\'", "'").strip()


def extract_default(definition: str) -> str | None:
    match = re.search(
        r"\bDEFAULT\s+((?:'[^']*')|(?:\([^)]+\))|(?:[A-Za-z0-9_.+-]+))",
        definition,
        flags=re.IGNORECASE,
    )
    return match.group(1) if match else None


def mysql_to_java_type(mysql_type: str) -> str:
    base = mysql_type.strip().lower().split()[0]
    base = base.split("(", 1)[0]
    if base in {"bigint"}:
        return "Long"
    if base in {"int", "integer", "smallint", "mediumint", "tinyint"}:
        return "Integer"
    if base in {"varchar", "char", "text", "tinytext", "mediumtext", "longtext", "json"}:
        return "String"
    if base in {"decimal", "numeric"}:
        return "BigDecimal"
    if base in {"datetime", "timestamp", "time"}:
        return "LocalDateTime"
    if base in {"date"}:
        return "LocalDate"
    if base in {"float"}:
        return "Float"
    if base in {"double"}:
        return "Double"
    if base in {"bit", "boolean", "bool"}:
        return "Boolean"
    return "String"


def extract_column_type(rest: str) -> str:
    stop_words = {
        "NOT",
        "NULL",
        "DEFAULT",
        "COMMENT",
        "PRIMARY",
        "UNIQUE",
        "KEY",
        "AUTO_INCREMENT",
        "COLLATE",
        "CHARACTER",
        "REFERENCES",
        "CHECK",
        "ON",
    }
    tokens = rest.strip().split()
    collected: list[str] = []
    for token in tokens:
        if token.upper() in stop_words:
            break
        collected.append(token)
    return " ".join(collected).strip()


def parse_field(definition: str) -> FieldSchema | None:
    match = re.match(rf"^\s*{IDENT_RE}\s+(.+)$", definition, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None

    name = normalize_identifier(match.group(1))
    rest = match.group(2).strip()
    column_type = extract_column_type(rest)
    comment_match = FIELD_COMMENT_RE.search(rest)
    nullable = not re.search(r"\bNOT\s+NULL\b", rest, flags=re.IGNORECASE)
    auto_increment = bool(re.search(r"\bAUTO_INCREMENT\b", rest, flags=re.IGNORECASE))
    is_inline_primary = bool(re.search(r"\bPRIMARY\s+KEY\b", rest, flags=re.IGNORECASE))

    return FieldSchema(
        name=name,
        type=column_type,
        java_type=mysql_to_java_type(column_type),
        comment=unescape_comment(comment_match.group(1)) if comment_match else "",
        is_primary=is_inline_primary or auto_increment,
        nullable=False if is_inline_primary or auto_increment else nullable,
        auto_increment=auto_increment,
        default=extract_default(rest),
    )


def parse_foreign_key(definition: str) -> list[ForeignKeySchema]:
    match = FOREIGN_KEY_RE.search(definition)
    if not match:
        return []

    groups = match.groups()
    if len(groups) == 4:
        name, fields_raw, ref_table, ref_fields_raw = groups
    else:
        name = None
        fields_raw, ref_table, ref_fields_raw = groups

    fields = parse_identifier_list(fields_raw)
    ref_fields = parse_identifier_list(ref_fields_raw)
    keys: list[ForeignKeySchema] = []
    for index, field_name in enumerate(fields):
        ref_field = ref_fields[index] if index < len(ref_fields) else ref_fields[0]
        keys.append(
            ForeignKeySchema(
                field=field_name,
                ref_table=normalize_identifier(ref_table),
                ref_field=ref_field,
                name=normalize_identifier(name) if name else None,
            )
        )
    return keys


def parse_create_table(statement: str) -> TableSchema | None:
    match = CREATE_TABLE_RE.search(statement)
    if not match:
        return None

    table_name = normalize_identifier(match.group(1))
    open_index = statement.find("(", match.end() - 1)
    close_index = find_matching_paren(statement, open_index)
    body = statement[open_index + 1 : close_index]
    suffix = statement[close_index + 1 :]
    comment_match = TABLE_COMMENT_RE.search(suffix)
    table = TableSchema(
        table_name=table_name,
        comment=unescape_comment(comment_match.group(1)) if comment_match else "",
    )

    primary_fields: set[str] = set()
    definitions = split_top_level_csv(body)
    for definition in definitions:
        normalized = definition.strip()
        upper = normalized.upper()
        if upper.startswith("PRIMARY KEY"):
            key_match = PRIMARY_KEY_RE.search(normalized)
            if key_match:
                primary_fields.update(parse_identifier_list(key_match.group(1)))
            continue
        if upper.startswith(("CONSTRAINT", "FOREIGN KEY")):
            table.foreign_keys.extend(parse_foreign_key(normalized))
            continue
        if upper.startswith(("UNIQUE", "KEY", "INDEX", "FULLTEXT", "SPATIAL", "CHECK")):
            continue

        field_schema = parse_field(normalized)
        if field_schema:
            table.fields.append(field_schema)

    for item in table.fields:
        if item.name in primary_fields:
            item.is_primary = True
            item.nullable = False

    return table


def parse_alter_foreign_key(statement: str) -> tuple[str, list[ForeignKeySchema]] | None:
    match = ALTER_FOREIGN_KEY_RE.search(statement)
    if not match:
        return None
    table_name, constraint_name, fields_raw, ref_table, ref_fields_raw = match.groups()
    fields = parse_identifier_list(fields_raw)
    ref_fields = parse_identifier_list(ref_fields_raw)
    keys = []
    for index, field_name in enumerate(fields):
        ref_field = ref_fields[index] if index < len(ref_fields) else ref_fields[0]
        keys.append(
            ForeignKeySchema(
                field=field_name,
                ref_table=normalize_identifier(ref_table),
                ref_field=ref_field,
                name=normalize_identifier(constraint_name),
            )
        )
    return normalize_identifier(table_name), keys


def parse_sql(sql: str, system_name: str) -> dict[str, Any]:
    tables: list[TableSchema] = []
    table_by_name: dict[str, TableSchema] = {}

    for statement in split_sql_statements(sql):
        table = parse_create_table(statement)
        if table:
            tables.append(table)
            table_by_name[table.table_name] = table
            continue

        alter_foreign_key = parse_alter_foreign_key(statement)
        if alter_foreign_key:
            table_name, keys = alter_foreign_key
            if table_name in table_by_name:
                table_by_name[table_name].foreign_keys.extend(keys)

    return {
        "system_name": system_name,
        "tables": [table.to_dict() for table in tables],
    }


def parse_topic_schema(topic: str) -> dict[str, Any]:
    topic_dir = OUTPUT_DIR / safe_dir_name(topic)
    sql_path = topic_dir / "database.sql"
    if not sql_path.exists():
        raise FileNotFoundError(f"缺少 database.sql: {sql_path}")
    schema = parse_sql(sql_path.read_text(encoding="utf-8-sig"), topic)
    schema_path = topic_dir / "schema.json"
    schema_path.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")
    return schema


def parse_all_topics(topics: list[str]) -> list[dict[str, Any]]:
    return [parse_topic_schema(topic) for topic in topics]


def read_schema_file(topic: str) -> str:
    path = (OUTPUT_DIR / safe_dir_name(topic) / "schema.json").resolve()
    if not str(path).startswith(str(OUTPUT_DIR.resolve())) or not path.exists():
        raise FileNotFoundError("schema.json 不存在。")
    return path.read_text(encoding="utf-8")


def schema_path_for_topic(topic: str) -> Path:
    return ROOT_DIR / "output" / safe_dir_name(topic) / "schema.json"
