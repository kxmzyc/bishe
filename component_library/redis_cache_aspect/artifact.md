# Spring Boot 3 轻量级 Redis 分布式缓存切面

下面组件可直接复制到 Spring Boot 3 项目中使用，基于：

- `@CacheResult` 自定义注解
- Spring AOP 方法拦截
- `StringRedisTemplate` 存取 JSON
- SpEL 动态构建缓存 key
- Redis 缓存空值，防止缓存穿透

---

## 1. `pom.xml` 依赖片段

```xml
<dependencies>
    <!-- Spring AOP -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-aop</artifactId>
    </dependency>

    <!-- Redis -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-redis</artifactId>
    </dependency>

    <!-- Jackson Java 8 Time 支持，Spring Boot Web 项目通常已间接包含 -->
    <dependency>
        <groupId>com.fasterxml.jackson.datatype</groupId>
        <artifactId>jackson-datatype-jsr310</artifactId>
    </dependency>

    <!-- Redis Lettuce 连接池，可选但推荐 -->
    <dependency>
        <groupId>org.apache.commons</groupId>
        <artifactId>commons-pool2</artifactId>
    </dependency>
</dependencies>

<build>
    <plugins>
        <!-- 支持 SpEL 使用方法参数名，例如 #userId、#dto.id -->
        <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-compiler-plugin</artifactId>
            <configuration>
                <parameters>true</parameters>
                <source>17</source>
                <target>17</target>
            </configuration>
        </plugin>
    </plugins>
</build>
```

---

## 2. Redis 配置

### `application.yml`

```yaml
spring:
  data:
    redis:
      host: localhost
      port: 6379
      database: 0
      timeout: 3s
      lettuce:
        pool:
          max-active: 16
          max-idle: 8
          min-idle: 2
          max-wait: 3s
```

---

## 3. Redis 与 JSON 序列化配置

> 使用 `StringRedisTemplate` 存取字符串 JSON，避免 RedisTemplate 默认 JDK 序列化带来的可读性和兼容性问题。

```java
package com.example.common.cache.config;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.serializer.StringRedisSerializer;

@Configuration
public class RedisCacheConfig {

    @Bean
    public StringRedisTemplate stringRedisTemplate(RedisConnectionFactory connectionFactory) {
        StringRedisTemplate template = new StringRedisTemplate();
        template.setConnectionFactory(connectionFactory);

        StringRedisSerializer stringSerializer = new StringRedisSerializer();

        template.setKeySerializer(stringSerializer);
        template.setValueSerializer(stringSerializer);
        template.setHashKeySerializer(stringSerializer);
        template.setHashValueSerializer(stringSerializer);

        template.afterPropertiesSet();
        return template;
    }

    @Bean("cacheObjectMapper")
    public ObjectMapper cacheObjectMapper() {
        ObjectMapper objectMapper = new ObjectMapper();

        objectMapper.registerModule(new JavaTimeModule());

        objectMapper.disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
        objectMapper.disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

        return objectMapper;
    }
}
```

---

## 4. 自定义注解 `@CacheResult`

```java
package com.example.common.cache.annotation;

import java.lang.annotation.Documented;
import java.lang.annotation.Retention;
import java.lang.annotation.Target;
import java.util.concurrent.TimeUnit;

import static java.lang.annotation.ElementType.METHOD;
import static java.lang.annotation.RetentionPolicy.RUNTIME;

@Documented
@Target(METHOD)
@Retention(RUNTIME)
public @interface CacheResult {

    /**
     * SpEL 表达式，用于生成缓存 key。
     *
     * 示例：
     * key = "#id"
     * key = "#userId + ':' + #type"
     * key = "#query.keyword + ':' + #query.pageNo"
     *
     * 支持：
     * #p0、#p1
     * #a0、#a1
     * #参数名
     */
    String key() default "";

    /**
     * Redis key 前缀。
     */
    String prefix() default "cache";

    /**
     * 过期时间。
     *
     * expire <= 0 表示不设置过期时间。
     */
    long expire() default 30;

    /**
     * 过期时间单位。
     */
    TimeUnit timeUnit() default TimeUnit.MINUTES;
}
```

---

## 5. 分布式缓存切面

### 空值缓存策略说明

本组件采用 **空值哨兵策略**：

- 当目标方法返回 `null` 时，不是不缓存，而是向 Redis 写入固定字符串：

```text
__CACHE_NULL_VALUE__
```

