# Spring Boot 3 通用 Excel 导入导出组件

下面代码基于：

- Spring Boot 3.x
- EasyExcel
- Jakarta Validation
- Servlet 6 / Jakarta EE

包名示例统一使用：

```java
com.example.common.excel
```

你可以直接复制到项目中，根据自己的项目包名调整。

---

## 1. Maven 依赖片段

```xml
<dependencies>
    <!-- Spring Web：Controller、MultipartFile、HttpServletResponse -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>

    <!-- 参数校验：jakarta.validation.Validator -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-validation</artifactId>
    </dependency>

    <!-- EasyExcel -->
    <dependency>
        <groupId>com.alibaba</groupId>
        <artifactId>easyexcel</artifactId>
        <version>4.0.3</version>
    </dependency>
</dependencies>
```

---

## 2. 导入错误行 ImportErrorRow

```java
package com.example.common.excel;

import java.io.Serializable;

/**
 * Excel 导入错误行信息
 *
 * @param <T> Excel 行数据类型
 */
public class ImportErrorRow<T> implements Serializable {

    private static final long serialVersionUID = 1L;

    /**
     * Excel 行号，从 1 开始
     */
    private Integer rowNumber;

    /**
     * 错误信息
     */
    private String errorMessage;

    /**
     * 原始行数据
     */
    private T rowData;

    public ImportErrorRow() {
    }

    public ImportErrorRow(Integer rowNumber, String errorMessage, T rowData) {
        this.rowNumber = rowNumber;
        this.errorMessage = errorMessage;
        this.rowData = rowData;
    }

    public Integer getRowNumber() {
        return rowNumber;
    }

    public void setRowNumber(Integer rowNumber) {
        this.rowNumber = rowNumber;
    }

    public String getErrorMessage() {
        return errorMessage;
    }

    public void setErrorMessage(String errorMessage) {
        this.errorMessage = errorMessage;
    }

    public T getRowData() {
        return rowData;
    }

    public void setRowData(T rowData) {
        this.rowData = rowData;
    }
}
```

---

## 3. 导入结果 ImportResult

```java
package com.example.common.excel;

import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;

/**
 * Excel 导入结果
 *
 * @param <T> Excel 行数据类型
 */
public class ImportResult<T> implements Serializable {

    private static final long serialVersionUID = 1L;

    /**
     * 成功数量
     */
    private int successCount;

    /**
     * 失败数量
     */
    private int failureCount;

    /**
     * 错误行
     */
    private List<ImportErrorRow<T>> errorRows = new ArrayList<>();

    public ImportResult() {
    }

    public void addSuccess(int count) {
        this.successCount += count;
    }

    public void addFailure(Integer rowNumber, String errorMessage, T rowData) {
        this.failureCount++;
        this.errorRows.add(new ImportErrorRow<>(rowNumber, errorMessage, rowData));
    }

    public boolean isAllSuccess() {
        return failureCount == 0;
    }

    public int getSuccessCount() {
        return successCount;
    }

    public void setSuccessCount(int successCount) {
        this.successCount = successCount;
    }

    public int getFailureCount() {
        return failureCount;
    }

    public void setFailureCount(int failureCount) {
        this.failureCount = failureCount;
    }

    public List<ImportErrorRow<T>> getErrorRows() {
        return errorRows;
    }

    public void setErrorRows(List<ImportErrorRow<T>> errorRows) {
        this.errorRows = errorRows;
    }
}
```

---

## 4. 通用导入监听器 CommonExcelImportListener

支持：

- EasyExcel 逐行读取
- Jakarta Bean Validation 校验
- 自定义业务校验
- 批量入库
- 入库失败错误收集
- Excel 解析异常收集

