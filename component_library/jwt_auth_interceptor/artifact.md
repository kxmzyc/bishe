# Spring Boot 3 + MyBatis-Plus 即插即用 JWT 全局鉴权模块

下面代码基于：

- Spring Boot 3.x
- Java 17+
- MyBatis-Plus
- `jjwt 0.12.x`
- `HandlerInterceptor`
- `Authorization: Bearer xxx` 请求头

建议包路径：

```text
com.example.common.jwt
com.example.common.web
```

你可以根据自己项目包名替换。

---

## 1. pom.xml 依赖片段

```xml
<dependencies>
    <!-- Spring Boot Web -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>

    <!-- MyBatis-Plus，项目中已有可不重复添加 -->
    <dependency>
        <groupId>com.baomidou</groupId>
        <artifactId>mybatis-plus-spring-boot3-starter</artifactId>
        <version>3.5.7</version>
    </dependency>

    <!-- JJWT 0.12.x -->
    <dependency>
        <groupId>io.jsonwebtoken</groupId>
        <artifactId>jjwt-api</artifactId>
        <version>0.12.6</version>
    </dependency>

    <dependency>
        <groupId>io.jsonwebtoken</groupId>
        <artifactId>jjwt-impl</artifactId>
        <version>0.12.6</version>
        <scope>runtime</scope>
    </dependency>

    <dependency>
        <groupId>io.jsonwebtoken</groupId>
        <artifactId>jjwt-jackson</artifactId>
        <version>0.12.6</version>
        <scope>runtime</scope>
    </dependency>
</dependencies>
```

---

## 2. application.yml 配置片段

> `secret` 必须是 Base64 编码后的密钥，HS256 至少需要 256 bit，也就是 32 字节原始密钥。

生成方式：

```bash
openssl rand -base64 32
```

配置示例：

```yaml
app:
  jwt:
    # 使用 openssl rand -base64 32 生成
    secret: "replace-with-your-base64-secret"
    issuer: "spring-boot-demo"
    header-name: "Authorization"
    token-prefix: "Bearer"
    access-token-expire-minutes: 120
    refresh-token-expire-days: 7

    # 白名单路径，不走 JWT 鉴权
    whitelist:
      - /auth/login
      - /auth/register
      - /doc.html
      - /swagger-ui/**
      - /v3/api-docs/**
      - /favicon.ico
```

---

# 3. JWT 配置属性类

文件路径：

```text
src/main/java/com/example/common/jwt/JwtProperties.java
```

```java
package com.example.common.jwt;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.ArrayList;
import java.util.List;

@ConfigurationProperties(prefix = "app.jwt")
public class JwtProperties {

    /**
     * Base64 编码后的密钥。
     */
    private String secret;

    /**
     * JWT 签发者。
     */
    private String issuer = "spring-boot-app";

    /**
     * 请求头名称。
     */
    private String headerName = "Authorization";

    /**
     * Token 前缀。
     */
    private String tokenPrefix = "Bearer";

    /**
     * Access Token 过期时间，单位：分钟。
     */
    private long accessTokenExpireMinutes = 120;

    /**
     * 可刷新期限，单位：天。
     */
    private long refreshTokenExpireDays = 7;

    /**
     * 鉴权白名单。
     */
    private List<String> whitelist = new ArrayList<>();

    public String getSecret() {
        return secret;
    }

    public void setSecret(String secret) {
        this.secret = secret;
    }

    public String getIssuer() {
        return issuer;
    }

    public void setIssuer(String issuer) {
        this.issuer = issuer;
    }

    public String getHeaderName() {
        return headerName;
    }

    public void setHeaderName(String headerName) {
        this.headerName = headerName;
    }

    public String getTokenPrefix() {
        return tokenPrefix;
    }

    public void setTokenPrefix(String tokenPrefix) {
        this.tokenPrefix = tokenPrefix;
    }

    public long getAccessTokenExpireMinutes() {
        return accessTokenExpireMinutes;
    }

    public void setAccessTokenExpireMinutes(long accessTokenExpireMinutes) {
        this.accessTokenExpireMinutes = accessTokenExpireMinutes;
    }

    public long getRefreshTokenExpireDays() {
        return refreshTokenExpireDays;
    }

    public void setRefreshTokenExpireDays(long refreshTokenExpireDays) {
        this.refreshTokenExpireDays = refreshTokenExpireDays;
    }

    public List<String> getWhitelist() {
        return whitelist;
    }

    public void setWhitelist(List<String> whitelist) {
        this.whitelist = whitelist;
    }
}
```

