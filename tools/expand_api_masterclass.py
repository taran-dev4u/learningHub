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


# 55 Concepts across 11 Subsections (16.1.1 to 16.11.5)
API_SUBSECTIONS = [
    {
        "num": "16.1",
        "title": "API Architectural Paradigms, Protocols & Transport Layers",
        "desc": "Foundational transport protocols and API paradigms from REST/ROA and HTTP/2-3 multiplexing to GraphQL DataLoaders, gRPC Protobuf binary framing, and Apollo Federation vs BFF.",
        "concepts": [
            ("16.1.1", "REST & Resource-Oriented Architecture (ROA): Richardson L0-L3, Verbs & Status Codes",
             "Richardson Maturity Model (L0 to L3 HATEOAS), HTTP safe vs idempotent verb semantics (GET, POST, PUT, PATCH, DELETE), status taxonomies (200/201/204/304/400/401/403/404/409/422/429/503), and content negotiation.",
             "https://www.youtube.com/watch?v=-mN3VyJuCjM", "00:00", "ByteByteGo", "https://github.com/microsoft/api-guidelines"),
            ("16.1.2", "HTTP/1.1 vs HTTP/2 Multiplexing vs HTTP/3 (QUIC): HOL Blocking & Connection Reuse",
             "TCP head-of-line blocking vs HTTP/2 HPACK header compression and single-connection stream multiplexing vs HTTP/3 UDP/QUIC 0-RTT handshakes and independent packet loss recovery.",
             "https://www.youtube.com/watch?v=UMwQjFzTQXw", "00:00", "ByteByteGo", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Evolution_of_HTTP"),
            ("16.1.3", "GraphQL Architecture: SDL, Resolvers, DataLoader N+1 Batching & Query Cost",
             "Schema Definition Language (SDL), Queries/Mutations/Subscriptions, AST execution resolvers, preventing cascading DB queries with DataLoader batching/memoization, and query complexity limits.",
             "https://www.youtube.com/watch?v=yWzKJPw_VzM", "00:00", "ByteByteGo", "https://graphql.org/learn/"),
            ("16.1.4", "gRPC & Protocol Buffers (Protobuf v3): Varints, 4 Streaming Modes & Deadlines",
             "HTTP/2 multiplexed framing, binary wire encoding (varints, zigzag, tag-wire types), Unary and Server/Client/Bidirectional streaming, gRPC-Web bridging, deadlines, and metadata interceptors.",
             "https://www.youtube.com/watch?v=wcY7bvyE4q4", "00:00", "Java Techie", "https://grpc.io/docs/what-is-grpc/core-concepts/"),
            ("16.1.5", "GraphQL Federation (Apollo Router / Subgraphs) vs BFF & tRPC Patterns",
             "Composing domain subgraphs via Apollo Federation (@key, @shareable, query plans) vs dedicated Backend-for-Frontend (BFF) aggregation layers and end-to-end typed tRPC contracts.",
             "https://www.youtube.com/watch?v=SSo-z16wEnc", "00:00", "Going Headless with John", "https://www.apollographql.com/docs/graphos/schema-design/federated-schemas/federation"),
        ],
    },
    {
        "num": "16.2",
        "title": "Real-Time, Streaming & Event-Driven API Patterns",
        "desc": "Full-duplex WebSockets, HTTP Server-Sent Events (SSE), HMAC-signed outbound webhooks with DLQs, 202 Accepted async job workflows, and AsyncAPI 3.0 event contracts.",
        "concepts": [
            ("16.2.1", "WebSockets (ws:// / wss://): Full-Duplex Frames, Heartbeats & Horizontal Fanout",
             "HTTP Upgrade handshakes, persistent bidirectional TCP frames, ping/pong keepalive liveness, slow-consumer backpressure, and scaling stateful sockets across pods via Redis Pub/Sub.",
             "https://www.youtube.com/watch?v=1BfCnjr_Vjg", "00:00", "Fireship", "https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API"),
            ("16.2.2", "Server-Sent Events (SSE): Unidirectional HTTP Streaming, Last-Event-ID & LLM Tokens",
             "Streaming text/event-stream frames natively over HTTP/2, automatic browser reconnection via Last-Event-ID cursors, proxy buffering traps (X-Accel-Buffering: no), and real-time LLM token streams.",
             "https://www.youtube.com/watch?v=3Ud6Ds2abO8", "00:00", "TechPrep", "https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events"),
            ("16.2.3", "Outbound Webhooks Engineering: HMAC-SHA256 Signing, Replay Windows & DLQs",
             "Standard Webhooks signing (HMAC-SHA256 with constant-time compare and 5-minute timestamp tolerance), delivery idempotency IDs, exponential backoff retries, circuit breakers, and dead-letter queues.",
             "https://www.youtube.com/watch?v=k2KkUzcdYtw", "00:00", "LeepCast", "https://standardwebhooks.com/"),
            ("16.2.4", "Long-Running Asynchronous APIs: HTTP 202 Accepted, Polling & Job State Machines",
             "Returning HTTP 202 Accepted with Location/Retry-After headers for multi-second workflows, idempotent operation status endpoints (PENDING/RUNNING/SUCCEEDED/FAILED), and callback completion hooks.",
             "https://www.youtube.com/watch?v=wEaeALcVj5c", "00:00", "Tapan kumar Barik", "https://learn.microsoft.com/en-us/azure/architecture/patterns/async-request-reply"),
            ("16.2.5", "AsyncAPI 3.0 & Event-Driven Contracts: Kafka, AMQP, MQTT & CloudEvents",
             "Machine-readable specifications for asynchronous channels and message bindings (Kafka, RabbitMQ, WebSockets), CloudEvents metadata envelopes, and decoupling event producers from consumers.",
             "https://www.youtube.com/watch?v=A_fp7RaG5UY", "00:00", "Devoxx", "https://www.asyncapi.com/docs/concepts"),
        ],
    },
    {
        "num": "16.3",
        "title": "API Specifications, Schema Governance & Versioning Lifecycle",
        "desc": "Contract-first OpenAPI 3.1 and JSON Schema, automated Spectral/Buf linting, URI vs header vs date-based versioning, additive schema evolution with Sunset headers, and Pact/Schemathesis verification.",
        "concepts": [
            ("16.3.1", "Contract-First OpenAPI 3.1 (OAS) & JSON Schema Draft 2020-12",
             "Designing YAML/JSON contracts before code, reusable $ref components, polymorphic oneOf/discriminator schemas, and automated client/server scaffolding with Swagger UI, Scalar, and Redoc.",
             "https://www.youtube.com/watch?v=mViFmjcDOoA", "00:00", "Tutorials Pedia", "https://spec.openapis.org/oas/v3.1.0"),
            ("16.3.2", "API Style Guides & Automated Linting: Spectral, Redocly & Buf CLI (Protobuf)",
             "Enforcing consistent naming, pagination, error schemas, and security rules in CI via Spectral/Redocly rulesets, and blocking breaking Protobuf field/wire-type changes with Buf CLI.",
             "https://www.youtube.com/watch?v=EOqZBvzQ27A", "00:00", "Code & Learn", "https://buf.build/docs/breaking/overview/"),
            ("16.3.3", "API Versioning Strategies: URI Path vs Media-Type vs Date-Based (Stripe-Version)",
             "Comparing /v1/ path routing, Accept vendor media types (application/vnd.org.v2+json), and Stripe-style pinned release dates with backwards-compatible request/response transformer gates.",
             "https://www.youtube.com/watch?v=LnPDUuaOUIE", "00:00", "Dot Net Tutorials", "https://docs.stripe.com/api/versioning"),
            ("16.3.4", "Backward-Compatible Schema Evolution: Additive Rules, Expand-Contract & Sunset Headers",
             "Making non-breaking additive changes (optional fields, tolerant readers), running multi-phase Expand-Contract field renames, and signaling retirements with RFC 8594 Sunset and Deprecation headers.",
             "https://www.youtube.com/watch?v=vsb4ZkUytrU", "00:00", "Erik Wilde", "https://datatracker.ietf.org/doc/html/rfc8594"),
            ("16.3.5", "Consumer-Driven Contract Testing (Pact), OpenAPI Diffing & Property Fuzzing",
             "Catching provider/consumer contract drift prior to deployment via Pact Broker verification matrices, JSON Schema validation, and OpenAPI diffing in pull-request CI gates.",
             "https://www.youtube.com/watch?v=o3ViNZpTaKE", "00:00", "NeuralNine", "https://docs.pact.io/"),
        ],
    },
    {
        "num": "16.4",
        "title": "Data Modeling, Pagination, Filtering & Transport Optimization",
        "desc": "Keyset cursor pagination vs offset traps, JSON:API compound filtering and sparse fieldsets, HTTP ETag/If-Match concurrency caching, edge CDN invalidation, and Brotli/NDJSON/CBOR wire optimization.",
        "concepts": [
            ("16.4.1", "Pagination Topologies: Offset-Limit Pitfalls vs Keyset Cursor-Based (RFC 8288 Link)",
             "Why SQL OFFSET degrades linearly and drifts under concurrent inserts, implementing stable keyset/seek cursors over indexed tuples (created_at, id), Base64 opaque tokens, and Link headers.",
             "https://www.youtube.com/watch?v=WUICbOOtAic", "00:00", "Ambient Coder", "https://jsonapi.org/format/#fetching-pagination"),
            ("16.4.2", "Compound Filtering, Multi-Field Sorting, Sparse Fieldsets & Batch Endpoints",
             "Structured query grammars (?filter[status]=active&sort=-created_at&fields=id,title), preventing arbitrary unindexed SQL scans via allowlisted sort/filter ASTs, and transactional batch endpoints.",
             "https://www.youtube.com/watch?v=eR3mYCNEIbU", "00:00", "Milan Jovanović", "https://jsonapi.org/format/#fetching-filtering"),
            ("16.4.3", "HTTP Caching & Conditional Requests: Cache-Control, ETag & If-Match Concurrency",
             "Directives (max-age, s-maxage, private, no-cache vs no-store, Vary), 304 Not Modified bandwidth savings via If-None-Match, and preventing lost updates with If-Match optimistic locking (412).",
             "https://www.youtube.com/watch?v=za182ut2vgQ", "00:00", "learn._engineering", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching"),
            ("16.4.4", "Edge CDN Caching & Invalidation: Surrogate Keys, stale-while-revalidate & Cache Poisoning",
             "Serving millisecond API reads from CDN edges with Surrogate-Key tag purging, non-blocking stale-while-revalidate refreshes, and avoiding Vary / Authorization header cache-poisoning leaks.",
             "https://www.youtube.com/watch?v=vQvzvg12OjM", "00:00", "The Dev Whiteboard", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cache-Control"),
            ("16.4.5", "Payload Compression (gzip / br / zstd), Chunked NDJSON & Binary Encodings",
             "Negotiating Content-Encoding (Brotli/Zstd/Gzip) while guarding against BREACH side-channels, streaming large tabular exports as NDJSON, and compact binary encodings (MessagePack, CBOR, Avro).",
             "https://www.youtube.com/watch?v=vNQqe6PGCH4", "00:00", "aloneguid", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Encoding"),
        ],
    },
    {
        "num": "16.5",
        "title": "API Resilience, Rate Limiting & Fault Tolerance",
        "desc": "Distributed Redis Lua rate-limiting algorithms, adaptive concurrency load shedding, atomic Idempotency-Key deduplication, circuit breakers with jittered retries, and RFC 9457 ProblemDetails.",
        "concepts": [
            ("16.5.1", "Rate Limiting Algorithms: Token Bucket, Leaky Bucket, Sliding Window & Redis Lua",
             "Comparing Token Bucket burstiness, Leaky Bucket smoothing, Fixed Window boundary spikes, and Sliding Window Counters, enforced atomically across API nodes via Redis Lua scripts.",
             "https://www.youtube.com/watch?v=MIJFyUPG4Z4", "00:00", "Hello Interview", "https://cloud.google.com/architecture/rate-limiting-strategies-techniques"),
            ("16.5.2", "Adaptive Concurrency Limits, Load Shedding (LIFO/CoDel) & HTTP 429 Headers",
             "Protecting saturated backends via Little's Law concurrency limits (AIMD/Vegas), shedding excess requests fast at the edge with LIFO queues and standardized 429 Retry-After / RateLimit-* headers.",
             "https://www.youtube.com/watch?v=JAWgpC-NaW8", "00:00", "Tech Primers", "https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/"),
            ("16.5.3", "Idempotency Engineering: Idempotency-Key Atomic Locks & Request Fingerprinting",
             "Preventing duplicate charges/orders using Idempotency-Key headers, payload SHA-256 mismatch detection (422), atomic in-flight locks (409), and cached response replay.",
             "https://www.youtube.com/watch?v=DQ57zYedMdQ", "00:00", "Hello Interview", "https://docs.stripe.com/api/idempotent_requests"),
            ("16.5.4", "Circuit Breakers, Bulkheads, Jittered Exponential Backoff & Retry Storms",
             "Isolating failing dependencies with Closed/Open/Half-Open state machines, thread/semaphore bulkheads, full-jitter exponential backoff, and capping retry budgets to stop cascading storms.",
             "https://www.youtube.com/watch?v=ADHcBxEXvFA", "00:00", "Defog Tech", "https://martinfowler.com/bliki/CircuitBreaker.html"),
            ("16.5.5", "End-to-End Timeout Budgets, Deadline Propagation & RFC 9457 ProblemDetails",
             "Subtracting elapsed hop time across RPC deadlines (grpc-timeout) to stop zombie work, and emitting standardized RFC 9457 application/problem+json error payloads without stack-trace leaks.",
             "https://www.youtube.com/watch?v=5vC-IZFkwkg", "00:00", "Bruce Hartpence - Learning Networks", "https://datatracker.ietf.org/doc/html/rfc9457"),
        ],
    },
    {
        "num": "16.6",
        "title": "API Authentication, Identity Federation & Authorization",
        "desc": "API key prefixing, mTLS and DPoP sender-constrained tokens, OAuth 2.1 + PKCE and BFF sessions, JWT asymmetric JWKS rotation, ReBAC/Zanzibar authorization, and OPA/Cedar policy-as-code.",
        "concepts": [
            ("16.6.1", "Credential Mechanics: Prefixed/Hashed API Keys, mTLS & DPoP Sender-Constrained Tokens",
             "Prefixing and SHA-256 hashing API keys (never raw in query strings), Mutual TLS (mTLS) bidirectional certificate verification, and OAuth 2.0 DPoP proof-of-possession binding against token theft.",
             "https://www.youtube.com/watch?v=7Q17ubqLfaM", "00:00", "Web Dev Simplified", "https://owasp.org/www-project-api-security/"),
            ("16.6.2", "OAuth 2.1 & OpenID Connect (OIDC): Auth Code + PKCE, Client Credentials & BFF",
             "Authorization Code + PKCE for SPAs/mobile, Client Credentials for M2M services, Refresh Token rotation with reuse detection, and keeping tokens out of browser JS via Backend-for-Frontend (BFF) cookies.",
             "https://www.youtube.com/watch?v=CPbvxxslDTU", "00:00", "InterSystems Learning Services", "https://oauth.net/2.1/"),
            ("16.6.3", "JWT Engineering: RS256/ES256/EdDSA Signatures, JWKS Key Rotation & Revocation",
             "Validating alg/kid/iss/aud/exp claims strictly (blocking alg=none confusion), caching .well-known/jwks.json with kid-miss refresh, short-TTL access tokens, and Redis revocation deny-lists.",
             "https://www.youtube.com/watch?v=XynEZo2Tg8A", "00:00", "TechDecode 360", "https://datatracker.ietf.org/doc/html/rfc7517"),
            ("16.6.4", "Authorization Models: Scopes, RBAC, ABAC & ReBAC (Zanzibar / OpenFGA / SpiceDB)",
             "Mapping OAuth scopes and coarse RBAC roles vs contextual ABAC predicates vs Google Zanzibar relationship graphs (OpenFGA / SpiceDB) for nested folder, org, and document permissions.",
             "https://www.youtube.com/watch?v=rvZ35YW4t5k", "00:00", "IBM Technology", "https://openfga.dev/docs/concepts"),
            ("16.6.5", "Policy-as-Code at the Edge: Open Policy Agent (OPA / Rego), Cedar & Envoy ext_authz",
             "Decoupling authorization logic from application handlers using Envoy ext_authz sidecars calling local OPA/Rego or AWS Cedar policy bundles with sub-millisecond in-memory evaluation.",
             "https://www.youtube.com/watch?v=M7IwpC9WpIg", "00:00", "Vincent Stevenson", "https://www.openpolicyagent.org/docs/latest/"),
        ],
    },
    {
        "num": "16.7",
        "title": "OWASP API Security Top 10 & Zero-Trust Threat Mitigation",
        "desc": "Defending against BOLA/IDOR, BFLA, BOPLA mass assignment, GraphQL/regex resource exhaustion, SSRF/CORS/CSRF attacks, and shadow-API inventory & PII redaction.",
        "concepts": [
            ("16.7.1", "Broken Object Level Authorization (BOLA / IDOR) & Broken Function Level Auth (BFLA)",
             "Enforcing tenant/owner-scoped database queries on every object lookup (stopping sequential ID enumeration), UUIDv4/opaque IDs, and separating admin/privileged endpoints with explicit BFLA guards.",
             "https://www.youtube.com/watch?v=YYe0FdfdgDU", "00:00", "freeCodeCamp.org", "https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/"),
            ("16.7.2", "Broken Object Property Level Authorization (BOPLA): Mass Assignment & DTO Projection",
             "Blocking unallowed field writes (is_admin, role, balance) with strict input DTO allowlists and preventing sensitive PII/internal-field leaks via explicit output response schemas.",
             "https://www.youtube.com/watch?v=ebRNkX0nwxY", "00:00", "CyberLearn Visual", "https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/"),
            ("16.7.3", "Unrestricted Resource Consumption: GraphQL Depth/Cost Limits, Payload Caps & ReDoS",
             "Preventing denial-of-wallet and DoS attacks via request body size caps, GraphQL persisted queries + depth/alias/cost limits, pagination max_page_size bounds, and linear-time regex engines.",
             "https://www.youtube.com/watch?v=_XB11QaOp_g", "00:00", "Ostorlab Academy", "https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/"),
            ("16.7.4", "SSRF in Webhooks & URL Fetchers, Strict CORS & CSRF Protections",
             "Validating outbound webhook/avatar URLs against DNS-rebind and private CIDR ranges (169.254.169.254, RFC 1918), enforcing exact CORS origin allowlists, and SameSite/anti-CSRF tokens.",
             "https://www.youtube.com/watch?v=Zyt7lUO3mY8", "00:00", "Loi Liang Yang", "https://owasp.org/API-Security/editions/2023/en/0xa7-server-side-request-forgery/"),
            ("16.7.5", "Shadow-API Discovery, WAF/Bot Mitigation, PII Redaction & Secret Leakage",
             "Eliminating undocumented zombie/beta routes via automated API inventory discovery, layering WAF + bot/credential-stuffing defenses, and scrubbing tokens/PII from logs and error payloads.",
             "https://www.youtube.com/watch?v=eTicinhBot8", "00:00", "AWS Events", "https://owasp.org/API-Security/editions/2023/en/0x11-t10/"),
        ],
    },
    {
        "num": "16.8",
        "title": "API Gateways, Ingress Controllers & Service Mesh Architecture",
        "desc": "Edge vs internal gateways (Kong, APISIX, Envoy), Kubernetes Gateway API HTTPRoute/GRPCRoute, REST-to-gRPC transcoding, Istio Ambient/sidecar mTLS, and multi-region active-active routing.",
        "concepts": [
            ("16.8.1", "API Gateway Topologies: Edge vs Internal Microgateway (Kong, APISIX, Envoy, AWS APIGW)",
             "Centralizing TLS termination, auth offloading, rate limiting, and routing without creating a monolith gateway bottleneck; comparing Kong, Apache APISIX, Envoy Gateway, Traefik, and AWS API Gateway.",
             "https://www.youtube.com/watch?v=6ULyxuHKxg8", "00:00", "ByteByteGo", "https://docs.konghq.com/gateway/latest/"),
            ("16.8.2", "Kubernetes Ingress vs Gateway API (HTTPRoute / GRPCRoute) & Envoy Filter Chains",
             "Moving beyond annotation-heavy Ingress to role-oriented Gateway API (GatewayClass, Gateway, HTTPRoute, GRPCRoute) for weighted traffic splitting, header matching, and cross-namespace policy attachment.",
             "https://www.youtube.com/watch?v=GhIrz-V9X6k", "00:00", "That DevOps Guy", "https://gateway-api.sigs.k8s.io/"),
            ("16.8.3", "Protocol Translation & Request Shaping: REST-to-gRPC Transcoding & Claim-Check",
             "Exposing internal Protobuf gRPC microservices as external REST/JSON endpoints via Envoy gRPC-JSON transcoder filters, header sanitization, and S3 Claim-Check pointers for oversized payloads.",
             "https://www.youtube.com/watch?v=NtkTMmKberk", "00:00", "solo.io", "https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_filters/grpc_json_transcoder_filter"),
            ("16.8.4", "Service Mesh East-West Governance: Istio Ambient vs Sidecars, SPIFFE mTLS & Canaries",
             "Automating zero-trust SPIFFE/SPIRE mTLS, retries, fault injection, and L7 canary routing across internal APIs using Istio/Linkerd sidecars or ztunnel/waypoint Ambient Mesh.",
             "https://www.youtube.com/watch?v=16fgzklcF7Y", "00:00", "TechWorld with Nana", "https://istio.io/latest/about/service-mesh/"),
            ("16.8.5", "Multi-Region Active-Active API Routing: Anycast, GeoDNS & Failover Draining",
             "Routing callers to nearest healthy edges via Anycast/latency-based DNS, deep health checks vs shallow liveness probes, gray-failure detection, and graceful region evacuation without thundering herds.",
             "https://www.youtube.com/watch?v=R0HWKmt_S6g", "00:00", "Master AWS with Yan", "https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/"),
        ],
    },
    {
        "num": "16.9",
        "title": "API Observability, Telemetry, Testing & Release Safety",
        "desc": "OpenTelemetry W3C distributed tracing, API Golden Signals & SLO burn alerts, high-cardinality metric hygiene, Prism/WireMock contract sandboxes, and k6 tail-latency load & chaos testing.",
        "concepts": [
            ("16.9.1", "Distributed Tracing Across APIs: OpenTelemetry, W3C traceparent & Baggage",
             "Propagating W3C traceparent and tracestate headers seamlessly across REST, GraphQL, gRPC, and Kafka boundaries to reconstruct full request waterfall timelines in Jaeger/Tempo.",
             "https://www.youtube.com/watch?v=lbrZ25eKUoI", "00:00", "raksrahul", "https://opentelemetry.io/docs/concepts/what-is-opentelemetry/"),
            ("16.9.2", "API Golden Signals & SLOs: p95/p99 Percentiles, Error Budgets & Burn Alerts",
             "Tracking Latency, Traffic, Errors, and Saturation; why averages lie compared to p95/p99 histograms; defining availability/latency SLOs and multi-window error-budget burn-rate alerts.",
             "https://www.youtube.com/watch?v=-U9E1PhrM3o", "00:00", "IBM Technology", "https://sre.google/sre-book/monitoring-distributed-systems/"),
            ("16.9.3", "Structured API Audit Logging, Correlation IDs & High-Cardinality Metric Traps",
             "Emitting JSON access/audit logs with X-Request-ID and trace_id correlation while keeping raw path IDs, user IDs, and UUIDs out of Prometheus metric labels (HTTP route templates only).",
             "https://www.youtube.com/watch?v=hLvwoow3XTk", "00:00", "IBM Technology", "https://opentelemetry.io/docs/specs/semconv/http/http-spans/"),
            ("16.9.4", "Mock Servers & Sandbox Environments: Prism, WireMock & Deterministic Fault Injection",
             "Unblocking frontend/partner teams via OpenAPI-driven Prism mock servers, deterministic WireMock stubs for 429/503/timeout testing, and isolated Stripe-style test-mode sandboxes.",
             "https://www.youtube.com/watch?v=aH0W3mQyOOA", "00:00", "Erik Wilde", "https://wiremock.org/docs/"),
            ("16.9.5", "Load & Chaos Testing for APIs: k6, Tail-Latency Benchmarking & Canary Gates",
             "Avoiding coordinated omission in k6 constant-arrival-rate load tests, measuring p99 degradation under dependency latency injection, and automating canary rollback gates.",
             "https://www.youtube.com/watch?v=ghuo8m7AXEM", "00:00", "Alex Hyett", "https://grafana.com/docs/k6/latest/"),
        ],
    },
    {
        "num": "16.10",
        "title": "API Developer Experience (DX), Portals & Monetization",
        "desc": "Self-service developer portals and Time-to-First-Call, idiomatic multi-language SDK codegen, Stripe usage-based metering and quotas, multi-tenant fair queuing, and AI/MCP agentic APIs.",
        "concepts": [
            ("16.10.1", "Self-Service Developer Portals, Interactive Docs & Time-to-First-Call (TTFC)",
             "Optimizing developer onboarding with instant copy-paste curl/SDK snippets, interactive Scalar/Swagger/Redoc consoles, self-serve key provisioning, and sub-5-minute Time-to-First-Call.",
             "https://www.youtube.com/watch?v=_gQaygjm_hg", "00:00", "ByteByteGo", "https://swagger.io/docs/specification/v3_0/about/"),
            ("16.10.2", "Multi-Language SDK Engineering: Stainless, Speakeasy, Retries & Pagination Iterators",
             "Generating idiomatic TypeScript, Python, Go, and Java SDKs from OpenAPI specs with built-in auto-pagination iterators, idempotency keys, typed error classes, and exponential retries.",
             "https://www.youtube.com/watch?v=l8pU-ixfw2A", "00:00", "Stainless", "https://openapi-generator.tech/"),
            ("16.10.3", "API Monetization, Metering & Quota Tiers: Usage-Based Billing & Entitlements",
             "Aggregating high-volume API usage events asynchronously (idempotent meter events to Stripe/Lago), caching plan entitlements at the gateway edge, and soft vs hard quota cutoffs.",
             "https://www.youtube.com/watch?v=o_6aujJ5WbM", "00:00", "Stripe Developers", "https://docs.stripe.com/billing/subscriptions/usage-based"),
            ("16.10.4", "Multi-Tenant API Isolation: Noisy-Neighbor Fair Queuing & Per-Tenant Shards",
             "Preventing single-tenant traffic bursts from starving shared pools via weighted fair queuing, shuffle sharding, per-tenant rate limits, and custom vanity CNAME domains.",
             "https://www.youtube.com/watch?v=G4e8lRUAUlY", "00:00", "Kalpajyoti Handique", "https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/considerations/tenancy-models"),
            ("16.10.5", "AI-Native & Agentic APIs: Model Context Protocol (MCP), Tool Schemas & Agent Auth",
             "Designing deterministic tool-calling API schemas, exposing resources/tools cleanly via Model Context Protocol (MCP), machine-readable llms.txt docs, and scoped OAuth delegation for AI agents.",
             "https://www.youtube.com/watch?v=eur8dUO9mvE", "00:00", "IBM Technology", "https://modelcontextprotocol.io/docs/learn/architecture"),
        ],
    },
    {
        "num": "16.11",
        "title": "Production API Migrations, Legacy Modernization & Incident Runbooks",
        "desc": "Strangler Fig monolith decomposition, shadow-traffic zero-downtime migrations, retry storm & pool exhaustion runbooks, JWKS/CORS/TLS outage triage, and Staff API architecture checklists.",
        "concepts": [
            ("16.11.1", "Strangler Fig Pattern: Decomposing Monolith Endpoints Behind an Edge Proxy",
             "Incrementally routing individual API paths from legacy monoliths to new microservices behind an API gateway without breaking client URLs, auth cookies, or transactional invariants.",
             "https://www.youtube.com/watch?v=gwu3lVUvIqQ", "00:00", "Java Guides", "https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig"),
            ("16.11.2", "Zero-Downtime API Migrations: Shadow Traffic Mirroring & Dual-Read Verification",
             "Validating new API backends under real production payloads via asynchronous dark-traffic mirroring, automated response diffing, progressive canary weights, and safe old-version sunsetting.",
             "https://www.youtube.com/watch?v=wm-fQncnWxY", "00:00", "Past The Diagram", "https://martinfowler.com/bliki/ParallelChange.html"),
            ("16.11.3", "Retry Storms, Cascading 503s & Connection Pool Exhaustion Incident Runbooks",
             "Mitigating metastable retry amplification loops where every layer retries 3x (3^N storm), shedding non-critical traffic, disabling retries temporarily, and clearing leaked upstream sockets.",
             "https://www.youtube.com/watch?v=l5ppBYwQ72o", "00:00", "Programming Tutorials", "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/"),
            ("16.11.4", "Clock Skew, JWKS Rotation Outages, CORS Preflight Failures & TLS Handshake Triage",
             "Diagnosing sudden 401 storms from missing JWKS cache-miss fallback or NTP clock drift, debugging OPTIONS CORS preflight blocks/missing Vary: Origin, and fixing expired intermediate TLS chains.",
             "https://www.youtube.com/watch?v=rI_Rj8aCelg", "00:00", "How To Solve Pro", "https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS"),
            ("16.11.5", "Staff API Architecture Review Checklist: Latency, Security, Governance & Cost",
             "End-to-end production sign-off: idempotency, cursor pagination, explicit timeouts, RFC 9457 errors, BOLA/rate-limit enforcement, OpenAPI linting, OTel spans, and backward compatibility.",
             "https://www.youtube.com/watch?v=Ch_IBiQvZ-c", "00:00", "ByteMonk", "https://google.aip.dev/general"),
        ],
    },
]

API_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://github.com/microsoft/api-guidelines" target="_blank" rel="noopener"><span class="res-icon">📋</span><span class="res-title">Microsoft REST API Guidelines</span><span class="res-source">Microsoft</span></a>
        <a class="res-link" href="https://google.aip.dev/general" target="_blank" rel="noopener"><span class="res-icon">📐</span><span class="res-title">Google API Improvement Proposals (AIPs)</span><span class="res-source">Google</span></a>
        <a class="res-link" href="https://spec.openapis.org/oas/v3.1.0" target="_blank" rel="noopener"><span class="res-icon">📜</span><span class="res-title">OpenAPI 3.1 Specification</span><span class="res-source">OpenAPI</span></a>
        <a class="res-link" href="https://grpc.io/docs/what-is-grpc/core-concepts/" target="_blank" rel="noopener"><span class="res-icon">🚀</span><span class="res-title">gRPC Core Concepts &amp; Architecture</span><span class="res-source">CNCF</span></a>
        <a class="res-link" href="https://owasp.org/API-Security/editions/2023/en/0x11-t10/" target="_blank" rel="noopener"><span class="res-icon">🔐</span><span class="res-title">OWASP API Security Top 10 (2023)</span><span class="res-source">OWASP</span></a>
        <a class="res-link" href="https://stoplight.io/open-source/spectral" target="_blank" rel="noopener"><span class="res-icon">🔍</span><span class="res-title">Spectral OpenAPI / AsyncAPI Linter</span><span class="res-source">Stoplight</span></a>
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


def update_section_16(sec16_text, standalone=False):
    sec16_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec16_text,
        count=1
    )
    if standalone:
        sec16_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec16_new,
            count=1
        )
    else:
        if 'href="tech_apis.html"' not in sec16_new:
            sec16_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_apis.html">Dedicated Masterclass ↗</a>',
                sec16_new,
                count=1
            )
    sec16_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec16_new,
        count=1
    )
    sec16_new = re.sub(
        r'<div class="pct-text" data-pp-text="16">[^<]+</div>',
        '<div class="pct-text" data-pp-text="16">0 / 55</div>',
        sec16_new,
        count=1
    )
    sec16_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Production API Design &amp; Architecture: REST/ROA, HTTP/2-3 QUIC multiplexing, GraphQL DataLoaders &amp; Apollo Federation vs BFF, gRPC Protobuf streaming, WebSockets/SSE/HMAC Webhooks/AsyncAPI 3.0, OpenAPI 3.1/Spectral/Buf/Stripe versioning/Pact, keyset pagination, ETag/CDN caching, Redis Lua rate limiting, adaptive load shedding, Idempotency-Key locks, circuit breakers/RFC 9457, OAuth 2.1/DPoP/JWKS/Zanzibar/OPA/OWASP API Top 10, Kong/Gateway API/Istio Ambient, OpenTelemetry/SLOs/Prism/k6, SDK codegen/Stripe metering/MCP, and Strangler Fig/retry-storm runbooks.</div>
    <div class="row"><b>Core Focus:</b> Contract-first OpenAPI/Protobuf governance, stable keyset pagination &amp; ETag caching, distributed Redis rate limiting &amp; idempotency, OAuth 2.1 + JWKS + BOLA/SSRF defenses, Gateway API &amp; OTel tracing, and zero-downtime migrations.</div>
    <div class="row"><b>Production Trade-offs:</b> REST cacheability &amp; simplicity vs GraphQL client flexibility vs gRPC binary throughput, BFF aggregation vs Federated subgraphs, and strict edge rate limiting vs adaptive concurrency load shedding.</div>
  </div>
