# Spring Boot 3 + MyBatis-Plus 通用 RBAC 权限模块

下面代码默认包名：

```text
com.example.rbac
```

你可以按需替换为自己的项目包名。

---

# 1. RBAC 表结构 SQL

适用 MySQL 8.x。

```sql
CREATE TABLE sys_user (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(64) NOT NULL COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码密文',
    nickname VARCHAR(64) DEFAULT NULL COMMENT '昵称',
    avatar VARCHAR(255) DEFAULT NULL COMMENT '头像',
    email VARCHAR(128) DEFAULT NULL COMMENT '邮箱',
    phone VARCHAR(32) DEFAULT NULL COMMENT '手机号',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '状态：1启用，0禁用',
    is_super_admin TINYINT NOT NULL DEFAULT 0 COMMENT '是否超级管理员：1是，0否',
    last_login_time DATETIME DEFAULT NULL COMMENT '最后登录时间',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除：1删除，0未删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_user_username (username),
    KEY idx_sys_user_status (status),
    KEY idx_sys_user_deleted (deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统用户表';


CREATE TABLE sys_role (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '角色ID',
    role_code VARCHAR(64) NOT NULL COMMENT '角色编码，如：admin、teacher、student',
    role_name VARCHAR(64) NOT NULL COMMENT '角色名称',
    description VARCHAR(255) DEFAULT NULL COMMENT '角色描述',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '状态：1启用，0禁用',
    sort INT NOT NULL DEFAULT 0 COMMENT '排序',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除：1删除，0未删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_role_code (role_code),
    KEY idx_sys_role_status (status),
    KEY idx_sys_role_deleted (deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统角色表';


CREATE TABLE sys_permission (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '权限ID',
    permission_code VARCHAR(128) NOT NULL COMMENT '权限码，如：user:add、user:delete',
    permission_name VARCHAR(128) NOT NULL COMMENT '权限名称',
    permission_type VARCHAR(32) NOT NULL DEFAULT 'API' COMMENT '权限类型：API、BUTTON、DATA',
    request_method VARCHAR(16) DEFAULT NULL COMMENT '请求方法：GET、POST、PUT、DELETE',
    request_path VARCHAR(255) DEFAULT NULL COMMENT '接口路径',
    description VARCHAR(255) DEFAULT NULL COMMENT '权限描述',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '状态：1启用，0禁用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除：1删除，0未删除',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sys_permission_code (permission_code),
    KEY idx_sys_permission_status (status),
    KEY idx_sys_permission_deleted (deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统权限表';


CREATE TABLE sys_menu (
    id BIGINT NOT NULL AUTO_INCREMENT COMMENT '菜单ID',
    parent_id BIGINT NOT NULL DEFAULT 0 COMMENT '父菜单ID，0表示根菜单',
    menu_name VARCHAR(128) NOT NULL COMMENT '菜单名称',
    menu_type VARCHAR(16) NOT NULL DEFAULT 'MENU' COMMENT '菜单类型：DIR目录、MENU菜单、BUTTON按钮',
    path VARCHAR(255) DEFAULT NULL COMMENT '前端路由路径',
    component VARCHAR(255) DEFAULT NULL COMMENT '前端组件路径',
    redirect VARCHAR(255) DEFAULT NULL COMMENT '重定向地址',
    icon VARCHAR(128) DEFAULT NULL COMMENT '图标',
    permission_code VARCHAR(128) DEFAULT NULL COMMENT '绑定权限码，为空表示登录可见',
    visible TINYINT NOT NULL DEFAULT 1 COMMENT '是否显示：1显示，0隐藏',
    keep_alive TINYINT NOT NULL DEFAULT 0 COMMENT '是否缓存页面：1是，0否',
    sort INT NOT NULL DEFAULT 0 COMMENT '排序',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '状态：1启用，0禁用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    deleted TINYINT NOT NULL DEFAULT 0 COMMENT '逻辑删除：1删除，0未删除',
    PRIMARY KEY (id),
    KEY idx_sys_menu_parent_id (parent_id),
    KEY idx_sys_menu_permission_code (permission_code),
    KEY idx_sys_menu_status (status),
    KEY idx_sys_menu_deleted (deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统菜单表';


CREATE TABLE sys_user_role (
    user_id BIGINT NOT NULL COMMENT '用户ID',
    role_id BIGINT NOT NULL COMMENT '角色ID',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (user_id, role_id),
    KEY idx_sys_user_role_role_id (role_id),
    CONSTRAINT fk_sys_user_role_user FOREIGN KEY (user_id) REFERENCES sys_user (id),
    CONSTRAINT fk_sys_user_role_role FOREIGN KEY (role_id) REFERENCES sys_role (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户角色关联表';


CREATE TABLE sys_role_permission (
    role_id BIGINT NOT NULL COMMENT '角色ID',
    permission_id BIGINT NOT NULL COMMENT '权限ID',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (role_id, permission_id),
    KEY idx_sys_role_permission_permission_id (permission_id),
    CONSTRAINT fk_sys_role_permission_role FOREIGN KEY (role_id) REFERENCES sys_role (id),
    CONSTRAINT fk_sys_role_permission_permission FOREIGN KEY (permission_id) REFERENCES sys_permission (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色权限关联表';
```

