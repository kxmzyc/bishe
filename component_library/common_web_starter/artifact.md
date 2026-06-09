# Spring Boot 3 + MyBatis-Plus 通用 Web Starter 组件

下面代码可直接放入一个独立 starter 模块，例如：

```text
common-web-spring-boot-starter
```

适用于：

- Spring Boot 3.x
- MyBatis-Plus 3.5.x
- jakarta.validation
- 统一返回 `Result<T>`
- 分页返回 `PageResult<T>`
- 统一业务异常
- 全局异常处理

---

## 1. Maven 依赖

### `pom.xml`

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">

    <modelVersion>4.0.0</modelVersion>

    <groupId>com.example</groupId>
    <artifactId>common-web-spring-boot-starter</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>

    <name>common-web-spring-boot-starter</name>

    <properties>
        <java.version>17</java.version>
        <spring.boot.version>3.2.5</spring.boot.version>
        <mybatis-plus.version>3.5.6</mybatis-plus.version>
    </properties>

    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-dependencies</artifactId>
                <version>${spring.boot.version}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>

    <dependencies>
        <!-- Spring Web -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>

        <!-- 参数校验：jakarta.validation -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>

        <!-- MyBatis-Plus Spring Boot 3 Starter -->
        <dependency>
            <groupId>com.baomidou</groupId>
            <artifactId>mybatis-plus-spring-boot3-starter</artifactId>
            <version>${mybatis-plus.version}</version>
        </dependency>
    </dependencies>

</project>
```

---

## 2. 项目结构

```text
src/main/java
└── com/example/common/web
    ├── autoconfigure
    │   └── CommonWebAutoConfiguration.java
    ├── exception
    │   ├── BusinessException.java
    │   ├── ErrorCode.java
    │   └── GlobalExceptionHandler.java
    └── response
        ├── PageResult.java
        └── Result.java

src/main/resources
└── META-INF/spring
    └── org.springframework.boot.autoconfigure.AutoConfiguration.imports
```

---

# 3. 统一返回对象 Result

## `Result.java`

```java
package com.example.common.web.response;

import com.example.common.web.exception.ErrorCode;

import java.io.Serializable;

/**
 * 统一接口返回对象
 *
 * @param <T> data 类型
 */
public class Result<T> implements Serializable {

    private static final long serialVersionUID = 1L;

    /**
     * 业务状态码
     */
    private Integer code;

    /**
     * 提示信息
     */
    private String message;

    /**
     * 返回数据
     */
    private T data;

    /**
     * 是否成功
     */
    private Boolean success;

    public Result() {
    }

    private Result(Integer code, String message, T data, Boolean success) {
        this.code = code;
        this.message = message;
        this.data = data;
        this.success = success;
    }

    public static <T> Result<T> success() {
        return new Result<>(ErrorCode.SUCCESS.getCode(), ErrorCode.SUCCESS.getMessage(), null, true);
    }

    public static <T> Result<T> success(T data) {
        return new Result<>(ErrorCode.SUCCESS.getCode(), ErrorCode.SUCCESS.getMessage(), data, true);
    }

    public static <T> Result<T> success(String message, T data) {
        return new Result<>(ErrorCode.SUCCESS.getCode(), message, data, true);
    }

    public static <T> Result<T> fail() {
        return new Result<>(ErrorCode.SYSTEM_ERROR.getCode(), ErrorCode.SYSTEM_ERROR.getMessage(), null, false);
    }

    public static <T> Result<T> fail(ErrorCode errorCode) {
        return new Result<>(errorCode.getCode(), errorCode.getMessage(), null, false);
    }

    public static <T> Result<T> fail(ErrorCode errorCode, String message) {
        return new Result<>(errorCode.getCode(), message, null, false);
    }

    public static <T> Result<T> fail(Integer code, String message) {
        return new Result<>(code, message, null, false);
    }

    public static <T> Result<T> fail(Integer code, String message, T data) {
        return new Result<>(code, message, data, false);
    }

    public Integer getCode() {
        return code;
    }

    public Result<T> setCode(Integer code) {
        this.code = code;
        return this;
    }

    public String getMessage() {
        return message;
    }

    public Result<T> setMessage(String message) {
        this.message = message;
        return this;
    }

