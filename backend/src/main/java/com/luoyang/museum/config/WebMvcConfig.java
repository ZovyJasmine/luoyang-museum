package com.luoyang.museum.config;

import jakarta.annotation.PostConstruct;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

/**
 * Web 相关配置：
 * 1. 把本地上传目录映射成可直接访问的 URL，文物图片才能在页面里显示；
 * 2. 允许前端（Vite 开发服务器）跨域调用接口；
 * 3. 注册后台鉴权拦截器。
 */
@Slf4j
@Configuration
@RequiredArgsConstructor
public class WebMvcConfig implements WebMvcConfigurer {

    private final AuthInterceptor authInterceptor;
    private final UserAuthInterceptor userAuthInterceptor;

    @Value("${app.upload.dir}")
    private String uploadDir;

    @Value("${app.upload.url-prefix}")
    private String urlPrefix;

    /**
     * 用"模式"而不是固定地址，是因为手机通过局域网访问时来源是 192.168.x.x，
     * 提前写死 localhost 会导致手机上一片跨域报错。
     * 正式上线前应改成只允许自己的域名（见开发计划第 10.3 节）。
     */
    @Value("${app.cors.allowed-origin-patterns}")
    private String[] allowedOriginPatterns;

    /**
     * 启动时把上传目录建出来，并把"最终解析到哪个绝对路径"打进日志。
     * 相对路径 ./uploads 会随"运行目录"变化，日志能第一时间暴露问题。
     */
    @PostConstruct
    public void initUploadDir() {
        Path path = Paths.get(uploadDir).toAbsolutePath().normalize();
        try {
            Files.createDirectories(path);
            log.info("文物图片目录：{}", path);
        } catch (IOException e) {
            log.error("无法创建图片目录：{}", path, e);
        }
    }

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        // 用 toUri() 而不是字符串拼接，可以正确兼容 Windows 反斜杠和中文路径
        String location = Paths.get(uploadDir).toAbsolutePath().normalize().toUri().toString();
        log.info("图片访问路径：{}/** -> {}", urlPrefix, location);
        registry.addResourceHandler(urlPrefix + "/**")
                .addResourceLocations(location);
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(authInterceptor)
                .addPathPatterns("/api/admin/**")
                .excludePathPatterns("/api/admin/login");

        registry.addInterceptor(userAuthInterceptor)
                .addPathPatterns("/api/user/**")
                .excludePathPatterns("/api/user/login", "/api/user/register", "/api/user/forgot/**");
    }

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOriginPatterns(allowedOriginPatterns)
                .allowedMethods("GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS")
                .allowedHeaders("*")
                .allowCredentials(true)
                .maxAge(3600);
    }
}