---

# 4. 当前登录用户对象 CurrentUser

文件路径：

```text
src/main/java/com/example/common/jwt/CurrentUser.java
```

```java
package com.example.common.jwt;

import java.io.Serializable;
import java.util.ArrayList;
import java.util.List;

public class CurrentUser implements Serializable {

    private Long userId;

    private String username;

    private List<String> roles = new ArrayList<>();

    public CurrentUser() {
    }

    public CurrentUser(Long userId, String username, List<String> roles) {
        this.userId = userId;
        this.username = username;
        this.roles = roles == null ? new ArrayList<>() : roles;
    }

    public Long getUserId() {
        return userId;
    }

    public CurrentUser setUserId(Long userId) {
        this.userId = userId;
        return this;
    }

    public String getUsername() {
        return username;
    }

    public CurrentUser setUsername(String username) {
        this.username = username;
        return this;
    }

    public List<String> getRoles() {
        return roles;
    }

    public CurrentUser setRoles(List<String> roles) {
        this.roles = roles == null ? new ArrayList<>() : roles;
        return this;
    }
}
```

---

# 5. UserContext ThreadLocal 工具类

文件路径：

```text
src/main/java/com/example/common/jwt/UserContext.java
```

```java
package com.example.common.jwt;

public final class UserContext {

    private static final ThreadLocal<CurrentUser> LOCAL = new ThreadLocal<>();

    private UserContext() {
    }

    public static void set(CurrentUser currentUser) {
        LOCAL.set(currentUser);
    }

    public static CurrentUser get() {
        return LOCAL.get();
    }

    public static CurrentUser getRequired() {
        CurrentUser currentUser = LOCAL.get();
        if (currentUser == null) {
            throw new JwtAuthException("当前用户未登录");
        }
        return currentUser;
    }

    public static Long getUserId() {
        CurrentUser currentUser = getRequired();
        return currentUser.getUserId();
    }

    public static String getUsername() {
        CurrentUser currentUser = getRequired();
        return currentUser.getUsername();
    }

    public static void clear() {
        LOCAL.remove();
    }
}
```

---

# 6. JWT 返回对象 JwtToken

文件路径：

```text
src/main/java/com/example/common/jwt/JwtToken.java
```

```java
package com.example.common.jwt;

import java.time.LocalDateTime;

public class JwtToken {

    private String tokenType = "Bearer";

    private String accessToken;

    private LocalDateTime expiresAt;

    private LocalDateTime refreshExpiresAt;

    public JwtToken() {
    }

    public JwtToken(String tokenType, String accessToken, LocalDateTime expiresAt, LocalDateTime refreshExpiresAt) {
        this.tokenType = tokenType;
        this.accessToken = accessToken;
        this.expiresAt = expiresAt;
        this.refreshExpiresAt = refreshExpiresAt;
    }

    public String getTokenType() {
        return tokenType;
    }

    public JwtToken setTokenType(String tokenType) {
        this.tokenType = tokenType;
        return this;
    }

    public String getAccessToken() {
        return accessToken;
    }

    public JwtToken setAccessToken(String accessToken) {
        this.accessToken = accessToken;
        return this;
    }

    public LocalDateTime getExpiresAt() {
        return expiresAt;
    }

    public JwtToken setExpiresAt(LocalDateTime expiresAt) {
        this.expiresAt = expiresAt;
        return this;
    }

    public LocalDateTime getRefreshExpiresAt() {
        return refreshExpiresAt;
    }

    public JwtToken setRefreshExpiresAt(LocalDateTime refreshExpiresAt) {
        this.refreshExpiresAt = refreshExpiresAt;
        return this;
    }
}
```

---

# 7. JWT 鉴权异常类

文件路径：