---

## 初始化示例数据

```sql
INSERT INTO sys_user
(id, username, password, nickname, status, is_super_admin)
VALUES
(1, 'admin', '$2a$10$replace_with_bcrypt_password', '超级管理员', 1, 1);

INSERT INTO sys_role
(id, role_code, role_name, status, sort)
VALUES
(1, 'admin', '管理员', 1, 1),
(2, 'student', '学生', 1, 2);

INSERT INTO sys_permission
(id, permission_code, permission_name, permission_type, request_method, request_path, status)
VALUES
(1, 'user:list', '用户列表', 'API', 'GET', '/api/users', 1),
(2, 'user:add', '新增用户', 'API', 'POST', '/api/users', 1),
(3, 'user:update', '修改用户', 'API', 'PUT', '/api/users/{id}', 1),
(4, 'user:delete', '删除用户', 'API', 'DELETE', '/api/users/{id}', 1),
(5, 'role:list', '角色列表', 'API', 'GET', '/api/roles', 1),
(6, 'menu:list', '菜单列表', 'API', 'GET', '/api/menus', 1);

INSERT INTO sys_menu
(id, parent_id, menu_name, menu_type, path, component, redirect, icon, permission_code, visible, keep_alive, sort, status)
VALUES
(1, 0, '系统管理', 'DIR', '/system', 'Layout', '/system/user', 'setting', NULL, 1, 0, 1, 1),
(2, 1, '用户管理', 'MENU', '/system/user', 'system/user/index', NULL, 'user', 'user:list', 1, 1, 1, 1),
(3, 1, '角色管理', 'MENU', '/system/role', 'system/role/index', NULL, 'peoples', 'role:list', 1, 1, 2, 1),
(4, 1, '菜单管理', 'MENU', '/system/menu', 'system/menu/index', NULL, 'tree', 'menu:list', 1, 1, 3, 1);

INSERT INTO sys_user_role(user_id, role_id) VALUES (1, 1);

INSERT INTO sys_role_permission(role_id, permission_id)
VALUES
(1, 1),
(1, 2),
(1, 3),
(1, 4),
(1, 5),
(1, 6);
```

---

# 2. 权限注解 `@RequirePermission`

