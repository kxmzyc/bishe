# Spring Boot 3 通用文件上传服务

下面代码默认包名：

```text
com.example.filestorage
```

你可以按需替换为自己的项目包名。

---

## 1. pom.xml 依赖片段

```xml
<properties>
    <java.version>17</java.version>
    <aws.sdk.version>2.25.60</aws.sdk.version>
</properties>

<dependencies>
    <!-- Spring Web：Multipart 上传、REST API -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>

    <!-- 参数校验 -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-validation</artifactId>
    </dependency>

    <!-- Amazon S3 SDK v2：兼容 Cloudflare R2 -->
    <dependency>
        <groupId>software.amazon.awssdk</groupId>
        <artifactId>s3</artifactId>
        <version>${aws.sdk.version}</version>
    </dependency>

    <!-- 让 IDE 识别 application.yml 配置提示，可选 -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-configuration-processor</artifactId>
        <optional>true</optional>
    </dependency>
</dependencies>
```

---

## 2. application.yml 配置模板

### 2.1 本地存储模式

```yaml
server:
  port: 8080

spring:
  servlet:
    multipart:
      max-file-size: 20MB
      max-request-size: 100MB

app:
  file-storage:
    # 可选：local / s3
    type: local

    # 单文件业务层限制
    max-size: 20MB

    # 允许上传的 Content-Type，留空表示不限制
    allowed-content-types:
      - image/jpeg
      - image/png
      - image/gif
      - application/pdf

    local:
      # 本地文件保存目录
      base-path: ./uploads

      # 访问 URL 前缀
      # 如果你自己配置了静态资源映射，可设置为 http://localhost:8080/uploads
      public-url: http://localhost:8080/uploads

    s3:
      endpoint: ""
      region: auto
      bucket: ""
      access-key: ""
      secret-key: ""
      path-style-access: true
      public-url: ""
      key-prefix: uploads
```

---

### 2.2 Cloudflare R2 存储模式

```yaml
server:
  port: 8080

spring:
  servlet:
    multipart:
      max-file-size: 20MB
      max-request-size: 100MB

app:
  file-storage:
    type: s3

    max-size: 20MB

    allowed-content-types:
      - image/jpeg
      - image/png
      - image/gif
      - application/pdf

    local:
      base-path: ./uploads
      public-url: http://localhost:8080/uploads

    s3:
      # Cloudflare R2 S3 API Endpoint
      # 格式：https://<account_id>.r2.cloudflarestorage.com
      endpoint: https://xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx.r2.cloudflarestorage.com

      # R2 一般使用 auto
      region: auto

      bucket: your-bucket-name

      access-key: your-r2-access-key
      secret-key: your-r2-secret-key

      # R2 建议开启 path-style
      path-style-access: true

      # 推荐配置为 R2 自定义域名，例如：
      # https://static.example.com
      # 如果不配置，会尝试返回 endpoint/bucket/key 形式的 URL，但通常不适合公网访问
      public-url: https://static.example.com

      # 对象 key 前缀
      key-prefix: uploads
```

---

## 3. 存储类型枚举

```java
package com.example.filestorage.storage;

public enum StorageType {

    LOCAL,

    S3

}
```

---

## 4. 配置属性类