```text
src/main/java/com/example/common/jwt/JwtAuthException.java
```

```java
package com.example.common.jwt;

public class JwtAuthException extends RuntimeException {

    public JwtAuthException(String message) {
        super(message);
    }

    public JwtAuthException(String message, Throwable cause) {
        super(message, cause);
    }
}
```

---

# 8. JWT 工具类：生成、解析、刷新、过期校验

文件路径：

```text
src/main/java/com/example/common/jwt/JwtTokenUtil.java
```

```java
package com.example.common.jwt;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.ExpiredJwtException;
import io.jsonwebtoken.JwtException;
import io.jsonwebtoken.JwtParser;
import io.jsonwebtoken.JwtParserBuilder;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.io.Decoders;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import javax.crypto.SecretKey;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Date;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
public class JwtTokenUtil {

    private static final String CLAIM_USER_ID = "uid";
    private static final String CLAIM_USERNAME = "username";
    private static final String CLAIM_ROLES = "roles";
    private static final String CLAIM_REFRESH_EXPIRES_AT = "refreshExpiresAt";

    private final JwtProperties properties;
    private final SecretKey secretKey;

    public JwtTokenUtil(JwtProperties properties) {
        this.properties = properties;

        if (!StringUtils.hasText(properties.getSecret())) {
            throw new IllegalArgumentException("app.jwt.secret 不能为空");
        }

        byte[] keyBytes = Decoders.BASE64.decode(properties.getSecret());
        this.secretKey = Keys.hmacShaKeyFor(keyBytes);
    }

    /**
     * 生成 Token。
     */
    public JwtToken generateToken(CurrentUser currentUser) {
        if (currentUser == null || currentUser.getUserId() == null) {
            throw new IllegalArgumentException("currentUser 或 userId 不能为空");
        }

        Instant now = Instant.now();
        Instant expiresAt = now.plusSeconds(properties.getAccessTokenExpireMinutes() * 60);
        Instant refreshExpiresAt = now.plusSeconds(properties.getRefreshTokenExpireDays() * 24 * 60 * 60);

        return buildToken(currentUser, now, expiresAt, refreshExpiresAt);
    }

    /**
     * 生成 Token。
     */
    public JwtToken generateToken(Long userId, String username, List<String> roles) {
        return generateToken(new CurrentUser(userId, username, roles));
    }

    /**
     * 刷新 Token。
     *
     * 允许 Access Token 已过期，但必须满足：
     * 1. 签名合法
     * 2. refreshExpiresAt 未过期
     */
    public JwtToken refreshToken(String oldToken) {
        Claims claims = parseClaimsAllowExpired(oldToken);

        Date refreshExpiresAtDate = claims.get(CLAIM_REFRESH_EXPIRES_AT, Date.class);
        if (refreshExpiresAtDate == null) {
            throw new JwtAuthException("Token 不支持刷新");
        }

        Instant refreshExpiresAt = refreshExpiresAtDate.toInstant();
        if (refreshExpiresAt.isBefore(Instant.now())) {
            throw new JwtAuthException("Token 刷新期限已过期，请重新登录");
        }

        CurrentUser currentUser = currentUserFromClaims(claims);

        Instant now = Instant.now();
        Instant newExpiresAt = now.plusSeconds(properties.getAccessTokenExpireMinutes() * 60);

        // 刷新不延长 refreshExpiresAt，避免无限续期
        return buildToken(currentUser, now, newExpiresAt, refreshExpiresAt);
    }

    /**
     * 解析 Token 并返回当前用户。
     *
     * Token 已过期会抛出 JwtAuthException。
     */
    public CurrentUser parseToken(String token) {
        Claims claims = parseClaims(token);
        return currentUserFromClaims(claims);
    }

    /**
     * 校验 Token 是否有效。
     */
    public boolean validateToken(String token) {
        try {
            parseClaims(token);
            return true;
        } catch (JwtAuthException e) {
            return false;
        }
    }

    /**
     * 判断 Token 是否已过期。
     */
    public boolean isTokenExpired(String token) {
        try {
            Claims claims = parseClaims(token);
            Date expiration = claims.getExpiration();
            return expiration == null || expiration.before(new Date());
        } catch (JwtAuthException e) {
            return true;
        }
    }

    /**
     * 获取 Token 过期时间。
     */
    public LocalDateTime getExpiration(String token) {
        Claims claims = parseClaimsAllowExpired(token);
        Date expiration = claims.getExpiration();
        if (expiration == null) {
            return null;
        }
        return LocalDateTime.ofInstant(expiration.toInstant(), ZoneId.systemDefault());
    }

    /**
     * 解析 Claims。
     *
     * Token 过期会抛出 JwtAuthException。
     */
    public Claims parseClaims(String token) {
        if (!StringUtils.hasText(token)) {
            throw new JwtAuthException("Token 不能为空");
        }

        try {
            return buildParser()
                    .parseSignedClaims(token)
                    .getPayload();
        } catch (ExpiredJwtException e) {
            throw new JwtAuthException("Token 已过期", e);
        } catch (JwtException | IllegalArgumentException e) {
            throw new JwtAuthException("Token 无效", e);
        }
    }

    /**
     * 解析 Claims，允许 Token 已过期。
     *
     * 主要用于刷新 Token。
     */
    public Claims parseClaimsAllowExpired(String token) {
        if (!StringUtils.hasText(token)) {
            throw new JwtAuthException("Token 不能为空");
        }

        try {
            return buildParser()
                    .parseSignedClaims(token)
                    .getPayload();
        } catch (ExpiredJwtException e) {
            return e.getClaims();
        } catch (JwtException | IllegalArgumentException e) {
            throw new JwtAuthException("Token 无效", e);
        }
    }

    private JwtToken buildToken(CurrentUser currentUser, Instant issuedAt, Instant expiresAt, Instant refreshExpiresAt) {
        Map<String, Object> claims = new LinkedHashMap<>();
        claims.put(CLAIM_USER_ID, currentUser.getUserId());
        claims.put(CLAIM_USERNAME, currentUser.getUsername());
        claims.put(CLAIM_ROLES, currentUser.getRoles() == null ? new ArrayList<>() : currentUser.getRoles());
        claims.put(CLAIM_REFRESH_EXPIRES_AT, Date.from(refreshExpiresAt));

        String token = Jwts.builder()
                .claims(claims)
                .subject(String.valueOf(currentUser.getUserId()))
                .issuer(properties.getIssuer())
                .issuedAt(Date.from(issuedAt))
                .expiration(Date.from(expiresAt))
                .signWith(secretKey, Jwts.SIG.HS256)
                .compact();

        return new JwtToken()
                .setTokenType(properties.getTokenPrefix())
                .setAccessToken(token)
                .setExpiresAt(LocalDateTime.ofInstant(expiresAt, ZoneId.systemDefault()))
                .setRefreshExpiresAt(LocalDateTime.ofInstant(refreshExpiresAt, ZoneId.systemDefault()));
    }

    private JwtParser buildParser() {
        JwtParserBuilder builder = Jwts.parser()
                .verifyWith(secretKey);

        if (StringUtils.hasText(properties.getIssuer())) {
            builder.requireIssuer(properties.getIssuer());
        }

        return builder.build();
    }

    private CurrentUser currentUserFromClaims(Claims claims) {
        Long userId = getLongValue(claims.get(CLAIM_USER_ID));
        String username = getStringValue(claims.get(CLAIM_USERNAME));
        List<String> roles = getStringListValue(claims.get(CLAIM_ROLES));

        if (userId == null) {
            throw new JwtAuthException("Token 中缺少用户ID");
        }

        return new CurrentUser(userId, username, roles);
    }

    private Long getLongValue(Object value) {
        if (value == null) {
            return null;
        }

        if (value instanceof Number number) {
            return number.longValue();
        }

        if (value instanceof String str && StringUtils.hasText(str)) {
            return Long.parseLong(str);
        }

        return null;
    }

    private String getStringValue(Object value) {
        return value == null ? null : String.valueOf(value);
    }

    @SuppressWarnings("unchecked")
    private List<String> getStringListValue(Object value) {
        List<String> result = new ArrayList<>();

        if (value == null) {
            return result;
        }

        if (value instanceof List<?> list) {
            for (Object item : list) {
                if (item != null) {
                    result.add(String.valueOf(item));
                }
            }
            return result;
        }

        result.add(String.valueOf(value));
        return result;
    }
}
```

