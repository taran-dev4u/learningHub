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


# 55 Concepts across 11 Subsections (15.1.1 to 15.11.5)
FASTAPI_SUBSECTIONS = [
    {
        "num": "15.1",
        "title": "Python Runtime Internals, GIL (PEP 703) & Modern Tooling",
        "desc": "CPython memory model & reference counting, PEP 703 free-threaded GIL removal, asyncio event loop + uvloop mechanics, CPU offloading with thread/process executors, PEP 695 static typing, and Astral uv + Ruff workflows.",
        "concepts": [
            ("15.1.1", "CPython Memory Model, Reference Counting, Cyclic GC & GIL / Free-Threaded Python (PEP 703)",
             "PyObject refcounts, cyclic garbage collector generations, why the GIL serializes bytecode execution across OS threads, C-extension GIL release (NumPy/I/O), and Python 3.13+ free-threaded builds (PEP 703).",
             "https://www.youtube.com/watch?v=zWPe_CUR4yU", "00:00", "ArjanCodes", "https://docs.python.org/3/glossary.html#term-global-interpreter-lock"),
            ("15.1.2", "AsyncIO Event Loop Internals: Coroutines, Tasks, Futures, epoll/kqueue & uvloop",
             "Cooperative multitasking via generator-backed coroutines (async/await), non-blocking OS selector multiplexing (epoll/kqueue), Task scheduling vs Future callbacks, and 2-4x throughput gains from Cython/libuv uvloop.",
             "https://www.youtube.com/watch?v=hgp3d8RUnsg", "00:00", "codeverra", "https://docs.python.org/3/library/asyncio-eventloop.html"),
            ("15.1.3", "Blocking Event Loops vs Executors: anyio.to_thread, Multiprocessing & TaskGroup",
             "Why synchronous I/O (requests, time.sleep) or CPU-bound loops stall every concurrent request on the event loop, offloading via anyio.to_thread / ProcessPoolExecutor, and structured cancellation with asyncio.TaskGroup.",
             "https://www.youtube.com/watch?v=QlkXji08lno", "00:00", "Indently", "https://anyio.readthedocs.io/en/stable/threads.html"),
            ("15.1.4", "Modern Python Type System: Generics (PEP 695), Protocols, ParamSpec, Mypy & Pyright",
             "PEP 695 type parameters, Annotated metadata, Protocol structural subtyping, ParamSpec decorator typing, TypedDict/TypeGuard narrowing, and strict static checking with Pyright and Mypy.",
             "https://www.youtube.com/watch?v=HAH1fiDbGVc", "00:00", "silicon valley test engineer", "https://docs.python.org/3/library/typing.html"),
            ("15.1.5", "Modern Python Packaging & Tooling: pyproject.toml, uv Workspaces, Ruff & Lockfiles",
             "Standardizing project metadata in pyproject.toml, deterministic cross-platform uv.lock resolution, monorepo uv workspaces, and millisecond linting/formatting with Ruff.",
             "https://www.youtube.com/watch?v=9GzaYW-4dp0", "00:00", "Geekle Official", "https://docs.astral.sh/uv/"),
        ],
    },
    {
        "num": "15.2",
        "title": "ASGI Protocol, Starlette & Server Worker Topologies",
        "desc": "WSGI vs ASGI specification mechanics, Starlette routing and streaming primitives, Uvicorn/Granian/Gunicorn worker models, pure ASGI middleware vs BaseHTTPMiddleware traps, and lifespan resource cleanup.",
        "concepts": [
            ("15.2.1", "WSGI vs ASGI Protocol: Scope/Receive/Send Channels, HTTP/2 & Lifespan Spec",
             "Synchronous WSGI callables vs async ASGI scope/receive/send message channels, full-duplex WebSocket & HTTP/2 support, and standardized ASGI lifespan startup/shutdown events.",
             "https://www.youtube.com/watch?v=oYrnTQAFH1Q", "00:00", "mCoding", "https://asgi.readthedocs.io/en/latest/specs/main.html"),
            ("15.2.2", "Starlette Foundations: Routing Trie, Request/Response Streaming & State",
             "How FastAPI inherits Starlette's Radix/regex route matcher, Mount sub-applications, streaming Request.stream() chunked reads, and lightweight app.state / request.state storage.",
             "https://www.youtube.com/watch?v=bzSFq5wtA24", "00:00", "Uplatz", "https://starlette.dev/routing/"),
            ("15.2.3", "Production ASGI Servers: Uvicorn, Hypercorn, Granian (Rust) & Gunicorn Workers",
             "Comparing Uvicorn (uvloop + httptools), Hypercorn (HTTP/2 & HTTP/3), and Rust-powered Granian, plus tuning single-worker Kubernetes pods vs Gunicorn UvicornWorker process managers.",
             "https://www.youtube.com/watch?v=3KY-YbMMa3k", "00:00", "Ai Tech", "https://uvicorn.dev/deployment/"),
            ("15.2.4", "Pure ASGI Middleware vs BaseHTTPMiddleware Buffering & ContextVar Traps",
             "Why Starlette's BaseHTTPMiddleware buffers response bodies, breaks streaming/SSE, and duplicates ContextVars, and writing zero-overhead pure ASGI __call__(scope, receive, send) middleware.",
             "https://www.youtube.com/watch?v=2-exKF2Vszg", "00:00", "Eric Roby", "https://starlette.dev/middleware/"),
            ("15.2.5", "Lifespan Context Managers (app.state), Graceful Shutdown & Worker Recycling",
             "Replacing deprecated @app.on_event hooks with async lifespan context managers to initialize HTTP/DB pools cleanly, drain in-flight requests on SIGTERM, and configure max-requests jitter recycling.",
             "https://www.youtube.com/watch?v=NYY6JeqS5h0", "00:00", "niklasdev", "https://fastapi.tiangolo.com/advanced/events/"),
        ],
    },
    {
        "num": "15.3",
        "title": "FastAPI Core Routing, Dependency Injection & OpenAPI 3.1",
        "desc": "APIRouter modularization and multipart streaming, declarative Depends() DAGs, yield teardown semantics, OpenAPI 3.1 schema contracts and SDK codegen, and RFC 9457 ProblemDetails error handlers.",
        "concepts": [
            ("15.3.1", "APIRouter Modularization, Parameter Extraction (Path/Query/Header/File) & Upload Streaming",
             "Structuring versioned APIRouter modules, Annotated parameter binding (Path, Query, Header, Cookie, Form), and memory-safe chunked UploadFile streaming to S3/disk.",
             "https://www.youtube.com/watch?v=6uN6GxMwzVI", "00:00", "Tisfoulla Academy", "https://fastapi.tiangolo.com/tutorial/path-params/"),
            ("15.3.2", "Dependency Injection (Depends) DAG Resolution, Scopes & use_cache Optimization",
             "Declarative dependency graph resolution for DB sessions, auth principals, and pagination, per-request sub-dependency caching (use_cache=True), and sync def threadpool vs async def execution.",
             "https://www.youtube.com/watch?v=bIOTbS7qOfY", "00:00", "AI Foundry Hub", "https://fastapi.tiangolo.com/tutorial/dependencies/"),
            ("15.3.3", "Yield Dependencies, Resource Teardown, Exception Propagation & BackgroundTasks",
             "Managing database/lock lifecycles in yield dependencies, understanding when teardown executes relative to response streaming and BackgroundTasks, and handling errors raised during yield cleanup.",
             "https://www.youtube.com/watch?v=ESVwKQLldjg", "00:00", "Part Time Larry", "https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/"),
            ("15.3.4", "OpenAPI 3.1 Schema Generation, response_model Filtering & SDK Codegen",
             "Enforcing strict output projection and PII stripping via response_model, documenting multi-status responses and examples, and generating typed TypeScript/Python clients from /openapi.json.",
             "https://www.youtube.com/watch?v=2rFyt818xM8", "00:00", "Coursesteach", "https://fastapi.tiangolo.com/tutorial/response-model/"),
            ("15.3.5", "Global Exception Handlers, RFC 9457 ProblemDetails & Custom Response Classes",
             "Translating domain exceptions into standardized RFC 9457 application/problem+json payloads via @app.exception_handler, overriding RequestValidationError, and mapping clean HTTP status codes.",
             "https://www.youtube.com/watch?v=7MHDDOrDx-w", "00:00", "ArjanCodes", "https://fastapi.tiangolo.com/tutorial/handling-errors/"),
        ],
    },
    {
        "num": "15.4",
        "title": "Pydantic v2 Validation, Serialization & Configuration",
        "desc": "Rust-accelerated pydantic-core validation, strict mode & discriminated unions, custom serialization with orjson and TypeAdapter, 12-factor pydantic-settings, and clean domain DTO boundaries.",
        "concepts": [
            ("15.4.1", "pydantic-core Rust Internals, model_validate_json & ConfigDict Hardening",
             "How pydantic-core compiles schema trees in Rust for 5-50x faster validation, single-pass model_validate_json parsing without intermediate dicts, frozen=True immutability, and extra='forbid' hardening.",
             "https://www.youtube.com/watch?v=HvSGRRCc8DU", "00:00", "Fun with Learning Technology", "https://docs.pydantic.dev/latest/concepts/performance/"),
            ("15.4.2", "Strict Mode, Field/Model Validators (Before/After/Wrap) & Discriminated Unions",
             "Preventing implicit type coercion bugs with strict=True, before/after/wrap @field_validator hooks, cross-field @model_validator invariants, and O(1) tagged Discriminated Unions for polymorphic payloads.",
             "https://www.youtube.com/watch?v=QM98ehowhsQ", "00:00", "James Clare", "https://docs.pydantic.dev/latest/concepts/validators/"),
            ("15.4.3", "Custom Serialization: Aliases, @computed_field, TypeAdapter & ORJSONResponse",
             "Bridging snake_case Python models and camelCase JSON via validation_alias/serialization_alias, @computed_field, validating arbitrary types via TypeAdapter, and zero-copy ORJSONResponse serialization.",
             "https://www.youtube.com/watch?v=FowV9xtebIY", "00:00", "Python Ninja", "https://docs.pydantic.dev/latest/concepts/serialization/"),
            ("15.4.4", "12-Factor Configuration with pydantic-settings, Nested Env & SecretStr Masking",
             "Fail-fast startup validation using BaseSettings, env_nested_delimiter='__' for structured configs, Docker/K8s secrets_dir loading, SecretStr masking in logs/tracebacks, and @lru_cache singleton settings.",
             "https://www.youtube.com/watch?v=FcWdzqCpj5c", "00:00", "BugBytes", "https://docs.pydantic.dev/latest/concepts/pydantic_settings/"),
            ("15.4.5", "Domain-Driven DTO Boundaries: Input Schemas, Patch Models (exclude_unset) & Generics",
             "Decoupling API DTOs from ORM entities, implementing safe partial PATCH updates with model_dump(exclude_unset=True), and building reusable Generic[T] pagination envelopes.",
             "https://www.youtube.com/watch?v=_-pjpclxWL8", "00:00", "BugBytes", "https://fastapi.tiangolo.com/tutorial/body-updates/"),
        ],
    },
    {
        "num": "15.5",
        "title": "Async SQLAlchemy 2.0, Postgres Drivers & Schema Migrations",
        "desc": "High-throughput asyncpg/psycopg3 drivers, SQLAlchemy 2.0 typed Mapped models & AsyncSession lifecycle, eliminating N+1 queries and MissingGreenlet errors, transaction isolation & SKIP LOCKED, and async Alembic migrations.",
        "concepts": [
            ("15.5.1", "Async Drivers (asyncpg vs psycopg3), create_async_engine & Pool Sizing (NullPool + PgBouncer)",
             "Binary wire-protocol speed of asyncpg vs psycopg3 async, tuning pool_size, max_overflow, pool_pre_ping, and pool_recycle, plus disabling SQLAlchemy pooling (NullPool) behind PgBouncer transaction pooling.",
             "https://www.youtube.com/watch?v=T0JXFhJ7pM0", "00:00", "BugBytes", "https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html"),
            ("15.5.2", "SQLAlchemy 2.0 Mapped[] Declarations, AsyncSession Unit of Work & expire_on_commit",
             "Type-checked DeclarativeBase with Mapped[] and mapped_column(), async_sessionmaker lifecycle, why expire_on_commit=False is mandatory in async apps, and isolating commit/rollback boundaries from read routes.",
             "https://www.youtube.com/watch?v=XWtj4zLl_tg", "00:00", "Ssali Jonathan", "https://docs.sqlalchemy.org/en/20/orm/session_basics.html"),
            ("15.5.3", "Eliminating Async N+1 Queries: lazy='raise', selectinload, joinedload & Keyset Pagination",
             "Why implicit lazy loading raises MissingGreenlet in AsyncSession, enforcing lazy='raise' safety nets, choosing selectinload vs joinedload, and replacing slow OFFSET scans with keyset cursor pagination.",
             "https://www.youtube.com/watch?v=RzkD8hIDbkk", "00:00", "BugBytes", "https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html"),
            ("15.5.4", "Transaction Boundaries, Isolation Levels, FOR UPDATE SKIP LOCKED & Bulk Core Queries",
             "Configuring REPEATABLE READ / SERIALIZABLE isolation, nested SAVEPOINTs (begin_nested), race-free job claiming with with_for_update(skip_locked=True), and high-throughput Core insert/upsert batches.",
             "https://www.youtube.com/watch?v=0YrGM2y2-Zo", "00:00", "PyCon US", "https://docs.sqlalchemy.org/en/20/orm/session_transaction.html"),
            ("15.5.5", "Alembic Async Migrations: env.py, Autogenerate Diffs & Zero-Downtime Expand-Contract",
             "Configuring async_engine_from_config inside Alembic env.py, inspecting autogenerated DDL diffs (indexes, enums, server defaults), Alembic revision DAG merges, and expand-contract lock-safe migrations.",
             "https://www.youtube.com/watch?v=e8NnDz8uT7o", "00:00", "Corey Schafer", "https://alembic.sqlalchemy.org/en/latest/cookbook.html#using-asyncio-with-alembic"),
        ],
    },
    {
        "num": "15.6",
        "title": "Authentication, Authorization, Security & API Hardening",
        "desc": "OAuth2/OIDC asymmetric JWT verification and Argon2id hashing, composable RBAC/ABAC Security() dependencies, HMAC webhooks & idempotency keys, CORS/CSRF/SSRF hardening, and distributed Redis rate limiting.",
        "concepts": [
            ("15.6.1", "OAuth2 Flows, Asymmetric JWT Verification (RS256/JWKS) & Argon2id Hashing",
             "OAuth2PasswordBearer token extraction, password hashing with pwdlib/Argon2id (mitigating bcrypt 72-byte & CPU limits), asymmetric RS256/EdDSA JWT validation via cached PyJWKClient JWKS, and refresh rotation.",
             "https://www.youtube.com/watch?v=hf-vTiLMaXs", "00:00", "AI Foundry Hub", "https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/"),
            ("15.6.2", "Composable RBAC/ABAC Security() Dependencies, Scopes & Multi-Tenant Contexts",
             "Enforcing hierarchical OAuth2 SecurityScopes via Security(), binding tenant-scoped repository filters automatically in dependencies, and separating authentication from resource-level ABAC checks.",
             "https://www.youtube.com/watch?v=_k2M-LpxId8", "00:00", "Ssali Jonathan", "https://fastapi.tiangolo.com/advanced/security/oauth2-scopes/"),
            ("15.6.3", "API Keys, HMAC Webhook Signature Verification & Idempotency Key Middleware",
             "Constant-time hmac.compare_digest webhook validation with replay timestamp windows, SHA-256 hashed API keys, and atomic Redis-backed Idempotency-Key locks for safe POST retries.",
             "https://www.youtube.com/watch?v=d9dKSjyOQVY", "00:00", "AI Build Along", "https://fastapi.tiangolo.com/tutorial/header-params/"),
            ("15.6.4", "Edge Hardening: Strict CORS, CSRF/Cookie Sessions, Security Headers & SSRF Defenses",
             "Configuring strict CORSMiddleware origin allowlists, HttpOnly/SameSite cookie auth with double-submit CSRF tokens, TrustedHostMiddleware, CSP/HSTS headers, and blocking private-IP SSRF redirects.",
             "https://www.youtube.com/watch?v=-AM5QVkb0OM", "00:00", "JVP Design", "https://fastapi.tiangolo.com/tutorial/cors/"),
            ("15.6.5", "Distributed Rate Limiting & Circuit Breakers with redis.asyncio Lua Scripts",
             "Replacing per-process slowapi memory counters with atomic Redis Lua sliding-window / token-bucket rate limiters keyed by user, tenant, or IP with standard Retry-After headers.",
             "https://www.youtube.com/watch?v=cGzz0zoyUO0", "00:00", "BugBytes", "https://redis.io/docs/latest/develop/clients/redis-py/"),
        ],
    },
    {
        "num": "15.7",
        "title": "Caching, Distributed Task Queues & Event-Driven Python",
        "desc": "Async Redis cache-aside & stampede locking, ARQ/Taskiq vs Celery task queues, durable DLQs & Transactional Outbox, FastStream/aiokafka event streaming, and resilient httpx.AsyncClient pooling.",
        "concepts": [
            ("15.7.1", "Async Redis Caching Patterns: Cache-Aside, Singleflight Stampede Locks & Serialization",
             "High-speed redis.asyncio connection pools, cache-aside TTL jittering, preventing thundering-herd stampedes with singleflight Redis locks, and fast Msgpack/JSON payload compression.",
             "https://www.youtube.com/watch?v=8LDwAX3iH1Q", "00:00", "Nilesh Technology", "https://redis.io/docs/latest/develop/use/patterns/"),
            ("15.7.2", "Async Task Queues: ARQ & Taskiq vs Celery Architecture, Brokers & Concurrency",
             "Why in-process BackgroundTasks lose jobs on pod restarts/OOMKills, comparing async-native ARQ and Taskiq (FastAPI Depends integration) against Celery prefork/gevent workers on Redis and RabbitMQ.",
             "https://www.youtube.com/watch?v=eAHAKowv6hk", "00:00", "Ssali Jonathan", "https://docs.celeryq.dev/en/stable/getting-started/first-steps-with-celery.html"),
            ("15.7.3", "Durable Messaging: Retries, Dead-Letter Queues, Cron Schedules & Transactional Outbox",
             "Configuring exponential backoff retries with jitter, isolating poison pills in Dead-Letter Queues (DLQs), distributed cron scheduling, and atomic Postgres Outbox publishing.",
             "https://www.youtube.com/watch?v=2DAjpfS6e6U", "00:00", "SereneTech", "https://arq-docs.helpmanual.io/"),
            ("15.7.4", "Kafka & Event Streaming in Python: aiokafka / FastStream Consumer Groups & Backpressure",
             "Embedding declarative Pydantic-typed Kafka/RabbitMQ consumers inside FastAPI via FastStream or aiokafka, manual offset commits, and bounded asyncio.Semaphore concurrency.",
             "https://www.youtube.com/watch?v=K4jjF8uWUmg", "00:00", "fromgiovanni", "https://faststream.ag2.ai/latest/"),
            ("15.7.5", "Outbound Resilience: httpx.AsyncClient Connection Pooling, Timeouts & Tenacity Retries",
             "Sharing a single lifespan-managed httpx.AsyncClient across requests to reuse TLS connections, enforcing explicit connect/read/pool timeouts, and wrapping idempotent calls in Tenacity jittered retries.",
             "https://www.youtube.com/watch?v=mrtsk9B9_Ho", "00:00", "NeuralNine", "https://www.python-httpx.org/async/"),
        ],
    },
    {
        "num": "15.8",
        "title": "Real-Time APIs, Streaming, GraphQL, gRPC & AI Backends",
        "desc": "Stateful WebSockets with Redis Pub/Sub fanout, Server-Sent Events (SSE) for LLM/telemetry streams, Strawberry GraphQL DataLoaders, async gRPC Python services, and production GenAI/MCP backends.",
        "concepts": [
            ("15.8.1", "Stateful WebSockets in FastAPI: Connection Managers, Heartbeats & Redis Pub/Sub Fanout",
             "Managing WebSocket lifecycles and WebSocketDisconnect cleanup, ping/pong keepalive heartbeats, and broadcasting messages horizontally across multi-worker pods using Redis Pub/Sub channels.",
             "https://www.youtube.com/watch?v=IE7RgbiQF64", "00:00", "Sigilipelli Mastery Path", "https://fastapi.tiangolo.com/advanced/websockets/"),
            ("15.8.2", "Server-Sent Events (SSE) & Chunked Streaming for LLM Tokens & Live Telemetry",
             "Unidirectional HTTP/2 text/event-stream delivery via StreamingResponse/sse-starlette, handling client disconnect cancellation (request.is_disconnected()), and flushing real-time LLM token chunks.",
             "https://www.youtube.com/watch?v=pnK1O_FCM9w", "00:00", "AI Foundry Hub", "https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse"),
            ("15.8.3", "Modern GraphQL with Strawberry + FastAPI: Typed Schemas, DataLoaders & Subscriptions",
             "Building code-first GraphQL APIs in FastAPI using Strawberry Python dataclasses, eliminating N+1 resolver explosions via async DataLoader batching, and GraphQL WebSocket subscriptions.",
             "https://www.youtube.com/watch?v=uSGR6FviCiY", "00:00", "BugBytes", "https://strawberry.rocks/docs/integrations/fastapi"),
            ("15.8.4", "High-Performance gRPC Python (grpc.aio), Protobuf Contracts & FastAPI Gateways",
             "Defining Protobuf v3 contracts, running non-blocking grpc.aio async servers and channel pools, propagating deadlines/metadata, and bridging REST/HTTP clients through a FastAPI gateway.",
             "https://www.youtube.com/watch?v=WB37L7PjI5k", "00:00", "MissCoding", "https://grpc.io/docs/languages/python/basics/"),
            ("15.8.5", "GenAI / LLM FastAPI Patterns: Async Client Pools, Guardrails, MCP Servers & Streaming",
             "Orchestrating parallel async OpenAI/Anthropic/vLLM calls with bounded semaphores, structured JSON tool outputs, streaming SSE responses, and mounting Model Context Protocol (MCP) servers.",
             "https://www.youtube.com/watch?v=cy6EAp4iNN4", "00:00", "Tech With Tim", "https://modelcontextprotocol.io/docs/develop/build-server"),
        ],
    },
    {
        "num": "15.9",
        "title": "Testing Engineering: Async Pytest, Testcontainers & Contracts",
        "desc": "Async pytest + httpx.AsyncClient suites, isolated savepoint transaction rollbacks, Testcontainers Postgres/Redis integration, deterministic respx/Polyfactory/Hypothesis testing, and Schemathesis OpenAPI fuzzing.",
        "concepts": [
            ("15.9.1", "Async Testing Pyramid: pytest-asyncio, httpx.AsyncClient(ASGITransport) & Overrides",
             "Replacing sync TestClient (which hides unawaited coroutines and event-loop conflicts) with pytest-asyncio + httpx.AsyncClient(transport=ASGITransport(app)) and clean app.dependency_overrides.",
             "https://www.youtube.com/watch?v=-AIPD0W36zI", "00:00", "TheCodeForge", "https://fastapi.tiangolo.com/advanced/async-tests/"),
            ("15.9.2", "Isolated Database Tests: Savepoint Rollbacks, async_sessionmaker Fixtures & Parallel xdist",
             "Wrapping each async test in an outer connection transaction with nested SAVEPOINT rollbacks, configuring loop_scope='session' fixtures cleanly, and scaling suites with pytest-xdist worker schemas.",
             "https://www.youtube.com/watch?v=4Oi-gl0qjKM", "00:00", "Elite Dev News", "https://pytest-asyncio.readthedocs.io/en/latest/"),
            ("15.9.3", "Real Infrastructure Testing with Testcontainers (PostgreSQL, Redis, Kafka)",
             "Eliminating SQLite-vs-PostgreSQL dialect drift (JSONB, ARRAY, SKIP LOCKED) using ephemeral Testcontainers Postgres/Redis/Kafka containers started once per pytest session.",
             "https://www.youtube.com/watch?v=SO7m7nod0ts", "00:00", "Corey Schafer", "https://testcontainers-python.readthedocs.io/en/latest/"),
            ("15.9.4", "Deterministic HTTP Mocking (respx), Polyfactory & Hypothesis Property Testing",
             "Intercepting outbound httpx calls deterministically with respx to simulate 429s/timeouts, generating rich Pydantic fixtures via Polyfactory, and uncovering edge-case validation bugs with Hypothesis.",
             "https://www.youtube.com/watch?v=b3tidEMinC0", "00:00", "Dimitris Kougioumtzis", "https://lundberg.github.io/respx/"),
            ("15.9.5", "OpenAPI Contract & Regression Testing with Schemathesis, Coverage & CI Gates",
             "Automatically fuzzing every FastAPI endpoint against its /openapi.json contract via Schemathesis to catch 500s, schema drift, and status-code violations in CI.",
             "https://www.youtube.com/watch?v=7vi3UYU3Np8", "00:00", "BugBytes", "https://schemathesis.readthedocs.io/en/stable/"),
        ],
    },
    {
        "num": "15.10",
        "title": "Observability: Structured Logging, Metrics, OTel & Profiling",
        "desc": "Structured JSON logging with structlog & ContextVar correlation, OpenTelemetry distributed tracing, Prometheus RED metrics & cardinality discipline, Kubernetes health probes, and py-spy/memray profiling.",
        "concepts": [
            ("15.10.1", "Structured JSON Logging (structlog), ContextVar Request IDs & PII Redaction",
             "Replacing stdlib print/text logs with structlog JSON processors, propagating request_id and trace_id via async-safe contextvars, and scrubbing passwords/tokens before log emission.",
             "https://www.youtube.com/watch?v=i-En7kzM_Ps", "00:00", "Analytics Vidhya", "https://www.structlog.org/en/stable/"),
            ("15.10.2", "OpenTelemetry Python: Auto-Instrumenting FastAPI, asyncpg, httpx & W3C Trace Propagation",
             "Exporting end-to-end distributed spans across FastAPI routes, SQLAlchemy/asyncpg queries, Redis, and outbound httpx calls with W3C traceparent propagation to Jaeger/Tempo.",
             "https://www.youtube.com/watch?v=OEHq_zfTrrE", "00:00", "Prograamer (A Programmer)", "https://opentelemetry-python-contrib.readthedocs.io/en/latest/instrumentation/fastapi/fastapi.html"),
            ("15.10.3", "Prometheus RED Metrics, Histogram Buckets & Label Cardinality Discipline",
             "Instrumenting Request rate, Error rate, and Duration histograms (prometheus-fastapi-instrumentator), avoiding high-cardinality user_id/raw-path labels, and exposing multiprocess metrics safely.",
             "https://www.youtube.com/watch?v=WWzl53ObYvo", "00:00", "Adam Gardner", "https://prometheus.github.io/client_python/"),
            ("15.10.4", "Kubernetes Health Probes (/healthz Liveness vs /readyz Readiness) & Dependency Checks",
             "Keeping /healthz strictly lightweight so transient DB blips do not trigger cascading pod restarts, while /readyz checks Postgres/Redis pool readiness for LoadBalancer traffic routing.",
             "https://www.youtube.com/watch?v=fqfieWP1jY4", "00:00", "Anton Putra", "https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/"),
            ("15.10.5", "Continuous & Live Profiling: py-spy Flamegraphs, Memray Leak Hunting & Event-Loop Lag",
             "Attaching zero-instrumentation sampling profiler py-spy to live production FastAPI PIDs, generating SVG flamegraphs, tracking native/Python allocations with Bloomberg Memray, and measuring event-loop lag.",
             "https://www.youtube.com/watch?v=Ap5NF8-Q3sY", "00:00", "KeyholeForge", "https://bloomberg.github.io/memray/"),
        ],
    },
    {
        "num": "15.11",
        "title": "Containers, Kubernetes Deployment & Production Incident Runbooks",
        "desc": "Multi-stage uv Docker builds, Kubernetes single-worker pods & HPA/preStop draining, clean hexagonal FastAPI architecture, blocking event-loop & MissingGreenlet triage, and memory leak / OOMKill 137 runbooks.",
        "concepts": [
            ("15.11.1", "Multi-Stage Distroless/Slim Docker Builds with uv Bytecode Compilation & Non-Root Users",
             "Building minimal multi-stage images with uv sync --frozen --no-dev --compile-bytecode, stripping build toolchains, dropping root privileges (USER appuser), and pinning reproducible base digests.",
             "https://www.youtube.com/watch?v=A5I45e0CDbI", "00:00", "ArjanCodes", "https://fastapi.tiangolo.com/deployment/docker/"),
            ("15.11.2", "Kubernetes FastAPI Tuning: Single-Worker Pods vs Gunicorn, HPA & preStop Draining",
             "Choosing 1-process-per-pod Uvicorn containers for deterministic K8s HPA scaling and clean Prometheus metrics, setting preStop sleep hooks to drain ALB/Ingress endpoints, and tuning CPU/RAM limits.",
             "https://www.youtube.com/watch?v=I5XLyuG7nNc", "00:00", "Timnology", "https://fastapi.tiangolo.com/deployment/server-workers/"),
            ("15.11.3", "Clean / Hexagonal FastAPI Architecture: Routers, Services, Repositories & Modular Monoliths",
             "Organizing large FastAPI codebases by domain bounded contexts (routers -> services -> repositories -> models), avoiding circular imports, and injecting abstract ports via Depends().",
             "https://www.youtube.com/watch?v=H9Blu0kWdZE", "00:00", "Eric Roby", "https://fastapi.tiangolo.com/tutorial/bigger-applications/"),
            ("15.11.4", "Event-Loop Blockage, MissingGreenlet & Connection Pool Exhaustion Triage",
             "Enabling PYTHONASYNCIODEBUG slow-callback detection, diagnosing sync def vs async def threadpool starvation (anyio CapacityLimiter), fixing MissingGreenlet lazy-load crashes, and TimeoutError pool leaks.",
             "https://www.youtube.com/watch?v=Ill8NYbU_wI", "00:00", "The Production Engineer", "https://docs.python.org/3/library/asyncio-dev.html"),
            ("15.11.5", "Memory Leak (RSS / MALLOC_ARENA_MAX), OOMKill 137 & Latency Spike Runbooks",
             "Debugging unbounded in-memory caches, unclosed async generators, and glibc arena fragmentation (MALLOC_ARENA_MAX=2 / jemalloc), and executing live Docker/Kubernetes OOMKill 137 recovery.",
             "https://www.youtube.com/watch?v=Ca4D33jO3o0", "00:00", "Subhobrata Mukherjee", "https://docs.astral.sh/uv/guides/integration/docker/"),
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
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec15_text,
        count=1
    )
    if standalone:
        sec15_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec15_new,
            count=1
        )
    else:
        if 'href="tech_fastapi.html"' not in sec15_new:
            sec15_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_fastapi.html">Dedicated Masterclass ↗</a>',
                sec15_new,
                count=1
            )
    sec15_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec15_new,
        count=1
    )
    sec15_new = re.sub(
        r'<div class="pct-text" data-pp-text="15">[^<]+</div>',
        '<div class="pct-text" data-pp-text="15">0 / 55</div>',
        sec15_new,
        count=1
    )
    sec15_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Python &amp; FastAPI Backend Engineering: CPython GIL &amp; PEP 703, asyncio/uvloop internals, Starlette &amp; Uvicorn/Granian ASGI workers, pure ASGI middleware &amp; lifespan pools, APIRouter/Depends() DAGs/OpenAPI 3.1/RFC 9457, Pydantic v2 Rust validation &amp; pydantic-settings, Async SQLAlchemy 2.0/asyncpg/SKIP LOCKED/Alembic, OAuth2 JWKS/RBAC/HMAC/Idempotency/Redis rate limiting, ARQ/Taskiq/Celery/FastStream/httpx, WebSockets/SSE/Strawberry GraphQL/gRPC/GenAI MCP, async pytest/Testcontainers/Schemathesis, structlog/OTel/Prometheus/py-spy/Memray, and uv Docker/K8s/event-loop/OOM runbooks.</div>
    <div class="row"><b>Core Focus:</b> Non-blocking event-loop concurrency, pure ASGI streaming, pydantic-core schemas &amp; DTO boundaries, AsyncSession expire_on_commit &amp; selectinload N+1 fixes, OAuth2 JWKS &amp; Redis Lua rate limits, async pytest + Testcontainers, and uv multi-stage containers.</div>
    <div class="row"><b>Production Trade-offs:</b> Single-process asyncio I/O concurrency vs CPU-bound GIL/process offloading, single-worker K8s pods vs Gunicorn managers, FastAPI BackgroundTasks vs durable ARQ/Celery queues, and BaseHTTPMiddleware simplicity vs pure ASGI streaming safety.</div>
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