```java
package com.example.filestorage.config;

import com.example.filestorage.storage.StorageType;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.util.unit.DataSize;

import java.util.ArrayList;
import java.util.List;

@ConfigurationProperties(prefix = "app.file-storage")
public class FileStorageProperties {

    /**
     * 存储类型：local / s3
     */
    private StorageType type = StorageType.LOCAL;

    /**
     * 业务层单文件大小限制。
     */
    private DataSize maxSize = DataSize.ofMegabytes(20);

    /**
     * 允许上传的 Content-Type，空集合表示不限制。
     */
    private List<String> allowedContentTypes = new ArrayList<>();

    private Local local = new Local();

    private S3 s3 = new S3();

    public StorageType getType() {
        return type;
    }

    public void setType(StorageType type) {
        this.type = type;
    }

    public DataSize getMaxSize() {
        return maxSize;
    }

    public void setMaxSize(DataSize maxSize) {
        this.maxSize = maxSize;
    }

    public List<String> getAllowedContentTypes() {
        return allowedContentTypes;
    }

    public void setAllowedContentTypes(List<String> allowedContentTypes) {
        this.allowedContentTypes = allowedContentTypes;
    }

    public Local getLocal() {
        return local;
    }

    public void setLocal(Local local) {
        this.local = local;
    }

    public S3 getS3() {
        return s3;
    }

    public void setS3(S3 s3) {
        this.s3 = s3;
    }

    public static class Local {

        /**
         * 本地存储根目录。
         */
        private String basePath = "./uploads";

        /**
         * 文件访问 URL 前缀。
         */
        private String publicUrl = "http://localhost:8080/uploads";

        public String getBasePath() {
            return basePath;
        }

        public void setBasePath(String basePath) {
            this.basePath = basePath;
        }

        public String getPublicUrl() {
            return publicUrl;
        }

        public void setPublicUrl(String publicUrl) {
            this.publicUrl = publicUrl;
        }
    }

    public static class S3 {

        /**
         * S3 Endpoint。
         * Cloudflare R2 示例：https://<account_id>.r2.cloudflarestorage.com
         */
        private String endpoint;

        /**
         * S3 Region。
         * Cloudflare R2 通常使用 auto。
         */
        private String region = "auto";

        private String bucket;

        private String accessKey;

        private String secretKey;

        /**
         * R2 建议开启。
         */
        private boolean pathStyleAccess = true;

        /**
         * CDN / 自定义域名访问前缀。
         */
        private String publicUrl;

        /**
         * 对象 key 前缀。
         */
        private String keyPrefix = "uploads";

        public String getEndpoint() {
            return endpoint;
        }

        public void setEndpoint(String endpoint) {
            this.endpoint = endpoint;
        }

        public String getRegion() {
            return region;
        }

        public void setRegion(String region) {
            this.region = region;
        }

        public String getBucket() {
            return bucket;
        }

        public void setBucket(String bucket) {
            this.bucket = bucket;
        }

        public String getAccessKey() {
            return accessKey;
        }

        public void setAccessKey(String accessKey) {
            this.accessKey = accessKey;
        }

        public String getSecretKey() {
            return secretKey;
        }

        public void setSecretKey(String secretKey) {
            this.secretKey = secretKey;
        }

        public boolean isPathStyleAccess() {
            return pathStyleAccess;
        }

        public void setPathStyleAccess(boolean pathStyleAccess) {
            this.pathStyleAccess = pathStyleAccess;
        }

        public String getPublicUrl() {
            return publicUrl;
        }

        public void setPublicUrl(String publicUrl) {
            this.publicUrl = publicUrl;
        }

        public String getKeyPrefix() {
            return keyPrefix;
        }

        public void setKeyPrefix(String keyPrefix) {
            this.keyPrefix = keyPrefix;
        }
    }
}
```

---

## 5. 配置类

```java
package com.example.filestorage.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(FileStorageProperties.class)
public class FileStorageAutoConfiguration {
}
```

---

## 6. S3 Client 配置

```java
package com.example.filestorage.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.util.StringUtils;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;

import java.net.URI;

@Configuration
@ConditionalOnProperty(prefix = "app.file-storage", name = "type", havingValue = "s3")
public class S3ClientConfiguration {

    @Bean
    public S3Client s3Client(FileStorageProperties properties) {
        FileStorageProperties.S3 s3 = properties.getS3();

        S3Configuration serviceConfiguration = S3Configuration.builder()
                .pathStyleAccessEnabled(s3.isPathStyleAccess())
                .build();

        S3Client.Builder builder = S3Client.builder()
                .region(Region.of(s3.getRegion()))
                .credentialsProvider(
                        StaticCredentialsProvider.create(
                                AwsBasicCredentials.create(
                                        s3.getAccessKey(),
                                        s3.getSecretKey()
                                )
                        )
                )
                .serviceConfiguration(serviceConfiguration);

        if (StringUtils.hasText(s3.getEndpoint())) {
            builder.endpointOverride(URI.create(s3.getEndpoint()));
        }

        return builder.build();
    }
}
```

