package com.bishefactory.generated.backend;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@MapperScan("com.bishefactory.generated.backend.mapper")
@SpringBootApplication
public class GeneratedBackendApplication {

    public static void main(String[] args) {
        SpringApplication.run(GeneratedBackendApplication.class, args);
    }
}