    public T getData() {
        return data;
    }

    public Result<T> setData(T data) {
        this.data = data;
        return this;
    }

    public Boolean getSuccess() {
        return success;
    }

    public Result<T> setSuccess(Boolean success) {
        this.success = success;
        return this;
    }
}
```

---

# 4. 分页返回对象 PageResult

适配 MyBatis-Plus 的 `IPage<T>` 和 `Page<T>`。

## `PageResult.java`

```java
package com.example.common.web.response;

import com.baomidou.mybatisplus.core.metadata.IPage;

import java.io.Serializable;
import java.util.Collections;
import java.util.List;

/**
 * 分页返回对象
 *
 * @param <T> records 元素类型
 */
public class PageResult<T> implements Serializable {

    private static final long serialVersionUID = 1L;

    /**
     * 当前页码
     */
    private Long current;

    /**
     * 每页条数
     */
    private Long size;

    /**
     * 总条数
     */
    private Long total;

    /**
     * 总页数
     */
    private Long pages;

    /**
     * 数据列表
     */
    private List<T> records;

    public PageResult() {
    }

    public PageResult(Long current, Long size, Long total, Long pages, List<T> records) {
        this.current = current;
        this.size = size;
        this.total = total;
        this.pages = pages;
        this.records = records;
    }

    public static <T> PageResult<T> empty(Long current, Long size) {
        return new PageResult<>(current, size, 0L, 0L, Collections.emptyList());
    }

    public static <T> PageResult<T> of(IPage<T> page) {
        if (page == null) {
            return empty(1L, 10L);
        }

        return new PageResult<>(
                page.getCurrent(),
                page.getSize(),
                page.getTotal(),
                page.getPages(),
                page.getRecords() == null ? Collections.emptyList() : page.getRecords()
        );
    }

    /**
     * 用于 Entity 分页后转换为 VO 分页
     *
     * @param page    原 MyBatis-Plus 分页对象
     * @param records 转换后的 records
     * @param <T>     VO 类型
     * @return PageResult
     */
    public static <T> PageResult<T> of(IPage<?> page, List<T> records) {
        if (page == null) {
            return empty(1L, 10L);
        }

        return new PageResult<>(
                page.getCurrent(),
                page.getSize(),
                page.getTotal(),
                page.getPages(),
                records == null ? Collections.emptyList() : records
        );
    }

    public Long getCurrent() {
        return current;
    }

    public PageResult<T> setCurrent(Long current) {
        this.current = current;
        return this;
    }

    public Long getSize() {
        return size;
    }

    public PageResult<T> setSize(Long size) {
        this.size = size;
        return this;
    }

    public Long getTotal() {
        return total;
    }

    public PageResult<T> setTotal(Long total) {
        this.total = total;
        return this;
    }

    public Long getPages() {
        return pages;
    }

    public PageResult<T> setPages(Long pages) {
        this.pages = pages;
        return this;
    }

    public List<T> getRecords() {
        return records;
    }

    public PageResult<T> setRecords(List<T> records) {
        this.records = records;
        return this;
    }
}
```

---

# 5. 错误码 ErrorCode

## `ErrorCode.java`

```java
package com.example.common.web.exception;

/**
 * 通用错误码
 */
public enum ErrorCode {

    SUCCESS(0, "成功"),

    PARAM_ERROR(40000, "请求参数错误"),
    UNAUTHORIZED(40100, "未登录或登录已过期"),
    FORBIDDEN(40300, "无权限访问"),
    NOT_FOUND(40400, "请求资源不存在"),
    METHOD_NOT_ALLOWED(40500, "请求方法不支持"),

    BUSINESS_ERROR(50000, "业务处理失败"),
    SYSTEM_ERROR(50001, "系统内部异常"),
    THIRD_PARTY_ERROR(50002, "第三方服务异常"),
    TOO_MANY_REQUESTS(42900, "请求过于频繁");

    private final Integer code;

    private final String message;

    ErrorCode(Integer code, String message) {
        this.code = code;
        this.message = message;
    }

    public Integer getCode() {
        return code;
    }

    public String getMessage() {
        return message;
    }
}
```

---

# 6. 业务异常 BusinessException

## `BusinessException.java`

```java
package com.example.common.web.exception;