---

## 7. 上传结果 DTO

```java
package com.example.filestorage.dto;

import com.example.filestorage.storage.StorageType;

public class FileUploadResult {

    private String originalFilename;

    private String storedFilename;

    private String objectKey;

    private String url;

    private String contentType;

    private long size;

    private StorageType storageType;

    public FileUploadResult() {
    }

    public FileUploadResult(
            String originalFilename,
            String storedFilename,
            String objectKey,
            String url,
            String contentType,
            long size,
            StorageType storageType
    ) {
        this.originalFilename = originalFilename;
        this.storedFilename = storedFilename;
        this.objectKey = objectKey;
        this.url = url;
        this.contentType = contentType;
        this.size = size;
        this.storageType = storageType;
    }

    public String getOriginalFilename() {
        return originalFilename;
    }

    public void setOriginalFilename(String originalFilename) {
        this.originalFilename = originalFilename;
    }

    public String getStoredFilename() {
        return storedFilename;
    }

    public void setStoredFilename(String storedFilename) {
        this.storedFilename = storedFilename;
    }

    public String getObjectKey() {
        return objectKey;
    }

    public void setObjectKey(String objectKey) {
        this.objectKey = objectKey;
    }

    public String getUrl() {
        return url;
    }

    public void setUrl(String url) {
        this.url = url;
    }

    public String getContentType() {
        return contentType;
    }

    public void setContentType(String contentType) {
        this.contentType = contentType;
    }

    public long getSize() {
        return size;
    }

    public void setSize(long size) {
        this.size = size;
    }

    public StorageType getStorageType() {
        return storageType;
    }

    public void setStorageType(StorageType storageType) {
        this.storageType = storageType;
    }
}
```

---

## 8. 统一响应 DTO

```java
package com.example.filestorage.dto;

public class ApiResponse<T> {

    private int code;

    private String message;

    private T data;

    public ApiResponse() {
    }

    private ApiResponse(int code, String message, T data) {
        this.code = code;
        this.message = message;
        this.data = data;
    }

    public static <T> ApiResponse<T> success(T data) {
        return new ApiResponse<>(0, "success", data);
    }

    public static <T> ApiResponse<T> fail(int code, String message) {
        return new ApiResponse<>(code, message, null);
    }

    public int getCode() {
        return code;
    }

    public String getMessage() {
        return message;
    }

    public T getData() {
        return data;
    }
}
```

---

## 9. 文件校验器

```java
package com.example.filestorage.storage;

import com.example.filestorage.config.FileStorageProperties;
import com.example.filestorage.exception.InvalidFileException;
import org.springframework.stereotype.Component;
import org.springframework.util.CollectionUtils;
import org.springframework.web.multipart.MultipartFile;

@Component
public class FileStorageValidator {

    private final FileStorageProperties properties;

    public FileStorageValidator(FileStorageProperties properties) {
        this.properties = properties;
    }

    public void validate(MultipartFile file) {
        if (file == null) {
            throw new InvalidFileException("上传文件不能为空");
        }

        if (file.isEmpty()) {
            throw new InvalidFileException("上传文件内容不能为空");
        }

        if (properties.getMaxSize() != null && file.getSize() > properties.getMaxSize().toBytes()) {
            throw new InvalidFileException("文件大小超过限制，最大允许：" + properties.getMaxSize());
        }

        if (!CollectionUtils.isEmpty(properties.getAllowedContentTypes())) {
            String contentType = file.getContentType();

            if (contentType == null || !properties.getAllowedContentTypes().contains(contentType)) {
                throw new InvalidFileException("不支持的文件类型：" + contentType);
            }
        }
    }
}
```

