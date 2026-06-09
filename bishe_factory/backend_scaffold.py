from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from .config import ROOT_DIR
from .engine import OUTPUT_DIR, safe_dir_name


GENERATED_DIR = ROOT_DIR / "generated_projects"
BASE_PACKAGE = "com.bishefactory.generated"
BACKEND_PACKAGE = f"{BASE_PACKAGE}.backend"


def slugify_system_name(system_name: str) -> str:
    aliases = {
        "在线考试": "online_exam_system",
        "外卖点餐": "takeout_order_system",
        "失物招领": "lost_found_platform",
        "宿舍管理": "dormitory_management_system",
        "二手书": "used_book_trade_system",
        "校园论坛": "campus_forum_system",
        "图书借阅": "library_borrow_system",
        "学生成绩": "student_score_system",
        "校园招聘": "campus_recruitment_system",
        "医院预约": "hospital_appointment_system",
    }
    for key, value in aliases.items():
        if key in system_name:
            return value
    ascii_slug = re.sub(r"[^a-zA-Z0-9]+", "_", system_name).strip("_").lower()
    return ascii_slug or safe_dir_name(system_name).lower()


def snake_to_pascal(value: str) -> str:
    return "".join(part.capitalize() for part in value.split("_") if part)


def snake_to_camel(value: str) -> str:
    pascal = snake_to_pascal(value)
    return pascal[:1].lower() + pascal[1:]


def snake_to_kebab(value: str) -> str:
    return value.replace("_", "-")


def package_path(package_name: str) -> Path:
    return Path(*package_name.split("."))


def java_imports_for_fields(fields: list[dict[str, Any]]) -> list[str]:
    types = {field["java_type"] for field in fields}
    imports: list[str] = []
    if "BigDecimal" in types:
        imports.append("java.math.BigDecimal")
    if "LocalDate" in types:
        imports.append("java.time.LocalDate")
    if "LocalDateTime" in types:
        imports.append("java.time.LocalDateTime")
    return imports


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def load_schema(topic: str) -> dict[str, Any]:
    schema_path = OUTPUT_DIR / safe_dir_name(topic) / "schema.json"
    if not schema_path.exists():
        raise FileNotFoundError(f"缺少 schema.json: {schema_path}")
    return json.loads(schema_path.read_text(encoding="utf-8-sig"))


