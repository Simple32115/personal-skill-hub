#!/usr/bin/env python3
"""
Render a COLA-style multi-module backend scaffold for a brand-new project.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import textwrap
from pathlib import Path


COMMON_TEMPLATES = {
    "pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-starter-parent</artifactId>
                <version>__SPRING_BOOT_VERSION__</version>
                <relativePath />
            </parent>

            <groupId>__GROUP_ID__</groupId>
            <artifactId>__PROJECT_NAME__</artifactId>
            <version>__PROJECT_VERSION__</version>
            <packaging>pom</packaging>

            <name>__PROJECT_NAME__</name>
            <description>COLA-style backend scaffold for __PROJECT_NAME__.</description>

            <modules>
__MODULE_ENTRIES__
            </modules>

            <properties>
                <java.version>__JAVA_VERSION__</java.version>
                <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
            </properties>
        </project>
    """,
    ".gitignore": """
        target/
        .idea/
        .vscode/
        *.iml
        *.log
    """,
    "__AI_GUIDANCE_PATH__": """
        当前项目的 `backend-cola-dev` skill 状态：__BACKEND_COLA_SKILL_STATUS__。

        安装位置：__BACKEND_COLA_SKILL_TARGETS__

        在这个项目里做 COLA 后端开发时，优先使用该 skill 继续推进接口设计、应用编排、领域抽象和基础设施实现。
    """,
    "__MODULE_PREFIX__-client/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-client</artifactId>

            <dependencies>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter-validation</artifactId>
                </dependency>
                <dependency>
                    <groupId>org.projectlombok</groupId>
                    <artifactId>lombok</artifactId>
                    <scope>provided</scope>
                </dependency>
__CLIENT_OPTIONAL_DEPENDENCIES__
            </dependencies>
        </project>
    """,
    "__MODULE_PREFIX__-client/src/main/java/__BASE_PACKAGE_PATH__/client/api/HealthCheckService.java": """
        package __BASE_PACKAGE__.client.api;

        import __BASE_PACKAGE__.client.dto.HealthCheckDTO;

        public interface HealthCheckService {

            HealthCheckDTO check();
        }
    """,
    "__MODULE_PREFIX__-client/src/main/java/__BASE_PACKAGE_PATH__/client/dto/HealthCheckDTO.java": """
        package __BASE_PACKAGE__.client.dto;

        import lombok.AllArgsConstructor;
        import lombok.Data;
        import lombok.NoArgsConstructor;

        @Data
        @NoArgsConstructor
        @AllArgsConstructor
        public class HealthCheckDTO {

            private String status;
            private String message;
        }
    """,
    "__MODULE_PREFIX__-domain/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-domain</artifactId>
        </project>
    """,
    "__MODULE_PREFIX__-domain/src/main/java/__BASE_PACKAGE_PATH__/domain/health/gateway/HealthCheckGateway.java": """
        package __BASE_PACKAGE__.domain.health.gateway;

        import __BASE_PACKAGE__.domain.health.model.HealthStatus;

        public interface HealthCheckGateway {

            HealthStatus currentStatus();
        }
    """,
    "__MODULE_PREFIX__-domain/src/main/java/__BASE_PACKAGE_PATH__/domain/health/model/HealthStatus.java": """
        package __BASE_PACKAGE__.domain.health.model;

        public enum HealthStatus {
            UP("application is healthy"),
            DOWN("application is unavailable");

            private final String message;

            HealthStatus(String message) {
                this.message = message;
            }

            public String getMessage() {
                return message;
            }
        }
    """,
    "__MODULE_PREFIX__-app/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-app</artifactId>

            <dependencies>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-client</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-domain</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter</artifactId>
                </dependency>
__APP_OPTIONAL_DEPENDENCIES__
            </dependencies>
        </project>
    """,
    "__MODULE_PREFIX__-app/src/main/java/__BASE_PACKAGE_PATH__/app/health/HealthCheckServiceImpl.java": """
        package __BASE_PACKAGE__.app.health;

        import __BASE_PACKAGE__.client.api.HealthCheckService;
        import __BASE_PACKAGE__.client.dto.HealthCheckDTO;
        import __BASE_PACKAGE__.domain.health.gateway.HealthCheckGateway;
        import __BASE_PACKAGE__.domain.health.model.HealthStatus;
        import org.springframework.stereotype.Service;

        @Service
        public class HealthCheckServiceImpl implements HealthCheckService {

            private final HealthCheckGateway healthCheckGateway;

            public HealthCheckServiceImpl(HealthCheckGateway healthCheckGateway) {
                this.healthCheckGateway = healthCheckGateway;
            }

            @Override
            public HealthCheckDTO check() {
                HealthStatus healthStatus = healthCheckGateway.currentStatus();
                return new HealthCheckDTO(healthStatus.name(), healthStatus.getMessage());
            }
        }
    """,
    "__MODULE_PREFIX__-infrastructure/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-infrastructure</artifactId>

            <dependencies>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-domain</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter</artifactId>
                </dependency>
            </dependencies>
        </project>
    """,
    "__MODULE_PREFIX__-infrastructure/src/main/java/__BASE_PACKAGE_PATH__/infrastructure/health/DefaultHealthCheckGateway.java": """
        package __BASE_PACKAGE__.infrastructure.health;

        import __BASE_PACKAGE__.domain.health.gateway.HealthCheckGateway;
        import __BASE_PACKAGE__.domain.health.model.HealthStatus;
        import org.springframework.stereotype.Component;

        @Component
        public class DefaultHealthCheckGateway implements HealthCheckGateway {

            @Override
            public HealthStatus currentStatus() {
                return HealthStatus.UP;
            }
        }
    """,
    "__MODULE_PREFIX__-adapter/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-adapter</artifactId>

            <dependencies>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-client</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-app</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter-web</artifactId>
                </dependency>
