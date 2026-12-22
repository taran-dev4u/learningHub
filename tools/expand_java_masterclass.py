import os
import sys
import tempfile
import time
import re
import html as html_lib

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def atomic_write(filepath, content):
    d = os.path.dirname(os.path.abspath(filepath))
    with tempfile.NamedTemporaryFile('w', dir=d, delete=False, encoding='utf-8', newline='\n') as tf:
        tf.write(content)
        temp_name = tf.name
    for attempt in range(4):
        try:
            os.replace(temp_name, filepath)
            break
        except OSError:
            if attempt == 3:
                raise
            time.sleep(0.1 * (attempt + 1))
    if os.path.exists(temp_name):
        try:
            os.unlink(temp_name)
        except OSError:
            pass


# 55 Concepts across 11 Subsections (14.1.1 to 14.11.5)
JAVA_SUBSECTIONS = [
    {
        "num": "14.1",
        "title": "JVM Internals, Memory Architecture, Garbage Collection & Modern Java",
        "desc": "Class loading, tiered C1/C2 JIT compilation vs GraalVM AOT, JVM memory regions, G1/Generational ZGC/Shenandoah collectors, Java 17/21/25 language features, and Compact Object Headers.",
        "concepts": [
            ("14.1.1", "ClassLoader Subsystem, Bytecode Execution, JIT (C1/C2) & GraalVM Native Image",
             "Parent-delegation class loading (Bootstrap, Platform, App), interpreter profiling to C1/C2 JIT machine code (inlining, escape analysis), and GraalVM closed-world AOT binaries.",
             "https://www.youtube.com/watch?v=DbtjV6AfjTY", "00:00", "TechStartUp", "https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-5.html"),
            ("14.1.2", "JVM Runtime Data Areas: Heap, Thread Stacks, Metaspace, Code Cache & Direct Memory",
             "Memory layout across Young/Old Heap, per-thread stack frames, native Metaspace class metadata, JIT Code Cache exhaustion traps, and off-heap ByteBuffer direct memory.",
             "https://www.youtube.com/watch?v=Ooh1X6CUbtc", "00:00", "Concept Over Code", "https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html#jvms-2.5"),
            ("14.1.3", "Garbage Collection Internals: Generational Hypothesis, G1 GC, ZGC & Shenandoah",
             "Region-based G1 GC (Remembered Sets, Humongous objects, Mixed GC pauses) vs concurrent colored-pointer Generational ZGC achieving sub-millisecond pauses on massive heaps.",
             "https://www.youtube.com/watch?v=qmVtSGUrQ04", "00:00", "CyberJAR", "https://docs.oracle.com/en/java/javase/21/gctuning/introduction-garbage-collection-tuning.html"),
            ("14.1.4", "Modern Java (17/21/25): Records, Sealed Classes, Pattern Matching & Stream Gatherers",
             "Modeling immutable DTOs with Records, closed algebraic domain hierarchies via sealed interfaces, exhaustive switch pattern matching, and Stream Gatherers.",
             "https://www.youtube.com/watch?v=0Yqp50MQMQ0", "00:00", "The Curious Coder", "https://docs.oracle.com/en/java/javase/21/language/java-language-changes-release.html"),
            ("14.1.5", "Object Memory Layout (JOL), Compact Object Headers (JEP 450/519) & Escape Analysis",
             "Inspecting Mark Word, Klass pointer compression (-XX:+UseCompressedOops), 64-bit Compact Object Headers saving 10-20% heap RAM, and scalar replacement via escape analysis.",
             "https://www.youtube.com/watch?v=3odBn_uux8M", "00:00", "Nehil Parashar", "https://openjdk.org/jeps/450"),
        ],
    },
    {
        "num": "14.2",
        "title": "Java Memory Model (JMM), Concurrency & Project Loom Virtual Threads",
        "desc": "Hardware-independent happens-before ordering, lock-free VarHandle CAS atomics, ThreadPoolExecutor sizing, CompletableFuture/Reactor, Java 21+ Virtual Threads, and ConcurrentHashMap/ScopedValue.",
        "concepts": [
            ("14.2.1", "Java Memory Model (JMM): Happens-Before, volatile, synchronized & VarHandle CAS",
             "Preventing CPU reordering and visibility bugs with happens-before edges, monitor locks, volatile memory barriers, and AtomicReference/VarHandle lock-free CAS loops.",
             "https://www.youtube.com/watch?v=IlWA7mMmPtM", "00:00", "The Java Loom", "https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html#jls-17.4"),
            ("14.2.2", "Concurrent Primitives: ThreadPoolExecutor Sizing, ForkJoinPool, ReentrantLock & StampedLock",
             "Configuring core/max threads, bounded queues, and CallerRunsPolicy backpressure, work-stealing ForkJoinPool mechanics, and optimistic reads with StampedLock.",
             "https://www.youtube.com/watch?v=ahBC69_iyk4", "00:00", "Defog Tech", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html"),
            ("14.2.3", "Async Composition: CompletableFuture Pipelines & Project Reactor (Mono / Flux)",
             "Chaining non-blocking futures with thenCompose/allOf on dedicated executors vs backpressure-aware Reactive Streams (Mono/Flux) without blocking Netty event loops.",
             "https://www.youtube.com/watch?v=qErXk0dv780", "00:00", "Kopi C", "https://projectreactor.io/docs/core/release/reference/"),
            ("14.2.4", "Project Loom (Java 21+): Virtual Threads, Carrier Pinning & Structured Concurrency",
             "M:N user-mode continuations on ForkJoinPool carriers for million-connection I/O, eliminating synchronized pinning (JEP 491), and StructuredTaskScope cancellation.",
             "https://www.youtube.com/watch?v=0NtIcbSsjBc", "00:00", "ByteMonk", "https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html"),
            ("14.2.5", "Thread-Safe Collections & Context: ConcurrentHashMap, ScopedValue & ThreadLocal Leaks",
             "Per-bin CAS + synchronized node locking in ConcurrentHashMap, why ThreadLocal causes leaks/bloat on thread pools & virtual threads, and immutable ScopedValue propagation.",
             "https://www.youtube.com/watch?v=umQvubq_Y1w", "00:00", "Code With K5KC", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html"),
        ],
    },
    {
        "num": "14.3",
        "title": "Spring Core Container, AOP Proxies & Boot Auto-Configuration",
        "desc": "IoC container bean lifecycle, JDK Dynamic vs CGLIB proxy mechanics, @Conditional auto-configuration internals, immutable @ConfigurationProperties, and Spring AOT/AppCDS/CRaC startup optimization.",
        "concepts": [
            ("14.3.1", "Spring IoC Container & Bean Lifecycle: ApplicationContext, BeanPostProcessor & Scopes",
             "BeanDefinition scanning, constructor injection vs circular dependency traps, BeanPostProcessor hooks, @PostConstruct/@PreDestroy, and singleton/request/prototype scope mismatches.",
             "https://www.youtube.com/watch?v=-TldvjsoB-s", "00:00", "RM Daily Life 🎥💻", "https://docs.spring.io/spring-framework/reference/core/beans.html"),
            ("14.3.2", "Spring AOP & Dynamic Proxies: JDK Proxy vs CGLIB Subclassing & Self-Invocation",
             "How Spring weaves @Aspect, @Async, @Cacheable, and @Transactional via runtime proxies, why internal this.method() calls bypass proxies, and @Order precedence.",
             "https://www.youtube.com/watch?v=Ynfso9cG60I", "00:00", "Spring Universe", "https://docs.spring.io/spring-framework/reference/core/aop.html"),
            ("14.3.3", "Spring Boot Auto-Configuration: AutoConfiguration.imports, @Conditional & Starters",
             "Deconstructing @EnableAutoConfiguration, classpath loading via AutoConfiguration.imports, @ConditionalOnClass/@ConditionalOnMissingBean, and authoring custom Spring starters.",
             "https://www.youtube.com/watch?v=Ui7KBN7Xiro", "00:00", "Java is Awesome", "https://docs.spring.io/spring-boot/reference/using/auto-configuration.html"),
            ("14.3.4", "Configuration, Profiles & Validation: @ConfigurationProperties & Jakarta Validation",
             "Type-safe immutable @ConfigurationProperties records with @Validated Jakarta constraints, Spring profiles, and externalized Kubernetes ConfigMap/Secret binding.",
             "https://www.youtube.com/watch?v=mnQFYvpe-dg", "00:00", "SystemDR - Scalable System Design", "https://docs.spring.io/spring-boot/reference/actuator/index.html"),
            ("14.3.5", "Fast Startup Engines: Spring AOT, AppCDS Class Data Sharing & Project CRaC",
             "Cutting Spring Boot cold starts from seconds to milliseconds using Build-Time AOT processing, JDK AppCDS shared class archives, and CRaC checkpoint/restore.",
             "https://www.youtube.com/watch?v=UVFJ0VXWBZo", "00:00", "Spring I/O", "https://docs.spring.io/spring-boot/reference/packaging/efficient.html"),
        ],
    },
    {
        "num": "14.4",
        "title": "Web MVC, WebFlux, GraphQL, gRPC & API Design",
        "desc": "Tomcat + Virtual Threads vs Netty WebFlux, Servlet Filters and RFC 9457 ProblemDetail, RestClient/@HttpExchange/WebClient, Spring for GraphQL DataLoader and gRPC-Java, and Spring Cloud Gateway.",
        "concepts": [
            ("14.4.1", "Spring Web MVC vs WebFlux: Tomcat + Virtual Threads vs Netty Event Loop",
             "DispatcherServlet request lifecycle, scaling blocking JDBC workloads cleanly on Tomcat + Virtual Threads vs Netty WebFlux backpressure for high-fanout streaming.",
             "https://www.youtube.com/watch?v=AZrVgdqU0Fs", "00:00", "Selenium Express", "https://docs.spring.io/spring-framework/reference/web/webmvc.html"),
            ("14.4.2", "Filters, HandlerInterceptors, Jackson Tuning & RFC 9457 ProblemDetail Errors",
             "Choosing OncePerRequestFilter vs HandlerInterceptor, optimizing Jackson ObjectMapper serialization, and standardizing REST error payloads via @RestControllerAdvice + ProblemDetail.",
             "https://www.youtube.com/watch?v=jP35fBQvJpE", "00:00", "Learn Programming With Vivek", "https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-ann-rest-exceptions.html"),
            ("14.4.3", "HTTP Clients: RestClient, @HttpExchange Interfaces, WebClient & Connection Pooling",
             "Adopting Spring 6.1 fluent RestClient and declarative @HttpExchange proxies over legacy RestTemplate, tuning Apache/Reactor HTTP connection pools, and per-route timeouts.",
             "https://www.youtube.com/watch?v=Kv6JEn5HL-M", "00:00", "Maciej Walkowiak 🍃 Spring Academy", "https://docs.spring.io/spring-framework/reference/integration/rest-clients.html"),
            ("14.4.4", "Spring for GraphQL (BatchMapping DataLoader) & High-Throughput gRPC-Java",
             "Eliminating GraphQL N+1 resolver storms with @BatchMapping DataLoaders, and building low-latency Protobuf gRPC-Java microservices with Virtual Thread executors.",
             "https://www.youtube.com/watch?v=N6KA-zuIxvo", "00:00", "Abstract Algorithms", "https://docs.spring.io/spring-graphql/reference/"),
            ("14.4.5", "Spring Cloud Gateway, OpenAPI 3.1 (springdoc) & Edge Traffic Policies",
             "Configuring reactive gateway routes, Redis Token-Bucket rate limiters, OAuth2 TokenRelay filters, and auto-generating contract-first OpenAPI 3.1 docs via springdoc.",
             "https://www.youtube.com/watch?v=HohIIDGFb-I", "00:00", "CYPCODE", "https://springdoc.org/"),
        ],
    },
    {
        "num": "14.5",
        "title": "Spring Data JPA, Hibernate Internals & Transaction Management",
        "desc": "Hibernate Persistence Context dirty checking, eliminating N+1 queries with JOIN FETCH and DTO projections, @Transactional propagation and locking, HikariCP pool sizing, and Flyway/Liquibase migrations.",
        "concepts": [
            ("14.5.1", "Hibernate Persistence Context: Entity States, Dirty Checking & OSIV Anti-Pattern",
             "Transient/Managed/Detached/Removed lifecycles, L1 identity map & automatic flush dirty checking, and why disabling Open-Session-In-View (spring.jpa.open-in-view=false) prevents pool stalls.",
             "https://www.youtube.com/watch?v=0pcWJ3jIUXA", "00:00", "Learn Programming With Vivek", "https://docs.spring.io/spring-data/jpa/reference/"),
            ("14.5.2", "Eliminating the N+1 Query Problem: JOIN FETCH, @EntityGraph, @BatchSize & DTOs",
             "Diagnosing lazy association query explosions, fixing them via JOIN FETCH / @EntityGraph, avoiding Hibernate HHH90003004 in-memory pagination, and read-only DTO/Record projections.",
             "https://www.youtube.com/watch?v=QNgmrDKEPtE", "00:00", "Amigoscode", "https://docs.hibernate.org/orm/6.4/userguide/html_single/"),
            ("14.5.3", "Declarative Transactions (@Transactional): Propagation, Rollback Rules & Locking",
             "REQUIRED vs REQUIRES_NEW connection exhaustion traps, why checked exceptions do not roll back by default, readOnly=true optimizations, and @Version optimistic locking.",
             "https://www.youtube.com/watch?v=IPUUzY27Gto", "00:00", "Java Code House", "https://docs.spring.io/spring-framework/reference/data-access/transaction.html"),
            ("14.5.4", "HikariCP Connection Pool Sizing, JDBC Batching & Spring Data JDBC / jOOQ",
             "Sizing HikariCP pools with PostgreSQL core formulas, enabling rewriteBatchedStatements/hibernate.jdbc.batch_size, and choosing jOOQ/Spring Data JDBC for SQL-heavy services.",
             "https://www.youtube.com/watch?v=PoEr3wCZvK4", "00:00", "Java Tech Solutions ", "https://github.com/brettwooldridge/HikariCP"),
            ("14.5.5", "Schema Evolution in CI/CD: Flyway vs Liquibase Zero-Downtime Migrations",
             "Versioning database DDL cleanly in Spring Boot startup or CI/CD pipelines using Flyway/Liquibase checksums, lock timeouts, and Expand-Contract backwards compatibility.",
             "https://www.youtube.com/watch?v=w12DsiqpxEg", "00:00", "Java Techie", "https://docs.spring.io/spring-boot/how-to/data-initialization.html"),
        ],
    },
    {
        "num": "14.6",
        "title": "Spring Security, OAuth2/OIDC & Zero-Trust Hardening",
        "desc": "SecurityFilterChain architecture, stateless JWT/JWKS OAuth2 resource servers, BFF token relay and CSRF/CORS hardening, Spring Cloud Vault secrets, and OWASP/SBOM supply-chain checks.",
        "concepts": [
            ("14.6.1", "Spring Security Architecture: SecurityFilterChain, DelegatingFilterProxy & Method Security",
             "How servlet requests traverse FilterChainProxy, AuthenticationManager provider delegation, SecurityContextHolder propagation, and @PreAuthorize SpEL method guards.",
             "https://www.youtube.com/watch?v=234brB8Nthw", "00:00", "Java Full Stack Interview Questions & Answers", "https://docs.spring.io/spring-security/reference/servlet/architecture.html"),
            ("14.6.2", "Stateless JWT, OAuth2 Resource Server & OIDC: JWKS Rotation, RBAC & Scopes",
             "Validating RS256/ES256 JWT signatures against cached JWKS endpoints, mapping custom scope/role claims to GrantedAuthority, and stateless SessionCreationPolicy.STATELESS.",
             "https://www.youtube.com/watch?v=Bu2pvcrmRHg", "00:00", "Secure AI Learning Lab", "https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html"),
            ("14.6.3", "OAuth2 Client, BFF Token Relay, CSRF/CORS Hardening & Security Headers",
             "Implementing Backend-for-Frontend (BFF) confidential OAuth2 clients so SPAs never hold raw JWTs in localStorage, strict CORS allowlists, CSRF tokens, and CSP headers.",
             "https://www.youtube.com/watch?v=YHWfJHKGYGI", "00:00", "The Dev World - by Sergio Lema", "https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html"),
            ("14.6.4", "Secrets Management & Multi-Tenancy: Spring Cloud Vault, KMS & Tenant Isolation",
             "Injecting dynamic short-lived database credentials via Spring Cloud Vault / AWS Secrets Manager, rotating leases automatically, and propagating tenant IDs safely.",
             "https://www.youtube.com/watch?v=E9XDfOVNN2U", "00:00", "HashiCorp, an IBM Company", "https://docs.spring.io/spring-cloud-vault/reference/"),
            ("14.6.5", "Supply-Chain Security & Dependency Auditing: OWASP Dependency-Check & SBOMs",
             "Automating CVE scanning in Maven/Gradle builds via OWASP Dependency-Check/Trivy, publishing CycloneDX SBOMs in Spring Boot 3.3+, and pinning Spring BOM versions.",
             "https://www.youtube.com/watch?v=43Qq3Ls2_jA", "00:00", "cyber._Sec._", "https://jeremylong.github.io/DependencyCheck/"),
        ],
    },
    {
        "num": "14.7",
        "title": "Microservice Resilience, Caching & Event-Driven Messaging",
        "desc": "Resilience4j circuit breakers/retries/bulkheads, two-level Caffeine + Redis caching, Spring for Apache Kafka DLT/retries, Transactional Outbox and Sagas, and Spring Batch/ShedLock.",
        "concepts": [
            ("14.7.1", "Resilience4j Fault Tolerance: Circuit Breakers, Jittered Retries, Bulkheads & TimeLimiters",
             "Count/Time-based sliding window Circuit Breakers, jittered exponential backoff Retries for idempotent calls, Semaphore vs ThreadPool Bulkheads, and cascading failure isolation.",
             "https://www.youtube.com/watch?v=9AXAUlp3DBw", "00:00", "Daily Code Buffer", "https://resilience4j.readme.io/docs/getting-started-3"),
            ("14.7.2", "Distributed Caching in Spring: @Cacheable, Caffeine L1 + Redis L2 & Stampede Prevention",
             "Configuring Spring Cache abstraction with ultra-fast in-memory Caffeine L1 + Redis L2 layers, sync=true per-key stampede locking, and JSON/Jackson serializer versioning.",
             "https://www.youtube.com/watch?v=Kpqt9xXsB-0", "00:00", "vlogize", "https://docs.spring.io/spring-boot/reference/io/caching.html"),
            ("14.7.3", "Spring for Apache Kafka: Producer acks=all, @KafkaListener Concurrency & DLT Retries",
             "Configuring idempotent KafkaTemplate producers, @KafkaListener batch/manual acks, and non-blocking exponential @RetryableTopic with Dead-Letter Topic (DLT) handlers.",
             "https://www.youtube.com/watch?v=aNBSd7T-RGA", "00:00", "Java Techie", "https://docs.spring.io/spring-kafka/reference/"),
            ("14.7.4", "Distributed Data Consistency: Transactional Outbox (Debezium), Sagas & Idempotency",
             "Eliminating dual-write DB+Kafka failures via atomic Outbox table writes + Debezium CDC, orchestrating Saga compensating transactions, and idempotent consumer deduplication.",
             "https://www.youtube.com/watch?v=ebLn2LqD-RI", "00:00", "Concept && Coding - by Shrayansh", "https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html"),
            ("14.7.5", "Spring Batch & Distributed Scheduling: Chunk Processing, Restartability & ShedLock",
             "Processing multi-million-row ETL jobs with Spring Batch fault-tolerant chunk ItemReader/ItemWriter/skip policies, and preventing duplicate @Scheduled cron runs via ShedLock.",
             "https://www.youtube.com/watch?v=DSl4xF5itaE", "00:00", "Bayonne Sensei", "https://docs.spring.io/spring-batch/reference/"),
        ],
    },
    {
        "num": "14.8",
        "title": "Spring AI, Observability & OpenTelemetry Production Telemetry",
        "desc": "Kubernetes Actuator probes and graceful shutdown, Micrometer Observation and OpenTelemetry tracing, Prometheus histograms and JSON MDC logging, Spring AI RAG/MCP agents, and Pyroscope continuous profiling.",
        "concepts": [
            ("14.8.1", "Spring Boot Actuator: Kubernetes Probes (Liveness/Readiness) & Graceful Shutdown",
             "Separating /actuator/health/liveness from /readiness to avoid cascading DB restart loops, securing Actuator ports, and draining active Tomcat requests on SIGTERM.",
             "https://www.youtube.com/watch?v=EruopVZZUw4", "00:00", "Tech Secrets Hidden", "https://docs.spring.io/spring-boot/reference/actuator/index.html"),
            ("14.8.2", "Micrometer Observation API & OpenTelemetry: Distributed Tracing & Context Propagation",
             "Instrumenting HTTP, Kafka, and JDBC spans once via Micrometer Observation API, exporting W3C traceparent headers to OTLP/Jaeger, and propagating context across Virtual Threads.",
             "https://www.youtube.com/watch?v=lbrZ25eKUoI", "00:00", "raksrahul", "https://docs.spring.io/spring-boot/reference/actuator/tracing.html"),
            ("14.8.3", "High-Cardinality Metrics & Structured Logging: Prometheus Histograms, Logback & MDC",
             "Configuring SLA/SLO percentile buckets without label cardinality explosion, emitting ECS/Logstash structured JSON logs, and injecting traceId/spanId via SLF4J MDC.",
             "https://www.youtube.com/watch?v=kdmoHza4Ip8", "00:00", "Bite Technology", "https://docs.spring.io/spring-boot/reference/features/logging.html"),
            ("14.8.4", "Spring AI Framework: ChatClient, Tool Calling, Pgvector RAG & MCP Integration",
             "Building production LLM services in Java using fluent ChatClient, Advisor RAG pipelines over Pgvector/Redis, @Tool function calling, Structured Output converters, and MCP.",
             "https://www.youtube.com/watch?v=azKntWC6d3w", "00:00", "TechyTacos", "https://docs.spring.io/spring-ai/reference/"),
            ("14.8.5", "Continuous Profiling & Alerting: Grafana Pyroscope, SLO Burn Alerts & GC Telemetry",
             "Streaming low-overhead JFR/async-profiler CPU and heap allocation profiles into Grafana Pyroscope linked to OpenTelemetry trace exemplars.",
             "https://www.youtube.com/watch?v=XL2yTCPy2e0", "00:00", "Grafana", "https://grafana.com/docs/pyroscope/latest/"),
        ],
    },
    {
        "num": "14.9",
        "title": "Testing Engineering: Unit, Slices, Contracts & Testcontainers",
        "desc": "Spring Boot test slices and context caching, Testcontainers with @ServiceConnection, Mockito/WireMock external stubbing, ArchUnit and Spring Cloud Contract fitness, and JMH/Awaitility.",
        "concepts": [
            ("14.9.1", "Spring Boot Testing Pyramid: @WebMvcTest / @DataJpaTest Slices & Context Caching",
             "Accelerating CI with Spring TestContext caching vs @MockitoBean cache-key invalidation traps, slice testing controllers/JPA queries, and @Transactional test rollback.",
             "https://www.youtube.com/watch?v=ijqWgKTe_tU", "00:00", "Learn Programming With Vivek", "https://docs.spring.io/spring-boot/reference/testing/index.html"),
            ("14.9.2", "Integration Testing with Testcontainers: PostgreSQL, Kafka & @ServiceConnection",
             "Spinning up real ephemeral PostgreSQL, Kafka, and Redis containers in JUnit 5 via @ServiceConnection without manual DynamicPropertySource boilerplate.",
             "https://www.youtube.com/watch?v=yuOv-wRvCMI", "00:00", "Dan Vega", "https://docs.spring.io/spring-boot/reference/testing/testcontainers.html"),
            ("14.9.3", "Mocking & HTTP Verification: Mockito, @MockitoBean, WireMock & MockRestServiceServer",
             "Simulating downstream HTTP timeouts, 429s, and circuit breaker open states deterministically in integration suites using WireMock and Spring's MockRestServiceServer.",
             "https://www.youtube.com/watch?v=1fLNqzmnLXc", "00:00", "SivaLabs", "https://wiremock.org/docs/"),
            ("14.9.4", "Consumer-Driven Contracts & Architecture Fitness: Spring Cloud Contract & ArchUnit",
             "Enforcing hexagonal/layered package boundaries and cyclic-dependency bans in CI via ArchUnit, plus producer/consumer contract verification via Spring Cloud Contract.",
             "https://www.youtube.com/watch?v=zZNYWodh2A4", "00:00", "Patrick Zinner", "https://www.archunit.org/userguide/html/000_Index.html"),
            ("14.9.5", "Concurrency & Load Testing: Awaitility Async Assertions & JMH Microbenchmarks",
             "Writing deterministic async Kafka/event assertions with Awaitility instead of Thread.sleep(), and measuring true JVM throughput with JMH (Blackhole, warmup iterations).",
             "https://www.youtube.com/watch?v=Bi0E7w1ZFFA", "00:00", "Devoxx", "https://github.com/openjdk/jmh"),
        ],
    },
    {
        "num": "14.10",
        "title": "Build Systems, Containers & Cloud-Native JVM Packaging",
        "desc": "Maven vs Gradle build caching and BOMs, Spring Modulith and Hexagonal architecture, Paketo Buildpacks and Jib layered images, Kubernetes JVM memory sizing, and GraalVM Native Image trade-offs.",
        "concepts": [
            ("14.10.1", "Maven vs Gradle Build Performance: Build Caching, Parallel Builds & Dependency Locking",
             "Slashing CI build times with Gradle remote build cache / mvnd, reproducible dependency locking, and strict Spring Boot BOM version management.",
             "https://www.youtube.com/watch?v=lsOkZpb7i2M", "00:00", "Devoxx", "https://docs.gradle.org/current/userguide/build_cache.html"),
            ("14.10.2", "Modular Monoliths & Hexagonal Architecture: Ports/Adapters & Spring Modulith",
             "Structuring bounded contexts with Hexagonal Ports & Adapters, verifying module encapsulation with Spring Modulith, and outbox-backed internal ApplicationModuleListener events.",
             "https://www.youtube.com/watch?v=uvlXQ4w-l94", "00:00", "ByteMonk", "https://docs.spring.io/spring-modulith/reference/"),
            ("14.10.3", "OCI Container Packaging: Paketo Buildpacks, Google Jib & Distroless jlink Images",
             "Building layered Spring Boot OCI images without Dockerfiles via Paketo Buildpacks or Jib (separating dependencies from app classes) and minimal jlink Distroless JREs.",
             "https://www.youtube.com/watch?v=d7Mv1JTrk80", "00:00", "Spring I/O", "https://docs.spring.io/spring-boot/reference/packaging/container-images/index.html"),
            ("14.10.4", "Kubernetes JVM Sizing: Cgroup Awareness, -XX:MaxRAMPercentage & CPU Throttling",
             "Leaving 25-30% container RAM headroom for Metaspace/CodeCache/Threads/Direct buffers (-XX:MaxRAMPercentage=70.0) to stop Exit 137 OOMKills, and avoiding CFS CPU throttling.",
             "https://www.youtube.com/watch?v=HoDaLc4K-48", "00:00", "Interview Prep Hub", "https://docs.oracle.com/en/java/javase/21/docs/specs/man/java.html"),
            ("14.10.5", "Native Compilation vs JIT: GraalVM Native Image Metadata & PGO Trade-Offs",
             "Comparing sub-100ms startup and tiny RSS of GraalVM Native Image against C2 JIT peak throughput, reflection reachability hints, and Profile-Guided Optimization (PGO).",
             "https://www.youtube.com/watch?v=FjRBHKUP-NA", "00:00", "Dan Vega", "https://docs.spring.io/spring-boot/reference/packaging/native-image/index.html"),
        ],
    },
    {
        "num": "14.11",
        "title": "Production JVM Diagnostics & Incident Runbooks",
        "desc": "Always-on JFR and async-profiler flame graphs, live jcmd thread/NMT diagnostics, Eclipse MAT memory leak forensics, HikariCP/Virtual Thread pinning triage, and GC pause storm playbooks.",
        "concepts": [
            ("14.11.1", "Production Profiling: Java Flight Recorder (JFR) & async-profiler Flame Graphs",
             "Recording <1% overhead continuous JFR flight recordings in production and generating native+Java CPU/allocation flame graphs via async-profiler.",
             "https://www.youtube.com/watch?v=r5fQw4nHux0", "00:00", "Production-Grade Engineering", "https://dev.java/learn/jvm/jfr/"),
            ("14.11.2", "Live Troubleshooting with jcmd: Thread Dumps, Heap Histograms & Native Memory Tracking",
             "Inspecting live production JVMs without restarts: Thread.print deadlock detection, GC.class_histogram live object counts, and VM.native_memory off-heap NMT diffing.",
             "https://www.youtube.com/watch?v=RpfuiA7QJUc", "00:00", "yCrash", "https://docs.oracle.com/en/java/javase/21/troubleshoot/diagnostic-tools.html"),
            ("14.11.3", "Memory Leak & OOM Runbook: Eclipse MAT Dominator Trees & Metaspace/Direct Leaks",
             "Capturing -XX:+HeapDumpOnOutOfMemoryError dumps cleanly, tracing GC Root retention paths in Eclipse MAT Dominator Trees, and debugging off-heap DirectByteBuffer/Metaspace leaks.",
             "https://www.youtube.com/watch?v=SuguH8YBl5g", "00:00", "yCrash", "https://eclipse.dev/mat/"),
            ("14.11.4", "Thread Starvation, HikariCP Pool Exhaustion & Virtual Thread Pinning Triage",
             "Diagnosing ConnectionTimeout / pool-starvation cascades, spotting synchronized carrier-thread pinning via -Djdk.tracePinnedThreads=full, and tuning socket/pool timeouts.",
             "https://www.youtube.com/watch?v=qBMMnYQ9moM", "00:00", "DevDecoded", "https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html"),
            ("14.11.5", "GC Pause Storm & CPU Spike Playbook: Allocation Rate Reduction & ZGC Tuning",
             "Analyzing -Xlog:gc* logs for allocation-rate spikes, Humongous G1 allocations, and to-space exhaustion, switching latency-critical services to Generational ZGC, and canary rollbacks.",
             "https://www.youtube.com/watch?v=64_OnXWnIEw", "00:00", "TechPathway", "https://docs.oracle.com/en/java/javase/21/gctuning/z-garbage-collector.html"),
        ],
    },
]

JAVA_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://docs.spring.io/spring-boot/reference/index.html" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Spring Boot Reference Documentation</span><span class="res-source">Spring</span></a>
        <a class="res-link" href="https://docs.spring.io/spring-framework/reference/index.html" target="_blank" rel="noopener"><span class="res-icon">🧱</span><span class="res-title">Spring Framework Core, AOP &amp; Web Reference</span><span class="res-source">Spring</span></a>
        <a class="res-link" href="https://docs.oracle.com/javase/specs/jvms/se21/html/index.html" target="_blank" rel="noopener"><span class="res-icon">🔬</span><span class="res-title">Java Virtual Machine Specification (SE 21)</span><span class="res-source">Oracle</span></a>
        <a class="res-link" href="https://docs.spring.io/spring-data/jpa/reference/" target="_blank" rel="noopener"><span class="res-icon">🗄️</span><span class="res-title">Spring Data JPA &amp; Query Optimization Guide</span><span class="res-source">Spring</span></a>
        <a class="res-link" href="https://docs.spring.io/spring-security/reference/index.html" target="_blank" rel="noopener"><span class="res-icon">🔐</span><span class="res-title">Spring Security &amp; OAuth2 Reference</span><span class="res-source">Spring</span></a>
        <a class="res-link" href="https://dev.java/learn/" target="_blank" rel="noopener"><span class="res-icon">☕</span><span class="res-title">Dev.java Official Modern Java &amp; Loom Guides</span><span class="res-source">Oracle</span></a>
      </div>
    </div>
  </div>'''

SISTER_GUIDES_HTML = '''  <div class="sister-guides-card">
    <div class="sister-title">🚀 Complete Engineering &amp; Cloud Masterclasses</div>
    <div class="sister-grid">
      <a class="sister-link" href="tech_aws.html">☁️ AWS Cloud</a>
      <a class="sister-link" href="tech_azure.html">🔷 Microsoft Azure</a>
      <a class="sister-link" href="tech_gcp.html">🌐 Google Cloud Platform</a>
      <a class="sister-link" href="tech_linux.html">🐧 Linux &amp; CLI</a>
      <a class="sister-link" href="tech_git.html">🌿 Git &amp; GitHub</a>
      <a class="sister-link" href="tech_docker_k8s.html">🐳 Docker &amp; Kubernetes</a>
      <a class="sister-link" href="tech_cicd.html">🚀 CI/CD Pipelines</a>
      <a class="sister-link" href="tech_terraform.html">🏗️ Terraform IaC</a>
      <a class="sister-link" href="tech_kafka.html">⚡ Apache Kafka</a>
      <a class="sister-link" href="tech_spark.html">📊 Apache Spark</a>
      <a class="sister-link" href="tech_postgres.html">🐘 PostgreSQL</a>
      <a class="sister-link" href="tech_redis.html">🔴 Redis Caching</a>
      <a class="sister-link" href="tech_java.html">☕ Java &amp; Spring Boot</a>
      <a class="sister-link" href="tech_fastapi.html">🐍 Python &amp; FastAPI</a>
      <a class="sister-link" href="tech_apis.html">🔌 Production APIs</a>
      <a class="sister-link active-hub" href="cloud_aws_azure.html">☁️ Cloud Platforms Hub &rarr;</a>
      <a class="sister-link active-hub" href="all_tech.html">🌐 All-in-One Tech Portal &rarr;</a>
    </div>
  </div>'''


def render_subsections_html(subsections):
    out = []
    for sub in subsections:
        num = sub["num"]
        title = sub["title"]
        desc = sub["desc"]
        concepts = sub["concepts"]

        out.append('  <div class="subsection">')
        out.append('    <div class="subsection-head">')
        out.append(f'      <span class="subsection-tag">{num}</span>')
        out.append(f'      <h3>{html_lib.escape(title)}</h3>')
        out.append(f'      <span style="font-size:11px;color:var(--text-faint);">{len(concepts)} concepts</span>')
        out.append('    </div>')
        out.append(f'    <div class="subsection-desc">{html_lib.escape(desc)}</div>')
        out.append('    <ol class="concepts">')

        for cid, cname, cdesc, yurl, ytime, ychan, docurl in concepts:
            norm_name = re.sub(r'[^a-z0-9]+', ' ', cname.lower()).strip()

            start_s = "0"
            m = re.search(r'[?&]t=(\d+)s?', yurl)
            if m:
                start_s = m.group(1)

            out.append(f'      <li data-cid="{cid}" data-name="{html_lib.escape(norm_name)}">')
            out.append('        <div class="done-check" title="Mark as done"></div>')
            out.append('        <div class="bookmark-star" title="Bookmark">☆</div>')
            out.append('        <div>')
            out.append(f'          <div class="cname">{html_lib.escape(cname)}</div>')
            out.append(f'          <div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">{html_lib.escape(cdesc)}</div>')
            out.append('        </div>')
            out.append(
                f'        <div class="res-links">'
                f'<a class="video" href="{html_lib.escape(yurl)}" data-vtitle="{html_lib.escape(cname)}" '
                f'data-vchannel="{html_lib.escape(ychan)}" data-start="{start_s}" data-vdur="" '
                f'target="_blank" rel="noopener" title="Watch walkthrough: {html_lib.escape(cname)}">🎬YT</a>'
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('      </li>')

        out.append('    </ol>')
        out.append('  </div>')
    return '\n'.join(out)


def update_section_14(sec14_text, standalone=False):
    sec14_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec14_text,
        count=1
    )
    if standalone:
        sec14_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec14_new,
            count=1
        )
    else:
        if 'href="tech_java.html"' not in sec14_new:
            sec14_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_java.html">Dedicated Masterclass ↗</a>',
                sec14_new,
                count=1
            )
    sec14_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec14_new,
        count=1
    )
    sec14_new = re.sub(
        r'<div class="pct-text" data-pp-text="14">[^<]+</div>',
        '<div class="pct-text" data-pp-text="14">0 / 55</div>',
        sec14_new,
        count=1
    )
    sec14_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Java &amp; Spring Boot Microservices: JVM ClassLoaders/C1-C2 JIT/G1-ZGC/Compact Object Headers, JMM &amp; Project Loom Virtual Threads/ScopedValue, Spring IoC/AOP/Auto-Config/AppCDS-CRaC, Web MVC vs WebFlux/GraphQL/gRPC/Gateway, Hibernate N+1/@Transactional/HikariCP/Flyway, OAuth2/JWT/BFF/Vault/SBOM Security, Resilience4j/Caffeine+Redis/Spring Kafka/Outbox/Batch, Actuator/Micrometer OTel/Spring AI/Pyroscope, Slice Tests/Testcontainers/WireMock/ArchUnit/JMH, Gradle/Spring Modulith/Buildpacks/MaxRAMPercentage/GraalVM, and JFR/jcmd/MAT/pinning/GC runbooks.</div>
    <div class="row"><b>Core Focus:</b> Heap/Metaspace/Direct memory &amp; Compact Headers, JMM &amp; Virtual Thread pinning, Spring AOP proxies &amp; AppCDS, JOIN FETCH/DTO projections, SecurityFilterChain/JWKS, Resilience4j &amp; Outbox CDC, Testcontainers &amp; JFR/jcmd diagnostics.</div>
    <div class="row"><b>Production Trade-offs:</b> C2 JIT peak throughput vs GraalVM AOT cold start, Tomcat + Virtual Threads vs WebFlux Netty backpressure, JPA productivity vs jOOQ/SQL control, and modular monoliths vs distributed microservices.</div>
  </div>
''',
        sec14_new,
        count=1
    )
    sec14_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        JAVA_RESOURCES_HTML + '\n',
        sec14_new,
        count=1
    )
    subs_html = render_subsections_html(JAVA_SUBSECTIONS)
    sub_start = sec14_new.find('<div class="subsection">')
    sub_end = sec14_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-14")
    return sec14_new[:sub_start] + subs_html + '\n' + sec14_new[sub_end:]


