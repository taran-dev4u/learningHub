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


# 55 Concepts across 11 Subsections (17.1.1 to 17.11.5)
OBS_SUBSECTIONS = [
    {
        "num": "17.1",
        "title": "Observability Foundations, Telemetry Pillars & Semantic Conventions",
        "desc": "Monitoring known-unknowns vs high-cardinality observability, the four telemetry signals (metrics, logs, traces, profiles), Golden Signals/RED/USE frameworks, OTel Semantic Conventions, and exemplars.",
        "concepts": [
            ("17.1.1", "Monitoring vs Observability: Unknown-Unknowns, High-Cardinality Debugging & Wide Events",
             "Why pre-aggregated threshold dashboards fail on novel distributed failures, and using arbitrarily high-cardinality wide events (user_id, tenant_id, build_sha) to slice live anomalies.",
             "https://www.youtube.com/watch?v=ACHr-qwHS8Y", "00:00", "NDC Conferences", "https://opentelemetry.io/docs/concepts/observability-primer/"),
            ("17.1.2", "The Four Telemetry Pillars: Metrics, Logs, Distributed Traces & Continuous Profiling",
             "Understanding signal trade-offs: cheap time-series metrics for alerting, structured logs for forensic context, distributed spans for cross-service waterfalls, and profiles for CPU/RAM line attribution.",
             "https://www.youtube.com/watch?v=zhP9kDG3B-I", "00:00", "International PHP Conference", "https://opentelemetry.io/docs/concepts/signals/"),
            ("17.1.3", "Signal Methodologies: Four Golden Signals, RED Method (Services) & USE Method (Resources)",
             "Applying Google SRE's Latency/Traffic/Errors/Saturation, Tom Wilkie's Request-Rate/Errors/Duration for stateless APIs, and Brendan Gregg's Utilization/Saturation/Errors for hardware/OS bottlenecks.",
             "https://www.youtube.com/watch?v=-U9E1PhrM3o", "00:00", "IBM Technology", "https://sre.google/sre-book/monitoring-distributed-systems/"),
            ("17.1.4", "OpenTelemetry Semantic Conventions & Resource Attributes (service.*, k8s.*, http.*)",
             "Standardizing telemetry schemas across polyglot teams (service.name, deployment.environment.name, k8s.pod.uid, http.request.method) so dashboards and alerts work identically everywhere.",
             "https://www.youtube.com/watch?v=iMgDfpw8z7Q", "00:00", "Oddly Yogi", "https://opentelemetry.io/docs/specs/semconv/"),
            ("17.1.5", "Exemplars & Cross-Signal Correlation: Bridging Metrics, Logs (trace_id) & Traces",
             "Attaching trace_id exemplars directly onto Prometheus histogram buckets and injecting trace/span IDs into JSON logs for 1-click jumps from a p99 spike to the exact failing trace and log lines.",
             "https://www.youtube.com/watch?v=qVITI34ZFuk", "00:00", "Grafana", "https://grafana.com/docs/grafana/latest/fundamentals/exemplars/"),
        ],
    },
    {
        "num": "17.2",
        "title": "OpenTelemetry Architecture, SDKs & Collector Pipelines",
        "desc": "Vendor-neutral OTLP protocols and W3C propagation, Collector Agent vs Gateway topologies, memory_limiter and OTTL PII redaction, Kubernetes/eBPF zero-code instrumentation, and tail-based sampling.",
        "concepts": [
            ("17.2.1", "OpenTelemetry Architecture: OTLP (gRPC/HTTP), API vs SDK & W3C Propagation",
             "Decoupling library instrumentation API from vendor-neutral SDK exporters via OTLP protobuf over gRPC/HTTP, and propagating traceparent/tracestate/baggage headers across async boundaries.",
             "https://www.youtube.com/watch?v=gviWKCXwyvY", "00:00", "Lightstep is now ServiceNow Cloud Observability", "https://opentelemetry.io/docs/specs/otel/protocol/"),
            ("17.2.2", "OTel Collector Topologies: Agent DaemonSet vs Gateway Deployment, Receivers & Exporters",
             "Building multi-tier telemetry pipelines with node-local DaemonSet agents feeding stateful Gateway collectors, wiring receivers -> processors -> exporters and connectors without vendor lock-in.",
             "https://www.youtube.com/watch?v=_CJrFW_yjRo", "00:00", "Adam Gardner", "https://opentelemetry.io/docs/collector/architecture/"),
            ("17.2.3", "Collector Resilience & Governance: memory_limiter, batch, OTTL & PII Redaction",
             "Preventing Collector OOM crashes under traffic spikes via memory_limiter backpressure + batching, and stripping credit cards/tokens/emails in-flight using OTTL transform/redaction processors.",
             "https://www.youtube.com/watch?v=RVHCqqRrSaw", "00:00", "Adam Gardner", "https://opentelemetry.io/docs/collector/configuration/"),
            ("17.2.4", "Zero-Code Auto-Instrumentation vs Manual Spans: K8s OTel Operator & eBPF (Beyla)",
             "Injecting language agents declaratively via Kubernetes OpenTelemetry Operator annotations and capturing HTTP/gRPC/SQL spans from opaque binaries using zero-code eBPF tools like Grafana Beyla.",
             "https://www.youtube.com/watch?v=QGQivIsVi20", "00:00", "Vikas Jha", "https://opentelemetry.io/docs/platforms/kubernetes/operator/"),
            ("17.2.5", "Head Sampling vs Tail-Based Sampling: Keeping 100% of Errors & Slow Outliers",
             "Why head sampling drops 99% of rare failures at trace start, and routing trace-ID-consistent streams to stateful tail_sampling collectors to retain 100% of 5xx errors and p99 latency outliers.",
             "https://www.youtube.com/watch?v=l4PeclHKl7I", "00:00", "CNCF [Cloud Native Computing Foundation]", "https://opentelemetry.io/docs/concepts/sampling/"),
        ],
    },
    {
        "num": "17.3",
        "title": "Prometheus Metrics Internals, TSDB & PromQL Mastery",
        "desc": "Pull scraping and TSDB WAL/block compaction, Counter/Gauge/Histogram/Native Exponential Histograms, PromQL rate/irate/histogram_quantile mastery, Thanos/Mimir horizontal scale, and cardinality control.",
        "concepts": [
            ("17.3.1", "Prometheus Architecture: Pull Scraping, Service Discovery, TSDB Blocks, WAL & Compaction",
             "How Prometheus discovers targets dynamically, appends samples to a 2-hour head block + WAL on disk, XOR-compresses floats, and compacts immutable chunks cleanly without heavy write locks.",
             "https://www.youtube.com/watch?v=h4Sl21AKiDg", "00:00", "TechWorld with Nana", "https://prometheus.io/docs/prometheus/latest/storage/"),
            ("17.3.2", "Metric Types: Counter, Gauge, Classic Histogram, Summary & Native Exponential Histograms",
             "Choosing monotonic Counters vs point-in-time Gauges, why client-side Summaries cannot aggregate across pods, and adopting zero-bucket-tuning Native Exponential Histograms.",
             "https://www.youtube.com/watch?v=fhx0ehppMGM", "00:00", "Prometheus Monitoring with Julius | PromLabs", "https://prometheus.io/docs/concepts/metric_types/"),
            ("17.3.3", "PromQL Deep Dive: rate() vs irate(), increase(), Aggregations & histogram_quantile()",
             "Understanding counter reset handling, avoiding irate() pitfalls on long scrape intervals, aggregating across pods before histogram_quantile(), and writing subqueries without missing spikes.",
             "https://www.youtube.com/watch?v=7uy_yovtyqw", "00:00", "Prometheus Monitoring with Julius | PromLabs", "https://prometheus.io/docs/prometheus/latest/querying/basics/"),
            ("17.3.4", "Scaling Prometheus: Recording Rules, Federation, Thanos, Cortex & Grafana Mimir",
             "Pre-computing expensive PromQL expressions via recording rules, decoupling long-term object storage via Thanos Sidecar/Store Gateway, and multi-tenant HA ingestion via Grafana Mimir.",
             "https://www.youtube.com/watch?v=Z5OJzRogAS4", "00:00", "CNCF [Cloud Native Computing Foundation]", "https://grafana.com/docs/mimir/latest/"),
            ("17.3.5", "High-Cardinality Explosions: Label Hygiene, metric_relabel_configs & TSDB Budgeting",
             "Preventing TSDB OOMs caused by unbounded user_id/UUID/raw-URL labels, dropping noisy metrics at scrape time with metric_relabel_configs, and monitoring active series churn.",
             "https://www.youtube.com/watch?v=ilyNu6RmkU4", "00:00", "Cloud Explainers", "https://prometheus.io/docs/practices/naming/"),
        ],
    },
    {
        "num": "17.4",
        "title": "Structured Logging Pipelines & Log Aggregation (Loki / ClickHouse)",
        "desc": "Canonical wide-event JSON log lines, Fluent Bit vs Vector DaemonSet shippers, Grafana Loki label-only object storage & LogQL, ClickHouse vs OpenSearch tradeoffs, and dynamic log sampling & PII governance.",
        "concepts": [
            ("17.4.1", "Structured JSON Logging: Canonical Log Lines (Wide Events), Severity & Correlation IDs",
             "Replacing noisy multi-line stack prints with single canonical per-request JSON log lines packing latency, user/tenant, status, DB time, and trace_id for instant machine querying.",
             "https://www.youtube.com/watch?v=9XJtEzmzG3g", "00:00", "Arpit Bhayani", "https://opentelemetry.io/docs/specs/otel/logs/"),
            ("17.4.2", "Log Shippers & Routing: Fluent Bit, Vector & OTel Collector Filelog Pipelines",
             "Collecting container stdout/stderr (/var/log/pods) and systemd journald reliably with lightweight C/Rust agents (Fluent Bit, Vector), CRI log parsing, and multi-line exception stitching.",
             "https://www.youtube.com/watch?v=B2IS-XS-cc0", "00:00", "TechWorld with Nana", "https://docs.fluentbit.io/manual/"),
            ("17.4.3", "Grafana Loki Architecture: Label-Only Indexing, Object Storage Chunks & LogQL",
             "Slashing log storage costs 10x by indexing only low-cardinality stream labels (app, namespace, env) rather than full text, compressing chunks to S3/GCS, and extracting metrics via LogQL.",
             "https://www.youtube.com/watch?v=57dQwcmqkpQ", "00:00", "Grafana", "https://grafana.com/docs/loki/latest/"),
            ("17.4.4", "Elasticsearch / OpenSearch vs ClickHouse for Logs: Inverted Indices & Compression",
             "Comparing full-text inverted index flexibility in OpenSearch against columnar ZSTD compression and blazing analytical aggregations in ClickHouse for petabyte log lakes.",
             "https://www.youtube.com/watch?v=Pt8u8cG9Clk", "00:00", "DoubleCloud", "https://clickhouse.com/use-cases/observability"),
            ("17.4.5", "Log Governance: Dynamic Sampling, PII/Secret Scrubbing & Tiered Retention",
             "Dropping repetitive 200 OK healthcheck logs at the edge while preserving 100% of warnings/errors, scrubbing JWTs/SSNs before ingestion, and automating S3 lifecycle retention.",
             "https://www.youtube.com/watch?v=Nd3RFjcO8ro", "00:00", "CSE Roadmap", "https://vector.dev/docs/"),
        ],
    },
    {
        "num": "17.5",
        "title": "Distributed Tracing, Service Maps & Backend Stores",
        "desc": "Span trees, async Span Links and critical-path waterfalls, context propagation across Kafka/gRPC/threads, Grafana Tempo TraceQL vs Jaeger v2, span-metrics service graphs, and browser RUM tracing.",
        "concepts": [
            ("17.5.1", "Trace & Span Anatomy: Parent-Child Trees, Span Links (Kafka/Async) & Critical Path",
             "Distinguishing synchronous parent-child spans from fan-out/batch Kafka Span Links, recording span events, and identifying the critical path actually blocking end-user latency.",
             "https://www.youtube.com/watch?v=mDQqRM9R7gM", "00:00", "Hands On Course Demo", "https://opentelemetry.io/docs/concepts/signals/traces/"),
            ("17.5.2", "Context Propagation Across Boundaries: HTTP, gRPC, Kafka Headers & ThreadPools",
             "Fixing broken/orphaned traces by injecting/extracting W3C traceparent across Kafka message headers, gRPC metadata, Python ContextVars, and Java Virtual Threads / executors.",
             "https://www.youtube.com/watch?v=lnfKAexAC_E", "00:00", "DevOps Hint", "https://opentelemetry.io/docs/concepts/context-propagation/"),
            ("17.5.3", "Tracing Backends: Grafana Tempo (Object-Store TraceQL), Jaeger v2 & Cloud Trace",
             "Running zero-index S3-backed Grafana Tempo with TraceQL structural trace queries vs OpenTelemetry-native Jaeger v2 vs managed AWS X-Ray / Google Cloud Trace.",
             "https://www.youtube.com/watch?v=hG478tNTojk", "00:00", "Exit Zero", "https://grafana.com/docs/tempo/latest/"),
            ("17.5.4", "Span Metrics Connectors & Service Dependency Graphs: RED Metrics from Traces",
             "Generating Prometheus RED latency histograms and live microservice dependency edge maps automatically inside the OTel Collector or Tempo without duplicate app metric instrumentation.",
             "https://www.youtube.com/watch?v=YfUSFnqiM74", "00:00", "APM-DT", "https://grafana.com/docs/tempo/latest/metrics-from-traces/"),
            ("17.5.5", "Real User Monitoring (RUM) to Backend Traces: Browser OTel & Core Web Vitals",
             "Connecting browser page loads, Core Web Vitals (LCP/INP/CLS), and fetch/XHR spans directly to backend API traces for true client-to-database end-to-end visibility.",
             "https://www.youtube.com/watch?v=l2_wsvv-Rhs", "00:00", "CNCF [Cloud Native Computing Foundation]", "https://opentelemetry.io/docs/languages/js/getting-started/browser/"),
        ],
    },
    {
        "num": "17.6",
        "title": "Continuous Profiling, Kernel eBPF & Deep Runtime Telemetry",
        "desc": "Always-on <1% overhead continuous profiling and differential flamegraphs, Pyroscope and Parca eBPF engines, perf/JFR/pprof/py-spy profilers, Cilium Hubble eBPF flows, and off-CPU/memory leak analysis.",
        "concepts": [
            ("17.6.1", "Continuous Profiling Architecture: <1% Sampling Overhead & Differential Flamegraphs",
             "Capturing stack frames continuously in production at 19–99 Hz and comparing pre/post-deploy differential flamegraphs to catch CPU and allocation regressions immediately.",
             "https://www.youtube.com/watch?v=dqArGJLohC0", "00:00", "Ruby Central", "https://grafana.com/docs/pyroscope/latest/"),
            ("17.6.2", "Profiling Engines: Grafana Pyroscope, Parca (eBPF) & OpenTelemetry Profiling",
             "Deploying kernel-wide eBPF profilers (Parca / Pyroscope eBPF) alongside language-level runtime profilers and linking CPU profiles directly to OpenTelemetry trace spans.",
             "https://www.youtube.com/watch?v=n5__cqrqxLE", "00:00", "Grafana", "https://www.parca.dev/docs/overview"),
            ("17.6.3", "Runtime Profilers: Linux perf, JVM JFR/async-profiler, Go pprof & Python py-spy",
             "Mastering ecosystem-specific low-overhead profilers: async-profiler safepoint-bias-free JVM flamegraphs, Go net/http/pprof heap/goroutine dumps, and Python py-spy / Memray.",
             "https://www.youtube.com/watch?v=u7-S-Hn-7Do", "00:00", "Devoxx UK", "https://www.brendangregg.com/flamegraphs.html"),
            ("17.6.4", "eBPF Observability: Kernel Tracepoints, kprobes, Cilium Hubble & Zero-Overhead Flows",
             "Observing DNS failures, TCP retransmits, HTTP L7 status codes, and dropped NetworkPolicy packets directly in kernel space via eBPF and Cilium Hubble without app sidecars.",
             "https://www.youtube.com/watch?v=8WCbGSCyDSo", "00:00", "CNCF [Cloud Native Computing Foundation]", "https://ebpf.io/what-is-ebpf/"),
            ("17.6.5", "Memory Leak, Lock Contention & Tail Latency with Allocation & Off-CPU Flamegraphs",
             "Why on-CPU flamegraphs miss mutex waits, epoll sleeps, and disk stalls, and diagnosing hidden blocking with off-CPU wake-up stacks and allocation-rate flamegraphs.",
             "https://www.youtube.com/watch?v=As8Jdq9Gpwg", "00:00", "HuseyinCodes", "https://www.brendangregg.com/offcpuanalysis.html"),
        ],
    },
    {
        "num": "17.7",
        "title": "Grafana Visualization, Dashboards-as-Code & Alerting Engineering",
        "desc": "Hierarchy-driven RED/USE dashboards and latency heatmaps, GitOps Grafonnet/Terraform provisioning, Alertmanager HA routing/inhibition, symptom-based alerting hygiene, and Blackbox synthetic probes.",
        "concepts": [
            ("17.7.1", "Actionable Dashboard Design: Fleet -> Service -> Pod Hierarchy & Latency Heatmaps",
             "Designing incident-ready Grafana dashboards around USE/RED rows, logarithmic latency heatmaps revealing bimodal slow paths, and variable-driven drilldowns.",
             "https://www.youtube.com/watch?v=8bVj5NuLhlA", "00:00", "Gheware DevOps AI", "https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/best-practices/"),
            ("17.7.2", "Dashboards-as-Code: Grafonnet, Terraform, GitOps Provisioning & Data Links",
             "Eliminating click-ops dashboard drift by versioning Grafana dashboards and datasources in Git via Terraform/Grafana Operator/Grafonnet with cross-panel Trace/Log data links.",
             "https://www.youtube.com/watch?v=u8FlE3KYztY", "00:00", "Azure Terraformer", "https://grafana.com/docs/grafana/latest/administration/provisioning/"),
            ("17.7.3", "Alertmanager Internals: Routing Trees, Grouping, Inhibition, Silences & HA Mesh",
             "Preventing pager storms during cluster outages via Alertmanager group_by aggregation, inhibit_rules (suppress pod alerts when node is down), maintenance silences, and HA gossip.",
             "https://www.youtube.com/watch?v=82oGWgDjr_M", "00:00", "Network Technician", "https://prometheus.io/docs/alerting/latest/alertmanager/"),
            ("17.7.4", "Symptom-Based vs Cause-Based Alerting: Eliminating Alert Fatigue & Flapping",
             "Paging humans strictly on actionable user-impacting symptoms (5xx burn, SLO drop) while demoting CPU/disk causes to dashboards/tickets, and tuning `for:` windows against flapping.",
             "https://www.youtube.com/watch?v=u6RmMZ6cOJE", "00:00", "SREday", "https://sre.google/sre-book/practical-alerting/"),
            ("17.7.5", "Synthetic Monitoring & Blackbox Probes: Multi-Region Canaries, TLS & DNS Checks",
             "Catching external outage blind spots (DNS hijacks, expired TLS certs, WAF blocks, broken login flows) with Prometheus Blackbox Exporter and multi-region synthetic Playwright probes.",
             "https://www.youtube.com/watch?v=wKHJdwYSXjA", "00:00", "OpenObserve", "https://github.com/prometheus/blackbox_exporter"),
        ],
    },
    {
        "num": "17.8",
        "title": "Service Level Objectives (SLOs), SLIs & Error Budget Governance",
        "desc": "Request-driven vs time-window SLIs, composite dependency availability math, error budget freeze policies, multi-window multi-burn-rate (MWMBR) alerting, and SLO-as-code with Sloth/Pyrra/OpenSLO.",
        "concepts": [
            ("17.8.1", "Defining Meaningful SLIs: Request-Driven vs Window-Based Availability & Freshness",
             "Measuring user happiness accurately via good/valid request ratios at the edge load balancer, latency thresholds (p99 < 250ms), and pipeline data freshness SLIs.",
             "https://www.youtube.com/watch?v=Akri1BlGp10", "00:00", "Tech Tutorials with Piyush", "https://sre.google/sre-book/service-level-objectives/"),
            ("17.8.2", "SLO Targets & Composite Availability Math: Why 99.99% Costs 10x More Than 99.9%",
             "Computing serial dependency availability ceilings (3 serial 99.9% services = 99.7%), distinguishing internal SLOs from contractual SLAs, and quantifying monthly error minutes.",
             "https://www.youtube.com/watch?v=uEqK11_LS-A", "00:00", "Learn Tech With Al", "https://sre.google/workbook/implementing-slos/"),
            ("17.8.3", "Error Budgets & Release Velocity: Freeze Policies & Product-SRE Alignment",
             "Converting reliability into an explicit 1 - SLO budget shared between Dev and SRE: shipping fast while budget remains, and halting non-critical deploys for reliability sprints when exhausted.",
             "https://www.youtube.com/watch?v=LkuunG_GBfs", "00:00", "Harness", "https://sre.google/workbook/error-budget-policy/"),
            ("17.8.4", "Multi-Window Multi-Burn-Rate (MWMBR) Alerting: Fast Spikes & Slow Leaks",
             "Implementing Google SRE's 14.4x (5m/1h) and 6x (30m/6h) dual-window burn-rate alerts so catastrophic outages page in 2 minutes while transient blips auto-reset without noise.",
             "https://www.youtube.com/watch?v=5wMkeZ9iXik", "00:00", "TechStackD", "https://sre.google/workbook/alerting-on-slos/"),
            ("17.8.5", "SLO-as-Code: Sloth, Pyrra & OpenSLO Generating Prometheus Rules Automatically",
             "Declaring human-readable OpenSLO/Sloth YAML specs in service repos to auto-generate Prometheus recording rules, MWMBR alerts, and Grafana SLO burn dashboards.",
             "https://www.youtube.com/watch?v=sH21GYG57iM", "00:00", "Nobl9", "https://sloth.dev/"),
        ],
    },
    {
        "num": "17.9",
        "title": "Chaos Engineering, Fault Injection & Resilience Verification",
        "desc": "Steady-state hypotheses and blast-radius guardrails, Kubernetes Chaos Mesh & AWS FIS, network latency/packet loss injection (tc netem, Istio, Toxiproxy), k6 soak testing, and GameDay DR drills.",
        "concepts": [
            ("17.9.1", "Chaos Engineering Principles: Steady-State Hypothesis & Blast Radius Containment",
             "Validating resilience empirically by defining measurable steady state, injecting real faults on minimal blast radius in staging/prod, and wiring automated emergency abort hooks.",
             "https://www.youtube.com/watch?v=DAVWilnLTkY", "00:00", "Uplatz", "https://principlesofchaos.org/"),
            ("17.9.2", "Kubernetes & Infrastructure Chaos: Chaos Mesh, LitmusChaos & AWS FIS",
             "Executing controlled pod-kill, CPU/memory stress, clock-skew, DNS failure, and AZ blackhole experiments via Chaos Mesh / LitmusChaos CRDs and AWS Fault Injection Service.",
             "https://www.youtube.com/watch?v=5G7Ebd8pop8", "00:00", "SystemDR - Scalable System Design", "https://chaos-mesh.org/docs/"),
            ("17.9.3", "Network & Application Fault Injection: tc netem, Istio Faults & Toxiproxy",
             "Verifying client timeouts, retries, and circuit breakers under realistic 300ms jitter, 5% packet loss, and HTTP 503 aborts using Istio VirtualService faults, tc netem, and Toxiproxy.",
             "https://www.youtube.com/watch?v=6clj2AjLTxI", "00:00", "SMAC Academy", "https://istio.io/latest/docs/tasks/traffic-management/fault-injection/"),
            ("17.9.4", "Load, Soak & Failure-Mode Testing: k6 Steady-State & Failover Validation",
             "Uncovering memory leaks, connection pool exhaustion, and file-descriptor drift via multi-hour k6 soak tests combined with active Chaos fault injection.",
             "https://www.youtube.com/watch?v=ghuo8m7AXEM", "00:00", "Alex Hyett", "https://grafana.com/docs/k6/latest/testing-guides/test-types/soak-testing/"),
            ("17.9.5", "GameDays & DR Verification: AZ Evacuation, Shuffle Sharding & Failover Drills",
             "Running quarterly cross-team GameDays to exercise runbooks under pressure: simulating primary DB loss, regional failover, and shuffle-sharded blast-radius isolation.",
             "https://www.youtube.com/watch?v=DrJ5jLrJIbo", "00:00", "Engineering with Thamo", "https://aws.amazon.com/builders-library/workload-isolation-using-shuffle-sharding/"),
        ],
    },
    {
        "num": "17.10",
        "title": "Incident Management, Postmortems & On-Call Engineering",
        "desc": "Incident Command System (ICS) roles and severity tiers, mitigation-first rollback/kill-switch tactics, blameless postmortems and action SLOs, sustainable on-call toil elimination, and observability FinOps.",
        "concepts": [
            ("17.10.1", "Incident Command System (ICS): IC, Comms Lead, Ops Lead & Severity Tiers (SEV1-4)",
             "Separating command coordination from hands-on debugging during SEV1 outages using clear IC/Comms/Ops roles, live status-page cadences, and crisp handoff protocols.",
             "https://www.youtube.com/watch?v=rDN9uojN6ow", "00:00", "Scott Benson", "https://sre.google/sre-book/managing-incidents/"),
            ("17.10.2", "Rapid Mitigation First: Feature-Flag Kill Switches, Canary Rollbacks & Traffic Shifting",
             "Prioritizing MTTR over root-cause perfection during live incidents: flipping circuit-breaker feature flags, reverting latest deploy SHAs, and draining unhealthy regions immediately.",
             "https://www.youtube.com/watch?v=tEp1vET5E88", "00:00", "Schemas Axiom Institute", "https://response.pagerduty.com/"),
            ("17.10.3", "Blameless Postmortems: Moving Beyond Five Whys, Timelines & Action Item SLOs",
             "Treating human error as a symptom of systemic missing guardrails; reconstructing exact detection/mitigation timelines and enforcing tracked remediation SLOs on P0 fixes.",
             "https://www.youtube.com/watch?v=uWA9gQBCbAY", "00:00", "Platform Signals", "https://sre.google/sre-book/postmortem-culture/"),
            ("17.10.4", "Sustainable On-Call Operations: Runbook Automation, Toil Reduction & Handoffs",
             "Capping manual operational toil below 50% of SRE engineering time, embedding clickable executable runbooks into alerts, and rotating multi-timezone shifts without burnout.",
             "https://www.youtube.com/watch?v=Tkc1phWDGtE", "00:00", "ReliableSystems", "https://sre.google/sre-book/eliminating-toil/"),
            ("17.10.5", "Observability FinOps: Cardinality Caps, Ingestion Quotas & Cost Attribution",
             "Controlling runaway Datadog/cloud telemetry bills via Collector drop rules, pre-aggregated span metrics, aggressive debug-log sampling, and per-team chargeback dashboards.",
             "https://www.youtube.com/watch?v=sjKkepz2Ug4", "00:00", "MoteeshMedia", "https://opentelemetry.io/docs/collector/management/"),
        ],
    },
    {
        "num": "17.11",
        "title": "Production SRE Diagnostics, Capacity Planning & Triage Runbooks",
        "desc": "Capacity planning with Little's Law, detecting gray failures & asymmetric drops, telemetry pipeline outage rescue, p99 tail-latency spike triage, and Staff SRE production readiness checklists.",
        "concepts": [
            ("17.11.1", "Capacity Planning & Saturation Modeling: Little's Law & Load-Test Extrapolation",
             "Predicting concurrency and pool saturation (L = lambda * W), planning N+1 / N+2 failover headroom before peak events (Black Friday), and validating autoscaler lag.",
             "https://www.youtube.com/watch?v=BAqf5QVd-RM", "00:00", "Systemdrllp5", "https://sre.google/sre-book/software-engineering-in-sre/"),
            ("17.11.2", "Gray Failures & Partial Outages: Detecting Asymmetric Drops & Zombie Instances",
             "Catching silent brownouts where shallow /healthz returns 200 OK while callers time out—comparing client-side vs server-side SLIs and ejecting degraded pods via outlier detection.",
             "https://www.youtube.com/watch?v=S_cizfXDd3w", "00:00", "Ben Dicken", "https://sre.google/sre-book/addressing-cascading-failures/"),
            ("17.11.3", "Telemetry Pipeline Outage Runbook: OTel Drop Queues, Prometheus OOM & Loki 429s",
             "Debugging telemetry blindspots live via Collector self-telemetry (otelcol_exporter_send_failed_spans), rescuing Prometheus TSDB OOM loops, and handling Loki/Mimir 429 ingestion bursts.",
             "https://www.youtube.com/watch?v=ZE00ixfQBX4", "00:00", "OpenObserve", "https://opentelemetry.io/docs/collector/troubleshooting/"),
            ("17.11.4", "Tail-Latency Spike Triage (p99 Regression): GC, Lock Contention & Noisy Neighbors",
             "Isolating sudden p99 jumps by correlating trace critical paths against CPU throttling (cfs_throttled), GC pauses, Hikari/DB pool queueing, and host noisy-neighbor PSI.",
             "https://www.youtube.com/watch?v=hpFqElHNLaY", "00:00", "CNCF [Cloud Native Computing Foundation]", "https://www.brendangregg.com/usemethod.html"),
            ("17.11.5", "Staff Observability & SRE Readiness Checklist: Golden Signals, SLOs & DR Proof",
             "Production launch sign-off: RED/USE dashboards, MWMBR SLO alerts, OTel W3C trace propagation, structured JSON correlation, executable runbooks, and verified chaos/failover drills.",
             "https://www.youtube.com/watch?v=2MTV0OQg3pI", "00:00", "Ops Reloaded", "https://sre.google/sre-book/production-environment/"),
        ],
    },
]