''',
        sec16_new,
        count=1
    )
    sec16_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        API_RESOURCES_HTML + '\n',
        sec16_new,
        count=1
    )
    subs_html = render_subsections_html(API_SUBSECTIONS)
    sub_start = sec16_new.find('<div class="subsection">')
    sub_end = sec16_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-16")
    return sec16_new[:sub_start] + subs_html + '\n' + sec16_new[sub_end:]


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


def expand_tech_apis():
    p = os.path.join(ROOT, 'tech_apis.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">API Architecture &middot; Masterclass 13 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise API engineering: REST/HTTP/2-3 QUIC, GraphQL Federation &amp; gRPC Protobuf, WebSockets/SSE/HMAC Webhooks/AsyncAPI, OpenAPI 3.1/Spectral/Buf/Pact, keyset pagination &amp; ETag/CDN caching, Redis Lua rate limiting, load shedding, Idempotency-Key &amp; RFC 9457, OAuth 2.1/DPoP/JWKS/Zanzibar/OPA/OWASP Top 10, Kong/Gateway API/Istio Ambient, OpenTelemetry/k6, SDK codegen/metering/MCP, and Strangler Fig/retry-storm runbooks.</p>',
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

    sec16_match = re.search(r'(<section class="section domain-section"[^>]*id="section-16"[\s\S]*?</section>)', html)
    if not sec16_match:
        raise ValueError("Could not find section-16 in tech_apis.html")

    sec16_text = sec16_match.group(1)
    sec16_new = update_section_16(sec16_text, standalone=True)
    html = html.replace(sec16_text, sec16_new, 1)

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_apis.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-apis in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-apis"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-apis in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">REST/HTTP/3, GraphQL Federation, gRPC Protobuf, WebSockets/SSE/Webhooks, OpenAPI 3.1/Buf/Pact, keyset pagination, ETag/CDN caching, Redis rate limiting, Idempotency-Key, OAuth 2.1/JWKS/OPA/OWASP, Gateway API/Istio, OTel/k6 &amp; Strangler Fig.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">REST, GraphQL, gRPC, OAuth 2.1, OWASP &amp; Gateways</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-apis in all_tech.html")

    # 2. Update Section 16 (Production API Design & Architecture) inside all_tech.html
    sec16_match = re.search(r'(<section class="section domain-section"[^>]*id="section-16"[\s\S]*?</section>)', html)
    if not sec16_match:
        raise ValueError("Could not find section-16 in all_tech.html")
    sec16_text = sec16_match.group(1)
    sec16_new = update_section_16(sec16_text, standalone=False)
    html = html.replace(sec16_text, sec16_new, 1)
    print("Updated section-16 in all_tech.html")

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
    expand_tech_apis()
    expand_all_tech()
    print("Finished expanding Production API Design & Architecture Masterclass!")