---

# 9. JWT HandlerInterceptor

文件路径：

```text
src/main/java/com/example/common/jwt/JwtAuthInterceptor.java
```

```java
package com.example.common.jwt;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class JwtAuthInterceptor implements HandlerInterceptor {

    private final JwtProperties properties;
    private final JwtTokenUtil jwtTokenUtil;

    public JwtAuthInterceptor(JwtProperties properties, JwtTokenUtil jwtTokenUtil) {
        this.properties = properties;
        this.jwtTokenUtil = jwtTokenUtil;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        // 放行 CORS 预检请求
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) {
            return true;
        }

        String token = resolveToken(request);
        if (!StringUtils.hasText(token)) {
            throw new JwtAuthException("请先登录");
        }

        CurrentUser currentUser = jwtTokenUtil.parseToken(token);
        UserContext.set(currentUser);

        return true;
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        UserContext.clear();
    }

    private String resolveToken(HttpServletRequest request) {
        String headerValue = request.getHeader(properties.getHeaderName());
        if (!StringUtils.hasText(headerValue)) {
            return null;
        }

        String prefix = properties.getTokenPrefix();
        if (!StringUtils.hasText(prefix)) {
            return headerValue.trim();
        }

        String expectedPrefix = prefix + " ";
        if (!headerValue.regionMatches(true, 0, expectedPrefix, 0, expectedPrefix.length())) {
            throw new JwtAuthException("Token 格式错误，应为：" + prefix + " <token>");
        }

        return headerValue.substring(expectedPrefix.length()).trim();
    }
}
```