```java
package com.example.rbac.annotation;

import com.example.rbac.enums.PermissionLogical;

import java.lang.annotation.*;

/**
 * 权限校验注解。
 *
 * 示例：
 * @RequirePermission("user:add")
 * @RequirePermission(value = {"user:add", "user:update"}, logical = PermissionLogical.ANY)
 */
@Target({ElementType.METHOD, ElementType.TYPE})
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface RequirePermission {

    /**
     * 需要的权限码。
     */
    String[] value();

    /**
     * 多权限之间的逻辑关系。
     */
    PermissionLogical logical() default PermissionLogical.ALL;

    /**
     * 无权限时提示信息。
     */
    String message() default "无操作权限";
}
```

```java
package com.example.rbac.enums;

public enum PermissionLogical {

    /**
     * 必须拥有全部权限。
     */
    ALL,

    /**
     * 拥有任意一个权限即可。
     */
    ANY
}
```

---

# 3. 权限异常

```java
package com.example.rbac.exception;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;

@ResponseStatus(HttpStatus.UNAUTHORIZED)
public class NotLoginException extends RuntimeException {

    public NotLoginException() {
        super("用户未登录");
    }

    public NotLoginException(String message) {
        super(message);
    }
}
```

```java
package com.example.rbac.exception;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;

@ResponseStatus(HttpStatus.FORBIDDEN)
public class PermissionDeniedException extends RuntimeException {

    public PermissionDeniedException() {
        super("无操作权限");
    }

    public PermissionDeniedException(String message) {
        super(message);
    }
}
```

---

# 4. 当前登录用户解析器

实际项目中通常由 JWT、Session、Spring Security 获取当前用户。为了模块可直接复制使用，这里提供一个默认实现：从请求头 `X-User-Id` 读取用户 ID。

如果你已经有登录模块，只需要实现 `CurrentUserProvider` 替换默认实现即可。

```java
package com.example.rbac.security;

public interface CurrentUserProvider {

    /**
     * 获取当前登录用户ID。
     *
     * @return 当前用户ID，未登录返回 null
     */
    Long getCurrentUserId();
}
```

```java
package com.example.rbac.security;

import jakarta.servlet.http.HttpServletRequest;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

@Component
public class HeaderCurrentUserProvider implements CurrentUserProvider {

    private final HttpServletRequest request;

    public HeaderCurrentUserProvider(HttpServletRequest request) {
        this.request = request;
    }

    @Override
    public Long getCurrentUserId() {
        String userId = request.getHeader("X-User-Id");
        if (!StringUtils.hasText(userId)) {
            return null;
        }
        return Long.valueOf(userId);
    }
}
```

---

# 5. 权限 AOP 切面

```java
package com.example.rbac.aspect;

import com.example.rbac.annotation.RequirePermission;
import com.example.rbac.enums.PermissionLogical;
import com.example.rbac.exception.NotLoginException;
import com.example.rbac.exception.PermissionDeniedException;
import com.example.rbac.security.CurrentUserProvider;
import com.example.rbac.service.PermissionService;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.reflect.MethodSignature;
import org.springframework.core.annotation.AnnotationUtils;
import org.springframework.stereotype.Component;
import org.springframework.util.CollectionUtils;

import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.List;

@Aspect
@Component
public class RequirePermissionAspect {

    private final PermissionService permissionService;
    private final CurrentUserProvider currentUserProvider;

    public RequirePermissionAspect(
            PermissionService permissionService,
            CurrentUserProvider currentUserProvider
    ) {
        this.permissionService = permissionService;
        this.currentUserProvider = currentUserProvider;
    }

    @Around("@annotation(com.example.rbac.annotation.RequirePermission) || @within(com.example.rbac.annotation.RequirePermission)")
    public Object checkPermission(ProceedingJoinPoint joinPoint) throws Throwable {
        RequirePermission requirePermission = getRequirePermission(joinPoint);

        if (requirePermission == null) {
            return joinPoint.proceed();
        }

        List<String> requiredCodes = Arrays.stream(requirePermission.value())
                .filter(code -> code != null && !code.isBlank())
                .distinct()
                .toList();

        if (CollectionUtils.isEmpty(requiredCodes)) {
            return joinPoint.proceed();
        }

        Long userId = currentUserProvider.getCurrentUserId();
        if (userId == null) {
            throw new NotLoginException();
        }

        boolean allowed;
        if (requirePermission.logical() == PermissionLogical.ALL) {
            allowed = permissionService.hasAllPermissions(userId, requiredCodes);
        } else {
            allowed = permissionService.hasAnyPermission(userId, requiredCodes);
        }

        if (!allowed) {
            throw new PermissionDeniedException(requirePermission.message());
        }

        return joinPoint.proceed();
    }

    private RequirePermission getRequirePermission(ProceedingJoinPoint joinPoint) {
        MethodSignature signature = (MethodSignature) joinPoint.getSignature();
        Method method = signature.getMethod();

        RequirePermission methodAnnotation = AnnotationUtils.findAnnotation(method, RequirePermission.class);
        if (methodAnnotation != null) {
            return methodAnnotation;
        }

        Class<?> targetClass = joinPoint.getTarget().getClass();
        return AnnotationUtils.findAnnotation(targetClass, RequirePermission.class);
    }
}
```