__ADAPTER_OPTIONAL_DEPENDENCIES__
            </dependencies>
        </project>
    """,
    "__MODULE_PREFIX__-adapter/src/main/java/__BASE_PACKAGE_PATH__/adapter/web/HealthCheckController.java": """
        package __BASE_PACKAGE__.adapter.web;

        import __BASE_PACKAGE__.client.api.HealthCheckService;
        import __BASE_PACKAGE__.client.dto.HealthCheckDTO;
        import org.springframework.web.bind.annotation.GetMapping;
        import org.springframework.web.bind.annotation.RequestMapping;
        import org.springframework.web.bind.annotation.RestController;

        @RestController
        @RequestMapping("/api/health")
        public class HealthCheckController {

            private final HealthCheckService healthCheckService;

            public HealthCheckController(HealthCheckService healthCheckService) {
                this.healthCheckService = healthCheckService;
            }

            @GetMapping("/check")
            public HealthCheckDTO check() {
                return healthCheckService.check();
            }
        }
    """,
    "__MODULE_PREFIX__-start/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-start</artifactId>

            <dependencies>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-adapter</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-app</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-domain</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-infrastructure</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-client</artifactId>
                    <version>${project.version}</version>
                </dependency>
__START_OPTIONAL_DEPENDENCIES__
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter-actuator</artifactId>
                </dependency>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter-jdbc</artifactId>
                </dependency>
                <dependency>
                    <groupId>p6spy</groupId>
                    <artifactId>p6spy</artifactId>
                    <version>3.9.1</version>
                </dependency>
                <dependency>
                    <groupId>com.mysql</groupId>
                    <artifactId>mysql-connector-j</artifactId>
                    <scope>runtime</scope>
                </dependency>
            </dependencies>

            <build>
                <plugins>
                    <plugin>
                        <groupId>org.springframework.boot</groupId>
                        <artifactId>spring-boot-maven-plugin</artifactId>
                    </plugin>
                </plugins>
            </build>
        </project>
    """,
    "__MODULE_PREFIX__-start/src/main/java/__BASE_PACKAGE_PATH__/start/__APPLICATION_CLASS__.java": """
        package __BASE_PACKAGE__.start;

        import org.springframework.boot.SpringApplication;
        import org.springframework.boot.autoconfigure.SpringBootApplication;
        import org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration;

        @SpringBootApplication(scanBasePackages = "__BASE_PACKAGE__", exclude = DataSourceAutoConfiguration.class)
        public class __APPLICATION_CLASS__ {

            public static void main(String[] args) {
                SpringApplication.run(__APPLICATION_CLASS__.class, args);
            }
        }
    """,
    "__MODULE_PREFIX__-start/src/main/java/__BASE_PACKAGE_PATH__/start/config/DevDataSourceConfig.java": """
        package __BASE_PACKAGE__.start.config;

        import org.springframework.boot.context.properties.ConfigurationProperties;
        import org.springframework.boot.jdbc.DataSourceBuilder;
        import org.springframework.context.annotation.Bean;
        import org.springframework.context.annotation.Configuration;
        import org.springframework.context.annotation.Profile;

        import javax.sql.DataSource;

        @Configuration
        @Profile("dev")
        public class DevDataSourceConfig {

            @Bean
            @ConfigurationProperties(prefix = "spring.datasource")
            public DataSource dataSource() {
                return DataSourceBuilder.create().build();
            }
        }
    """,
    "__MODULE_PREFIX__-start/src/main/resources/spy.properties": """
        module.log=com.p6spy.engine.logging.P6LogFactory,com.p6spy.engine.outage.P6OutageFactory
        logMessageFormat=com.baomidou.mybatisplus.extension.p6spy.MybatisPlusLogFactory
        customLogMessageFormat=%(executionTime)|%(sqlSingleLine)
        appender=com.p6spy.engine.spy.appender.Slf4JLogger
        excludecategories=info,debug,result,batch,resultset
        outagedetection=true
        outagedetectioninterval=2
        dateformat=yyyy-MM-dd HH:mm:ss
    """,
    "__MODULE_PREFIX__-start/src/main/resources/application.yaml": """
        spring:
          application:
            name: __PROJECT_NAME__

        server:
          port: 8080

        management:
          endpoints:
            web:
              exposure:
                include: health,info
    """,
    "__MODULE_PREFIX__-start/src/main/resources/logback-spring.xml": """
        <configuration>
            <include resource="org/springframework/boot/logging/logback/defaults.xml"/>

            <!-- 设置应用名称和日志路径 -->
            <property name="APP_NAME" value="__PROJECT_NAME__"/>
            <property name="LOG_PATH" value="${user.home}/${APP_NAME}/logs"/>
            <property name="FILE_LOG_ENCODING" value="utf-8"/>
            <property name="SIMPLE_LOG_PATTERN" value="%d{yyyy-MM-dd HH:mm:ss.SSS}|${APP_NAME}|%X{traceId}|%X{spanId}|%-5level|%thread|%logger|%msg%n"/>

            <!-- 控制台输出 appender -->
            <appender name="console" class="ch.qos.logback.core.ConsoleAppender">
                <encoder>
                    <pattern>${CONSOLE_LOG_PATTERN}</pattern>
                    <charset>${FILE_LOG_ENCODING}</charset>
                </encoder>
            </appender>

            <springProfile name="dev">
                <logger name="org.springframework.aop" level="INFO" additivity="false">
                    <appender-ref ref="console"/>
                </logger>
            </springProfile>

            <logger name="org.springframework" level="INFO"/>
            <logger name="org.apache.commons" level="INFO"/>
            <logger name="org.redisson.connection" level="INFO"/>
            <logger name="springfox" level="INFO"/>
            <logger name="logging.level.org.springframework.data.mongodb.core" level="DEBUG"/>

            <include resource="logback/application.xml" optional="true"/>
            <include resource="logback/controller.xml" optional="true"/>
            <include resource="logback/colaCatch.xml" optional="true"/>
            <include resource="logback/httpclient.xml" optional="true"/>
            <include resource="logback/p6spy.xml" optional="true"/>

        </configuration>
    """,
    "__MODULE_PREFIX__-start/src/main/resources/logback/application.xml": """
        <?xml version="1.0" encoding="UTF-8" ?>
        <included>

            <appender name="applicationLogAppender" class="ch.qos.logback.core.rolling.RollingFileAppender">
                <file>${LOG_PATH}/application.log</file>
                <append>true</append>
                <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
                    <FileNamePattern>${LOG_PATH}/application.log.%d{yyyy-MM-dd}.%i</FileNamePattern>
                    <MaxHistory>4</MaxHistory>
                    <maxFileSize>500MB</maxFileSize>
                    <totalSizeCap>2GB</totalSizeCap>
                </rollingPolicy>
                <encoder class="ch.qos.logback.classic.encoder.PatternLayoutEncoder">
                    <pattern>${SIMPLE_LOG_PATTERN}</pattern>
                    <immediateFlush>true</immediateFlush>
                    <charset>${FILE_LOG_ENCODING}</charset>
                </encoder>
            </appender>

            <appender name="applicationLogAsyncAppender" class="ch.qos.logback.classic.AsyncAppender">
                <appender-ref ref="applicationLogAppender"/>
                <neverBlock>true</neverBlock>
                <discardingThreshold>0</discardingThreshold>
                <queueSize>2048</queueSize>
            </appender>

            <springProfile name="local">
                <root level="INFO">
                    <appender-ref ref="console"/>
                    <appender-ref ref="applicationLogAsyncAppender"/>
                </root>
            </springProfile>

            <springProfile name="dev">
                <root level="INFO">
                    <appender-ref ref="console"/>
                    <appender-ref ref="applicationLogAsyncAppender"/>
                </root>
            </springProfile>

            <springProfile name="beta">
                <root level="INFO">
                    <appender-ref ref="console"/>
                    <appender-ref ref="applicationLogAsyncAppender"/>
                </root>
            </springProfile>

            <springProfile name="prod">
                <root level="INFO">
                    <appender-ref ref="console"/>
                    <appender-ref ref="applicationLogAsyncAppender"/>
                </root>
            </springProfile>

        </included>
    """,
    "__MODULE_PREFIX__-start/src/main/resources/logback/controller.xml": """
        <?xml version="1.0" encoding="UTF-8" ?>
        <included>

            <appender name="controllerLogAppender" class="ch.qos.logback.core.rolling.RollingFileAppender">
                <file>${LOG_PATH}/controller.log</file>
                <append>true</append>
                <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
                    <FileNamePattern>${LOG_PATH}/controller.log.%d{yyyy-MM-dd}.%i</FileNamePattern>
                    <MaxHistory>4</MaxHistory>
                    <maxFileSize>500MB</maxFileSize>
                    <totalSizeCap>2GB</totalSizeCap>
                </rollingPolicy>
                <encoder class="ch.qos.logback.classic.encoder.PatternLayoutEncoder">
                    <pattern>${SIMPLE_LOG_PATTERN}</pattern>
                    <immediateFlush>true</immediateFlush>
                    <charset>${FILE_LOG_ENCODING}</charset>
                </encoder>
            </appender>

            <appender name="controllerLogAsyncAppender" class="ch.qos.logback.classic.AsyncAppender">
                <appender-ref ref="controllerLogAppender"/>
                <neverBlock>true</neverBlock>
                <discardingThreshold>0</discardingThreshold>
                <queueSize>2048</queueSize>
            </appender>

            <springProfile name="local">
                <logger name="controllerLog" level="DEBUG" additivity="true">
                    <appender-ref ref="console"/>
                    <appender-ref ref="controllerLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="dev">
                <logger name="controllerLog" level="DEBUG" additivity="true">
                    <appender-ref ref="console"/>
                    <appender-ref ref="controllerLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="beta">
                <logger name="controllerLog" level="INFO" additivity="true">
                    <appender-ref ref="controllerLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="prod">
                <logger name="controllerLog" level="INFO" additivity="true">
                    <appender-ref ref="controllerLogAsyncAppender"/>
                </logger>
            </springProfile>

        </included>
    """,
    "__MODULE_PREFIX__-start/src/main/resources/logback/colaCatch.xml": """
        <?xml version="1.0" encoding="UTF-8" ?>
        <included>

            <appender name="colaCatchLogAppender" class="ch.qos.logback.core.rolling.RollingFileAppender">
                <file>${LOG_PATH}/colaCatch.log</file>
                <append>true</append>
                <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
                    <FileNamePattern>${LOG_PATH}/colaCatch.log.%d{yyyy-MM-dd}.%i</FileNamePattern>
                    <MaxHistory>4</MaxHistory>
                    <maxFileSize>500MB</maxFileSize>
                    <totalSizeCap>2GB</totalSizeCap>
                </rollingPolicy>
                <encoder class="ch.qos.logback.classic.encoder.PatternLayoutEncoder">
                    <pattern>${SIMPLE_LOG_PATTERN}</pattern>
                    <immediateFlush>true</immediateFlush>
                    <charset>${FILE_LOG_ENCODING}</charset>
                </encoder>
            </appender>

            <appender name="colaCatchLogAsyncAppender" class="ch.qos.logback.classic.AsyncAppender">
                <appender-ref ref="colaCatchLogAppender"/>
                <neverBlock>true</neverBlock>
                <discardingThreshold>0</discardingThreshold>
                <queueSize>2048</queueSize>
            </appender>

            <springProfile name="local">
                <logger name="com.alibaba.cola.catchlog" level="DEBUG" additivity="true">
                    <appender-ref ref="console"/>
                    <appender-ref ref="colaCatchLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="dev">
                <logger name="com.alibaba.cola.catchlog" level="DEBUG" additivity="true">
                    <appender-ref ref="console"/>
                    <appender-ref ref="colaCatchLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="beta">
                <logger name="com.alibaba.cola.catchlog" level="INFO" additivity="true">
                    <appender-ref ref="colaCatchLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="prod">
                <logger name="com.alibaba.cola.catchlog" level="INFO" additivity="true">
                    <appender-ref ref="colaCatchLogAsyncAppender"/>
                </logger>
            </springProfile>

        </included>
    """,
    "__MODULE_PREFIX__-start/src/main/resources/logback/httpclient.xml": """
        <?xml version="1.0" encoding="UTF-8" ?>
        <included>

            <appender name="httpclientLogAppender" class="ch.qos.logback.core.rolling.RollingFileAppender">
                <file>${LOG_PATH}/httpclient.log</file>
                <append>true</append>
                <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
                    <FileNamePattern>${LOG_PATH}/httpclient.log.%d{yyyy-MM-dd}.%i</FileNamePattern>
                    <MaxHistory>4</MaxHistory>
                    <maxFileSize>500MB</maxFileSize>
                    <totalSizeCap>2GB</totalSizeCap>
                </rollingPolicy>
                <encoder class="ch.qos.logback.classic.encoder.PatternLayoutEncoder">
                    <pattern>${SIMPLE_LOG_PATTERN}</pattern>
                    <immediateFlush>true</immediateFlush>
                    <charset>${FILE_LOG_ENCODING}</charset>
                </encoder>
            </appender>

            <appender name="httpclientLogAsyncAppender" class="ch.qos.logback.classic.AsyncAppender">
                <appender-ref ref="httpclientLogAppender"/>
                <neverBlock>true</neverBlock>
                <discardingThreshold>0</discardingThreshold>
                <queueSize>2048</queueSize>
            </appender>

            <springProfile name="local">
                <logger name="httpclientLog" level="DEBUG" additivity="false">
                    <appender-ref ref="console"/>
                    <appender-ref ref="httpclientLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="dev">
                <logger name="httpclientLog" level="DEBUG" additivity="false">
                    <appender-ref ref="console"/>
                    <appender-ref ref="httpclientLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="beta">
                <logger name="httpclientLog" level="INFO" additivity="false">
                    <appender-ref ref="httpclientLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="prod">
                <logger name="httpclientLog" level="INFO" additivity="false">
                    <appender-ref ref="httpclientLogAsyncAppender"/>
                </logger>
            </springProfile>

        </included>
    """,
    "__MODULE_PREFIX__-start/src/main/resources/logback/p6spy.xml": """
        <?xml version="1.0" encoding="UTF-8" ?>
        <included>

            <appender name="p6spyLogAppender" class="ch.qos.logback.core.rolling.RollingFileAppender">
                <file>${LOG_PATH}/p6spy.log</file>
                <append>true</append>
                <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
                    <FileNamePattern>${LOG_PATH}/p6spy.log.%d{yyyy-MM-dd}.%i</FileNamePattern>
                    <MaxHistory>4</MaxHistory>
                    <maxFileSize>500MB</maxFileSize>
                    <totalSizeCap>2GB</totalSizeCap>
                </rollingPolicy>
                <encoder class="ch.qos.logback.classic.encoder.PatternLayoutEncoder">
                    <pattern>${SIMPLE_LOG_PATTERN}</pattern>
                    <immediateFlush>true</immediateFlush>
                    <charset>${FILE_LOG_ENCODING}</charset>
                </encoder>
            </appender>

            <appender name="p6spyLogAsyncAppender" class="ch.qos.logback.classic.AsyncAppender">
                <appender-ref ref="p6spyLogAppender"/>
                <neverBlock>true</neverBlock>
                <discardingThreshold>0</discardingThreshold>
                <queueSize>2048</queueSize>
            </appender>

            <springProfile name="local">
                <logger name="p6spy" level="DEBUG" additivity="false">
                    <appender-ref ref="console"/>
                    <appender-ref ref="p6spyLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="dev">
                <logger name="p6spy" level="DEBUG" additivity="false">
                    <appender-ref ref="console"/>
                    <appender-ref ref="p6spyLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="beta">
                <logger name="p6spy" level="INFO" additivity="false">
                    <appender-ref ref="p6spyLogAsyncAppender"/>
                </logger>
            </springProfile>

            <springProfile name="prod">
                <logger name="p6spy" level="INFO" additivity="false">
                    <appender-ref ref="p6spyLogAsyncAppender"/>
                </logger>
            </springProfile>

        </included>
    """,
}

