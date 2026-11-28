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
    with tempfile.NamedTemporaryFile('w', dir=d, delete=False, encoding='utf-8') as tf:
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


JAVA_SUBSECTIONS = [
    {
        "num": "14.1",
        "title": "JVM Internals, Memory Architecture, Garbage Collection & Modern Java",
        "desc": "Class loading, bytecode JIT compilation vs GraalVM AOT, JVM memory regions, G1/ZGC low-latency garbage collection, and Java 17/21 language features.",
        "concepts": [
            ("14.1.1", "ClassLoader Subsystem, Bytecode Execution, JIT Compiler (C1/C2) & GraalVM Native Image",
             "Parent-delegation class loading (Bootstrap, Platform, Application), interpreter profiling to tiered C1/C2 JIT machine code (inlining, escape analysis), and GraalVM AOT closed-world native binaries.",
             "https://www.youtube.com/watch?v=DbtjV6AfjTY", "00:00", "TechStartUp", "https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-5.html"),
            ("14.1.2", "JVM Runtime Data Areas: Heap, Thread Stacks, Metaspace, Code Cache & Direct Memory",
             "Memory isolation across Young/Old Heap generations, per-thread stack frames & StackOverflowError, native Metaspace class metadata, JIT Code Cache exhaustion, and off-heap ByteBuffer direct memory.",
             "https://www.youtube.com/watch?v=Ooh1X6CUbtc", "00:00", "Concept Over Code", "https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-2.html#jvms-2.5"),
            ("14.1.3", "Garbage Collection Internals: Generational Hypothesis, G1 GC, Generational ZGC & Shenandoah",
             "How weak generational hypothesis shapes region-based G1 GC (Remembered Sets, Humongous objects, Mixed GC pauses) vs concurrent colored-pointer Generational ZGC achieving sub-millisecond pauses on multi-terabyte heaps.",
             "https://www.youtube.com/watch?v=qmVtSGUrQ04", "00:00", "CyberJAR", "https://docs.oracle.com/en/java/javase/21/gctuning/introduction-garbage-collection-tuning.html"),
            ("14.1.4", "Modern Java (17/21): Records, Sealed Classes, Pattern Matching & Stream Collectors",
             "Eliminating boilerplate with immutable Records, modeling closed algebraic domain hierarchies via sealed interfaces, exhaustive switch pattern matching, and Stream Gatherers/collectors pitfalls.",
             "https://www.youtube.com/watch?v=0Yqp50MQMQ0", "00:00", "The Curious Coder", "https://docs.oracle.com/en/java/javase/21/language/java-language-changes-release.html"),
        ],
    },
    {
        "num": "14.2",
        "title": "Java Memory Model (JMM), Concurrency & Project Loom Virtual Threads",
        "desc": "Hardware-independent happens-before ordering, lock-free CAS atomics, thread pool sizing, reactive streams, and Java 21 virtual thread continuations.",
        "concepts": [
            ("14.2.1", "Java Memory Model (JMM): Happens-Before, volatile, synchronized Monitors & CAS Atomics",
             "Preventing CPU store-buffer reordering and visibility bugs with happens-before edges, biased/thin/inflated monitor locks, volatile memory barriers, and VarHandle/AtomicReference lock-free CAS loops.",
             "https://www.youtube.com/watch?v=IlWA7mMmPtM", "00:00", "The Java Loom", "https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html#jls-17.4"),
            ("14.2.2", "Concurrent Primitives: ThreadPoolExecutor Sizing, ForkJoinPool, ReentrantLock & StampedLock",
             "Configuring core/max threads, bounded queues, and CallerRunsPolicy backpressure, work-stealing ForkJoinPool mechanics, and optimistic read locking with StampedLock vs fair ReentrantLock.",
             "https://www.youtube.com/watch?v=ahBC69_iyk4", "00:00", "Defog Tech", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html"),
            ("14.2.3", "Async Composition: CompletableFuture Pipelines & Project Reactor (Mono / Flux)",
             "Chaining non-blocking futures with thenCompose/allOf and isolated executors vs backpressure-aware Reactive Streams (Mono/Flux) schedulers and avoiding block() on Netty event loops.",
             "https://www.youtube.com/watch?v=qErXk0dv780", "00:00", "Kopi C", "https://projectreactor.io/docs/core/release/reference/"),
            ("14.2.4", "Project Loom (Java 21): Virtual Threads, Carrier Pinning & Structured Concurrency",
             "M:N user-mode continuations mounted onto ForkJoinPool carrier threads for massive I/O concurrency, diagnosing synchronized carrier-thread pinning (pre-JEP 491), and scoped StructuredTaskScope error cancellation.",
             "https://www.youtube.com/watch?v=0NtIcbSsjBc", "00:00", "ByteMonk", "https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html"),
        ],
    },
    {
        "num": "14.3",
        "title": "Spring Core Container, AOP Proxies & Spring Boot Auto-Configuration",
        "desc": "IoC container bean lifecycle, JDK vs CGLIB proxy mechanics, @Conditional auto-configuration internals, and production Actuator/Micrometer telemetry.",
        "concepts": [
            ("14.3.1", "Spring IoC Container & Bean Lifecycle: ApplicationContext, BeanPostProcessor & Scopes",
             "BeanDefinition scanning, constructor injection vs circular dependency traps, BeanPostProcessor extension hooks, @PostConstruct/@PreDestroy, and singleton/request/prototype scope mismatches.",
             "https://www.youtube.com/watch?v=-TldvjsoB-s", "00:00", "RM Daily Life 🎥💻", "https://docs.spring.io/spring-framework/reference/core/beans.html"),
            ("14.3.2", "Spring AOP & Dynamic Proxies: JDK Dynamic Proxy vs CGLIB Subclassing & Self-Invocation",
             "How Spring weaves cross-cutting @Aspect, @Async, and @Cacheable logic via runtime proxies, why internal this.method() calls bypass proxies, and aspect ordering with @Order.",
             "https://www.youtube.com/watch?v=Ynfso9cG60I", "00:00", "Spring Universe", "https://docs.spring.io/spring-framework/reference/core/aop.html"),
            ("14.3.3", "Spring Boot Auto-Configuration Internals: @SpringBootApplication, AutoConfiguration.imports & @Conditional",
             "Deconstructing @EnableAutoConfiguration, classpath scanning via AutoConfiguration.imports, @ConditionalOnClass/@ConditionalOnMissingBean evaluation, and writing custom starter libraries.",
             "https://www.youtube.com/watch?v=Ui7KBN7Xiro", "00:00", "Java is Awesome", "https://docs.spring.io/spring-boot/reference/using/auto-configuration.html"),
            ("14.3.4", "Configuration, Validation & Observability: @ConfigurationProperties, Actuator & Micrometer OTel",
             "Type-safe immutable @ConfigurationProperties binding with Jakarta Bean Validation, environment profiles, Kubernetes liveness/readiness Actuator probes, and Micrometer + OpenTelemetry distributed tracing.",
             "https://www.youtube.com/watch?v=mnQFYvpe-dg", "00:00", "SystemDR - Scalable System Design", "https://docs.spring.io/spring-boot/reference/actuator/index.html"),
        ],
    },
    {
        "num": "14.4",
        "title": "Spring Web MVC, WebFlux, Spring Data JPA & Transaction Internals",
        "desc": "Servlet vs reactive request pipelines, Hibernate Persistence Context dirty checking, eliminating N+1 queries, and @Transactional isolation/propagation.",
        "concepts": [
            ("14.4.1", "Spring Web MVC vs WebFlux: Tomcat Thread-Per-Request vs Netty Event Loop & @RestControllerAdvice",
             "DispatcherServlet request lifecycle, OncePerRequestFilter vs HandlerInterceptor, global RFC 9457 ProblemDetail error handling via @RestControllerAdvice, and when WebFlux Netty outperforms Tomcat.",
             "https://www.youtube.com/watch?v=AZrVgdqU0Fs", "00:00", "Selenium Express", "https://docs.spring.io/spring-framework/reference/web/webmvc.html"),
            ("14.4.2", "Spring Data JPA & Hibernate Internals: Persistence Context, Dirty Checking & HikariCP Pool Tuning",
             "Transient/Managed/Detached/Removed entity states, L1 Persistence Context identity map and automatic flush dirty checking, OSIV anti-pattern, and sizing HikariCP pools with PostgreSQL formulas.",
             "https://www.youtube.com/watch?v=0pcWJ3jIUXA", "00:00", "Learn Programming With Vivek", "https://docs.spring.io/spring-data/jpa/reference/"),
            ("14.4.3", "Eliminating the N+1 Query Problem: JOIN FETCH, @EntityGraph, @BatchSize & DTO Projections",
             "Diagnosing lazy association query explosions, fixing them with JOIN FETCH or @EntityGraph, avoiding Hibernate in-memory pagination warnings (HHH90003004), and read-only Spring Data DTO/Interface projections.",
             "https://www.youtube.com/watch?v=NTte-bY8_3U", "00:00", "Codewith AI PD", "https://docs.hibernate.org/orm/6.4/userguide/html_single/"),
            ("14.4.4", "Declarative Transactions (@Transactional): Propagation Levels, Rollback Rules & Locking",
             "REQUIRED vs REQUIRES_NEW connection exhaustion risks, why checked exceptions do not roll back by default, readOnly=true flush-mode optimizations, and @Version optimistic vs PESSIMISTIC_WRITE locks.",
             "https://www.youtube.com/watch?v=IPUUzY27Gto", "00:00", "Java Code House", "https://docs.spring.io/spring-framework/reference/data-access/transaction.html"),
        ],
    },
    {
        "num": "14.5",
        "title": "Spring Security, OAuth2/OIDC & Microservice Resilience Patterns",
        "desc": "Servlet SecurityFilterChain internals, stateless JWT/JWKS resource servers, synchronous & reactive service clients, API gateways, and Resilience4j.",
        "concepts": [
            ("14.5.1", "Spring Security Architecture: SecurityFilterChain, DelegatingFilterProxy & Method Security",
             "How servlet requests traverse FilterChainProxy, AuthenticationManager provider delegation, SecurityContextHolder ThreadLocal propagation (and Virtual Thread context), and @PreAuthorize SpEL rules.",
             "https://www.youtube.com/watch?v=234brB8Nthw", "00:00", "Java Full Stack Interview Questions & Answers", "https://docs.spring.io/spring-security/reference/servlet/architecture.html"),
            ("14.5.2", "Stateless JWT, OAuth2 Resource Server & OIDC Integration: JWKS, RBAC & CORS/CSRF",
             "Validating asymmetric RS256/ES256 JWT signatures via cached JWKS endpoints, mapping custom scope/role claims to GrantedAuthority, disabling session state, and strict CORS/CSRF origin hardening.",
             "https://www.youtube.com/watch?v=Bu2pvcrmRHg", "00:00", "Secure AI Learning Lab", "https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html"),
            ("14.5.3", "Inter-Service Communication & API Gateways: RestClient, OpenFeign, WebClient, gRPC & Spring Cloud Gateway",
             "Synchronous Spring 6.1 RestClient & @HttpExchange interfaces, reactive WebClient connection pooling, high-throughput Protobuf gRPC-Java services, and Spring Cloud Gateway routing & token relay.",
             "https://www.youtube.com/watch?v=HohIIDGFb-I", "00:00", "CYPCODE", "https://docs.spring.io/spring-cloud-gateway/reference/"),
            ("14.5.4", "Resilience4j Fault Tolerance: Circuit Breakers, Retries, Bulkheads, Rate Limiters & TimeLimiters",
             "Count/Time-based sliding window Circuit Breakers (Closed/Open/Half-Open), jittered exponential backoff Retries for idempotent calls, Semaphore vs ThreadPool Bulkheads, and cascading failure isolation.",
             "https://www.youtube.com/watch?v=9AXAUlp3DBw", "00:00", "Daily Code Buffer", "https://resilience4j.readme.io/docs/getting-started-3"),
        ],
    },
    {
        "num": "14.6",
        "title": "Distributed Microservices, Testing, Container Tuning & Diagnostics",
        "desc": "Transactional Outbox and Saga consistency, Testcontainers integration suites, container-aware JVM memory/CDS tuning, and JFR/flame graph profiling.",
        "concepts": [
            ("14.6.1", "Distributed Data Consistency: Transactional Outbox (Debezium/Kafka), Sagas & Idempotent Consumers",
             "Solving dual-write database-plus-Kafka failures via atomic Outbox table writes + Debezium CDC, orchestrating Saga compensating transactions, and deduplicating consumer offsets.",
             "https://www.youtube.com/watch?v=ebLn2LqD-RI", "00:00", "Concept && Coding - by Shrayansh", "https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html"),
            ("14.6.2", "Spring Boot Testing Pyramid: @WebMvcTest/@DataJpaTest Slices, Context Caching & Testcontainers",
             "Accelerating CI with Spring test-context caching vs @MockBean cache-key invalidation traps, slice testing controllers/repositories, and spinning up real ephemeral PostgreSQL/Kafka via Testcontainers.",
             "https://www.youtube.com/watch?v=yuOv-wRvCMI", "00:00", "Dan Vega", "https://docs.spring.io/spring-boot/reference/testing/index.html"),
            ("14.6.3", "Containerized JVM & Cloud-Native Packaging: Buildpacks/Jib, MaxRAMPercentage, AppCDS & Graceful Shutdown",
             "Building layered OCI images without Dockerfiles via Paketo Buildpacks/Jib, cgroup-aware -XX:MaxRAMPercentage sizing to stop K8s OOMKills, Spring AOT + AppCDS fast startup, and SIGTERM graceful shutdown.",
             "https://www.youtube.com/watch?v=q9LgVDUXmR0", "00:00", "BELLSOFT", "https://docs.spring.io/spring-boot/reference/packaging/container-images/index.html"),
            ("14.6.4", "Production JVM Diagnostics: Java Flight Recorder (JFR), jcmd Heap Dumps & Flame Graphs",
             "Always-on <1% overhead JFR continuous event profiling, capturing live heap histograms and thread deadlock dumps via jcmd, and pinpointing CPU/allocation hotspots with async-profiler flame graphs.",
             "https://www.youtube.com/watch?v=r5fQw4nHux0", "00:00", "Production-Grade Engineering", "https://dev.java/learn/jvm/jfr/"),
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
        '<span class="focus-bar-stats">24 concepts &bull; 6 subsections</span>',
        sec14_text
    )
    if standalone:
        sec14_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec14_new,
            count=1
        )
    sec14_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">6 subsections · 24 concepts</div>',
        sec14_new
    )
    sec14_new = re.sub(
        r'<div class="pct-text" data-pp-text="14">[^<]+</div>',
        '<div class="pct-text" data-pp-text="14">0 / 24</div>',
        sec14_new
    )
    sec14_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">Enterprise JVM &amp; microservice architecture: ClassLoader &amp; C1/C2 JIT, G1/Generational ZGC, Java Memory Model &amp; Project Loom Virtual Threads, Spring IoC/AOP proxies, Auto-Configuration, Hibernate N+1 elimination, OAuth2/JWT Security, Resilience4j, Outbox CDC, Testcontainers &amp; JFR profiling.</div>
    <div class="row"><b>Core Focus:</b> Heap/Metaspace/Direct memory, CompletableFuture vs Reactor, Virtual Thread pinning, @Transactional propagation, JOIN FETCH/DTO projections, SecurityFilterChain/JWKS, Buildpacks/AppCDS &amp; jcmd/JFR diagnostics.</div>
    <div class="row"><b>Production Trade-offs:</b> C2 JIT peak throughput vs GraalVM AOT cold-start footprint, Virtual Threads vs WebFlux Netty backpressure, and JPA dirty checking productivity vs explicit SQL projection control.</div>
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


def expand_tech_java():
    p = os.path.join(ROOT, 'tech_java.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Enterprise Microservices &middot; Masterclass 11 &middot; 6 Subsections &middot; 24 Concepts</div>',
        html
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise JVM &amp; Spring Boot engineering: ClassLoader &amp; JIT/GraalVM, G1/ZGC collectors, JMM &amp; Project Loom Virtual Threads, Spring IoC/AOP &amp; Auto-Config, Hibernate N+1 &amp; @Transactional, OAuth2/JWT, Resilience4j, Outbox/Saga, Testcontainers, AppCDS &amp; JFR profiling.</p>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="stats">[\s\S]*?</div>\s*</div>\s*</div>',
        '''<div class="stats">
    <div class="stat"><div class="n">6</div><div class="l">Subsections</div></div>
    <div class="stat"><div class="n">24</div><div class="l">Concepts</div></div>
    <div class="stat"><div class="n">100%</div><div class="l">Curated</div></div>
    <div class="stat"><div class="n">25+</div><div class="l">Verified Docs &amp; Labs</div></div>
  </div>''',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        '<span class="pct" id="overall-pct">0 / 24</span>',
        html
    )
    html = re.sub(
        r'placeholder="Search \d+ concepts…"',
        'placeholder="Search 24 concepts…"',
        html
    )

    html = re.sub(
        r"  const themeBtn = document\.getElementById\('theme-toggle'\);\s*\n\s*if \(themeBtn\) themeBtn\.addEventListener\('click', \(\) => \{[\s\S]*?\}\);",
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

    atomic_write(p, html)
    print("Saved tech_java.html successfully!")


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
        '<p class="domain-card-desc">JVM internals &amp; G1/ZGC, JMM &amp; Project Loom Virtual Threads, Spring IoC/AOP &amp; Auto-Config, JPA N+1 &amp; @Transactional, OAuth2/JWT, Resilience4j, Outbox CDC, Testcontainers &amp; JFR.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">6 Subsections</span>
<span class="domain-card-chip">24 Concepts</span>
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
        r'<div class="edition">[^<]*All-in-One Tech[^<]*</div>',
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