---

## 10. FileStorageService 接口

```java
package com.example.filestorage.storage;

import com.example.filestorage.dto.FileUploadResult;
import org.springframework.web.multipart.MultipartFile;

import java.util.ArrayList;
import java.util.List;

public interface FileStorageService {

    FileUploadResult upload(MultipartFile file);

    default List<FileUploadResult> uploadBatch(List<MultipartFile> files) {
        List<FileUploadResult> results = new ArrayList<>();

        for (MultipartFile file : files) {
            results.add(upload(file));
        }

        return results;
    }

    void delete(String objectKey);

    StorageType getStorageType();
}
```

---

## 11. 本地存储实现 LocalFileStorageService

```java
package com.example.filestorage.storage.local;

import com.example.filestorage.config.FileStorageProperties;
import com.example.filestorage.dto.FileUploadResult;
import com.example.filestorage.exception.FileStorageException;
import com.example.filestorage.storage.FileStorageService;
import com.example.filestorage.storage.FileStorageValidator;
import com.example.filestorage.storage.StorageType;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.UUID;

@Service
@ConditionalOnProperty(
        prefix = "app.file-storage",
        name = "type",
        havingValue = "local",
        matchIfMissing = true
)
public class LocalFileStorageService implements FileStorageService {

    private final FileStorageProperties properties;

    private final FileStorageValidator validator;

    public LocalFileStorageService(
            FileStorageProperties properties,
            FileStorageValidator validator
    ) {
        this.properties = properties;
        this.validator = validator;
    }

    @Override
    public FileUploadResult upload(MultipartFile file) {
        validator.validate(file);

        String originalFilename = cleanFilename(file.getOriginalFilename());
        String storedFilename = generateStoredFilename(originalFilename);
        String objectKey = buildObjectKey(storedFilename);

        Path basePath = Path.of(properties.getLocal().getBasePath()).toAbsolutePath().normalize();
        Path targetPath = basePath.resolve(objectKey).normalize();

        if (!targetPath.startsWith(basePath)) {
            throw new FileStorageException("非法文件路径");
        }

        try {
            Files.createDirectories(targetPath.getParent());

            try (InputStream inputStream = file.getInputStream()) {
                Files.copy(inputStream, targetPath);
            }

            String url = buildPublicUrl(properties.getLocal().getPublicUrl(), objectKey);

            return new FileUploadResult(
                    originalFilename,
                    storedFilename,
                    objectKey,
                    url,
                    file.getContentType(),
                    file.getSize(),
                    StorageType.LOCAL
            );
        } catch (IOException e) {
            throw new FileStorageException("本地文件上传失败", e);
        }
    }

    @Override
    public void delete(String objectKey) {
        if (!StringUtils.hasText(objectKey)) {
            return;
        }

        Path basePath = Path.of(properties.getLocal().getBasePath()).toAbsolutePath().normalize();
        Path targetPath = basePath.resolve(objectKey).normalize();

        if (!targetPath.startsWith(basePath)) {
            throw new FileStorageException("非法文件路径");
        }

        try {
            Files.deleteIfExists(targetPath);
        } catch (IOException e) {
            throw new FileStorageException("本地文件删除失败", e);
        }
    }

    @Override
    public StorageType getStorageType() {
        return StorageType.LOCAL;
    }

    private String buildObjectKey(String storedFilename) {
        LocalDate now = LocalDate.now();

        return String.format(
                "%d/%02d/%02d/%s",
                now.getYear(),
                now.getMonthValue(),
                now.getDayOfMonth(),
                storedFilename
        );
    }

    private String generateStoredFilename(String originalFilename) {
        String extension = getExtension(originalFilename);
        return UUID.randomUUID().toString().replace("-", "") + extension;
    }

    private String getExtension(String filename) {
        if (!StringUtils.hasText(filename)) {
            return "";
        }

        int index = filename.lastIndexOf(".");
        if (index < 0) {
            return "";
        }

        return filename.substring(index);
    }

    private String cleanFilename(String filename) {
        if (!StringUtils.hasText(filename)) {
            return "unknown";
        }

        return Path.of(filename).getFileName().toString();
    }

    private String buildPublicUrl(String publicUrl, String objectKey) {
        if (!StringUtils.hasText(publicUrl)) {
            return objectKey;
        }

        return publicUrl.replaceAll("/+$", "") + "/" + objectKey;
    }
}
```