---

# 10. WebMvcConfigurer 注册拦截器并支持白名单

文件路径：

```text
src/main/java/com/example/common/jwt/JwtWebMvcConfigurer.java
```

```java
package com.example.common.jwt;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.util.ArrayList;
import java.util.List;

@Configuration
@EnableConfigurationProperties(JwtProperties.class)
public class JwtWebMvcConfigurer implements WebMvcConfigurer {

    private final JwtProperties properties;
    private final JwtAuthInterceptor jwtAuthInterceptor;

    public JwtWebMvcConfigurer(JwtProperties properties, JwtAuthInterceptor jwtAuthInterceptor) {
        this.properties = properties;
        this.jwtAuthInterceptor = jwtAuthInterceptor;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        List<String> excludePaths = new ArrayList<>();

        // 配置文件白名单
        if (properties.getWhitelist() != null) {
            excludePaths.addAll(properties.getWhitelist());
        }

        // 常用静态资源
        excludePaths.add("/");
        excludePaths.add("/error");
        excludePaths.add("/static/**");
        excludePaths.add("/public/**");
        excludePaths.add("/resources/**");

        registry.addInterceptor(jwtAuthInterceptor)
                .addPathPatterns("/**")
                .excludePathPatterns(excludePaths);
    }
}
```

---

# 11. 统一返回对象

文件路径：

```text
src/main/java/com/example/common/web/ApiResult.java
```

```java
package com.example.common.web;

public class ApiResult<T> {

    private Integer code;

    private String message;

    private T data;

    public ApiResult() {
    }

    public ApiResult(Integer code, String message, T data) {
        this.code = code;
        this.message = message;
        this.data = data;
    }

    public static <T> ApiResult<T> success() {
        return new ApiResult<>(200, "success", null);
    }

    public static <T> ApiResult<T> success(T data) {
        return new ApiResult<>(200, "success", data);
    }

    public static <T> ApiResult<T> fail(Integer code, String message) {
        return new ApiResult<>(code, message, null);
    }

    public Integer getCode() {
        return code;
    }

    public ApiResult<T> setCode(Integer code) {
        this.code = code;
        return this;
    }

    public String getMessage() {
        return message;
    }

    public ApiResult<T> setMessage(String message) {
        this.message = message;
        return this;
    }

    public T getData() {
        return data;
    }

    public ApiResult<T> setData(T data) {
        this.data = data;
        return this;
    }
}
```