OPENAPI_TEMPLATES = {
    "__MODULE_PREFIX__-client-openapi/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-client-openapi</artifactId>

            <dependencies>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter-validation</artifactId>
                </dependency>
            </dependencies>
        </project>
    """,
    "__MODULE_PREFIX__-client-openapi/src/main/java/__BASE_PACKAGE_PATH__/client/openapi/response/OpenApiHealthCheckResponse.java": """
        package __BASE_PACKAGE__.client.openapi.response;

        public class OpenApiHealthCheckResponse {

            private String code;
            private String message;
            private String status;

            public OpenApiHealthCheckResponse() {
            }

            public OpenApiHealthCheckResponse(String code, String message, String status) {
                this.code = code;
                this.message = message;
                this.status = status;
            }

            public String getCode() {
                return code;
            }

            public void setCode(String code) {
                this.code = code;
            }

            public String getMessage() {
                return message;
            }

            public void setMessage(String message) {
                this.message = message;
            }

            public String getStatus() {
                return status;
            }

            public void setStatus(String status) {
                this.status = status;
            }
        }
    """,
    "__MODULE_PREFIX__-client/src/main/java/__BASE_PACKAGE_PATH__/client/openapi/HealthCheckOpenApiService.java": """
        package __BASE_PACKAGE__.client.openapi;

        import __BASE_PACKAGE__.client.openapi.response.OpenApiHealthCheckResponse;

        public interface HealthCheckOpenApiService {

            OpenApiHealthCheckResponse check();
        }
    """,
    "__MODULE_PREFIX__-app/src/main/java/__BASE_PACKAGE_PATH__/app/openapi/HealthCheckOpenApiServiceImpl.java": """
        package __BASE_PACKAGE__.app.openapi;

        import __BASE_PACKAGE__.client.api.HealthCheckService;
        import __BASE_PACKAGE__.client.dto.HealthCheckDTO;
        import __BASE_PACKAGE__.client.openapi.HealthCheckOpenApiService;
        import __BASE_PACKAGE__.client.openapi.response.OpenApiHealthCheckResponse;
        import org.springframework.stereotype.Service;

        @Service
        public class HealthCheckOpenApiServiceImpl implements HealthCheckOpenApiService {

            private final HealthCheckService healthCheckService;

            public HealthCheckOpenApiServiceImpl(HealthCheckService healthCheckService) {
                this.healthCheckService = healthCheckService;
            }

            @Override
            public OpenApiHealthCheckResponse check() {
                HealthCheckDTO result = healthCheckService.check();
                return new OpenApiHealthCheckResponse("200", result.getMessage(), result.getStatus());
            }
        }
    """,
    "__MODULE_PREFIX__-adapter/src/main/java/__BASE_PACKAGE_PATH__/adapter/openapi/HealthCheckOpenApiController.java": """
        package __BASE_PACKAGE__.adapter.openapi;

        import __BASE_PACKAGE__.client.openapi.HealthCheckOpenApiService;
        import __BASE_PACKAGE__.client.openapi.response.OpenApiHealthCheckResponse;
        import org.springframework.web.bind.annotation.GetMapping;
        import org.springframework.web.bind.annotation.RequestMapping;
        import org.springframework.web.bind.annotation.RestController;

        @RestController
        @RequestMapping("/openapi/health")
        public class HealthCheckOpenApiController {

            private final HealthCheckOpenApiService healthCheckOpenApiService;

            public HealthCheckOpenApiController(HealthCheckOpenApiService healthCheckOpenApiService) {
                this.healthCheckOpenApiService = healthCheckOpenApiService;
            }

            @GetMapping("/check")
            public OpenApiHealthCheckResponse check() {
                return healthCheckOpenApiService.check();
            }
        }
    """,
}

BACKEND_TEMPLATES = {
    "__MODULE_PREFIX__-adapter-backend/pom.xml": """
        <project xmlns="http://maven.apache.org/POM/4.0.0"
                 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                 xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
            <modelVersion>4.0.0</modelVersion>

            <parent>
                <groupId>__GROUP_ID__</groupId>
                <artifactId>__PROJECT_NAME__</artifactId>
                <version>__PROJECT_VERSION__</version>
                <relativePath>../pom.xml</relativePath>
            </parent>

            <artifactId>__MODULE_PREFIX__-adapter-backend</artifactId>

            <dependencies>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-client</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>__GROUP_ID__</groupId>
                    <artifactId>__MODULE_PREFIX__-app</artifactId>
                    <version>${project.version}</version>
                </dependency>
                <dependency>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-starter-web</artifactId>
                </dependency>
            </dependencies>
        </project>
    """,
    "__MODULE_PREFIX__-adapter-backend/src/main/java/__BASE_PACKAGE_PATH__/adapter/backend/controller/BackendHealthController.java": """
        package __BASE_PACKAGE__.adapter.backend.controller;

        import __BASE_PACKAGE__.client.api.HealthCheckService;
        import __BASE_PACKAGE__.client.dto.HealthCheckDTO;
        import org.springframework.web.bind.annotation.GetMapping;
        import org.springframework.web.bind.annotation.RequestMapping;
        import org.springframework.web.bind.annotation.RestController;

        @RestController
        @RequestMapping("/backend/health")
        public class BackendHealthController {

            private final HealthCheckService healthCheckService;

            public BackendHealthController(HealthCheckService healthCheckService) {
                this.healthCheckService = healthCheckService;
            }

            @GetMapping("/check")
            public HealthCheckDTO check() {
                return healthCheckService.check();
            }
        }
    """,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a COLA-style backend scaffold.",
    )
    parser.add_argument("--output-dir", required=True, help="Parent directory for the generated project")
    parser.add_argument("--project-name", required=True, help="Root Maven project name")
    parser.add_argument("--module-prefix", required=True, help="Module prefix, e.g. order")
    parser.add_argument("--base-package", help="Base package, default: com.data1.<module-prefix>")
    parser.add_argument("--group-id", help="Maven groupId, default: base package")
    parser.add_argument("--version", default="1.0.0-SNAPSHOT", help="Project version")
    parser.add_argument("--java-version", default="17", help="Java version")
    parser.add_argument("--spring-boot-version", default="3.2.4", help="Spring Boot version")
    parser.add_argument("--application-class", help="Application class name")
    parser.add_argument("--with-backend", action="store_true", help="Generate adapter-backend module")
    parser.add_argument("--with-openapi", action="store_true", help="Generate client-openapi and OpenAPI sample")
    parser.add_argument(
        "--ai-tool",
        default=os.environ.get("AI_CODING_TOOL", "codex"),
        help="AI coding tool for project skill installation: codex, cursor, claude-code, claude, or antigravity",
    )
    parser.add_argument(
        "--skip-backend-cola-skill",
        action="store_true",
        help="Skip copying backend-cola-dev into the generated project's AI-tool-specific skills directory",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite the target project directory")
    return parser.parse_args()


def normalize_package_token(raw: str) -> str:
    token = re.sub(r"[^a-zA-Z0-9]+", ".", raw).strip(".").lower()
    token = re.sub(r"\.{2,}", ".", token)
    return token


def resolve_base_package(args: argparse.Namespace) -> str:
    if args.base_package:
        base_package = args.base_package.strip()
    else:
        suffix = normalize_package_token(args.module_prefix) or "app"
        base_package = f"com.data1.{suffix}"

    if not base_package.startswith("com.data1"):
        raise ValueError(
            f"Base package must start with 'com.data1'. Received: {base_package}"
        )
    return base_package


def to_pascal_case(raw: str) -> str:
    tokens = [token for token in raw.replace("_", "-").split("-") if token]
    return "".join(token[:1].upper() + token[1:] for token in tokens) or "Application"


def normalize_template(content: str) -> str:
    return textwrap.dedent(content).strip() + "\n"


def optional_dependency_xml(group_id: str, artifact_id: str) -> str:
    return textwrap.dedent(
        f"""
            <dependency>
                <groupId>{group_id}</groupId>
                <artifactId>{artifact_id}</artifactId>
                <version>${{project.version}}</version>
            </dependency>
        """
    ).rstrip()


def normalize_ai_tool(raw: str) -> str:
    normalized = raw.strip().lower().replace("_", "-")
    aliases = {
        "claude": "claude-code",
        "claudecode": "claude-code",
        "claude-code": "claude-code",
        "codex": "codex",
        "cursor": "cursor",
        "antigravity": "antigravity",
    }
    if normalized not in aliases:
        supported = ", ".join(["codex", "cursor", "claude-code", "antigravity"])
        raise ValueError(f"Unsupported AI coding tool: {raw}. Supported: {supported}")
    return aliases[normalized]


def resolve_project_skill_dirs(target_dir: Path, ai_tool: str) -> list[Path]:
    if ai_tool == "codex":
        return [target_dir / ".agents" / "skills"]
    if ai_tool == "claude-code":
        return [target_dir / ".claude" / "skills"]
    if ai_tool == "cursor":
        return [target_dir / ".cursor" / "skills", target_dir / ".agents" / "skills"]
    if ai_tool == "antigravity":
        legacy_path = target_dir / ".agent" / "skills"
        modern_path = target_dir / ".agents" / "skills"
        if legacy_path.exists() and not modern_path.exists():
            return [legacy_path]
        return [modern_path]
    raise ValueError(f"Unsupported AI coding tool: {ai_tool}")


def resolve_ai_guidance_path(ai_tool: str) -> str:
    if ai_tool == "claude-code":
        return "CLAUDE.md"
    if ai_tool == "cursor":
        return ".cursor/AGENTS.md"
    return "AGENTS.md"


def build_replacements(args: argparse.Namespace) -> dict[str, str]:
    base_package = resolve_base_package(args)
    group_id = args.group_id or base_package
    application_class = args.application_class or f"{to_pascal_case(args.module_prefix)}Application"
    ai_tool = normalize_ai_tool(args.ai_tool)
    skill_target_paths = [
        f"{skill_dir.as_posix().removeprefix('./')}/backend-cola-dev"
        for skill_dir in resolve_project_skill_dirs(Path("."), ai_tool)
    ]

    module_names = [
        f"{args.module_prefix}-client",
        f"{args.module_prefix}-app",
        f"{args.module_prefix}-domain",
        f"{args.module_prefix}-infrastructure",
        f"{args.module_prefix}-adapter",
        f"{args.module_prefix}-start",
    ]
    if args.with_backend:
        module_names.insert(5, f"{args.module_prefix}-adapter-backend")
    if args.with_openapi:
        module_names.insert(1, f"{args.module_prefix}-client-openapi")

    module_entries = "\n".join(f"                <module>{module_name}</module>" for module_name in module_names)

    start_optional = []
    if args.with_backend:
        start_optional.append(optional_dependency_xml(group_id, f"{args.module_prefix}-adapter-backend"))
    if args.with_openapi:
        start_optional.append(optional_dependency_xml(group_id, f"{args.module_prefix}-client-openapi"))

    client_optional = []
    app_optional = []
    adapter_optional = []
    if args.with_openapi:
        openapi_dep = optional_dependency_xml(group_id, f"{args.module_prefix}-client-openapi")
        client_optional.append(openapi_dep)
        app_optional.append(openapi_dep)
        adapter_optional.append(openapi_dep)

    return {
        "__GROUP_ID__": group_id,
        "__PROJECT_NAME__": args.project_name,
        "__PROJECT_VERSION__": args.version,
        "__MODULE_PREFIX__": args.module_prefix,
        "__BASE_PACKAGE__": base_package,
        "__BASE_PACKAGE_PATH__": base_package.replace(".", "/"),
        "__JAVA_VERSION__": args.java_version,
        "__SPRING_BOOT_VERSION__": args.spring_boot_version,
        "__APPLICATION_CLASS__": application_class,
        "__MODULE_ENTRIES__": module_entries,
        "__CLIENT_OPTIONAL_DEPENDENCIES__": ("\n".join(client_optional) + "\n") if client_optional else "",
        "__START_OPTIONAL_DEPENDENCIES__": ("\n".join(start_optional) + "\n") if start_optional else "",
        "__APP_OPTIONAL_DEPENDENCIES__": ("\n".join(app_optional) + "\n") if app_optional else "",
        "__ADAPTER_OPTIONAL_DEPENDENCIES__": ("\n".join(adapter_optional) + "\n") if adapter_optional else "",
        "__AI_TOOL__": ai_tool,
        "__AI_GUIDANCE_PATH__": resolve_ai_guidance_path(ai_tool),
        "__BACKEND_COLA_SKILL_TARGETS__": ", ".join(skill_target_paths),
        "__BACKEND_COLA_SKILL_STATUS__": (
            "已按当前 AI Coding 工具初始化"
            if not args.skip_backend_cola_skill
            else "已按参数跳过初始化"
        ),
    }


def render_text(raw: str, replacements: dict[str, str]) -> str:
    rendered = normalize_template(raw)
    for key, value in replacements.items():
        rendered = rendered.replace(key, value)
    return rendered


def render_path(raw_path: str, replacements: dict[str, str]) -> Path:
    rendered = raw_path
    for key, value in replacements.items():
        rendered = rendered.replace(key, value)
    return Path(rendered)


def collect_templates(args: argparse.Namespace) -> dict[str, str]:
    templates = dict(COMMON_TEMPLATES)
    if args.with_openapi:
        templates.update(OPENAPI_TEMPLATES)
    if args.with_backend:
        templates.update(BACKEND_TEMPLATES)
    return templates


def copy_backend_cola_skill(target_dir: Path, ai_tool: str) -> list[Path]:
    script_path = Path(__file__).resolve()
    skill_hub_root = script_path.parents[2]
    source_skill_dir = skill_hub_root / "backend-cola-dev"

    if not source_skill_dir.exists():
        print(f"[WARN] backend-cola-dev skill not found: {source_skill_dir}")
        return []

    copied_targets: list[Path] = []
    for skill_dir in resolve_project_skill_dirs(target_dir, ai_tool):
        target_skill_dir = skill_dir / "backend-cola-dev"
        target_skill_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source_skill_dir, target_skill_dir, dirs_exist_ok=True)
        copied_targets.append(target_skill_dir)
    return copied_targets


def write_templates(target_dir: Path, templates: dict[str, str], replacements: dict[str, str]) -> list[Path]:
    generated_files: list[Path] = []
    for relative_path, template in templates.items():
        output_path = target_dir / render_path(relative_path, replacements)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(render_text(template, replacements), encoding="utf-8")
        generated_files.append(output_path)
    return generated_files


def main() -> int:
    args = parse_args()
    try:
        replacements = build_replacements(args)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        return 1
    output_root = Path(args.output_dir).resolve()
    project_dir = output_root / args.project_name

    if project_dir.exists():
        if not args.force:
            print(f"[ERROR] Target directory already exists: {project_dir}")
            print("Use --force to overwrite it.")
            return 1
        shutil.rmtree(project_dir)

    project_dir.mkdir(parents=True, exist_ok=True)

    templates = collect_templates(args)
    generated_files = write_templates(project_dir, templates, replacements)
    skill_targets: list[Path] = []
    ai_tool = normalize_ai_tool(args.ai_tool)
    if not args.skip_backend_cola_skill:
        skill_targets = copy_backend_cola_skill(project_dir, ai_tool)

    print(f"[OK] Generated project scaffold at: {project_dir}")
    print(f"[OK] Files written: {len(generated_files)}")
    print(f"[OK] Base package: {replacements['__BASE_PACKAGE__']}")
    print("Modules:")
    for line in replacements["__MODULE_ENTRIES__"].splitlines():
        print(f"  {line.strip().replace('<module>', '').replace('</module>', '')}")
    print(f"[OK] AI coding tool: {ai_tool}")
    if args.skip_backend_cola_skill:
        print("[OK] backend-cola-dev skill bootstrap skipped by option.")
    elif skill_targets:
        print("[OK] Initialized backend-cola-dev at:")
        for skill_target in skill_targets:
            print(f"  {skill_target.relative_to(project_dir)}")
    else:
        print("[WARN] backend-cola-dev skill bootstrap was not completed.")
    print("Next:")
    print("  1. Replace the default parent/BOM if your team has one.")
    print("  2. Rename the sample health domain into your first real domain.")
    print("  3. Use backend-cola-dev for follow-up COLA backend development in this project.")
    print("  4. Add project-specific middleware only after the scaffold is stable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