---

## 12. S3 存储实现 S3FileStorageService

```java
package com.example.filestorage.storage.s3;

import com.example.filestorage.config.FileStorageProperties;
import com.example.filestorage.dto.FileUploadResult;
import com.example.filestorage.exception.FileStorageException;
import com.example.filestorage.storage.FileStorageService;
import com.example.filestorage.storage.FileStorageValidator;
import com.example.filestorage.storage.StorageType;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;
import org.springframework.web.multipart.MultipartFile;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.DeleteObjectRequest;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.model.S3Exception;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.UUID;

@Service
@ConditionalOnProperty(prefix = "app.file-storage", name = "type", havingValue = "s3")
public class S3FileStorageService implements FileStorageService {

    private final S3Client s3Client;

    private final FileStorageProperties properties;

    private final FileStorageValidator validator;

    public S3FileStorageService(
            S3Client s3Client,
            FileStorageProperties properties,
            FileStorageValidator validator
    ) {
        this.s3Client = s3Client;
        this.properties = properties;
        this.validator = validator;
    }

    @Override
    public FileUploadResult upload(MultipartFile file) {
        validator.validate(file);

        String originalFilename = cleanFilename(file.getOriginalFilename());
        String storedFilename = generateStoredFilename(originalFilename);
        String objectKey = buildObjectKey(storedFilename);

        try (InputStream inputStream = file.getInputStream()) {
            PutObjectRequest request = PutObjectRequest.builder()
                    .bucket(properties.getS3().getBucket())
                    .key(objectKey)
                    .contentType(file.getContentType())
                    .contentLength(file.getSize())
                    .build();

            s3Client.putObject(
                    request,
                    RequestBody.fromInputStream(inputStream, file.getSize())
            );

            String url = buildPublicUrl(objectKey);

            return new FileUploadResult(
                    originalFilename,
                    storedFilename,
                    objectKey,
                    url,
                    file.getContentType(),
                    file.getSize(),
                    StorageType.S3
            );
        } catch (IOException e) {
            throw new FileStorageException("读取上传文件失败", e);
        } catch (S3Exception e) {
            throw new FileStorageException("S3 文件上传失败：" + e.awsErrorDetails().errorMessage(), e);
        }
    }

    @Override
    public void delete(String objectKey) {
        if (!StringUtils.hasText(objectKey)) {
            return;
        }

        try {
            DeleteObjectRequest request = DeleteObjectRequest.builder()
                    .bucket(properties.getS3().getBucket())
                    .key(objectKey)
                    .build();

            s3Client.deleteObject(request);
        } catch (S3Exception e) {
            throw new FileStorageException("S3 文件删除失败：" + e.awsErrorDetails().errorMessage(), e);
        }
    }

    @Override
    public StorageType getStorageType() {
        return StorageType.S3;
    }

    private String buildObjectKey(String storedFilename) {
        LocalDate now = LocalDate.now();
        String datePath = String.format(
                "%d/%02d/%02d/%s",
                now.getYear(),
                now.getMonthValue(),
                now.getDayOfMonth(),
                storedFilename
        );

        String keyPrefix = properties.getS3().getKeyPrefix();

        if (!StringUtils.hasText(keyPrefix)) {
            return datePath;
        }

        return trimSlash(keyPrefix) + "/" + datePath;
    }

    private String generateStoredFilename(String originalFilename) {
        String extension = getExtension(originalFilename);
        return UUID.randomUUID().toString().replace("-", "") + extension;
    }

    private String getExtension(String filename) {
        if (!StringUtils.hasText(filename)) {
            return "";
        }

        int index = filename.lastIndexOf(".");
        if (index < 0) {
            return "";
        }

        return filename.substring(index);
    }

    private String cleanFilename(String filename) {
        if (!StringUtils.hasText(filename)) {
            return "unknown";
        }

        return Path.of(filename).getFileName().toString();
    }

    private String buildPublicUrl(String objectKey) {
        String publicUrl = properties.getS3().getPublicUrl();

        if (StringUtils.hasText(publicUrl)) {
            return publicUrl.replaceAll("/+$", "") + "/" + objectKey;
        }

        String endpoint = properties.getS3().getEndpoint();

        if (StringUtils.hasText(endpoint)) {
            return endpoint.replaceAll("/+$", "")
                    + "/"
                    + properties.getS3().getBucket()
                    + "/"
                    + objectKey;
        }

        return "https://"
                + properties.getS3().getBucket()
                + ".s3."
                + properties.getS3().getRegion()
                + ".amazonaws.com/"
                + objectKey;
    }

    private String trimSlash(String value) {
        return value.replaceAll("^/+", "").replaceAll("/+$", "");
    }
}
```

