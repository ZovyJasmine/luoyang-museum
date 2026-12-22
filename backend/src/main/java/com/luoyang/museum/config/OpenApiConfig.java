package com.luoyang.museum.config;

import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Contact;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.security.SecurityScheme;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * 接口文档配置。
 * 启动后访问 http://localhost:8080/swagger-ui.html 即可在线调试接口。
 *
 * 这里声明了 bearerAuth 方案，Swagger 页面右上角会出现 Authorize 按钮，
 * 把登录接口返回的 token 粘进去，后台接口就能直接调试了。
 */
@Configuration
public class OpenApiConfig {

    public static final String BEARER_SCHEME = "bearerAuth";

    @Bean
    public OpenAPI museumOpenApi() {
        return new OpenAPI()
                .info(new Info()
                        .title("洛阳博物馆文物展示平台 接口文档")
                        .version("1.0.0")
                        .description("毕业设计项目：文物浏览、检索与后台管理接口")
                        .contact(new Contact().name("开发组")))
                .components(new Components().addSecuritySchemes(BEARER_SCHEME,
                        new SecurityScheme()
                                .type(SecurityScheme.Type.HTTP)
                                .scheme("bearer")
                                .bearerFormat("JWT")
                                .description("填入登录接口返回的 token，不需要手动加 Bearer 前缀")));
    }
}