def wire_standalone_progress_and_theme(html):
    if "querySelector('[data-pp-text]')" not in html:
        html = re.sub(
            r"(const bar = document\.getElementById\('overall-bar'\);\s*const txt = document\.getElementById\('overall-pct'\);\s*if \(bar\) bar\.style\.width = pct \+ '%';\s*if \(txt\) txt\.textContent = d \+ ' / ' \+ all\.length;)",
            r"""\1
    document.querySelectorAll('.section.domain-section').forEach(sec => {
      const items = sec.querySelectorAll('.concepts li[data-cid]');
      if (!items.length) return;
      let sDone = 0;
      items.forEach(li => { if (doneSet.has(li.dataset.cid)) sDone++; });
      const sPct = Math.round((sDone / items.length) * 100);
      const pTxt = sec.querySelector('[data-pp-text]');
      if (pTxt) pTxt.textContent = sDone + ' / ' + items.length;
      const pFill = sec.querySelector('[data-pp-fill]');
      if (pFill) pFill.style.width = sPct + '%';
    });""",
            html,
            count=1
        )
    html = re.sub(
        r"  const themeBtn = document\.getElementById\('theme-toggle'\);\s*\r?\n\s*if \(themeBtn\) themeBtn\.addEventListener\('click', \(\) => \{[\s\S]*?\}\);",
        '''  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const navBtn = document.querySelector('[data-hub-theme]');
    if (navBtn) { navBtn.click(); return; }
    let cur = localStorage.getItem(KEY_THEME) || 'dark';
    let next = cur === 'light' ? 'dark' : (cur === 'dark' ? 'black' : 'light');
    localStorage.setItem(KEY_THEME, next);
    localStorage.setItem('hub_theme', next);
    applyTheme(next);
  });''',
        html,
        count=1
    )
    return html


