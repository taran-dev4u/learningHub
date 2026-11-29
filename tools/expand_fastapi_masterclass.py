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


FASTAPI_SUBSECTIONS = [
    {
        "num": "15.1",
        "title": "Python Runtime, GIL, AsyncIO Event Loop & Concurrency Internals",
        "desc": "CPython memory model & reference counting, PEP 703 free-threaded GIL removal, asyncio event loop + uvloop mechanics, CPU offloading with thread/process executors, and modern static typing with uv.",
        "concepts": [
            ("15.1.1", "CPython Internals, Memory Management, Reference Counting & Global Interpreter Lock (GIL / PEP 703)",
             "PyObject refcounts, cyclic garbage collector generations, why the GIL serializes bytecode execution across OS threads, C-extension GIL release (NumPy/I/O), and Python 3.13+ free-threaded builds (PEP 703).",
             "https://www.youtube.com/watch?v=zWPe_CUR4yU", "00:00", "ArjanCodes", "https://docs.python.org/3/glossary.html#term-global-interpreter-lock"),
            ("15.1.2", "AsyncIO Event Loop Internals: Coroutines, Tasks, Futures, epoll/kqueue & uvloop",
             "Cooperative multitasking via generator-backed coroutines (async/await), non-blocking OS selector multiplexing (epoll/kqueue), Task scheduling vs Future callbacks, and 2-4x throughput gains from Cython/libuv uvloop.",
             "https://www.youtube.com/watch?v=hgp3d8RUnsg", "00:00", "codeverra", "https://docs.python.org/3/library/asyncio-eventloop.html"),
            ("15.1.3", "Blocking Event Loops vs Thread/Process Executors: anyio.to_thread, Multiprocessing & TaskGroups",
             "Why synchronous I/O (requests, time.sleep) or CPU-bound loops stall every concurrent request on the event loop, offloading via anyio.to_thread / ProcessPoolExecutor, and structured cancellation with asyncio.TaskGroup.",
             "https://www.youtube.com/watch?v=QlkXji08lno", "00:00", "Indently", "https://anyio.readthedocs.io/en/stable/threads.html"),
            ("15.1.4", "Modern Python Typing & Packaging: TypeVar/ParamSpec, Generics, Ruff, Mypy/Pyright & uv",
             "PEP 695 type parameters, Annotated metadata, Protocol structural subtyping, ParamSpec decorator typing, static verification via mypy/pyright, and ultra-fast deterministic lockfiles & workspaces with Astral uv and Ruff.",
             "https://www.youtube.com/watch?v=9GzaYW-4dp0", "00:00", "Geekle Official", "https://docs.astral.sh/uv/"),
        ],
    },
    {
        "num": "15.2",
        "title": "ASGI Architecture, FastAPI Core, Routing & Lifespan Management",
        "desc": "WSGI vs ASGI protocol mechanics, Uvicorn/Gunicorn process topologies, OpenAPI 3.1 route generation, FastAPI dependency injection graphs, middleware pipelines, and lifespan context managers.",
        "concepts": [
            ("15.2.1", "WSGI vs ASGI Protocol: Starlette, Uvicorn/Hypercorn & Gunicorn Worker Topologies",
             "Synchronous WSGI callables vs async ASGI scope/receive/send message channels, Starlette toolkit foundations, HTTP/1.1 vs HTTP/2/WebSockets, and tuning Gunicorn + UvicornWorker counts in containers vs single-process K8s pods.",
             "https://www.youtube.com/watch?v=oYrnTQAFH1Q", "00:00", "mCoding", "https://uvicorn.dev/deployment/"),
            ("15.2.2", "FastAPI Routing, Path/Query/Header Extraction & OpenAPI 3.1 Schema Generation",
             "APIRouter modularization, type-driven parameter parsing (Path, Query, Header, Cookie, Body, Form, UploadFile), status_code/response_model filtering, and automatic OpenAPI 3.1 JSON Schema + Swagger/ReDoc contracts.",
             "https://www.youtube.com/watch?v=6uN6GxMwzVI", "00:00", "Tisfoulla Academy", "https://fastapi.tiangolo.com/tutorial/path-params/"),
            ("15.2.3", "Dependency Injection (Depends) Graph, Yield Dependencies & Sub-Dependency Caching",
             "Declarative DAG resolution for DB sessions, auth principals, and pagination, per-request sub-dependency caching (use_cache=True), yield teardown exception handling, and how FastAPI executes sync def vs async def dependencies.",
             "https://www.youtube.com/watch?v=bIOTbS7qOfY", "00:00", "AI Foundry Hub", "https://fastapi.tiangolo.com/tutorial/dependencies/"),
            ("15.2.4", "ASGI Middleware Stack, Lifespan Context Managers, BackgroundTasks & StreamingResponse",
             "Pure ASGI middleware vs BaseHTTPMiddleware streaming/body-buffering pitfalls, replacing @app.on_event with async lifespan context managers (app.state pools), in-process BackgroundTasks, and chunked StreamingResponse generators.",
             "https://www.youtube.com/watch?v=NYY6JeqS5h0", "00:00", "niklasdev", "https://fastapi.tiangolo.com/advanced/events/"),
        ],
    },
    {
        "num": "15.3",
        "title": "Pydantic v2 Validation, Serialization & Domain Modeling",
        "desc": "Rust-accelerated pydantic-core validation, strict mode & discriminated unions, custom serialization with orjson, TypeAdapter hot paths, and 12-factor environment configuration.",
        "concepts": [
            ("15.3.1", "Pydantic v2 Rust Core (pydantic-core), BaseModel Validation & Performance Internals",
             "How pydantic-core compiles schema trees in Rust for 5-50x faster validation over v1, model_validate vs model_validate_json single-pass parsing, ConfigDict immutability (frozen=True), and extra='forbid' hardening.",
             "https://www.youtube.com/watch?v=HvSGRRCc8DU", "00:00", "Fun with Learning Technology", "https://docs.pydantic.dev/latest/concepts/performance/"),
            ("15.3.2", "Strict Mode, Field Validators, Model Validators & Discriminated Unions",
             "Preventing implicit type coercion bugs with strict=True, before/after/wrap @field_validator hooks, cross-field @model_validator invariants, and O(1) tagged Discriminated Unions for polymorphic API payloads.",
             "https://www.youtube.com/watch?v=QM98ehowhsQ", "00:00", "James Clare", "https://docs.pydantic.dev/latest/concepts/validators/"),
            ("15.3.3", "Custom Serialization, Aliases (populate_by_name), TypeAdapter & Zero-Copy JSON (orjson)",
             "Bridging snake_case Python models and camelCase JSON via validation_alias/serialization_alias, @computed_field, @field_serializer, validating arbitrary types via TypeAdapter, and ORJSONResponse fast path serialization.",
             "https://www.youtube.com/watch?v=FowV9xtebIY", "00:00", "Python Ninja", "https://docs.pydantic.dev/latest/concepts/serialization/"),
            ("15.3.4", "12-Factor Configuration with pydantic-settings, Nested Env Parsing & SecretStr",
             "Fail-fast startup validation using BaseSettings, env_nested_delimiter='__' for structured configs, Docker/K8s secrets_dir loading, SecretStr masking in logs/tracebacks, and @lru_cache singleton settings injection.",
             "https://www.youtube.com/watch?v=FcWdzqCpj5c", "00:00", "BugBytes", "https://docs.pydantic.dev/latest/concepts/pydantic_settings/"),
        ],
    },
    {
        "num": "15.4",
        "title": "Async SQLAlchemy 2.0, Database Engines & Alembic Migrations",
        "desc": "High-throughput asyncpg/psycopg3 drivers, SQLAlchemy 2.0 typed Mapped models & AsyncSession lifecycle, eliminating N+1 queries and MissingGreenlet errors, and async Alembic migrations.",
        "concepts": [
            ("15.4.1", "Async Database Drivers (asyncpg / psycopg3), create_async_engine & Connection Pool Sizing",
             "Binary wire-protocol speed of asyncpg vs psycopg3 async, configuring pool_size, max_overflow, pool_pre_ping, and pool_recycle, plus disabling SQLAlchemy pooling (NullPool) behind PgBouncer transaction pooling.",
             "https://www.youtube.com/watch?v=T0JXFhJ7pM0", "00:00", "BugBytes", "https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html"),
            ("15.4.2", "SQLAlchemy 2.0 Mapped Declarations, AsyncSession Unit of Work & expire_on_commit Traps",
             "Type-checked DeclarativeBase with Mapped[] and mapped_column(), async_sessionmaker lifecycle, why expire_on_commit=False is mandatory in async apps, and isolating explicit commit/rollback boundaries from read routes.",
             "https://www.youtube.com/watch?v=XWtj4zLl_tg", "00:00", "Ssali Jonathan", "https://docs.sqlalchemy.org/en/20/orm/session_basics.html"),
            ("15.4.3", "Eliminating Async N+1 Queries: selectinload, joinedload, MissingGreenlet & Bulk Core Queries",
             "Why implicit lazy loading raises MissingGreenlet in AsyncSession, enforcing lazy='raise' safety nets, choosing selectinload (IN batching) vs joinedload (JOIN + unique()), and high-speed Core insert/update bulk statements.",
             "https://www.youtube.com/watch?v=RzkD8hIDbkk", "00:00", "BugBytes", "https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html"),
            ("15.4.4", "Alembic Schema Migrations: Async env.py, Autogenerate Diffs & Zero-Downtime Rollouts",
             "Configuring async_engine_from_config inside Alembic env.py, inspecting autogenerated DDL diffs (indexes, enums, server defaults), Alembic revision DAG merges, and expand-contract lock-safe production migrations.",
             "https://www.youtube.com/watch?v=e8NnDz8uT7o", "00:00", "Corey Schafer", "https://alembic.sqlalchemy.org/en/latest/cookbook.html#using-asyncio-with-alembic"),
        ],
    },
    {
        "num": "15.5",
        "title": "Authentication, Security, Caching & Background Job Queues",
        "desc": "OAuth2/OIDC JWT validation and Argon2id hashing, RBAC and Redis sliding-window rate limiting, durable Celery/ARQ/Taskiq job queues, and real-time WebSockets & SSE fanout.",
        "concepts": [
            ("15.5.1", "OAuth2 Password/Bearer Flows, Asymmetric JWT Verification (RS256/JWKS) & Argon2id Hashing",
             "OAuth2PasswordBearer token extraction, password hashing with pwdlib/Argon2id (mitigating bcrypt 72-byte & CPU limits), asymmetric RS256/EdDSA JWT validation via cached PyJWKClient JWKS, and refresh token rotation.",
             "https://www.youtube.com/watch?v=hf-vTiLMaXs", "00:00", "AI Foundry Hub", "https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/"),
            ("15.5.2", "Fine-Grained RBAC Dependencies, API Keys, CORS Hardening & Rate Limiting (redis.asyncio)",
             "Composable role/scope Security() dependencies, SecurityScopes enforcement, strict CORSMiddleware origin allowlists, HMAC/SHA-256 hashed API keys, and distributed Redis Lua sliding-window rate limiters.",
             "https://www.youtube.com/watch?v=_k2M-LpxId8", "00:00", "Ssali Jonathan", "https://fastapi.tiangolo.com/tutorial/cors/"),
            ("15.5.3", "Distributed Task Queues Beyond BackgroundTasks: Celery, ARQ, Taskiq & Redis/RabbitMQ Brokers",
             "Why in-process BackgroundTasks lose jobs on pod restarts/OOMKills, delegating durable retries, dead-letter queues, and scheduled cron jobs to async-native ARQ/Taskiq or Celery workers with Redis/RabbitMQ brokers.",
             "https://www.youtube.com/watch?v=eAHAKowv6hk", "00:00", "Ssali Jonathan", "https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html"),
            ("15.5.4", "Real-Time FastAPI: WebSockets Connection Managers, Pub/Sub Fanout & Server-Sent Events (SSE)",
             "Handling stateful WebSocket lifecycles and WebSocketDisconnect cleanup, scaling multi-worker broadcast via Redis Pub/Sub channels, and lightweight HTTP/2 Server-Sent Events (SSE) for LLM token & live telemetry streaming.",
             "https://www.youtube.com/watch?v=pnK1O_FCM9w", "00:00", "AI Foundry Hub", "https://fastapi.tiangolo.com/advanced/websockets/"),
        ],
    },
    {
        "num": "15.6",
        "title": "Testing, OpenTelemetry Observability, Dockerization & Production Tuning",
        "desc": "Async pytest + httpx.AsyncClient suites, Testcontainers Postgres/Redis integration, structured logging & OpenTelemetry distributed tracing, multi-stage uv Docker builds, and live py-spy profiling.",
        "concepts": [
            ("15.6.1", "Pytest Async Testing Pyramid: httpx.AsyncClient, ASGITransport, Overrides & Transactional Rollbacks",
             "Replacing sync TestClient with pytest-asyncio + httpx.AsyncClient(transport=ASGITransport(app)), isolating test state via app.dependency_overrides, and wrapping each test in a rolled-back savepoint transaction.",
             "https://www.youtube.com/watch?v=-AIPD0W36zI", "00:00", "TheCodeForge", "https://fastapi.tiangolo.com/advanced/async-tests/"),
            ("15.6.2", "Integration Testing with Testcontainers, Polyfactory & Contract Verification",
             "Eliminating SQLite-vs-PostgreSQL dialect drift with ephemeral Testcontainers Postgres/Redis containers, generating realistic Pydantic test data via Polyfactory, and validating OpenAPI schemas with Schemathesis.",
             "https://www.youtube.com/watch?v=SO7m7nod0ts", "00:00", "Corey Schafer", "https://testcontainers-python.readthedocs.io/en/latest/"),
            ("15.6.3", "Structured Logging (structlog), Correlation IDs, Prometheus Metrics & OpenTelemetry Tracing",
             "ContextVar request/trace correlation IDs with structlog JSON processors, exporting RED latency/error metrics to Prometheus, and auto-instrumenting FastAPI + asyncpg + httpx spans via OpenTelemetry.",
             "https://www.youtube.com/watch?v=OEHq_zfTrrE", "00:00", "Prograamer (A Programmer)", "https://opentelemetry-python-contrib.readthedocs.io/en/latest/instrumentation/fastapi/fastapi.html"),
            ("15.6.4", "Multi-Stage Docker Builds with uv, Uvicorn Workers, Graceful SIGTERM & Profiling (py-spy)",
             "Building slim non-root Docker images with uv bytecode compilation, tuning --workers and --limit-concurrency, handling Kubernetes SIGTERM preStop draining, and zero-overhead flamegraph profiling via py-spy / Memray.",
             "https://www.youtube.com/watch?v=A5I45e0CDbI", "00:00", "ArjanCodes", "https://fastapi.tiangolo.com/deployment/docker/"),
        ],
    },
]