OBS_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://opentelemetry.io/docs/" target="_blank" rel="noopener"><span class="res-icon">🔭</span><span class="res-title">OpenTelemetry Official Documentation</span><span class="res-source">CNCF OTel</span></a>
        <a class="res-link" href="https://sre.google/books/" target="_blank" rel="noopener"><span class="res-icon">📘</span><span class="res-title">Google SRE Book &amp; Workbook (Free)</span><span class="res-source">Google SRE</span></a>
        <a class="res-link" href="https://prometheus.io/docs/prometheus/latest/querying/basics/" target="_blank" rel="noopener"><span class="res-icon">🔥</span><span class="res-title">Prometheus &amp; PromQL Official Reference</span><span class="res-source">Prometheus</span></a>
        <a class="res-link" href="https://grafana.com/docs/loki/latest/" target="_blank" rel="noopener"><span class="res-icon">🪵</span><span class="res-title">Grafana Loki, Tempo &amp; Pyroscope Docs</span><span class="res-source">Grafana</span></a>
        <a class="res-link" href="https://www.brendangregg.com/usemethod.html" target="_blank" rel="noopener"><span class="res-icon">⚡</span><span class="res-title">Brendan Gregg's USE Method &amp; Flamegraphs</span><span class="res-source">Systems Perf</span></a>
        <a class="res-link" href="https://principlesofchaos.org/" target="_blank" rel="noopener"><span class="res-icon">🧪</span><span class="res-title">Principles of Chaos Engineering</span><span class="res-source">Chaos</span></a>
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
      <a class="sister-link" href="tech_observability.html">🔭 Observability &amp; SRE</a>
      <a class="sister-link active-hub" href="cloud_aws_azure.html">☁️ Cloud Platforms Hub &rarr;</a>
      <a class="sister-link active-hub" href="all_tech.html">🌐 All-in-One Tech Portal &rarr;</a>
    </div>
  </div>'''

SISTER_PAGES = [
    "tech_aws.html",
    "tech_azure.html",
    "tech_gcp.html",
    "tech_linux.html",
    "tech_git.html",
    "tech_docker_k8s.html",
    "tech_cicd.html",
    "tech_terraform.html",
    "tech_kafka.html",
    "tech_spark.html",
    "tech_postgres.html",
    "tech_redis.html",
    "tech_java.html",
    "tech_fastapi.html",
    "tech_apis.html",
    "tech_observability.html",
]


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


def build_section_17(standalone=False):
    subs_html = render_subsections_html(OBS_SUBSECTIONS)
    focus_right = ""
    if not standalone:
        focus_right = '''<div class="focus-bar-right">