---

# 6. 实体类

## SysUser

```java
package com.example.rbac.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("sys_user")
public class SysUser {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String username;

    private String password;

    private String nickname;

    private String avatar;

    private String email;

    private String phone;

    private Integer status;

    private Integer isSuperAdmin;

    private LocalDateTime lastLoginTime;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;

    @TableLogic
    private Integer deleted;
}
```

## SysRole

```java
package com.example.rbac.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("sys_role")
public class SysRole {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String roleCode;

    private String roleName;

    private String description;

    private Integer status;

    private Integer sort;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;

    @TableLogic
    private Integer deleted;
}
```

## SysPermission

```java
package com.example.rbac.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("sys_permission")
public class SysPermission {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String permissionCode;

    private String permissionName;

    private String permissionType;

    private String requestMethod;

    private String requestPath;

    private String description;

    private Integer status;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;

    @TableLogic
    private Integer deleted;
}
```

## SysMenu

```java
package com.example.rbac.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("sys_menu")
public class SysMenu {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long parentId;

    private String menuName;

    private String menuType;

    private String path;

    private String component;

    private String redirect;

    private String icon;

    private String permissionCode;

    private Integer visible;

    private Integer keepAlive;

    private Integer sort;

    private Integer status;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;

    @TableLogic
    private Integer deleted;
}
```

---

# 7. Mapper

## SysUserMapper

```java
package com.example.rbac.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.example.rbac.entity.SysUser;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface SysUserMapper extends BaseMapper<SysUser> {
}
```

## SysPermissionMapper

```java
package com.example.rbac.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.example.rbac.entity.SysPermission;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

import java.util.List;

@Mapper
public interface SysPermissionMapper extends BaseMapper<SysPermission> {

    @Select("""
            SELECT DISTINCT p.permission_code
            FROM sys_user_role ur
            INNER JOIN sys_role r
                ON r.id = ur.role_id
                AND r.status = 1
                AND r.deleted = 0
            INNER JOIN sys_role_permission rp
                ON rp.role_id = r.id
            INNER JOIN sys_permission p
                ON p.id = rp.permission_id
                AND p.status = 1
                AND p.deleted = 0
            WHERE ur.user_id = #{userId}
            """)
    List<String> selectPermissionCodesByUserId(Long userId);

    @Select("""
            SELECT p.permission_code
            FROM sys_permission p
            WHERE p.status = 1
              AND p.deleted = 0
            """)
    List<String> selectAllEnabledPermissionCodes();
}
```

## SysMenuMapper