/**
 * 业务异常
 */
public class BusinessException extends RuntimeException {

    private final Integer code;

    private final String message;

    public BusinessException(ErrorCode errorCode) {
        super(errorCode.getMessage());
        this.code = errorCode.getCode();
        this.message = errorCode.getMessage();
    }

    public BusinessException(ErrorCode errorCode, String message) {
        super(message);
        this.code = errorCode.getCode();
        this.message = message;
    }

    public BusinessException(Integer code, String message) {
        super(message);
        this.code = code;
        this.message = message;
    }

    public BusinessException(ErrorCode errorCode, Throwable cause) {
        super(errorCode.getMessage(), cause);
        this.code = errorCode.getCode();
        this.message = errorCode.getMessage();
    }

    public BusinessException(ErrorCode errorCode, String message, Throwable cause) {
        super(message, cause);
        this.code = errorCode.getCode();
        this.message = message;
    }

    public Integer getCode() {
        return code;
    }

    @Override
    public String getMessage() {
        return message;
    }
}
```

---

# 7. 全局异常处理 GlobalExceptionHandler

适配：

- `BusinessException`
- `jakarta.validation.Valid`
- `@Validated`
- `@RequestBody` 参数校验
- `@RequestParam` / `@PathVariable` 参数校验
- JSON 格式错误
- 请求方式错误
- 404
- 其他系统异常

## `GlobalExceptionHandler.java`

```java
package com.example.common.web.exception;

import com.example.common.web.response.Result;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.ConstraintViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.BindException;
import org.springframework.validation.FieldError;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.HandlerMethodValidationException;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.servlet.NoHandlerFoundException;

import java.util.List;
import java.util.stream.Collectors;