- 再次访问时，如果命中该哨兵值，直接返回 `null`
- 这样可以防止热点不存在数据反复打到数据库，缓解缓存穿透
- 空值缓存使用注解中配置的相同过期时间
- 如果不想长期缓存空值，建议给此类接口设置较短过期时间，例如 `expire = 30, timeUnit = TimeUnit.SECONDS`

---

### `CacheResultAspect.java`

```java
package com.example.common.cache.aspect;

import com.example.common.cache.annotation.CacheResult;
import com.fasterxml.jackson.databind.JavaType;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.reflect.MethodSignature;
import org.springframework.aop.support.AopUtils;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.BridgeMethodResolver;
import org.springframework.core.DefaultParameterNameDiscoverer;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.expression.EvaluationContext;
import org.springframework.expression.ExpressionParser;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.lang.Nullable;
import org.springframework.stereotype.Component;
import org.springframework.util.DigestUtils;
import org.springframework.util.StringUtils;
import org.springframework.context.expression.MethodBasedEvaluationContext;

import java.lang.reflect.Method;
import java.lang.reflect.Type;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.TimeUnit;

@Aspect
@Component
@Order(Ordered.LOWEST_PRECEDENCE - 100)
public class CacheResultAspect {

    private static final String NULL_VALUE = "__CACHE_NULL_VALUE__";

    private final StringRedisTemplate stringRedisTemplate;
    private final ObjectMapper objectMapper;
    private final ExpressionParser expressionParser = new SpelExpressionParser();
    private final DefaultParameterNameDiscoverer parameterNameDiscoverer =
            new DefaultParameterNameDiscoverer();

    public CacheResultAspect(
            StringRedisTemplate stringRedisTemplate,
            @Qualifier("cacheObjectMapper") ObjectMapper objectMapper
    ) {
        this.stringRedisTemplate = stringRedisTemplate;
        this.objectMapper = objectMapper;
    }

    @Around("@annotation(cacheResult)")
    public Object around(ProceedingJoinPoint joinPoint, CacheResult cacheResult) throws Throwable {
        Method method = getSpecificMethod(joinPoint);

        if (Void.TYPE.equals(method.getReturnType())) {
            return joinPoint.proceed();
        }

        String redisKey = buildRedisKey(joinPoint, method, cacheResult);

        String cachedValue = safeGet(redisKey);

        if (cachedValue != null) {
            if (NULL_VALUE.equals(cachedValue)) {
                return null;
            }

            try {
                return deserialize(cachedValue, method.getGenericReturnType());
            } catch (Exception ex) {
                safeDelete(redisKey);
            }
        }

        Object result = joinPoint.proceed();

        if (result == null) {
            safeSet(redisKey, NULL_VALUE, cacheResult.expire(), cacheResult.timeUnit());
            return null;
        }

        try {
            String json = objectMapper.writeValueAsString(result);
            safeSet(redisKey, json, cacheResult.expire(), cacheResult.timeUnit());
        } catch (Exception ignored) {
            // 序列化失败时不影响业务返回
        }

        return result;
    }

    private Method getSpecificMethod(ProceedingJoinPoint joinPoint) {
        MethodSignature signature = (MethodSignature) joinPoint.getSignature();
        Method method = signature.getMethod();

        Class<?> targetClass = joinPoint.getTarget() != null
                ? joinPoint.getTarget().getClass()
                : signature.getDeclaringType();

        Method specificMethod = AopUtils.getMostSpecificMethod(method, targetClass);
        return BridgeMethodResolver.findBridgedMethod(specificMethod);
    }

    private String buildRedisKey(
            ProceedingJoinPoint joinPoint,
            Method method,
            CacheResult cacheResult
    ) {
        String prefix = StringUtils.hasText(cacheResult.prefix())
                ? cacheResult.prefix().trim()
                : "cache";

        String keyExpression = cacheResult.key();

        String keyPart;

        if (StringUtils.hasText(keyExpression)) {
            keyPart = parseSpelKey(joinPoint, method, keyExpression);
        } else {
            keyPart = buildDefaultKey(joinPoint, method);
        }

        return prefix + ":" + keyPart;
    }

    private String parseSpelKey(
            ProceedingJoinPoint joinPoint,
            Method method,
            String keyExpression
    ) {
        Object target = joinPoint.getTarget();
        Object[] args = joinPoint.getArgs();

        EvaluationContext context = new MethodBasedEvaluationContext(
                target,
                method,
                args,
                parameterNameDiscoverer
        );

        context.setVariable("target", target);
        context.setVariable("methodName", method.getName());
        context.setVariable("args", args);

        Object value = expressionParser.parseExpression(keyExpression).getValue(context);

        return stringifyKey(value);
    }

    private String buildDefaultKey(ProceedingJoinPoint joinPoint, Method method) {
        String argsJson;

        try {
            argsJson = objectMapper.writeValueAsString(joinPoint.getArgs());
        } catch (Exception ex) {
            argsJson = String.valueOf(joinPoint.getArgs());
        }

        String rawKey = method.getDeclaringClass().getName()
                + "#"
                + method.getName()
                + ":"
                + argsJson;

        return method.getName() + ":" + md5(rawKey);
    }

    private String stringifyKey(@Nullable Object value) {
        if (value == null) {
            return "null";
        }

        if (value instanceof CharSequence
                || value instanceof Number
                || value instanceof Boolean
                || value instanceof Enum<?>) {
            return value.toString();
        }

        try {
            String json = objectMapper.writeValueAsString(value);
            return md5(json);
        } catch (Exception ex) {
            return md5(String.valueOf(value));
        }
    }

    private Object deserialize(String json, Type returnType) throws Exception {
        JavaType javaType = objectMapper.getTypeFactory().constructType(returnType);
        return objectMapper.readValue(json, javaType);
    }

    private String md5(String raw) {
        return DigestUtils.md5DigestAsHex(raw.getBytes(StandardCharsets.UTF_8));
    }

    @Nullable
    private String safeGet(String key) {
        try {
            return stringRedisTemplate.opsForValue().get(key);
        } catch (Exception ex) {
            return null;
        }
    }

    private void safeSet(String key, String value, long expire, TimeUnit timeUnit) {
        try {
            if (expire > 0) {
                stringRedisTemplate.opsForValue().set(key, value, expire, timeUnit);
            } else {
                stringRedisTemplate.opsForValue().set(key, value);
            }
        } catch (Exception ignored) {
            // Redis 写入失败不影响主流程
        }
    }

    private void safeDelete(String key) {
        try {
            stringRedisTemplate.delete(key);
        } catch (Exception ignored) {
            // Redis 删除失败不影响主流程
        }
    }
}
```