```java
package com.example.rbac.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.example.rbac.entity.SysMenu;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Select;

import java.util.List;

@Mapper
public interface SysMenuMapper extends BaseMapper<SysMenu> {

    @Select("""
            SELECT
                id,
                parent_id,
                menu_name,
                menu_type,
                path,
                component,
                redirect,
                icon,
                permission_code,
                visible,
                keep_alive,
                sort,
                status,
                create_time,
                update_time,
                deleted
            FROM sys_menu
            WHERE status = 1
              AND deleted = 0
            ORDER BY sort ASC, id ASC
            """)
    List<SysMenu> selectEnabledMenus();
}
```

---

# 8. 前端动态菜单 VO

适配 Vue / React 常用动态路由格式。

```java
package com.example.rbac.vo;

import lombok.Data;

import java.util.ArrayList;
import java.util.List;

@Data
public class MenuVO {

    private Long id;

    private Long parentId;

    private String name;

    private String title;

    private String menuType;

    private String path;

    private String component;

    private String redirect;

    private String icon;

    private String permissionCode;

    private Integer visible;

    private Integer keepAlive;

    private Integer sort;

    private Meta meta;

    private List<MenuVO> children = new ArrayList<>();

    @Data
    public static class Meta {

        private String title;

        private String icon;

        private Boolean keepAlive;

        private String permissionCode;
    }
}
```

---

# 9. PermissionService 接口

```java
package com.example.rbac.service;

import com.example.rbac.vo.MenuVO;

import java.util.Collection;
import java.util.List;
import java.util.Set;

public interface PermissionService {

    /**
     * 获取用户权限码集合。
     */
    Set<String> getUserPermissionCodes(Long userId);

    /**
     * 判断用户是否拥有指定权限。
     */
    boolean hasPermission(Long userId, String permissionCode);

    /**
     * 判断用户是否拥有全部权限。
     */
    boolean hasAllPermissions(Long userId, Collection<String> permissionCodes);

    /**
     * 判断用户是否拥有任意权限。
     */
    boolean hasAnyPermission(Long userId, Collection<String> permissionCodes);

    /**
     * 获取用户动态菜单树。
     */
    List<MenuVO> listUserMenus(Long userId);

    /**
     * 清理指定用户权限缓存。
     */
    void evictUserPermissionCache(Long userId);

    /**
     * 清理全部权限缓存。
     */
    void evictAllPermissionCache();
}
```

---

# 10. PermissionService 核心实现

支持：

- 加载用户权限码
- 超级管理员自动拥有全部权限
- 本地缓存权限码
- 校验单个权限
- 校验全部权限
- 校验任意权限
- 根据权限生成前端动态菜单树