FASTAPI_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://fastapi.tiangolo.com/" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">FastAPI Official Documentation</span><span class="res-source">FastAPI</span></a>
        <a class="res-link" href="https://docs.pydantic.dev/latest/" target="_blank" rel="noopener"><span class="res-icon">🦀</span><span class="res-title">Pydantic v2 Validation &amp; Settings Docs</span><span class="res-source">Pydantic</span></a>
        <a class="res-link" href="https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html" target="_blank" rel="noopener"><span class="res-icon">🗄️</span><span class="res-title">SQLAlchemy 2.0 Asyncio ORM Reference</span><span class="res-source">SQLAlchemy</span></a>
        <a class="res-link" href="https://alembic.sqlalchemy.org/en/latest/cookbook.html#using-asyncio-with-alembic" target="_blank" rel="noopener"><span class="res-icon">🧬</span><span class="res-title">Alembic Async Migrations Cookbook</span><span class="res-source">Alembic</span></a>
        <a class="res-link" href="https://uvicorn.dev/deployment/" target="_blank" rel="noopener"><span class="res-icon">⚡</span><span class="res-title">Uvicorn ASGI Deployment &amp; Workers Guide</span><span class="res-source">Uvicorn</span></a>
        <a class="res-link" href="https://docs.astral.sh/uv/" target="_blank" rel="noopener"><span class="res-icon">📦</span><span class="res-title">Astral uv Modern Python Packaging</span><span class="res-source">Astral</span></a>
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


