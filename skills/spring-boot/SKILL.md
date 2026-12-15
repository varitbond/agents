---
name: spring-boot
description: "Spring Boot conventions: constructor injection, YAML/profile configuration, package-by-feature structure, SLF4J logging, JPA/parameterized-query input handling, and the Maven/Gradle build-and-verify workflow. Use when writing or reviewing Spring Boot Java/Kotlin code (.java, .kt)."
---

# Spring Boot

Guidelines for building Spring Boot applications.

**When to load:** writing or reviewing Spring Boot code (`.java`, `.kt`), its configuration, or its build setup.

## General

- Make only high-confidence suggestions when reviewing code changes
- Write maintainable code; comment on why non-obvious design decisions were made
- Handle edge cases and write clear exception handling
- Note the usage and purpose of libraries/external dependencies in comments where it isn't obvious

## Dependency injection

- Constructor injection for all required dependencies
- Dependency fields are `private final`

## Configuration

- YAML (`application.yml`) for externalized configuration
- Spring profiles per environment (dev, test, prod)
- `@ConfigurationProperties` for type-safe configuration binding
- Externalize secrets via environment variables or a secret manager — never in config files

## Code organization

- Package by feature/domain, not by layer
- Keep controllers thin, services focused, repositories simple
- Utility classes are `final` with a private constructor

## Service layer

- Business logic lives in `@Service`-annotated classes
- Services are stateless and testable; inject repositories via the constructor
- Method signatures use domain IDs or DTOs, not exposed repository entities, unless there's a specific reason to

## Logging

- SLF4J for all logging: `private static final Logger logger = LoggerFactory.getLogger(MyClass.class);`
- No direct Logback/Log4j2 use, no `System.out.println()`
- Parameterized logging: `logger.info("User {} logged in", userId);`

## Security and input handling

- Parameterized queries always — Spring Data JPA or `NamedParameterJdbcTemplate` — never string-concatenated SQL
- Validate request bodies and parameters with JSR-380 annotations (`@NotNull`, `@Size`, ...) and `BindingResult`

## Build and verification

- After adding or modifying code, verify the project still builds
- Maven: `mvn clean package`; Gradle: `./gradlew build` (`gradlew.bat build` on Windows)
- Ensure all tests pass as part of the build

## Useful commands

| Gradle | Maven | Description |
|---|---|---|
| `./gradlew bootRun` | `./mvnw spring-boot:run` | Run the application |
| `./gradlew build` | `./mvnw package` | Build the application |
| `./gradlew test` | `./mvnw test` | Run tests |
| `./gradlew bootJar` | `./mvnw spring-boot:repackage` | Package as a JAR |
| `./gradlew bootBuildImage` | `./mvnw spring-boot:build-image` | Package as a container image |