---

## 13. 统一异常类

```java
package com.example.filestorage.exception;

public class FileStorageException extends RuntimeException {

    private final String code;

    public FileStorageException(String message) {
        super(message);
        this.code = "FILE_STORAGE_ERROR";
    }

    public FileStorageException(String message, Throwable cause) {
        super(message, cause);
        this.code = "FILE_STORAGE_ERROR";
    }

    public FileStorageException(String code, String message) {
        super(message);
        this.code = code;
    }

    public FileStorageException(String code, String message, Throwable cause) {
        super(message, cause);
        this.code = code;
    }

    public String getCode() {
        return code;
    }
}
```

---

## 14. 非法文件异常

```java
package com.example.filestorage.exception;

public class InvalidFileException extends FileStorageException {

    public InvalidFileException(String message) {
        super("INVALID_FILE", message);
    }
}
```

---

## 15. 统一异常处理器

```java
package com.example.filestorage.exception;

import com.example.filestorage.dto.ApiResponse;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.BindException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.multipart.MaxUploadSizeExceededException;

@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(InvalidFileException.class)
    public ResponseEntity<ApiResponse<Void>> handleInvalidFileException(
            InvalidFileException e,
            HttpServletRequest request
    ) {
        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(ApiResponse.fail(400, e.getMessage()));
    }

    @ExceptionHandler(FileStorageException.class)
    public ResponseEntity<ApiResponse<Void>> handleFileStorageException(
            FileStorageException e,
            HttpServletRequest request
    ) {
        return ResponseEntity
                .status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(ApiResponse.fail(500, e.getMessage()));
    }

    @ExceptionHandler(MaxUploadSizeExceededException.class)
    public ResponseEntity<ApiResponse<Void>> handleMaxUploadSizeExceededException(
            MaxUploadSizeExceededException e
    ) {
        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(ApiResponse.fail(400, "上传文件大小超过系统限制"));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ApiResponse<Void>> handleMethodArgumentNotValidException(
            MethodArgumentNotValidException e
    ) {
        String message = e.getBindingResult()
                .getFieldErrors()
                .stream()
                .findFirst()
                .map(error -> error.getField() + " " + error.getDefaultMessage())
                .orElse("参数校验失败");

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(ApiResponse.fail(400, message));
    }

    @ExceptionHandler(BindException.class)
    public ResponseEntity<ApiResponse<Void>> handleBindException(BindException e) {
        String message = e.getBindingResult()
                .getFieldErrors()
                .stream()
                .findFirst()
                .map(error -> error.getField() + " " + error.getDefaultMessage())
                .orElse("参数绑定失败");

        return ResponseEntity
                .status(HttpStatus.BAD_REQUEST)
                .body(ApiResponse.fail(400, message));
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ApiResponse<Void>> handleException(Exception e) {
        return ResponseEntity
                .status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(ApiResponse.fail(500, "系统内部错误"));
    }
}
```