<button class="focus-btn" onclick="navigateDomain(-1)" type="button">← Prev Domain</button>
<button class="focus-btn view-all-btn" onclick="switchDomain('all')" type="button">🌐 View All (17)</button>
<button class="focus-btn" onclick="navigateDomain(1)" type="button">Next Domain →</button>
<a class="focus-btn masterclass-btn" href="tech_observability.html">Dedicated Masterclass ↗</a>
</div>
'''
    return f'''<section class="section domain-section" data-domain="observability" id="section-17" style="--section-color:hsl(160, 80%, 42%)">
<div id="observability"></div>
<div class="domain-focus-bar">
<div class="focus-bar-left">
<span class="focus-bar-pill">Domain 17 of 17</span>
<span class="focus-bar-title">Observability, OpenTelemetry &amp; SRE Engineering</span>
<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>
</div>
{focus_right}</div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(160, 82%, 38%), hsl(185, 75%, 30%))">
<div class="num">17</div>
<div class="info">
<div class="label">Section 17 of 17</div>
<h2>17. Observability, OpenTelemetry &amp; SRE Engineering</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="17">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="17"></div></div>
</div>
</div>
<div class="section-desc">
    <div class="tagline">End-to-end Observability &amp; SRE Engineering: wide events &amp; semantic conventions, OpenTelemetry Collectors (OTTL, PII redaction, tail-based sampling, Beyla eBPF), Prometheus TSDB/PromQL/Mimir/Thanos &amp; cardinality hygiene, Fluent Bit/Vector/Loki/ClickHouse log pipelines, Grafana Tempo TraceQL &amp; RUM traces, Pyroscope/Parca/perf/async-profiler/Cilium Hubble profiling, Alertmanager/Blackbox/Grafonnet, SLIs/SLOs/MWMBR burn-rate alerts/Sloth, Chaos Mesh/tc netem/GameDays, ICS incident command/blameless postmortems/FinOps, and Little's Law/gray-failure/p99 triage runbooks.</div>
    <div class="row"><b>Core Focus:</b> Cross-signal metric-log-trace correlation via W3C traceparent and exemplars, resilient OTel Collector pipelines, PromQL &amp; cardinality discipline, error-budget MWMBR alerting, continuous eBPF profiling, and mitigation-first incident response.</div>
    <div class="row"><b>Production Trade-offs:</b> Head vs stateful tail-based sampling cost, Loki label-only object storage vs OpenSearch/ClickHouse full-text analytics, 99.99% reliability cost vs feature velocity, and agent sidecars vs zero-code eBPF telemetry.</div>
  </div>
{OBS_RESOURCES_HTML}
{subs_html}
</section>'''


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


def build_tech_observability():
    p = os.path.join(ROOT, 'tech_observability.html')
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            html = f.read()
    else:
        with open(os.path.join(ROOT, 'tech_apis.html'), 'r', encoding='utf-8') as f:
            html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<title>[^<]+</title>',
        '<title>Observability, OpenTelemetry &amp; SRE Engineering Masterclass | Taran\'s Learning Hub</title>',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="tech-bc-curr">[^<]+</span>',
        '<span class="tech-bc-curr">Observability, OpenTelemetry &amp; SRE Engineering Masterclass</span>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Reliability &amp; Telemetry &middot; Masterclass 14 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<h1>[^<]+</h1>',
        '<h1>Observability, OpenTelemetry &amp; SRE Engineering Masterclass</h1>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Production reliability &amp; telemetry engineering: wide events &amp; semantic conventions, OpenTelemetry Collectors (OTTL, tail sampling, eBPF Beyla), Prometheus TSDB/PromQL/Mimir, Fluent Bit/Vector/Loki/ClickHouse logs, Tempo TraceQL &amp; RUM, Pyroscope/Parca/perf/Hubble continuous profiling, Alertmanager/Blackbox, SLIs/SLOs/MWMBR burn alerts, Chaos Mesh/GameDays, ICS incident command/postmortems/FinOps, and p99/gray-failure triage runbooks.</p>',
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

    sec_match = re.search(r'<section class="section domain-section"[^>]*id="section-(?:16|17)"[\s\S]*?</section>', html)
    if not sec_match:
        raise ValueError("Could not find target section in tech_observability.html shell")
    html = html[:sec_match.start()] + build_section_17(standalone=True) + html[sec_match.end():]

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_observability.html successfully (11 subsections, 55 concepts)!")


def sync_sister_cards():
    for fname in SISTER_PAGES:
        p = os.path.join(ROOT, fname)
        if not os.path.exists(p):
            continue
        with open(p, 'r', encoding='utf-8') as f:
            html = f.read()
        new_html = re.sub(
            r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
            SISTER_GUIDES_HTML + '\n',
            html,
            count=1
        )
        if new_html != html:
            atomic_write(p, new_html)
            print(f"Synced sister-guides-card in {fname}")


def update_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update domain card indices (/ 13 -> / 14) and add/update #card-observability
    html = re.sub(r'(<span class="domain-card-idx">Domain \d+ / )\d+(</span>)', r'\g<1>14\g<2>', html)

    obs_card = '''<div class="domain-card" data-domain="observability" id="card-observability" onclick="switchDomain('observability')">