---

## 6. 使用示例

```java
package com.example.module.user.service;

import com.example.common.cache.annotation.CacheResult;
import com.example.module.user.dto.UserDetailDTO;
import org.springframework.stereotype.Service;

import java.util.concurrent.TimeUnit;

@Service
public class UserService {

    @CacheResult(
            prefix = "user:detail",
            key = "#userId",
            expire = 10,
            timeUnit = TimeUnit.MINUTES
    )
    public UserDetailDTO getUserDetail(Long userId) {
        // 查询数据库或远程接口
        return queryUserDetailFromDatabase(userId);
    }

    @CacheResult(
            prefix = "user:list",
            key = "#status + ':' + #pageNo + ':' + #pageSize",
            expire = 1,
            timeUnit = TimeUnit.MINUTES
    )
    public Object listUsers(Integer status, Integer pageNo, Integer pageSize) {
        return queryUserListFromDatabase(status, pageNo, pageSize);
    }

    private UserDetailDTO queryUserDetailFromDatabase(Long userId) {
        return null;
    }

    private Object queryUserListFromDatabase(Integer status, Integer pageNo, Integer pageSize) {
        return null;
    }
}
```

---

## 7. Redis Key 示例

```java
@CacheResult(prefix = "user:detail", key = "#userId")
```

当：

```java
getUserDetail(1001L)
```

最终 Redis key 为：

```text
user:detail:1001
```

---

```java
@CacheResult(prefix = "order:detail", key = "#userId + ':' + #orderId")
```

最终 Redis key 示例：

```text
order:detail:1001:90001
```

---

## 8. 注意事项

1. 同类内部方法调用不会触发 Spring AOP，例如：

```java
this.getUserDetail(1L);
```

不会走缓存切面。

2. 建议缓存方法返回 DTO、VO、基本类型、集合类型，不建议直接返回实体懒加载对象。

3. 方法参数名 SpEL，例如 `#userId`，需要 Maven 编译参数：

```xml
<parameters>true</parameters>
```

4. 空值缓存已启用，适合防止缓存穿透；对于可能快速创建的数据，建议设置较短过期时间。