/**
 * 全局异常处理器
 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    /**
     * 业务异常
     */
    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<Result<Void>> handleBusinessException(BusinessException ex) {
        return ResponseEntity
                .status(HttpStatus.OK)
                .body(Result.fail(ex.getCode(), ex.getMessage()));
    }

    /**
     * @RequestBody + @Valid 参数校验异常
     */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Result<List<String>>> handleMethodArgumentNotValidException(MethodArgumentNotValidException ex) {
        List<String> errors = ex.getBindingResult()
                .getFieldErrors()
                .stream()
                .map(this::formatFieldError)
                .collect(Collectors.toList());

        String message = String.join("；", errors);

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR.getCode(), message, errors));
    }

    /**
     * 表单对象参数绑定异常
     */
    @ExceptionHandler(BindException.class)
    public ResponseEntity<Result<List<String>>> handleBindException(BindException ex) {
        List<String> errors = ex.getBindingResult()
                .getFieldErrors()
                .stream()
                .map(this::formatFieldError)
                .collect(Collectors.toList());

        String message = String.join("；", errors);

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR.getCode(), message, errors));
    }

    /**
     * @RequestParam / @PathVariable + @Validated 参数校验异常
     */
    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<Result<List<String>>> handleConstraintViolationException(ConstraintViolationException ex) {
        List<String> errors = ex.getConstraintViolations()
                .stream()
                .map(this::formatConstraintViolation)
                .collect(Collectors.toList());

        String message = String.join("；", errors);

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR.getCode(), message, errors));
    }

    /**
     * Spring Boot 3 / Spring 6 方法级参数校验异常
     */
    @ExceptionHandler(HandlerMethodValidationException.class)
    public ResponseEntity<Result<Void>> handleHandlerMethodValidationException(HandlerMethodValidationException ex) {
        String message = ex.getAllErrors()
                .stream()
                .map(error -> error.getDefaultMessage() == null ? ErrorCode.PARAM_ERROR.getMessage() : error.getDefaultMessage())
                .collect(Collectors.joining("；"));

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR, message));
    }

    /**
     * 缺少请求参数
     */
    @ExceptionHandler(MissingServletRequestParameterException.class)
    public ResponseEntity<Result<Void>> handleMissingServletRequestParameterException(MissingServletRequestParameterException ex) {
        String message = "缺少必填参数：" + ex.getParameterName();

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR, message));
    }

    /**
     * 参数类型转换失败
     */
    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<Result<Void>> handleMethodArgumentTypeMismatchException(MethodArgumentTypeMismatchException ex) {
        String requiredType = ex.getRequiredType() == null ? "未知类型" : ex.getRequiredType().getSimpleName();
        String message = "参数类型错误：" + ex.getName() + "，期望类型：" + requiredType;

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR, message));
    }

    /**
     * JSON 格式错误、请求体不可读
     */
    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<Result<Void>> handleHttpMessageNotReadableException(HttpMessageNotReadableException ex) {
        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(Result.fail(ErrorCode.PARAM_ERROR, "请求体格式错误，请检查 JSON 格式"));
    }

    /**
     * 请求方式不支持
     */
    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public ResponseEntity<Result<Void>> handleHttpRequestMethodNotSupportedException(HttpRequestMethodNotSupportedException ex) {
        String message = "不支持 " + ex.getMethod() + " 请求";

        return ResponseEntity
                .status(HttpStatus.METHOD_NOT_ALLOWED)
                .body(Result.fail(ErrorCode.METHOD_NOT_ALLOWED, message));
    }

    /**
     * 404
     *
     * 需要配置：
     * spring.mvc.throw-exception-if-no-handler-found=true
     * spring.web.resources.add-mappings=false
     */
    @ExceptionHandler(NoHandlerFoundException.class)
    public ResponseEntity<Result<Void>> handleNoHandlerFoundException(NoHandlerFoundException ex) {
        String message = "接口不存在：" + ex.getRequestURL();

        return ResponseEntity
                .status(HttpStatus.NOT_FOUND)
                .body(Result.fail(ErrorCode.NOT_FOUND, message));
    }

    /**
     * 兜底异常
     */
    @ExceptionHandler(Exception.class)
    public ResponseEntity<Result<Void>> handleException(Exception ex) {
        return ResponseEntity
                .status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(Result.fail(ErrorCode.SYSTEM_ERROR));
    }

    private String formatFieldError(FieldError fieldError) {
        String field = fieldError.getField();
        String message = fieldError.getDefaultMessage();
        return field + " " + message;
    }

    private String formatConstraintViolation(ConstraintViolation<?> violation) {
        String path = violation.getPropertyPath() == null ? "" : violation.getPropertyPath().toString();
        String message = violation.getMessage();
        return path + " " + message;
    }
}
```

---

# 8. Starter 自动配置

## `CommonWebAutoConfiguration.java`

```java
package com.example.common.web.autoconfigure;

import com.example.common.web.exception.GlobalExceptionHandler;
import org.springframework.boot.autoconfigure.AutoConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Conditional;

/**
 * Common Web Starter 自动配置
 */
@AutoConfiguration
public class CommonWebAutoConfiguration {

    @Bean
    public GlobalExceptionHandler globalExceptionHandler() {
        return new GlobalExceptionHandler();
    }
}
```

> 注意：上面不需要 `@ComponentScan`，starter 通过自动配置把 `GlobalExceptionHandler` 注册成 Bean。

---

## `org.springframework.boot.autoconfigure.AutoConfiguration.imports`

路径：

```text
src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports
```

内容：

```text
com.example.common.web.autoconfigure.CommonWebAutoConfiguration
```

---

# 9. Controller 示例，简短但可运行

下面示例可以直接放到业务项目中。

业务项目引入 starter 后：

```xml
<dependency>
    <groupId>com.example</groupId>
    <artifactId>common-web-spring-boot-starter</artifactId>
    <version>1.0.0</version>
</dependency>
```

---

## 示例目录

```text
src/main/java
└── com/example/demo
    ├── DemoApplication.java
    └── controller
        └── UserController.java
```

---

## `DemoApplication.java`

```java
package com.example.demo;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class DemoApplication {

    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }
}
```

---

## `UserController.java`

```java
package com.example.demo.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.common.web.exception.BusinessException;
import com.example.common.web.exception.ErrorCode;
import com.example.common.web.response.PageResult;
import com.example.common.web.response.Result;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.List;

@Validated
@RestController
@RequestMapping("/api/users")
public class UserController {

    private static final List<UserVO> MOCK_USERS = new ArrayList<>();