```java
package com.example.rbac.service.impl;

import com.example.rbac.entity.SysMenu;
import com.example.rbac.entity.SysUser;
import com.example.rbac.mapper.SysMenuMapper;
import com.example.rbac.mapper.SysPermissionMapper;
import com.example.rbac.mapper.SysUserMapper;
import com.example.rbac.service.PermissionService;
import com.example.rbac.vo.MenuVO;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.util.CollectionUtils;
import org.springframework.util.StringUtils;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class PermissionServiceImpl implements PermissionService {

    private static final Long ROOT_PARENT_ID = 0L;

    /**
     * 只给前端返回目录和菜单，不返回按钮。
     */
    private static final Set<String> FRONT_MENU_TYPES = Set.of("DIR", "MENU");

    private final SysUserMapper sysUserMapper;
    private final SysPermissionMapper sysPermissionMapper;
    private final SysMenuMapper sysMenuMapper;

    private final Map<Long, CacheItem<Set<String>>> permissionCache = new ConcurrentHashMap<>();

    @Value("${rbac.permission-cache-ttl-seconds:600}")
    private long permissionCacheTtlSeconds;

    public PermissionServiceImpl(
            SysUserMapper sysUserMapper,
            SysPermissionMapper sysPermissionMapper,
            SysMenuMapper sysMenuMapper
    ) {
        this.sysUserMapper = sysUserMapper;
        this.sysPermissionMapper = sysPermissionMapper;
        this.sysMenuMapper = sysMenuMapper;
    }

    @Override
    public Set<String> getUserPermissionCodes(Long userId) {
        if (userId == null) {
            return Collections.emptySet();
        }

        CacheItem<Set<String>> cacheItem = permissionCache.get(userId);
        if (cacheItem != null && !cacheItem.isExpired()) {
            return cacheItem.getData();
        }

        Set<String> permissionCodes = loadUserPermissionCodesFromDatabase(userId);

        permissionCache.put(
                userId,
                new CacheItem<>(
                        permissionCodes,
                        LocalDateTime.now().plus(Duration.ofSeconds(permissionCacheTtlSeconds))
                )
        );

        return permissionCodes;
    }

    @Override
    public boolean hasPermission(Long userId, String permissionCode) {
        if (userId == null || !StringUtils.hasText(permissionCode)) {
            return false;
        }

        return getUserPermissionCodes(userId).contains(permissionCode);
    }

    @Override
    public boolean hasAllPermissions(Long userId, Collection<String> permissionCodes) {
        if (userId == null || CollectionUtils.isEmpty(permissionCodes)) {
            return false;
        }

        Set<String> userPermissionCodes = getUserPermissionCodes(userId);

        for (String permissionCode : permissionCodes) {
            if (!StringUtils.hasText(permissionCode)) {
                continue;
            }
            if (!userPermissionCodes.contains(permissionCode)) {
                return false;
            }
        }

        return true;
    }

    @Override
    public boolean hasAnyPermission(Long userId, Collection<String> permissionCodes) {
        if (userId == null || CollectionUtils.isEmpty(permissionCodes)) {
            return false;
        }

        Set<String> userPermissionCodes = getUserPermissionCodes(userId);

        for (String permissionCode : permissionCodes) {
            if (!StringUtils.hasText(permissionCode)) {
                continue;
            }
            if (userPermissionCodes.contains(permissionCode)) {
                return true;
            }
        }

        return false;
    }

    @Override
    public List<MenuVO> listUserMenus(Long userId) {
        Set<String> userPermissionCodes = getUserPermissionCodes(userId);

        List<SysMenu> menus = sysMenuMapper.selectEnabledMenus();

        List<MenuVO> allowedMenus = menus.stream()
                .filter(menu -> FRONT_MENU_TYPES.contains(menu.getMenuType()))
                .filter(menu -> Objects.equals(menu.getVisible(), 1))
                .filter(menu -> isMenuAllowed(menu, userPermissionCodes))
                .map(this::toMenuVO)
                .toList();

        return buildMenuTree(allowedMenus);
    }

    @Override
    public void evictUserPermissionCache(Long userId) {
        if (userId != null) {
            permissionCache.remove(userId);
        }
    }

    @Override
    public void evictAllPermissionCache() {
        permissionCache.clear();
    }

    private Set<String> loadUserPermissionCodesFromDatabase(Long userId) {
        SysUser user = sysUserMapper.selectById(userId);

        if (user == null) {
            return Collections.emptySet();
        }

        if (!Objects.equals(user.getStatus(), 1)) {
            return Collections.emptySet();
        }

        if (Objects.equals(user.getIsSuperAdmin(), 1)) {
            return new HashSet<>(sysPermissionMapper.selectAllEnabledPermissionCodes());
        }

        return new HashSet<>(sysPermissionMapper.selectPermissionCodesByUserId(userId));
    }

    private boolean isMenuAllowed(SysMenu menu, Set<String> userPermissionCodes) {
        String permissionCode = menu.getPermissionCode();

        /**
         * 菜单没有绑定权限码，则登录用户可见。
         * 例如：工作台、首页、个人中心、系统管理目录。
         */
        if (!StringUtils.hasText(permissionCode)) {
            return true;
        }

        return userPermissionCodes.contains(permissionCode);
    }

    private MenuVO toMenuVO(SysMenu menu) {
        MenuVO vo = new MenuVO();

        vo.setId(menu.getId());
        vo.setParentId(menu.getParentId());
        vo.setName(buildRouteName(menu));
        vo.setTitle(menu.getMenuName());
        vo.setMenuType(menu.getMenuType());
        vo.setPath(menu.getPath());
        vo.setComponent(menu.getComponent());
        vo.setRedirect(menu.getRedirect());
        vo.setIcon(menu.getIcon());
        vo.setPermissionCode(menu.getPermissionCode());
        vo.setVisible(menu.getVisible());
        vo.setKeepAlive(menu.getKeepAlive());
        vo.setSort(menu.getSort());

        MenuVO.Meta meta = new MenuVO.Meta();
        meta.setTitle(menu.getMenuName());
        meta.setIcon(menu.getIcon());
        meta.setKeepAlive(Objects.equals(menu.getKeepAlive(), 1));
        meta.setPermissionCode(menu.getPermissionCode());

        vo.setMeta(meta);

        return vo;
    }

    private String buildRouteName(SysMenu menu) {
        if (!StringUtils.hasText(menu.getPath())) {
            return "menu_" + menu.getId();
        }

        String path = menu.getPath()
                .replace("/", "_")
                .replace("-", "_");

        while (path.startsWith("_")) {
            path = path.substring(1);
        }

        if (!StringUtils.hasText(path)) {
            return "menu_" + menu.getId();
        }

        return path;
    }

    private List<MenuVO> buildMenuTree(List<MenuVO> menus) {
        Map<Long, MenuVO> menuMap = new LinkedHashMap<>();

        for (MenuVO menu : menus) {
            menuMap.put(menu.getId(), menu);
        }

        List<MenuVO> roots = new ArrayList<>();

        for (MenuVO menu : menus) {
            Long parentId = menu.getParentId();

            if (Objects.equals(parentId, ROOT_PARENT_ID) || !menuMap.containsKey(parentId)) {
                roots.add(menu);
            } else {
                MenuVO parent = menuMap.get(parentId);
                parent.getChildren().add(menu);
            }
        }

        sortMenuTree(roots);

        return roots;
    }

    private void sortMenuTree(List<MenuVO> menus) {
        if (menus == null) {
            return;
        }

        menus.sort(Comparator
                .comparing(MenuVO::getSort, Comparator.nullsLast(Integer::compareTo))
                .thenComparing(MenuVO::getId));

        for (MenuVO menu : menus) {
            sortMenuTree(menu.getChildren());
        }
    }

    private static class CacheItem<T> {

        private final T data;

        private final LocalDateTime expireTime;

        private CacheItem(T data, LocalDateTime expireTime) {
            this.data = data;
            this.expireTime = expireTime;
        }

        public T getData() {
            return data;
        }

        public boolean isExpired() {
            return LocalDateTime.now().isAfter(expireTime);
        }
    }
}
```

