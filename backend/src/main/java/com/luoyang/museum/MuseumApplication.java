package com.luoyang.museum;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * 项目启动类。
 * MapperScan 指定 Mapper 接口所在包，这样就不用在每个 Mapper 上加 @Mapper 注解。
 */
@SpringBootApplication
@MapperScan("com.luoyang.museum.mapper")
public class MuseumApplication {

    public static void main(String[] args) {
        SpringApplication.run(MuseumApplication.class, args);
    }
}