def expand_tech_java():
    p = os.path.join(ROOT, 'tech_java.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Enterprise Microservices &middot; Masterclass 11 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise JVM &amp; Spring Boot engineering: ClassLoader/C1-C2 JIT/G1-ZGC/Compact Headers, JMM &amp; Virtual Threads/ScopedValue, Spring IoC/AOP/AppCDS/CRaC, Web MVC/WebFlux/GraphQL/gRPC/Gateway, Hibernate N+1/@Transactional/HikariCP/Flyway, OAuth2/JWT/BFF/Vault/SBOM, Resilience4j/Caffeine+Redis/Kafka/Outbox/Batch, Actuator/OTel/Spring AI/Pyroscope, Testcontainers/WireMock/ArchUnit/JMH, Gradle/Modulith/Buildpacks/MaxRAMPercentage/GraalVM, and JFR/jcmd/MAT/GC runbooks.</p>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="stats">[\s\S]*?</div>\s*(?=<div class="overall-progress">)',
        '''<div class="stats">
    <div class="stat"><div class="n">11</div><div class="l">Subsections</div></div>
    <div class="stat"><div class="n">55</div><div class="l">Concepts</div></div>
    <div class="stat"><div class="n">100%</div><div class="l">Curated</div></div>
    <div class="stat"><div class="n">60+</div><div class="l">Verified Docs &amp; Labs</div></div>
  </div>\n\n  ''',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        '<span class="pct" id="overall-pct">0 / 55</span>',
        html,
        count=1
    )
    html = re.sub(
        r'placeholder="Search \d+ concepts…"',
        'placeholder="Search 55 concepts…"',
        html,
        count=1
    )

    sec14_match = re.search(r'(<section class="section domain-section"[^>]*id="section-14"[\s\S]*?</section>)', html)
    if not sec14_match:
        raise ValueError("Could not find section-14 in tech_java.html")

    sec14_text = sec14_match.group(1)
    sec14_new = update_section_14(sec14_text, standalone=True)
    html = html.replace(sec14_text, sec14_new, 1)

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_java.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-java in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-java"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-java in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">JVM internals, G1/ZGC &amp; Loom Virtual Threads, Spring IoC/AOP/AppCDS, WebFlux/GraphQL/gRPC, JPA N+1 &amp; HikariCP, OAuth2/Vault, Resilience4j/Kafka/Outbox, Spring AI/OTel, Testcontainers/ArchUnit, Modulith/GraalVM &amp; JFR/MAT.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">JVM, Loom, Spring Boot, JPA, Security &amp; JFR</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-java in all_tech.html")

    # 2. Update Section 14 (Java & Spring Boot) inside all_tech.html
    sec14_match = re.search(r'(<section class="section domain-section"[^>]*id="section-14"[\s\S]*?</section>)', html)
    if not sec14_match:
        raise ValueError("Could not find section-14 in all_tech.html")
    sec14_text = sec14_match.group(1)
    sec14_new = update_section_14(sec14_text, standalone=False)
    html = html.replace(sec14_text, sec14_new, 1)
    print("Updated section-14 in all_tech.html")

    # 3. Re-derive actual subsection and concept totals across all_tech.html
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed all_tech.html totals: {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">v4 (?:·|&bull;) All-in-One Tech &amp; Engineering Portal (?:·|&bull;) 13 Disciplines (?:·|&bull;) \d+ Subsections (?:·|&bull;) \d+ Concepts</div>',
        f'<div class="edition">v4 · All-in-One Tech &amp; Engineering Portal · 13 Disciplines · {total_subs} Subsections · {total_concepts} Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Subsections</div></div>)',
        rf'\g<1>{total_subs}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Concepts</div></div>)',
        rf'\g<1>{total_concepts}\g<2>',
        html
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        f'<span class="pct" id="overall-pct">0 / {total_concepts}</span>',
        html
    )
    html = re.sub(
        r'placeholder="Search \d+ engineering &amp; infrastructure concepts…"',
        f'placeholder="Search {total_concepts} engineering &amp; infrastructure concepts…"',
        html
    )

    atomic_write(p, html)
    print("Saved all_tech.html successfully!")


if __name__ == '__main__':
    expand_tech_java()
    expand_all_tech()
    print("Finished expanding Java & Spring Boot Microservices Masterclass!")