---

# 11. 动态菜单接口

```java
package com.example.rbac.controller;

import com.example.rbac.exception.NotLoginException;
import com.example.rbac.security.CurrentUserProvider;
import com.example.rbac.service.PermissionService;
import com.example.rbac.vo.MenuVO;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 前端动态菜单接口。
 */
@RestController
public class UserMenuController {

    private final PermissionService permissionService;
    private final CurrentUserProvider currentUserProvider;

    public UserMenuController(
            PermissionService permissionService,
            CurrentUserProvider currentUserProvider
    ) {
        this.permissionService = permissionService;
        this.currentUserProvider = currentUserProvider;
    }

    @GetMapping("/api/me/menus")
    public List<MenuVO> listCurrentUserMenus() {
        Long userId = currentUserProvider.getCurrentUserId();
        if (userId == null) {
            throw new NotLoginException();
        }

        return permissionService.listUserMenus(userId);
    }
}
```

---

# 12. 权限注解使用示例

```java
package com.example.rbac.demo;

import com.example.rbac.annotation.RequirePermission;
import com.example.rbac.enums.PermissionLogical;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/users")
public class UserController {

    @GetMapping
    @RequirePermission("user:list")
    public String list() {
        return "用户列表";
    }

    @PostMapping
    @RequirePermission("user:add")
    public String add() {
        return "新增用户";
    }

    @PutMapping("/{id}")
    @RequirePermission("user:update")
    public String update(@PathVariable Long id) {
        return "修改用户：" + id;
    }

    @DeleteMapping("/{id}")
    @RequirePermission("user:delete")
    public String delete(@PathVariable Long id) {
        return "删除用户：" + id;
    }

    @PostMapping("/save")
    @RequirePermission(
            value = {"user:add", "user:update"},
            logical = PermissionLogical.ANY,
            message = "需要新增用户或修改用户权限"
    )
    public String save() {
        return "新增或修改用户";
    }
}
```