def render_pom(slug: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.bishefactory.generated</groupId>
    <artifactId>{slug}-backend</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>

    <properties>
        <java.version>17</java.version>
        <spring.boot.version>3.2.5</spring.boot.version>
        <mybatis-plus.version>3.5.6</mybatis-plus.version>
        <mysql.version>8.3.0</mysql.version>
    </properties>

    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-dependencies</artifactId>
                <version>${{spring.boot.version}}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>
        <dependency>
            <groupId>com.baomidou</groupId>
            <artifactId>mybatis-plus-spring-boot3-starter</artifactId>
            <version>${{mybatis-plus.version}}</version>
        </dependency>
        <dependency>
            <groupId>com.mysql</groupId>
            <artifactId>mysql-connector-j</artifactId>
            <version>${{mysql.version}}</version>
            <scope>runtime</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
                <version>${{spring.boot.version}}</version>
            </plugin>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.13.0</version>
                <configuration>
                    <source>${{java.version}}</source>
                    <target>${{java.version}}</target>
                    <encoding>UTF-8</encoding>
                    <parameters>true</parameters>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>"""


def render_application_yml(slug: str) -> str:
    db_name = slug.replace("-", "_")
    return f"""server:
  port: ${{SERVER_PORT:8080}}

spring:
  application:
    name: {slug}-backend
  datasource:
    driver-class-name: com.mysql.cj.jdbc.Driver
    url: jdbc:mysql://${{DB_HOST:localhost}}:${{DB_PORT:3306}}/${{DB_NAME:{db_name}}}?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false
    username: ${{DB_USERNAME:root}}
    password: ${{DB_PASSWORD:root}}

mybatis-plus:
  mapper-locations: classpath*:/mapper/**/*.xml
  configuration:
    map-underscore-to-camel-case: true
  global-config:
    db-config:
      logic-delete-field: is_deleted
      logic-delete-value: 1
      logic-not-delete-value: 0
"""


def render_application() -> str:
    return f"""package {BACKEND_PACKAGE};

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@MapperScan("{BACKEND_PACKAGE}.mapper")
@SpringBootApplication
public class GeneratedBackendApplication {{

    public static void main(String[] args) {{
        SpringApplication.run(GeneratedBackendApplication.class, args);
    }}
}}
"""


def render_result() -> str:
    return f"""package {BACKEND_PACKAGE}.common;

public class Result<T> {{

    private int code;
    private String message;
    private T data;

    public Result() {{
    }}

    private Result(int code, String message, T data) {{
        this.code = code;
        this.message = message;
        this.data = data;
    }}

    public static <T> Result<T> success(T data) {{
        return new Result<>(0, "success", data);
    }}

    public static <T> Result<T> success() {{
        return new Result<>(0, "success", null);
    }}

    public static <T> Result<T> fail(String message) {{
        return new Result<>(500, message, null);
    }}

    public int getCode() {{
        return code;
    }}

    public void setCode(int code) {{
        this.code = code;
    }}

    public String getMessage() {{
        return message;
    }}

    public void setMessage(String message) {{
        this.message = message;
    }}

    public T getData() {{
        return data;
    }}

    public void setData(T data) {{
        this.data = data;
    }}
}}
"""


def render_page_result() -> str:
    return f"""package {BACKEND_PACKAGE}.common;

import com.baomidou.mybatisplus.core.metadata.IPage;
import java.util.List;

public class PageResult<T> {{

    private long current;
    private long size;
    private long total;
    private List<T> records;

    public PageResult() {{
    }}

    public PageResult(long current, long size, long total, List<T> records) {{
        this.current = current;
        this.size = size;
        this.total = total;
        this.records = records;
    }}

    public static <T> PageResult<T> of(IPage<T> page) {{
        return new PageResult<>(page.getCurrent(), page.getSize(), page.getTotal(), page.getRecords());
    }}

    public long getCurrent() {{
        return current;
    }}

    public void setCurrent(long current) {{
        this.current = current;
    }}

    public long getSize() {{
        return size;
    }}

    public void setSize(long size) {{
        this.size = size;
    }}

    public long getTotal() {{
        return total;
    }}

    public void setTotal(long total) {{
        this.total = total;
    }}

    public List<T> getRecords() {{
        return records;
    }}

    public void setRecords(List<T> records) {{
        this.records = records;
    }}
}}
"""


def render_mybatis_config() -> str:
    return f"""package {BACKEND_PACKAGE}.config;

import com.baomidou.mybatisplus.annotation.DbType;
import com.baomidou.mybatisplus.extension.plugins.MybatisPlusInterceptor;
import com.baomidou.mybatisplus.extension.plugins.inner.PaginationInnerInterceptor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class MybatisPlusConfig {{

    @Bean
    public MybatisPlusInterceptor mybatisPlusInterceptor() {{
        MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();
        interceptor.addInnerInterceptor(new PaginationInnerInterceptor(DbType.MYSQL));
        return interceptor;
    }}
}}
"""


def render_entity(table: dict[str, Any]) -> str:
    class_name = snake_to_pascal(table["table_name"])
    imports = java_imports_for_fields(table["fields"])
    import_lines = [
        "import com.baomidou.mybatisplus.annotation.IdType;",
        "import com.baomidou.mybatisplus.annotation.TableField;",
        "import com.baomidou.mybatisplus.annotation.TableId;",
        "import com.baomidou.mybatisplus.annotation.TableLogic;",
        "import com.baomidou.mybatisplus.annotation.TableName;",
    ]
    import_lines.extend(f"import {item};" for item in imports)
    fields = []
    for field in table["fields"]:
        annotations = []
        if field["is_primary"]:
            id_type = "IdType.AUTO" if field.get("auto_increment") else "IdType.INPUT"
            annotations.append(f'    @TableId(value = "{field["name"]}", type = {id_type})')
        else:
            annotations.append(f'    @TableField("{field["name"]}")')
        if field["name"] == "is_deleted":
            annotations.append("    @TableLogic")
        comment = field.get("comment") or field["name"]
        prop = snake_to_camel(field["name"])
        java_type = field["java_type"]
        fields.append(
            f"""    /**
     * {comment}
     */
{chr(10).join(annotations)}
    private {java_type} {prop};
"""
        )

    accessors = []
    for field in table["fields"]:
        prop = snake_to_camel(field["name"])
        method = snake_to_pascal(field["name"])
        java_type = field["java_type"]
        accessors.append(
            f"""    public {java_type} get{method}() {{
        return {prop};
    }}

    public void set{method}({java_type} {prop}) {{
        this.{prop} = {prop};
    }}
"""
        )

    return f"""package {BACKEND_PACKAGE}.entity;

{chr(10).join(import_lines)}

/**
 * {table.get("comment") or table["table_name"]}
 */
@TableName("{table["table_name"]}")
public class {class_name} {{

{chr(10).join(fields)}
{chr(10).join(accessors)}
}}
"""


def render_mapper(table: dict[str, Any]) -> str:
    class_name = snake_to_pascal(table["table_name"])
    return f"""package {BACKEND_PACKAGE}.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import {BACKEND_PACKAGE}.entity.{class_name};

public interface {class_name}Mapper extends BaseMapper<{class_name}> {{
}}
"""


def render_service(table: dict[str, Any]) -> str:
    class_name = snake_to_pascal(table["table_name"])
    return f"""package {BACKEND_PACKAGE}.service;

import com.baomidou.mybatisplus.extension.service.IService;
import {BACKEND_PACKAGE}.entity.{class_name};

public interface {class_name}Service extends IService<{class_name}> {{
}}
"""


def render_service_impl(table: dict[str, Any]) -> str:
    class_name = snake_to_pascal(table["table_name"])
    return f"""package {BACKEND_PACKAGE}.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import {BACKEND_PACKAGE}.entity.{class_name};
import {BACKEND_PACKAGE}.mapper.{class_name}Mapper;
import {BACKEND_PACKAGE}.service.{class_name}Service;
import org.springframework.stereotype.Service;

@Service
public class {class_name}ServiceImpl extends ServiceImpl<{class_name}Mapper, {class_name}> implements {class_name}Service {{
}}
"""


def render_controller(table: dict[str, Any]) -> str:
    class_name = snake_to_pascal(table["table_name"])
    var_name = snake_to_camel(table["table_name"])
    service_name = f"{var_name}Service"
    route = snake_to_kebab(table["table_name"])
    return f"""package {BACKEND_PACKAGE}.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import {BACKEND_PACKAGE}.common.PageResult;
import {BACKEND_PACKAGE}.common.Result;
import {BACKEND_PACKAGE}.entity.{class_name};
import {BACKEND_PACKAGE}.service.{class_name}Service;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/{route}")
public class {class_name}Controller {{

    private final {class_name}Service {service_name};

    public {class_name}Controller({class_name}Service {service_name}) {{
        this.{service_name} = {service_name};
    }}

    @GetMapping
    public Result<PageResult<{class_name}>> page(
            @RequestParam(defaultValue = "1") long current,
            @RequestParam(defaultValue = "10") long size
    ) {{
        Page<{class_name}> page = {service_name}.page(new Page<>(current, size));
        return Result.success(PageResult.of(page));
    }}

    @GetMapping("/{{id}}")
    public Result<{class_name}> getById(@PathVariable Long id) {{
        return Result.success({service_name}.getById(id));
    }}

    @PostMapping
    public Result<{class_name}> create(@RequestBody {class_name} request) {{
        {service_name}.save(request);
        return Result.success(request);
    }}

    @PutMapping("/{{id}}")
    public Result<{class_name}> update(@PathVariable Long id, @RequestBody {class_name} request) {{
        request.setId(id);
        {service_name}.updateById(request);
        return Result.success(request);
    }}

    @DeleteMapping("/{{id}}")
    public Result<Void> remove(@PathVariable Long id) {{
        {service_name}.removeById(id);
        return Result.success();
    }}
}}
"""


def render_mapper_xml(table: dict[str, Any]) -> str:
    class_name = snake_to_pascal(table["table_name"])
    columns = ", ".join(field["name"] for field in table["fields"])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN" "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="{BACKEND_PACKAGE}.mapper.{class_name}Mapper">
    <sql id="Base_Column_List">
        {columns}
    </sql>
</mapper>
"""


def copy_database_sql(topic: str, backend_dir: Path) -> None:
    source = OUTPUT_DIR / safe_dir_name(topic) / "database.sql"
    target = backend_dir / "src" / "main" / "resources" / "db" / "init-db.sql"
    if source.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def write_backend_project(topic: str) -> dict[str, Any]:
    schema = load_schema(topic)
    slug = slugify_system_name(schema["system_name"])
    project_dir = GENERATED_DIR / slug
    backend_dir = project_dir / "backend"
    if backend_dir.exists():
        shutil.rmtree(backend_dir)
    backend_dir.mkdir(parents=True, exist_ok=True)

    java_root = backend_dir / "src" / "main" / "java" / package_path(BACKEND_PACKAGE)
    resources_root = backend_dir / "src" / "main" / "resources"
    write_text(backend_dir / "pom.xml", render_pom(slug))
    write_text(resources_root / "application.yml", render_application_yml(slug))
    write_text(java_root / "GeneratedBackendApplication.java", render_application())
    write_text(java_root / "common" / "Result.java", render_result())
    write_text(java_root / "common" / "PageResult.java", render_page_result())
    write_text(java_root / "config" / "MybatisPlusConfig.java", render_mybatis_config())
    copy_database_sql(topic, backend_dir)

    for table in schema["tables"]:
        class_name = snake_to_pascal(table["table_name"])
        write_text(java_root / "entity" / f"{class_name}.java", render_entity(table))
        write_text(java_root / "mapper" / f"{class_name}Mapper.java", render_mapper(table))
        write_text(java_root / "service" / f"{class_name}Service.java", render_service(table))
        write_text(java_root / "service" / "impl" / f"{class_name}ServiceImpl.java", render_service_impl(table))
        write_text(java_root / "controller" / f"{class_name}Controller.java", render_controller(table))
        write_text(resources_root / "mapper" / f"{class_name}Mapper.xml", render_mapper_xml(table))

    manifest_path = project_dir / "manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    manifest.update(
        {
            "topic": topic,
            "system_name": schema["system_name"],
            "slug": slug,
            "backend_dir": str(backend_dir.relative_to(ROOT_DIR)),
            "base_package": BACKEND_PACKAGE,
            "tables": len(schema["tables"]),
            "generated_at": int(time.time() * 1000),
        }
    )
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest


def compile_backend(slug: str, java_home: str | None = None) -> dict[str, Any]:
    backend_dir = GENERATED_DIR / slug / "backend"
    mvn_command = "mvn.cmd" if os.name == "nt" else "mvn"
    env = os.environ.copy()
    if java_home:
        env["JAVA_HOME"] = java_home
        java_bin = str(Path(java_home) / "bin")
        env["PATH"] = f"{java_bin}{os.pathsep}{env.get('PATH', '')}"
    started_at = int(time.time() * 1000)
    log: dict[str, Any] = {
        "target": str(backend_dir.relative_to(ROOT_DIR)),
        "command": f"{mvn_command} clean compile -q",
        "java_home": env.get("JAVA_HOME", ""),
        "started_at": started_at,
        "finished_at": None,
        "status": "failed",
        "returncode": None,
        "stdout": "",
        "stderr": "",
    }

    try:
        completed = subprocess.run(
            [mvn_command, "clean", "compile", "-q"],
            cwd=backend_dir,
            text=True,
            capture_output=True,
            timeout=180,
            env=env,
        )
        log["returncode"] = completed.returncode
        log["stdout"] = completed.stdout[-8000:]
        log["stderr"] = completed.stderr[-8000:]
        output = f"{completed.stdout}\n{completed.stderr}"
        if completed.returncode == 0:
            log["status"] = "success"
        elif (
            "JAVA_HOME" in output
            or "java" in output.lower()
            and "not recognized" in output.lower()
            or "Could not transfer artifact" in output
            and "Permission denied" in output
        ):
            log["status"] = "blocked"
        else:
            log["status"] = "failed"
    except FileNotFoundError as exc:
        log["status"] = "blocked"
        log["stderr"] = str(exc)
    except subprocess.TimeoutExpired as exc:
        log["status"] = "failed"
        log["stderr"] = f"compile timeout: {exc}"
    finally:
        log["finished_at"] = int(time.time() * 1000)

    write_text(GENERATED_DIR / slug / "build_log.json", json.dumps({"backend": log}, ensure_ascii=False, indent=2))
    return log


def scaffold_backend(
    topic: str,
    compile_project: bool = False,
    java_home: str | None = None,
) -> dict[str, Any]:
    manifest = write_backend_project(topic)
    result = {"manifest": manifest, "build": None}
    if compile_project:
        result["build"] = compile_backend(str(manifest["slug"]), java_home=java_home)
    return result