<div class="domain-card-head">
<div class="domain-card-icon">🔭</div>
<div class="domain-card-meta">
<span class="domain-card-idx">Domain 14 / 14</span>
<h3 class="domain-card-title">Observability, OpenTelemetry &amp; SRE</h3>
</div>
</div>
<p class="domain-card-desc">Wide events &amp; OTel Collector, Prometheus TSDB/PromQL/Mimir, Loki/ClickHouse logs, Tempo TraceQL &amp; RUM, Pyroscope/Parca/Hubble eBPF profiling, Alertmanager, SLIs/SLOs/MWMBR, Chaos Mesh, ICS postmortems &amp; p99 runbooks.</p>
<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">OTel, Prometheus, Grafana, SLOs &amp; Chaos SRE</span>
</div>
<div class="domain-card-actions">
<button class="domain-btn-view" onclick="event.stopPropagation(); switchDomain('observability')" type="button">Focus Domain</button>
<a class="domain-btn-masterclass" href="tech_observability.html">Dedicated Masterclass ↗</a>
</div>
</div>'''

    if 'id="card-observability"' in html:
        html = re.sub(
            r'<div class="domain-card[^"]*"[^>]*id="card-observability"[\s\S]*?(?=<div class="domain-crosslink-card")',
            obs_card,
            html,
            count=1
        )
    else:
        html = html.replace('<div class="domain-crosslink-card">', obs_card + '<div class="domain-crosslink-card">', 1)

    # 2. Update sticky pill bar (All Tech (14) + Observability pill)
    html = re.sub(r'All Tech \(\d+\)', 'All Tech (14)', html)
    obs_pill = '<button class="d-nav-pill" data-target="observability" onclick="switchDomain(\'observability\')">🔭 Observability</button>'
    if 'data-target="observability"' not in html:
        html = html.replace(
            '<a href="cloud_aws_azure.html" class="d-nav-pill link-pill">',
            obs_pill + '<a href="cloud_aws_azure.html" class="d-nav-pill link-pill">',
            1
        )

    # 3. Update global section counters (16 -> 17) across all sections
    html = re.sub(r'(<span class="focus-bar-pill">Domain \d+ of )\d+(</span>)', r'\g<1>17\g<2>', html)
    html = re.sub(r'(🌐 View All \()\d+(\))', r'\g<1>17\g<2>', html)
    html = re.sub(r'(<div class="label">Section \d+ of )\d+(</div>)', r'\g<1>17\g<2>', html)

    # 4. Insert or replace section-17
    sec17_html = build_section_17(standalone=False)
    if 'id="section-17"' in html:
        html = re.sub(
            r'<section class="section domain-section"[^>]*id="section-17"[\s\S]*?</section>',
            sec17_html,
            html,
            count=1
        )
    else:
        sec16_end = html.find('</section>', html.find('id="section-16"'))
        if sec16_end == -1:
            raise ValueError("Could not find end of section-16 in all_tech.html")
        insert_pos = sec16_end + len('</section>')
        html = html[:insert_pos] + sec17_html + html[insert_pos:]

    # 5. Update DOMAIN_SLUGS JS array
    if '"observability"' not in html:
        html = html.replace(
            '"apis"]',
            '"apis", "observability"]',
            1
        )

    # 6. Re-derive actual subsection, concept, and discipline totals across all_tech.html
    total_disciplines = len(re.findall(r'<div class="domain-card"[^>]*data-domain="', html))
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed all_tech.html totals: {total_disciplines} disciplines, {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">v4 (?:·|&bull;) All-in-One Tech &amp; Engineering Portal (?:·|&bull;) \d+ Disciplines (?:·|&bull;) \d+ Subsections (?:·|&bull;) \d+ Concepts</div>',
        f'<div class="edition">v4 · All-in-One Tech &amp; Engineering Portal · {total_disciplines} Disciplines · {total_subs} Subsections · {total_concepts} Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Disciplines</div></div>)',
        rf'\g<1>{total_disciplines}\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Masterclasses</div></div>)',
        rf'\g<1>{total_disciplines}\g<2>',
        html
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
    build_tech_observability()
    sync_sister_cards()
    update_all_tech()
    print("Finished building Observability, OpenTelemetry & SRE Engineering Masterclass!")
