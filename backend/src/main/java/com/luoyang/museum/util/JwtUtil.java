package com.luoyang.museum.util;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.util.Date;

/**
 * JWT 工具类。
 * 令牌里只放"用户 ID""用户名""角色"这类非敏感信息，
 * 因为 JWT 的载荷只是 Base64 编码，任何人拿到都能解开看。
 */
@Component
public class JwtUtil {

    /** 密钥放在 application-local.yml，不进代码仓库 */
    @Value("${app.jwt.secret}")
    private String secret;

    @Value("${app.jwt.expire-minutes:720}")
    private long expireMinutes;

    public String generate(Long adminId, String username) {
        return generate(adminId, username, "admin");
    }

    /** scope 用于区分前台用户与后台管理员，避免两种令牌互相冒用 */
    public String generate(Long id, String username, String scope) {
        return generate(id, username, scope, null);
    }

    /** 前台用户令牌额外带 tokenVersion，改密码后旧令牌立即失效 */
    public String generate(Long id, String username, String scope, Integer tokenVersion) {
        var builder = baseBuilder(id, username, scope);
        if (tokenVersion != null) {
            builder.claim("ver", tokenVersion);
        }
        return builder.signWith(key()).compact();
    }

    /**
     * 后台管理员令牌。
     *
     * @param role 角色：SUPER / ADMIN / EDITOR
     * @param src  账号来源：admin=后台管理员表，user=前台用户表升级而来
     *             拦截器会据此决定是否需要每次回查数据库（角色被改后立即失效）
     */
    public String generateAdmin(Long id, String username, String role, String src) {
        return baseBuilder(id, username, "admin")
                .claim("role", role)
                .claim("src", src)
                .signWith(key()).compact();
    }

    /**
     * 解析并校验令牌。
     * 签名不对、已过期都会抛异常，由调用方统一处理成 401。
     */
    public Claims parse(String token) {
        return Jwts.parser()
                .verifyWith(key())
                .build()
                .parseSignedClaims(token)
                .getPayload();
    }

    private io.jsonwebtoken.JwtBuilder baseBuilder(Long id, String username, String scope) {
        Date now = new Date();
        Date expireAt = new Date(now.getTime() + expireMinutes * 60 * 1000);
        return Jwts.builder()
                .subject(String.valueOf(id))
                .claim("scope", scope)
                .claim("username", username)
                .issuedAt(now)
                .expiration(expireAt);
    }

    private SecretKey key() {
        // HS256 要求密钥至少 256 位（32 字节），太短会直接抛异常
        return Keys.hmacShaKeyFor(secret.getBytes(StandardCharsets.UTF_8));
    }
}