```java
package com.example.common.excel;

import com.alibaba.excel.context.AnalysisContext;
import com.alibaba.excel.event.AnalysisEventListener;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validator;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 通用 EasyExcel 导入监听器
 *
 * @param <T> Excel 行模型类型
 */
public class CommonExcelImportListener<T> extends AnalysisEventListener<T> {

    private static final int DEFAULT_BATCH_SIZE = 500;

    /**
     * 批量大小
     */
    private final int batchSize;

    /**
     * 批量保存逻辑
     */
    private final Consumer<List<T>> batchSaveConsumer;

    /**
     * Jakarta Validator，可为空
     */
    private final Validator validator;

    /**
     * 自定义业务校验，可为空
     * 返回 null 或空字符串表示校验通过
     * 返回非空字符串表示校验失败
     */
    private final Function<T, String> businessValidator;

    /**
     * 导入结果
     */
    private final ImportResult<T> result = new ImportResult<>();

    /**
     * 缓存待入库数据
     */
    private final List<RowData<T>> cachedRows = new ArrayList<>();

    public CommonExcelImportListener(Consumer<List<T>> batchSaveConsumer) {
        this(DEFAULT_BATCH_SIZE, batchSaveConsumer, null, null);
    }

    public CommonExcelImportListener(
            int batchSize,
            Consumer<List<T>> batchSaveConsumer
    ) {
        this(batchSize, batchSaveConsumer, null, null);
    }

    public CommonExcelImportListener(
            int batchSize,
            Consumer<List<T>> batchSaveConsumer,
            Validator validator,
            Function<T, String> businessValidator
    ) {
        if (batchSaveConsumer == null) {
            throw new IllegalArgumentException("batchSaveConsumer must not be null");
        }
        if (batchSize <= 0) {
            throw new IllegalArgumentException("batchSize must be greater than 0");
        }
        this.batchSize = batchSize;
        this.batchSaveConsumer = batchSaveConsumer;
        this.validator = validator;
        this.businessValidator = businessValidator;
    }

    @Override
    public void invoke(T data, AnalysisContext context) {
        int rowNumber = getCurrentRowNumber(context);

        String errorMessage = validateRow(data);
        if (hasText(errorMessage)) {
            result.addFailure(rowNumber, errorMessage, data);
            return;
        }

        cachedRows.add(new RowData<>(rowNumber, data));

        if (cachedRows.size() >= batchSize) {
            saveCachedRows();
        }
    }

    @Override
    public void doAfterAllAnalysed(AnalysisContext context) {
        saveCachedRows();
    }

    /**
     * 处理 Excel 解析异常、类型转换异常等
     */
    @Override
    public void onException(Exception exception, AnalysisContext context) {
        Integer rowNumber = null;
        if (context != null && context.readRowHolder() != null) {
            rowNumber = context.readRowHolder().getRowIndex() + 1;
        }

        String message = exception.getMessage();
        if (!hasText(message)) {
            message = exception.getClass().getSimpleName();
        }

        result.addFailure(rowNumber, "Excel 解析失败：" + message, null);
    }

    public ImportResult<T> getResult() {
        return result;
    }

    private void saveCachedRows() {
        if (cachedRows.isEmpty()) {
            return;
        }

        List<RowData<T>> rowsToSave = new ArrayList<>(cachedRows);
        List<T> dataList = rowsToSave.stream()
                .map(RowData::getData)
                .collect(Collectors.toList());

        try {
            batchSaveConsumer.accept(dataList);
            result.addSuccess(dataList.size());
        } catch (Exception e) {
            String errorMessage = rootMessage(e);
            for (RowData<T> row : rowsToSave) {
                result.addFailure(
                        row.getRowNumber(),
                        "入库失败：" + errorMessage,
                        row.getData()
                );
            }
        } finally {
            cachedRows.clear();
        }
    }

    private String validateRow(T data) {
        if (data == null) {
            return "空行或数据解析为空";
        }

        if (validator != null) {
            Set<ConstraintViolation<T>> violations = validator.validate(data);
            if (violations != null && !violations.isEmpty()) {
                return violations.stream()
                        .map(v -> v.getPropertyPath() + " " + v.getMessage())
                        .collect(Collectors.joining；("; "));
            }
        }

        if (businessValidator != null) {
            String businessError = businessValidator.apply(data);
            if (hasText(businessError)) {
                return businessError;
            }
        }

        return null;
    }

    private int getCurrentRowNumber(AnalysisContext context) {
        if (context == null || context.readRowHolder() == null) {
            return -1;
        }
        return context.readRowHolder().getRowIndex() + 1;
    }

    private String rootMessage(Throwable throwable) {
        Throwable root = throwable;
        while (root.getCause() != null) {
            root = root.getCause();
        }

        String message = root.getMessage();
        if (hasText(message)) {
            return message;
        }

        return root.getClass().getSimpleName();
    }

    private boolean hasText(String value) {
        return value != null && !value.trim().isEmpty();
    }

    private static class RowData<T> {

        private final Integer rowNumber;

        private final T data;

        private RowData(Integer rowNumber, T data) {
            this.rowNumber = rowNumber;
            this.data = data;
        }

        public Integer getRowNumber() {
            return rowNumber;
        }

        public T getData() {
            return data;
        }
    }
}
```