---

# 12. 统一异常处理片段

文件路径：

```text
src/main/java/com/example/common/web/GlobalExceptionHandler.java
```

```java
package com.example.common.web;

import com.example.common.jwt.JwtAuthException;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.Map;

@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(JwtAuthException.class)
    public ApiResult<Map<String, Object>> handleJwtAuthException(JwtAuthException e, HttpServletRequest request) {
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("path", request.getRequestURI());
        detail.put("time", LocalDateTime.now());

        return ApiResult.fail(HttpStatus.UNAUTHORIZED.value(), e.getMessage())
                .setData(detail);
    }

    @ExceptionHandler(Exception.class)
    public ApiResult<Map<String, Object>> handleException(Exception e, HttpServletRequest request) {
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("path", request.getRequestURI());
        detail.put("time", LocalDateTime.now());

        return ApiResult.fail(HttpStatus.INTERNAL_SERVER_ERROR.value(), "系统异常")
                .setData(detail);
    }
}
```

---

# 13. 登录接口使用示例

登录成功后生成 Token。

文件路径示例：

```text
src/main/java/com/example/modules/auth/controller/AuthController.java
```

```java
package com.example.modules.auth.controller;

import com.example.common.jwt.JwtToken;
import com.example.common.jwt.JwtTokenUtil;
import com.example.common.web.ApiResult;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/auth")
public class AuthController {

    private final JwtTokenUtil jwtTokenUtil;

    public AuthController(JwtTokenUtil jwtTokenUtil) {
        this.jwtTokenUtil = jwtTokenUtil;
    }

    @PostMapping("/login")
    public ApiResult<JwtToken> login(@RequestBody LoginRequest request) {
        /*
         * 这里写你自己的登录逻辑：
         * 1. 根据 username 查询数据库
         * 2. 校验密码
         * 3. 查询角色权限
         */

        Long userId = 1L;
        String username = request.getUsername();
        List<String> roles = List.of("USER");

        JwtToken token = jwtTokenUtil.generateToken(userId, username, roles);
        return ApiResult.success(token);
    }

    @PostMapping("/refresh")
    public ApiResult<JwtToken> refresh(@RequestHeader("Authorization") String authorization) {
        String token = authorization.replaceFirst("(?i)^Bearer\\s+", "");
        JwtToken newToken = jwtTokenUtil.refreshToken(token);
        return ApiResult.success(newToken);
    }

    public static class LoginRequest {

        private String username;

        private String password;

        public String getUsername() {
            return username;
        }

        public LoginRequest setUsername(String username) {
            this.username = username;
            return this;
        }

        public String getPassword() {
            return password;
        }

        public LoginRequest setPassword(String password) {
            this.password = password;
            return this;
        }
    }
}
```

> 如果 `/auth/refresh` 也需要在 Token 过期后刷新，需要加入白名单，否则过期 Token 会被拦截器提前拦截。

```yaml
app:
  jwt:
    whitelist:
      - /auth/login
      - /auth/register
      - /auth/refresh
```

---

# 14. 业务接口获取当前用户示例

```java
package com.example.modules.user.controller;

import com.example.common.jwt.CurrentUser;
import com.example.common.jwt.UserContext;
import com.example.common.web.ApiResult;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class UserProfileController {

    @GetMapping("/user/profile")
    public ApiResult<CurrentUser> profile() {
        CurrentUser currentUser = UserContext.getRequired();
        return ApiResult.success(currentUser);
    }

    @GetMapping("/user/id")
    public ApiResult<Long> userId() {
        return ApiResult.success(UserContext.getUserId());
    }
}
```

---

# 15. 请求示例

登录：

```http
POST /auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "123456"
}
```

返回：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "tokenType": "Bearer",
    "accessToken": "eyJhbGciOiJIUzI1NiJ9.xxx.xxx",
    "expiresAt": "2026-01-01T12:00:00",
    "refreshExpiresAt": "2026-01-08T10:00:00"
  }
}
```

携带 Token 访问接口：

```http
GET /user/profile
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.xxx.xxx
```

刷新 Token：

```http
POST /auth/refresh
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.xxx.xxx
```
