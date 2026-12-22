# -*- coding: utf-8 -*-
import os, shutil
src = r'D:\毕业设计\frontend\dist'
dst = r'D:\毕业设计\backend\src\main\resources\static'
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)
n = sum(len(f) for _, _, f in os.walk(dst))
print('已复制前端构建产物到 static/，文件数', n)

java = '''package com.luoyang.museum.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.ClassPathResource;
import org.springframework.core.io.Resource;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;
import org.springframework.web.servlet.resource.PathResourceResolver;

import java.io.IOException;

/**
 * 单页应用（Vue Router history 模式）静态资源处理。
 *
 * 前端打包后放进 classpath:/static/，由后端直接托管。
 * 直接访问 /relics/1 这类前端路由时，服务器上并不存在对应文件，
 * 这里统一回退到 index.html，交给前端路由处理。
 */
@Configuration
public class SpaWebConfig implements WebMvcConfigurer {

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        registry.addResourceHandler("/**")
                .addResourceLocations("classpath:/static/")
                .resourceChain(true)
                .addResolver(new PathResourceResolver() {
                    @Override
                    protected Resource getResource(String resourcePath, Resource location) throws IOException {
                        Resource requested = location.createRelative(resourcePath);
                        if (requested.exists() && requested.isReadable()) {
                            return requested;
                        }
                        // 接口与上传文件不参与前端路由回退
                        if (resourcePath.startsWith("api/") || resourcePath.startsWith("uploads/")) {
                            return null;
                        }
                        return new ClassPathResource("/static/index.html");
                    }
                });
    }
}
'''
p = r'D:\毕业设计\backend\src\main\java\com\luoyang\museum\config\SpaWebConfig.java'
open(p, 'w', encoding='utf-8', newline='').write(java)
print('SpaWebConfig.java 已生成')