def update_section_15(sec15_text, standalone=False):
    sec15_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">24 concepts &bull; 6 subsections</span>',
        sec15_text
    )
    if standalone:
        sec15_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec15_new,
            count=1
        )
    sec15_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">6 subsections · 24 concepts</div>',
        sec15_new
    )
    sec15_new = re.sub(
        r'<div class="pct-text" data-pp-text="15">[^<]+</div>',
        '<div class="pct-text" data-pp-text="15">0 / 24</div>',
        sec15_new
    )
    sec15_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">High-concurrency Python backend engineering: CPython GIL &amp; PEP 703, asyncio/uvloop internals, Starlette &amp; Uvicorn ASGI workers, FastAPI Depends() graphs, Pydantic v2 Rust validation, Async SQLAlchemy 2.0, Alembic migrations, OAuth2/JWT + Redis rate limiting, ARQ/Celery workers, OpenTelemetry &amp; Dockerized production tuning.</div>
    <div class="row"><b>Core Focus:</b> Non-blocking event-loop concurrency, anyio thread offloading, pydantic-core schemas &amp; pydantic-settings, AsyncSession expire_on_commit &amp; selectinload N+1 fixes, async pytest + Testcontainers, and uv multi-stage containers.</div>
    <div class="row"><b>Production Trade-offs:</b> Single-process asyncio I/O concurrency vs CPU-bound GIL offloading, FastAPI BackgroundTasks vs durable Redis/Celery queues, and BaseHTTPMiddleware simplicity vs pure ASGI streaming safety.</div>
  </div>