def expand_tech_fastapi():
    p = os.path.join(ROOT, 'tech_fastapi.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Async Backend Engineering &middot; Masterclass 12 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Asynchronous Python &amp; FastAPI engineering: CPython GIL &amp; PEP 703, asyncio/uvloop, Starlette &amp; Uvicorn/Granian ASGI workers, Depends() DI &amp; OpenAPI 3.1, Pydantic v2 Rust core, Async SQLAlchemy 2.0 &amp; Alembic, OAuth2 JWKS &amp; Redis rate limiting, ARQ/Celery/FastStream, WebSockets/SSE/GraphQL/gRPC/MCP, Async Pytest + Testcontainers + Schemathesis, structlog/OTel/Prometheus/py-spy, and uv Docker/K8s/OOM runbooks.</p>',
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
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_fastapi.html successfully (11 subsections, 55 concepts)!")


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
        '<p class="domain-card-desc">CPython GIL &amp; PEP 703, asyncio/uvloop, Uvicorn/Granian ASGI, Depends() &amp; OpenAPI 3.1, Pydantic v2 Rust core, Async SQLAlchemy 2.0 &amp; Alembic, OAuth2 JWKS/RBAC, ARQ/Celery/FastStream, WebSockets/SSE/GraphQL/gRPC, Testcontainers/Schemathesis, OTel/py-spy &amp; uv K8s runbooks.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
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
    expand_tech_fastapi()
    expand_all_tech()
    print("Finished expanding Python & FastAPI Backend Engineering Masterclass!")