---

# 13. 权限缓存清理接口示例

当你修改了用户角色、角色权限之后，需要清理缓存。

```java
package com.example.rbac.controller;

import com.example.rbac.annotation.RequirePermission;
import com.example.rbac.service.PermissionService;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/rbac/cache")
public class RbacCacheController {

    private final PermissionService permissionService;

    public RbacCacheController(PermissionService permissionService) {
        this.permissionService = permissionService;
    }

    @DeleteMapping("/users/{userId}/permissions")
    @RequirePermission("rbac:cache:clear")
    public String evictUserPermissionCache(@PathVariable Long userId) {
        permissionService.evictUserPermissionCache(userId);
        return "已清理用户权限缓存";
    }

    @DeleteMapping("/permissions")
    @RequirePermission("rbac:cache:clear")
    public String evictAllPermissionCache() {
        permissionService.evictAllPermissionCache();
        return "已清理全部权限缓存";
    }
}
```

---

# 14. MyBatis-Plus 配置建议

```yaml
mybatis-plus:
  configuration:
    map-underscore-to-camel-case: true
  global-config:
    db-config:
      logic-delete-field: deleted
      logic-delete-value: 1
      logic-not-delete-value: 0

rbac:
  permission-cache-ttl-seconds: 600
```

---

# 15. 启动类扫描 Mapper

```java
package com.example;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@MapperScan("com.example.rbac.mapper")
@SpringBootApplication
public class Application {

    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }
}
```

---

# 16. 前端菜单返回示例

请求：

```http
GET /api/me/menus
X-User-Id: 1
```

返回：

```json
[
  {
    "id": 1,
    "parentId": 0,
    "name": "system",
    "title": "系统管理",
    "menuType": "DIR",
    "path": "/system",
    "component": "Layout",
    "redirect": "/system/user",
    "icon": "setting",
    "permissionCode": null,
    "visible": 1,
    "keepAlive": 0,
    "sort": 1,
    "meta": {
      "title": "系统管理",
      "icon": "setting",
      "keepAlive": false,
      "permissionCode": null
    },
    "children": [
      {
        "id": 2,
        "parentId": 1,
        "name": "system_user",
        "title": "用户管理",
        "menuType": "MENU",
        "path": "/system/user",
        "component": "system/user/index",
        "redirect": null,
        "icon": "user",
        "permissionCode": "user:list",
        "visible": 1,
        "keepAlive": 1,
        "sort": 1,
        "meta": {
          "title": "用户管理",
          "icon": "user",
          "keepAlive": true,
          "permissionCode": "user:list"
        },
        "children": []
      }
    ]
  }
]
```

这个模块可以直接用于：

- 后端接口权限控制
- 前端按钮权限控制
- 前端动态菜单渲染
- 用户角色权限缓存管理
- 本科毕设后台管理系统通用 RBAC 权限模块 reuse