> 注意：上面有一处中文分号容易误复制，下面是修正版完整 `validateRow` 方法。如果你复制整个类，请使用下面这个方法替换掉原方法。

```java
private String validateRow(T data) {
    if (data == null) {
        return "空行或数据解析为空";
    }

    if (validator != null) {
        Set<ConstraintViolation<T>> violations = validator.validate(data);
        if (violations != null && !violations.isEmpty()) {
            return violations.stream()
                    .map(v -> v.getPropertyPath() + " " + v.getMessage())
                    .collect(Collectors.joining("; "));
        }
    }

    if (businessValidator != null) {
        String businessError = businessValidator.apply(data);
        if (hasText(businessError)) {
            return businessError;
        }
    }

    return null;
}
```

---

## 5. 导入工具类 ExcelImportUtil

```java
package com.example.common.excel;

import com.alibaba.excel.EasyExcel;
import jakarta.validation.Validator;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Function;

/**
 * Excel 导入工具类
 */
public final class ExcelImportUtil {

    private ExcelImportUtil() {
    }

    public static <T> ImportResult<T> importExcel(
            MultipartFile file,
            Class<T> headClass,
            Consumer<List<T>> batchSaveConsumer
    ) throws IOException {
        return importExcel(
                file,
                headClass,
                500,
                batchSaveConsumer,
                null,
                null
        );
    }

    public static <T> ImportResult<T> importExcel(
            MultipartFile file,
            Class<T> headClass,
            int batchSize,
            Consumer<List<T>> batchSaveConsumer,
            Validator validator,
            Function<T, String> businessValidator
    ) throws IOException {
        try (InputStream inputStream = file.getInputStream()) {
            return importExcel(
                    inputStream,
                    headClass,
                    batchSize,
                    batchSaveConsumer,
                    validator,
                    businessValidator
            );
        }
    }

    public static <T> ImportResult<T> importExcel(
            InputStream inputStream,
            Class<T> headClass,
            int batchSize,
            Consumer<List<T>> batchSaveConsumer,
            Validator validator,
            Function<T, String> businessValidator
    ) {
        CommonExcelImportListener<T> listener = new CommonExcelImportListener<>(
                batchSize,
                batchSaveConsumer,
                validator,
                businessValidator
        );

        EasyExcel.read(inputStream, headClass, listener)
                .sheet()
                .doRead();

        return listener.getResult();
    }
}
```

---

## 6. 导出工具类 ExcelExportUtil

正确设置响应头：

- `Content-Type`
- `Character-Encoding`
- `Content-Disposition`
- 防止文件名中文乱码
- 防止缓存