---

## 16. FileUploadController

```java
package com.example.filestorage.controller;

import com.example.filestorage.dto.ApiResponse;
import com.example.filestorage.dto.FileUploadResult;
import com.example.filestorage.exception.InvalidFileException;
import com.example.filestorage.storage.FileStorageService;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Arrays;
import java.util.List;

@RestController
@RequestMapping("/api/files")
public class FileUploadController {

    private final FileStorageService fileStorageService;

    public FileUploadController(FileStorageService fileStorageService) {
        this.fileStorageService = fileStorageService;
    }

    /**
     * 单文件上传。
     *
     * 请求方式：
     * POST /api/files/upload
     *
     * form-data:
     * key=file
     * value=文件
     */
    @PostMapping(
            value = "/upload",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ApiResponse<FileUploadResult> upload(@RequestPart("file") MultipartFile file) {
        FileUploadResult result = fileStorageService.upload(file);
        return ApiResponse.success(result);
    }

    /**
     * 批量上传。
     *
     * 请求方式：
     * POST /api/files/batch
     *
     * form-data:
     * key=files
     * value=多个文件
     */
    @PostMapping(
            value = "/batch",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public ApiResponse<List<FileUploadResult>> uploadBatch(
            @RequestPart("files") MultipartFile[] files
    ) {
        if (files == null || files.length == 0) {
            throw new InvalidFileException("上传文件不能为空");
        }

        List<FileUploadResult> results = fileStorageService.uploadBatch(Arrays.asList(files));
        return ApiResponse.success(results);
    }

    /**
     * 可选：删除文件。
     *
     * DELETE /api/files?objectKey=xxx
     */
    @DeleteMapping
    public ApiResponse<Void> delete(@RequestParam String objectKey) {
        fileStorageService.delete(objectKey);
        return ApiResponse.success(null);
    }
}
```

---

## 17. 本地文件访问静态资源映射

如果使用本地存储，并且希望通过：

```text
http://localhost:8080/uploads/2025/01/01/xxx.png
```

直接访问文件，需要加上下面配置。

```java
package com.example.filestorage.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.nio.file.Path;

@Configuration
@ConditionalOnProperty(
        prefix = "app.file-storage",
        name = "type",
        havingValue = "local",
        matchIfMissing = true
)
public class LocalFileResourceConfiguration implements WebMvcConfigurer {

    private final FileStorageProperties properties;

    public LocalFileResourceConfiguration(FileStorageProperties properties) {
        this.properties = properties;
    }

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        Path uploadPath = Path.of(properties.getLocal().getBasePath())
                .toAbsolutePath()
                .normalize();

        String location = uploadPath.toUri().toString();

        registry.addResourceHandler("/uploads/**")
                .addResourceLocations(location);
    }
}
```

---

## 18. 调用示例

### 单文件上传

```text
POST http://localhost:8080/api/files/upload
Content-Type: multipart/form-data

file: your-file.png
```

### 批量上传

```text
POST http://localhost:8080/api/files/batch
Content-Type: multipart/form-data

files: a.png
files: b.png
files: c.pdf
```

### 返回示例

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "originalFilename": "demo.png",
    "storedFilename": "1f9c3f3d7e3a4abcbce8d1e7ddf27e90.png",
    "objectKey": "uploads/2026/06/09/1f9c3f3d7e3a4abcbce8d1e7ddf27e90.png",
    "url": "https://static.example.com/uploads/2026/06/09/1f9c3f3d7e3a4abcbce8d1e7ddf27e90.png",
    "contentType": "image/png",
    "size": 102400,
    "storageType": "S3"
  }
}
```