''',
        sec15_new,
        count=1
    )
    sec15_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        FASTAPI_RESOURCES_HTML + '\n',
        sec15_new,
        count=1
    )
    subs_html = render_subsections_html(FASTAPI_SUBSECTIONS)
    sub_start = sec15_new.find('<div class="subsection">')
    sub_end = sec15_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-15")
    return sec15_new[:sub_start] + subs_html + '\n' + sec15_new[sub_end:]


def expand_tech_fastapi():
    p = os.path.join(ROOT, 'tech_fastapi.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Async Backend Engineering &middot; Masterclass 12 &middot; 6 Subsections &middot; 24 Concepts</div>',
        html
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Asynchronous Python &amp; FastAPI engineering: CPython GIL &amp; PEP 703, asyncio/uvloop event loops, ASGI &amp; Uvicorn workers, Depends() DI graphs, Pydantic v2 Rust core, Async SQLAlchemy 2.0 &amp; Alembic, OAuth2/JWT, Celery/ARQ, WebSockets/SSE, Pytest + Testcontainers, OpenTelemetry &amp; Dockerized uv builds.</p>',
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

    sec15_match = re.search(r'(<section class="section domain-section"[^>]*id="section-15"[\s\S]*?</section>)', html)
    if not sec15_match:
        raise ValueError("Could not find section-15 in tech_fastapi.html")

    sec15_text = sec15_match.group(1)
    sec15_new = update_section_15(sec15_text, standalone=True)
    html = html.replace(sec15_text, sec15_new, 1)

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )

    atomic_write(p, html)
    print("Saved tech_fastapi.html successfully!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-python in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-python"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-python in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">CPython GIL &amp; PEP 703, asyncio/uvloop, ASGI &amp; Uvicorn workers, Depends() DI, Pydantic v2 Rust core, Async SQLAlchemy 2.0 &amp; Alembic, OAuth2/JWT, Celery/ARQ, OpenTelemetry &amp; Docker uv.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">6 Subsections</span>
<span class="domain-card-chip">24 Concepts</span>
<span class="domain-card-chip highlight">AsyncIO, ASGI, Pydantic v2, SQLAlchemy 2.0 &amp; OTel</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-python in all_tech.html")

    # 2. Update Section 15 (Python & FastAPI) inside all_tech.html
    sec15_match = re.search(r'(<section class="section domain-section"[^>]*id="section-15"[\s\S]*?</section>)', html)
    if not sec15_match:
        raise ValueError("Could not find section-15 in all_tech.html")
    sec15_text = sec15_match.group(1)
    sec15_new = update_section_15(sec15_text, standalone=False)
    html = html.replace(sec15_text, sec15_new, 1)
    print("Updated section-15 in all_tech.html")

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
    expand_tech_fastapi()
    expand_all_tech()
    print("Finished expanding Python & FastAPI Backend Engineering Masterclass!")