```java
package com.example.common.excel;

import com.alibaba.excel.EasyExcel;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Collection;

/**
 * Excel 导出工具类
 */
public final class ExcelExportUtil {

    private ExcelExportUtil() {
    }

    public static <T> void export(
            HttpServletResponse response,
            String fileName,
            String sheetName,
            Class<T> headClass,
            Collection<T> data
    ) {
        try {
            setExcelResponseHeader(response, fileName);

            EasyExcel.write(response.getOutputStream(), headClass)
                    .autoCloseStream(false)
                    .sheet(sheetName)
                    .doWrite(data);
        } catch (IOException e) {
            throw new RuntimeException("Excel 导出失败", e);
        }
    }

    public static void setExcelResponseHeader(
            HttpServletResponse response,
            String fileName
    ) {
        String safeFileName = fileName;
        if (safeFileName == null || safeFileName.trim().isEmpty()) {
            safeFileName = "export";
        }

        if (!safeFileName.endsWith(".xlsx")) {
            safeFileName = safeFileName + ".xlsx";
        }

        String encodedFileName = URLEncoder.encode(
                safeFileName,
                StandardCharsets.UTF_8
        ).replaceAll("\\+", "%20");

        response.reset();
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());
        response.setContentType(
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        );

        response.setHeader(
                "Content-Disposition",
                "attachment; filename*=UTF-8''" + encodedFileName
        );

        response.setHeader("Pragma", "no-cache");
        response.setHeader("Cache-Control", "no-cache, no-store, must-revalidate");
        response.setDateHeader("Expires", 0);
    }
}
```

---

## 7. Excel 行模型示例 UserExcelRow

```java
package com.example.demo.excel;

import com.alibaba.excel.annotation.ExcelProperty;
import com.alibaba.excel.annotation.format.DateTimeFormat;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

import java.time.LocalDate;

/**
 * 用户 Excel 导入导出模型
 */
public class UserExcelRow {

    @ExcelProperty("用户名")
    @NotBlank(message = "用户名不能为空")
    private String username;

    @ExcelProperty("手机号")
    @NotBlank(message = "手机号不能为空")
    private String phone;

    @ExcelProperty("邮箱")
    @Email(message = "邮箱格式不正确")
    private String email;

    @ExcelProperty("年龄")
    @NotNull(message = "年龄不能为空")
    @Min(value = 1, message = "年龄不能小于 1")
    @Max(value = 120, message = "年龄不能大于 120")
    private Integer age;

    @ExcelProperty("生日")
    @DateTimeFormat("yyyy-MM-dd")
    private LocalDate birthday;

    public UserExcelRow() {
    }

    public UserExcelRow(
            String username,
            String phone,
            String email,
            Integer age,
            LocalDate birthday
    ) {
        this.username = username;
        this.phone = phone;
        this.email = email;
        this.age = age;
        this.birthday = birthday;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }

    public String getEmail() {
        return email;
    }

    public void setEmail(String email) {
        this.email = email;
    }

    public Integer getAge() {
        return age;
    }

    public void setAge(Integer age) {
        this.age = age;
    }

    public LocalDate getBirthday() {
        return birthday;
    }

    public void setBirthday(LocalDate birthday) {
        this.birthday = birthday;
    }
}
```

---

## 8. 示例 UserService

实际项目中这里可以替换为 MyBatis-Plus、JPA、MyBatis 的批量保存逻辑。

```java
package com.example.demo.service;

import com.example.demo.excel.UserExcelRow;

import java.util.List;

public interface UserService {

    /**
     * 批量保存导入数据
     */
    void saveBatch(List<UserExcelRow> rows);

    /**
     * 查询导出数据
     */
    List<UserExcelRow> listForExport();
}
```

---

## 9. 示例 UserServiceImpl