    static {
        MOCK_USERS.add(new UserVO(1L, "张三", 20));
        MOCK_USERS.add(new UserVO(2L, "李四", 21));
        MOCK_USERS.add(new UserVO(3L, "王五", 22));
    }

    @GetMapping("/{id}")
    public Result<UserVO> getById(@PathVariable Long id) {
        return MOCK_USERS.stream()
                .filter(user -> user.getId().equals(id))
                .findFirst()
                .map(Result::success)
                .orElseThrow(() -> new BusinessException(ErrorCode.NOT_FOUND, "用户不存在"));
    }

    @GetMapping("/page")
    public Result<PageResult<UserVO>> page(
            @RequestParam(defaultValue = "1") @Min(value = 1, message = "页码不能小于 1") Long current,
            @RequestParam(defaultValue = "10") @Min(value = 1, message = "每页条数不能小于 1") @Max(value = 100, message = "每页条数不能大于 100") Long size
    ) {
        Page<UserVO> page = new Page<>(current, size);

        int fromIndex = Math.toIntExact(Math.min((current - 1) * size, MOCK_USERS.size()));
        int toIndex = Math.toIntExact(Math.min(current * size, MOCK_USERS.size()));

        page.setTotal(MOCK_USERS.size());
        page.setRecords(MOCK_USERS.subList(fromIndex, toIndex));

        return Result.success(PageResult.of(page));
    }

    @PostMapping
    public Result<UserVO> create(@Valid @RequestBody CreateUserRequest request) {
        Long id = (long) MOCK_USERS.size() + 1;

        UserVO user = new UserVO(id, request.getName(), request.getAge());
        MOCK_USERS.add(user);

        return Result.success("创建成功", user);
    }

    public static class CreateUserRequest {

        @NotBlank(message = "用户名不能为空")
        private String name;

        @Min(value = 1, message = "年龄不能小于 1")
        @Max(value = 120, message = "年龄不能大于 120")
        private Integer age;

        public CreateUserRequest() {
        }

        public String getName() {
            return name;
        }

        public CreateUserRequest setName(String name) {
            this.name = name;
            return this;
        }

        public Integer getAge() {
            return age;
        }

        public CreateUserRequest setAge(Integer age) {
            this.age = age;
            return this;
        }
    }

    public static class UserVO {

        private Long id;

        private String name;

        private Integer age;

        public UserVO() {
        }

        public UserVO(Long id, String name, Integer age) {
            this.id = id;
            this.name = name;
            this.age = age;
        }

        public Long getId() {
            return id;
        }

        public UserVO setId(Long id) {
            this.id = id;
            return this;
        }

        public String getName() {
            return name;
        }

        public UserVO setName(String name) {
            this.name = name;
            return this;
        }

        public Integer getAge() {
            return age;
        }

        public UserVO setAge(Integer age) {
            this.age = age;
            return this;
        }
    }
}
```

---

# 10. 可选配置：让 404 进入全局异常处理

如果需要让不存在的接口也返回统一 `Result`，在业务项目中添加：

## `application.yml`

```yaml
spring:
  mvc:
    throw-exception-if-no-handler-found: true
  web:
    resources:
      add-mappings: false
```

---

# 11. 测试效果

## 正常分页请求

```http
GET http://localhost:8080/api/users/page?current=1&size=2
```

返回：

```json
{
  "code": 0,
  "message": "成功",
  "data": {
    "current": 1,
    "size": 2,
    "total": 3,
    "pages": 2,
    "records": [
      {
        "id": 1,
        "name": "张三",
        "age": 20
      },
      {
        "id": 2,
        "name": "李四",
        "age": 21
      }
    ]
  },
  "success": true
}
```

---

## 参数校验失败

```http
GET http://localhost:8080/api/users/page?current=0&size=200
```

返回：

```json
{
  "code": 40000,
  "message": "page.current 页码不能小于 1；page.size 每页条数不能大于 100",
  "data": [
    "page.current 页码不能小于 1",
    "page.size 每页条数不能大于 100"
  ],
  "success": false
}
```

---

## 业务异常

```http
GET http://localhost:8080/api/users/999
```

返回：

```json
{
  "code": 40400,
  "message": "用户不存在",
  "data": null,
  "success": false
}
```