```java
package com.example.demo.service.impl;

import com.example.demo.excel.UserExcelRow;
import com.example.demo.service.UserService;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * 示例实现
 * 实际项目中替换为数据库批量入库
 */
@Service
public class UserServiceImpl implements UserService {

    private final List<UserExcelRow> memoryDb = new CopyOnWriteArrayList<>();

    @Override
    public void saveBatch(List<UserExcelRow> rows) {
        if (rows == null || rows.isEmpty()) {
            return;
        }

        memoryDb.addAll(rows);
    }

    @Override
    public List<UserExcelRow> listForExport() {
        if (memoryDb.isEmpty()) {
            List<UserExcelRow> demoList = new ArrayList<>();
            demoList.add(new UserExcelRow(
                    "张三",
                    "13800000001",
                    "zhangsan@example.com",
                    20,
                    LocalDate.of(2004, 1, 1)
            ));
            demoList.add(new UserExcelRow(
                    "李四",
                    "13800000002",
                    "lisi@example.com",
                    21,
                    LocalDate.of(2003, 5, 20)
            ));
            return demoList;
        }

        return new ArrayList<>(memoryDb);
    }
}
```

---

## 10. Controller 示例

```java
package com.example.demo.controller;

import com.example.common.excel.ExcelExportUtil;
import com.example.common.excel.ExcelImportUtil;
import com.example.common.excel.ImportResult;
import com.example.demo.excel.UserExcelRow;
import com.example.demo.service.UserService;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Validator;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;
import java.util.function.Function;

@RestController
@RequestMapping("/api/users")
public class UserExcelController {

    private final UserService userService;

    private final Validator validator;

    public UserExcelController(
            UserService userService,
            Validator validator
    ) {
        this.userService = userService;
        this.validator = validator;
    }

    /**
     * Excel 导入
     *
     * 请求方式：
     * POST /api/users/import
     *
     * form-data:
     * file: xxx.xlsx
     */
    @PostMapping(
            value = "/import",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ImportResult<UserExcelRow> importUsers(
            @RequestPart("file") MultipartFile file
    ) throws IOException {

        Function<UserExcelRow, String> businessValidator = row -> {
            if (row.getPhone() != null && !row.getPhone().matches("^1[3-9]\\d{9}$")) {
                return "手机号格式不正确";
            }
            return null;
        };

        return ExcelImportUtil.importExcel(
                file,
                UserExcelRow.class,
                500,
                batchRows -> userService.saveBatch(batchRows),
                validator,
                businessValidator
        );
    }

    /**
     * Excel 导出
     *
     * GET /api/users/export
     */
    @GetMapping("/export")
    public void exportUsers(HttpServletResponse response) {
        List<UserExcelRow> rows = userService.listForExport();

        ExcelExportUtil.export(
                response,
                "用户数据",
                "用户列表",
                UserExcelRow.class,
                rows
        );
    }

    /**
     * 下载导入模板
     *
     * GET /api/users/template
     */
    @GetMapping("/template")
    public void downloadTemplate(HttpServletResponse response) {
        ExcelExportUtil.export(
                response,
                "用户导入模板",
                "用户列表",
                UserExcelRow.class,
                List.of()
        );
    }
}
```

---

## 11. 重要修正：完整可复制版 CommonExcelImportListener

上面第 4 节为了说明单独指出了一个容易误复制点。下面给出最终完整可复制版本。

```java
package com.example.common.excel;

import com.alibaba.excel.context.AnalysisContext;
import com.alibaba.excel.event.AnalysisEventListener;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validator;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * 通用 EasyExcel 导入监听器
 *
 * @param <T> Excel 行模型类型
 */
public class CommonExcelImportListener<T> extends AnalysisEventListener<T> {

    private static final int DEFAULT_BATCH_SIZE = 500;

    private final int batchSize;

    private final Consumer<List<T>> batchSaveConsumer;

    private final Validator validator;

    private final Function<T, String> businessValidator;

    private final ImportResult<T> result = new ImportResult<>();

    private final List<RowData<T>> cachedRows = new ArrayList<>();

    public CommonExcelImportListener(Consumer<List<T>> batchSaveConsumer) {
        this(DEFAULT_BATCH_SIZE, batchSaveConsumer, null, null);
    }

    public CommonExcelImportListener(
            int batchSize,
            Consumer<List<T>> batchSaveConsumer
    ) {
        this(batchSize, batchSaveConsumer, null, null);
    }

    public CommonExcelImportListener(
            int batchSize,
            Consumer<List<T>> batchSaveConsumer,
            Validator validator,
            Function<T, String> businessValidator
    ) {
        if (batchSaveConsumer == null) {
            throw new IllegalArgumentException("batchSaveConsumer must not be null");
        }
        if (batchSize <= 0) {
            throw new IllegalArgumentException("batchSize must be greater than 0");
        }
        this.batchSize = batchSize;
        this.batchSaveConsumer = batchSaveConsumer;
        this.validator = validator;
        this.businessValidator = businessValidator;
    }

    @Override
    public void invoke(T data, AnalysisContext context) {
        int rowNumber = getCurrentRowNumber(context);

        String errorMessage = validateRow(data);
        if (hasText(errorMessage)) {
            result.addFailure(rowNumber, errorMessage, data);
            return;
        }

        cachedRows.add(new RowData<>(rowNumber, data));

        if (cachedRows.size() >= batchSize) {
            saveCachedRows();
        }
    }

    @Override
    public void doAfterAllAnalysed(AnalysisContext context) {
        saveCachedRows();
    }

    @Override
    public void onException(Exception exception, AnalysisContext context) {
        Integer rowNumber = null;
        if (context != null && context.readRowHolder() != null) {
            rowNumber = context.readRowHolder().getRowIndex() + 1;
        }

        String message = exception.getMessage();
        if (!hasText(message)) {
            message = exception.getClass().getSimpleName();
        }

        result.addFailure(rowNumber, "Excel 解析失败：" + message, null);
    }

    public ImportResult<T> getResult() {
        return result;
    }

    private void saveCachedRows() {
        if (cachedRows.isEmpty()) {
            return;
        }

        List<RowData<T>> rowsToSave = new ArrayList<>(cachedRows);
        List<T> dataList = rowsToSave.stream()
                .map(RowData::getData)
                .collect(Collectors.toList());

        try {
            batchSaveConsumer.accept(dataList);
            result.addSuccess(dataList.size());
        } catch (Exception e) {
            String errorMessage = rootMessage(e);
            for (RowData<T> row : rowsToSave) {
                result.addFailure(
                        row.getRowNumber(),
                        "入库失败：" + errorMessage,
                        row.getData()
                );
            }
        } finally {
            cachedRows.clear();
        }
    }

    private String validateRow(T data) {
        if (data == null) {
            return "空行或数据解析为空";
        }

        if (validator != null) {
            Set<ConstraintViolation<T>> violations = validator.validate(data);
            if (violations != null && !violations.isEmpty()) {
                return violations.stream()
                        .map(v -> v.getPropertyPath() + " " + v.getMessage())
                        .collect(Collectors.joining("; "));
            }
        }

        if (businessValidator != null) {
            String businessError = businessValidator.apply(data);
            if (hasText(businessError)) {
                return businessError;
            }
        }

        return null;
    }

    private int getCurrentRowNumber(AnalysisContext context) {
        if (context == null || context.readRowHolder() == null) {
            return -1;
        }
        return context.readRowHolder().getRowIndex() + 1;
    }

    private String rootMessage(Throwable throwable) {
        Throwable root = throwable;
        while (root.getCause() != null) {
            root = root.getCause();
        }

        String message = root.getMessage();
        if (hasText(message)) {
            return message;
        }

        return root.getClass().getSimpleName();
    }

    private boolean hasText(String value) {
        return value != null && !value.trim().isEmpty();
    }

    private static class RowData<T> {

        private final Integer rowNumber;

        private final T data;

        private RowData(Integer rowNumber, T data) {
            this.rowNumber = rowNumber;
            this.data = data;
        }

        public Integer getRowNumber() {
            return rowNumber;
        }

        public T getData() {
            return data;
        }
    }
}
```
