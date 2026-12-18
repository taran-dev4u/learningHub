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


# 55 Concepts across 11 Subsections (10.1.1 to 10.11.5)
KAFKA_SUBSECTIONS = [
    {
        "num": "10.1",
        "title": "Kafka Core Architecture, Commit Log & KRaft Quorum",
        "desc": "Foundational storage and control-plane internals: immutable partitioned commit logs, Linux OS page-cache zero-copy sendfile(), Raft-based KRaft metadata consensus, Murmur2 sharding, and binary wire protocol pipelining.",
        "concepts": [
            ("10.1.1", "Distributed Commit Log: Append-Only Segments, Offsets & Sequential Disk I/O",
             "Why Kafka treats topics as immutable, monotonically indexed append-only commit logs, achieving disk throughput near memory speeds by avoiding random seeks and tracking consumer positions via numeric offsets.",
             "https://www.youtube.com/watch?v=R873BlNVUB4", "00:00", "Hussein Nasser", "https://kafka.apache.org/44/getting-started/introduction/"),
            ("10.1.2", "Broker Internals: Linux OS Page Cache, Zero-Copy sendfile() & Reactor Thread Pools",
             "Bypassing JVM heap overhead by relying on Linux OS page cache for writes/reads, DMA zero-copy socket transfers via sendfile(), and acceptor/processor reactor thread pools.",
             "https://www.youtube.com/watch?v=V2tQ4kHZefw", "00:00", "Pipeline Whiteboard", "https://kafka.apache.org/44/design/design/"),
            ("10.1.3", "KRaft Consensus Architecture: ZooKeeper Elimination, Raft Controller Quorum & Metadata Log",
             "Replacing external ZooKeeper ensembles with an embedded Raft quorum storing cluster state in the __cluster_metadata topic, supporting millions of partitions with sub-second controller failover.",
             "https://www.youtube.com/watch?v=6YL0L4lb9iM", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/operations/kraft/"),
            ("10.1.4", "Topics, Partitions & Key-Based Sharding: Ordering Guarantees, Partition Sizing & Hot Keys",
             "Scaling horizontal throughput via partition sharding, per-partition total order vs global non-ordering, Murmur2 key hashing, and mitigating skewed hot keys without breaking ordering.",
             "https://www.youtube.com/watch?v=y9BStKvVzSs", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/implementation/distribution/"),
            ("10.1.5", "Kafka Binary Wire Protocol: Request Pipelining, Correlation IDs & Request Purgatory",
             "How TCP clients pipeline Produce/Fetch frames using API keys, versions, and correlation IDs, while brokers park long-polling Fetch and acks=all requests inside hierarchical timing wheels (Purgatory).",
             "https://www.youtube.com/watch?v=de8Nq4sb01E", "00:00", "Confluent Developer", "https://kafka.apache.org/44/design/protocol/"),
        ],
    },
    {
        "num": "10.2",
        "title": "Replication, Durability, Storage Segments & Log Compaction",
        "desc": "High-availability replication protocols, In-Sync Replicas and ELR, High Watermark and Leader Epoch safety, segment index layouts, key-based compaction, and rack-aware follower fetching.",
        "concepts": [
            ("10.2.1", "Partition Replication: Leader/Follower Model, In-Sync Replicas (ISR) & Eligible Leader Replicas",
             "How partition leaders serve writes while followers pull replication batches, ISR membership thresholds (replica.lag.time.max.ms), Eligible Leader Replicas (ELR), and unclean leader election trade-offs.",
             "https://www.youtube.com/watch?v=MDKQWx4Zvqs", "00:00", "SystemDR - Scalable System Design", "https://kafka.apache.org/44/operations/eligible-leader-replicas/"),
            ("10.2.2", "High Watermark (HW), Leader Epoch & Deterministic Log Truncation Consistency",
             "Preventing consumers from reading uncommitted records via the High Watermark offset, why HW-only truncation caused divergence on rapid leader flaps, and how Leader Epochs guarantee log convergence.",
             "https://www.youtube.com/watch?v=9g5LdsnrM1o", "00:00", "DevXOps Tech", "https://kafka.apache.org/44/design/protocol/"),
            ("10.2.3", "Log Segments, Index Files (.index, .timeindex) & Retention Policies (Time/Size)",
             "Physical partition storage layout: rolling .log segments (segment.bytes / segment.ms), sparse offset (.index) and timestamp (.timeindex) binary-search indexes, and background retention deletion.",
             "https://www.youtube.com/watch?v=hDi2VPiAmt0", "00:00", "CodeOvation", "https://kafka.apache.org/44/implementation/log/"),
            ("10.2.4", "Log Compaction (cleanup.policy=compact): Tombstones, Cleaner Threads & State Materialization",
             "Retaining at least the latest value per message key forever for CDC and KTable state recovery, dirty-ratio compaction triggers, null-value tombstone records, and delete.retention.ms grace windows.",
             "https://www.youtube.com/watch?v=VAkhYxu1qII", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/configuration/topic-configs/"),
            ("10.2.5", "Rack-Aware Replication, Follower Fetching (KIP-392) & Cross-AZ Bandwidth Optimization",
             "Spreading partition replicas across cloud availability zones via broker.rack and allowing consumers to fetch from the closest AZ follower replica (client.rack) to cut cross-AZ egress costs.",
             "https://www.youtube.com/watch?v=hrs4H7giyJw", "00:00", "System Design Lab", "https://kafka.apache.org/44/operations/basic-kafka-operations/"),
        ],
    },
    {
        "num": "10.3",
        "title": "Producer Internals, Delivery Guarantees & Exactly-Once Semantics (EOS)",
        "desc": "Client-side batching pipelines, compression trade-offs, durability acks, idempotent sequence numbers, cross-partition transactional semantics, and large-payload/backpressure engineering.",
        "concepts": [
            ("10.3.1", "Producer Pipeline: Interceptors, Partitioners, RecordAccumulator & Sender Thread",
             "Thread-safe producer architecture: interceptors, serializers, UniformStickyPartitioner batch filling, per-partition Deque buffers in RecordAccumulator, and asynchronous Sender I/O.",
             "https://www.youtube.com/watch?v=dGCDrKmapoQ", "00:00", "Concept && Coding - by Shrayansh", "https://kafka.apache.org/44/implementation/network-layer/"),
            ("10.3.2", "Batching & Compression Tuning: linger.ms, batch.size, LZ4/Zstd/Snappy & Throughput vs Latency",
             "Maximizing network and broker efficiency by tuning batch.size and linger.ms, selecting end-to-end batch compression codecs (lz4, zstd, snappy, gzip), and avoiding broker-side recompression CPU spikes.",
             "https://www.youtube.com/watch?v=0oaMYAy7OYg", "00:00", "Interview Deep Dives", "https://kafka.apache.org/44/configuration/producer-configs/"),
            ("10.3.3", "Durability & Ack Semantics: acks=0/1/all, min.insync.replicas & delivery.timeout.ms",
             "Configuring zero-loss writes with acks=all paired with topic min.insync.replicas=2 (RF=3), bounded delivery.timeout.ms retries, and max.in.flight.requests.per.connection ordering safety.",
             "https://www.youtube.com/watch?v=nW2EYHNuBKk", "00:00", "Codetuber", "https://docs.confluent.io/platform/current/installation/configuration/topic-configs.html"),
            ("10.3.4", "Idempotent Producers (PID, Sequence Numbers) & Transactional EOS (TransactionCoordinator)",
             "Eliminating retry duplicates via Producer ID + monotonic sequence numbers, and achieving atomic multi-partition read-process-write EOS via transactional.id, __transaction_state 2PC, and read_committed.",
             "https://www.youtube.com/watch?v=Ki2D2o9aVl8", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/operations/transaction-protocol/"),
            ("10.3.5", "Large Payloads, Claim-Check Pattern & Producer Backpressure (buffer.memory / max.block.ms)",
             "Handling oversized messages without choking broker replication via S3 Claim-Check pointers vs max.message.bytes tuning, and bounding caller latency under buffer exhaustion.",
             "https://www.youtube.com/watch?v=u15fn1ngZko", "00:00", "TechPathway", "https://docs.confluent.io/platform/current/installation/configuration/producer-configs.html"),
        ],
    },
    {
        "num": "10.4",
        "title": "Consumer Groups, Rebalancing Protocols & Resilience Patterns",
        "desc": "Group coordination, incremental cooperative and KIP-848 rebalancing, safe offset commit mechanics, dead-letter retry topologies, and KIP-932 Share Groups queue consumption.",
        "concepts": [
            ("10.4.1", "Consumer Group Coordination: GroupCoordinator, __consumer_offsets, Poll Loop & Heartbeats",
             "Scaling consumption across group instances (max 1 consumer per partition), background heartbeat threads (session.timeout.ms, heartbeat.interval.ms), and avoiding poll-loop eviction.",
             "https://www.youtube.com/watch?v=e5uAhoT1hhU", "00:00", "Hussein Nasser", "https://kafka.apache.org/44/configuration/group-configs/"),
            ("10.4.2", "Partition Assignment & Rebalancing: Eager, CooperativeStickyAssignor & KIP-848 Protocol",
             "Comparing Range, RoundRobin, and Sticky assignors; eliminating stop-the-world pauses with incremental CooperativeStickyAssignor; and server-side KIP-848 next-gen consumer rebalancing.",
             "https://www.youtube.com/watch?v=CRz_2ygimgA", "00:00", "DevXOps Tech", "https://kafka.apache.org/44/operations/consumer-rebalance-protocol/"),
            ("10.4.3", "Offset Commit Strategies: Auto-Commit Risks, Manual commitSync/commitAsync & Static Membership",
             "Why enable.auto.commit=true risks at-most-once loss or duplicate spikes on crash, combining commitAsync() in hot loops with commitSync() in rebalance listeners, and static group.instance.id.",
             "https://www.youtube.com/watch?v=0OvLr6_wkn0", "00:00", "Interview Deep Dives", "https://kafka.apache.org/44/configuration/consumer-configs/"),
            ("10.4.4", "Poison Pills, Non-Blocking Retry Topics & Dead-Letter Queues (DLQ) with Backpressure",
             "Isolating malformed deserialization or transient downstream failures without stalling partition progress: tiered exponential retry topics, pause()/resume() backpressure, and DLQ replay.",
             "https://www.youtube.com/watch?v=imD0PIR_Qdc", "00:00", "Code with Sam", "https://www.confluent.io/blog/error-handling-patterns-in-kafka/"),
            ("10.4.5", "Queues for Kafka (KIP-932 Share Groups): Cooperative Work-Queue Scaling Beyond Partitions",
             "Breaking the 1-consumer-per-partition ceiling with Share Groups for point-to-point queue workloads featuring per-record ack/release/reject semantics and lock-based delivery.",
             "https://www.youtube.com/watch?v=Wb0xyqgaIqw", "00:00", "Confluent Developer", "https://cwiki.apache.org/confluence/display/KAFKA/KIP-932%3A+Queues+for+Kafka"),
        ],
    },
    {
        "num": "10.5",
        "title": "Schema Registry, Serialization & Event Contract Governance",
        "desc": "Schema contract enforcement via 5-byte wire headers, Avro/Protobuf/JSON evolution rules, subject naming strategies, Data Contracts with client-side field encryption, and HA Schema Registry deployments.",
        "concepts": [
            ("10.5.1", "Schema Registry & 5-Byte Wire Format: Avro, Protobuf, JSON Schema & ID Caching",
             "Decoupling payload schemas from event bytes via magic byte + 4-byte schema ID headers, client schema caching, and comparing Avro, Protobuf, and JSON Schema wire footprints.",
             "https://www.youtube.com/watch?v=fT_tml-0eSw", "00:00", "The Lazy Senior", "https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html"),
            ("10.5.2", "Schema Evolution & Compatibility Modes: BACKWARD, FORWARD, FULL & TRANSITIVE Rules",
             "Enforcing non-breaking producer/consumer upgrades with default values, optional fields, and strict compatibility checks across latest or all historical schema versions.",
             "https://www.youtube.com/watch?v=2bPx3hfKX04", "00:00", "Confluent, an IBM Company", "https://docs.confluent.io/platform/current/schema-registry/fundamentals/serdes-develop/index.html"),
            ("10.5.3", "Subject Naming Strategies: TopicName, RecordName & TopicRecordName Multi-Event Topics",
             "Routing single-type topics via TopicNameStrategy vs multiplexing ordered heterogeneous domain events onto one partition using RecordNameStrategy or TopicRecordNameStrategy.",
             "https://www.youtube.com/watch?v=3xy-FbfqCPs", "00:00", "Data platform with behrooz", "https://docs.confluent.io/platform/current/schema-registry/fundamentals/serdes-develop/index.html#subject-name-strategy"),
            ("10.5.4", "Data Contracts, Schema Rules & Client-Side Field Level Encryption (CSFLE)",
             "Embedding domain validation rules (CEL), metadata PII tags, migration rules, and KMS-backed per-field encryption directly in schemas so sensitive fields stay encrypted on brokers.",
             "https://www.youtube.com/watch?v=_SzeO8j7yx4", "00:00", "Confluent Developer", "https://docs.confluent.io/platform/current/schema-registry/fundamentals/data-contracts.html"),
            ("10.5.5", "Schema Registry High Availability, _schemas Compacted Topic & CI/CD Compatibility Gates",
             "Running primary-follower HA Schema Registry nodes backed by a single-partition compacted _schemas topic and gating pull requests with automated schema compatibility checks.",
             "https://www.youtube.com/watch?v=RgEoYw6u0sg", "00:00", "Confluent Developer", "https://docs.confluent.io/platform/current/schema-registry/installation/deployment.html"),
        ],
    },
    {
        "num": "10.6",
        "title": "Kafka Connect, CDC Pipelines & Enterprise Integration",
        "desc": "Distributed Connect clusters, Debezium log-based CDC, the Transactional Outbox Pattern, Single Message Transforms and dead-letter handling, and production sink tuning.",
        "concepts": [
            ("10.6.1", "Kafka Connect Architecture: Standalone vs Distributed Workers, Tasks & Internal Topics",
             "Declarative integration via Connector/Task parallelism, distributed internal config/offset/status topics, incremental cooperative worker rebalancing, and REST control planes.",
             "https://www.youtube.com/watch?v=mdsNGujpsF8", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/kafka-connect/overview/"),
            ("10.6.2", "Change Data Capture (CDC) with Debezium: WAL Log Mining, Binlog & Signal Snapshots",
             "Streaming zero-impact row-level changes from PostgreSQL pgoutput WAL / MySQL binlog, heartbeat topics for slot advancement, and incremental lock-free chunked snapshots.",
             "https://www.youtube.com/watch?v=0Ib0hv90kvc", "00:00", "ByteDistrict", "https://debezium.io/documentation/reference/stable/architecture.html"),
            ("10.6.3", "Transactional Outbox Pattern: Eliminating Dual-Write Races with Debezium Routing",
             "Persisting domain state and outbox events inside one ACID database transaction and using Debezium's EventRouter SMT to publish reliable domain events without 2PC.",
             "https://www.youtube.com/watch?v=5YLpjPmsPCA", "00:00", "Confluent, an IBM Company", "https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html"),
            ("10.6.4", "Single Message Transforms (SMTs), Predicates, Converters & Connect Dead-Letter Queues",
             "Chaining lightweight in-flight record transformations (ExtractField, MaskField, TimestampRouter), conditional predicates, and errors.tolerance=all DLQ isolation.",
             "https://www.youtube.com/watch?v=3Gj_SoyuTYk", "00:00", "Robin Moffatt", "https://docs.confluent.io/platform/current/connect/transforms/overview.html"),
            ("10.6.5", "Sink Connector Delivery Guarantees, Parallelism Tuning & Offset Management",
             "Scaling JDBC/S3/Elasticsearch sinks via tasks.max, tuning batch.size and flush intervals, understanding idempotent upserts vs EOS sink commits, and resetting connector offsets.",
             "https://www.youtube.com/watch?v=_RdMCc4HGPY", "00:00", "Robin Moffatt", "https://docs.confluent.io/platform/current/connect/concepts.html"),
        ],
    },
    {
        "num": "10.7",
        "title": "Kafka Streams, Stateful Processing & Streaming SQL",
        "desc": "Stream-table duality, embedded RocksDB state stores with standby replicas, event-time windowing and grace periods, co-partitioned joins, and interactive queries vs Flink/ksqlDB.",
        "concepts": [
            ("10.7.1", "Kafka Streams Topology: KStream, KTable, GlobalKTable & Stream-Table Duality",
             "Building embeddable Java stream topologies with event streams (KStream), changelog-backed materialized views (KTable), broadcast lookup tables (GlobalKTable), and sub-topology tasks.",
             "https://www.youtube.com/watch?v=C9aXtOy5pPc", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/streams/developer-guide/dsl-api/"),
            ("10.7.2", "Stateful Processing: Embedded RocksDB State Stores, Changelog Topics & Standby Replicas",
             "Scaling local NVMe RocksDB state stores beyond JVM heap limits, backing state with compacted Kafka changelog topics, and accelerating failover via num.standby.replicas.",
             "https://www.youtube.com/watch?v=OSlnhsKXru4", "00:00", "SystemDR - Scalable System Design", "https://kafka.apache.org/44/streams/developer-guide/processor-api/"),
            ("10.7.3", "Time Semantics & Windowing: Event Time, Tumbling, Hopping, Session & Grace Periods",
             "Handling out-of-order late events using TimestampExtractors, bounded Tumbling/Hopping/Sliding/Session windows, grace() retention limits, and Suppression emissions.",
             "https://www.youtube.com/watch?v=7eO1toucB74", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/streams/developer-guide/dsl-api/#windowing"),
            ("10.7.4", "Stream Joins & Repartitioning: Stream-Stream, Stream-Table, FK Joins & Co-Partitioning",
             "Satisfying equal-partition and identical-key co-partitioning requirements for joins, automatic repartition topics after key changes, and KTable-KTable foreign-key joins.",
             "https://www.youtube.com/watch?v=yre8-u7umLE", "00:00", "vlogize", "https://kafka.apache.org/44/streams/developer-guide/dsl-api/#joining"),
            ("10.7.5", "Interactive Queries, Processor API Punctuators, ksqlDB & Apache Flink on Kafka",
             "Serving RPC state lookups directly from Kafka Streams pods, low-level Processor API punctuators, declarative SQL via ksqlDB, and when to graduate to distributed Apache Flink.",
             "https://www.youtube.com/watch?v=Wqko7MunKZs", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/streams/developer-guide/interactive-queries/"),
        ],
    },
    {
        "num": "10.8",
        "title": "Cloud-Native Storage, Tiered Storage & Geo-Replication",
        "desc": "KIP-405 Tiered Storage offloading, diskless object-first Kafka engines, MirrorMaker 2 multi-cluster replication, cross-region failover offset translation, and Strimzi Kubernetes operations.",
        "concepts": [
            ("10.8.1", "Tiered Storage (KIP-405) & RemoteLogManager: S3/GCS Object Offloading & Fast Recovery",
             "Separating compute from storage by asynchronously copying closed log segments to S3/GCS/Azure Blob while retaining hot segments on NVMe for rapid broker replacement and replay.",
             "https://www.youtube.com/watch?v=vzkOqLORBR8", "00:00", "Interview Deep Dives", "https://kafka.apache.org/44/operations/tiered-storage/"),
            ("10.8.2", "Diskless & Object-First Kafka Architectures: WarpStream, AutoMQ & Zero-AZ-Fee Designs",
             "Eliminating local broker disks and cross-AZ replication charges by batching writes directly into S3/object storage with stateless agents and metadata coordinators.",
             "https://www.youtube.com/watch?v=tptwbl4Pe5Y", "00:00", "NetApp Instaclustr", "https://docs.warpstream.com/warpstream/overview/architecture"),
            ("10.8.3", "Multi-Cluster Geo-Replication: MirrorMaker 2 (MM2), Active-Active & Loop Prevention",
             "Cross-region mirroring using Kafka Connect-based MM2, preventing infinite replication cycles via source-cluster topic prefixes and ReplicationPolicy customization.",
             "https://www.youtube.com/watch?v=S-qUM6kdtDw", "00:00", "Interview Deep Dives", "https://kafka.apache.org/44/operations/geo-replication-cross-cluster-data-mirroring/"),
            ("10.8.4", "Disaster Recovery Failover: Offset Translation (RemoteClusterUtils), RPO/RTO & Failback",
             "Syncing consumer group checkpoints across regions, translating consumer offsets cleanly via RemoteClusterUtils during failover, and orchestrating split-free failback.",
             "https://www.youtube.com/watch?v=Y4ctPuDIXhY", "00:00", "Nubenetes", "https://docs.confluent.io/platform/current/multi-dc-deployments/overview.html"),
            ("10.8.5", "Kubernetes-Native Kafka: Strimzi Operator, KRaft NodePools, Local NVMe & PDBs",
             "Running production Kafka on Kubernetes using Strimzi CRDs (Kafka, KafkaNodePool, KafkaTopic, KafkaUser), anti-affinity scheduling, rolling upgrades, and PodDisruptionBudgets.",
             "https://www.youtube.com/watch?v=144O4YumfWk", "00:00", "Strimzi", "https://strimzi.io/docs/operators/latest/overview.html"),
        ],
    },
    {
        "num": "10.9",
        "title": "Kafka Security, Multi-Tenancy & Governance",
        "desc": "Zero-trust TLS 1.3 and SASL/OIDC authentication, StandardAuthorizer ACLs, multi-tenant client quotas, KMS envelope encryption & PrivateLink networking, and GitOps topic governance.",
        "concepts": [
            ("10.9.1", "Transport & Authentication: TLS 1.3 Encryption, SASL (SCRAM/OAUTHBEARER) & mTLS",
             "Securing client-broker and inter-broker traffic with TLS 1.3, authenticating principals via SASL/SCRAM-SHA-512, OIDC OAUTHBEARER tokens, or mutual TLS client certificates.",
             "https://www.youtube.com/watch?v=1woDczncJyA", "00:00", "Interview Deep Dives", "https://kafka.apache.org/44/security/security-overview/"),
            ("10.9.2", "Authorization & Auditing: StandardAuthorizer ACLs, Prefixed Resources & Super Users",
             "Enforcing least-privilege Read/Write/Create/Describe ACLs on topics, consumer groups, and transactional IDs via StandardAuthorizer and auditing denied requests.",
             "https://www.youtube.com/watch?v=Jb7XTUFhUHY", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/security/authorization-and-acls/"),
            ("10.9.3", "Multi-Tenant Isolation: Client Produce/Fetch Byte Quotas & Request CPU Throttling",
             "Protecting shared clusters from noisy-neighbor producers and backfill consumers using per-user/client-id byte-rate quotas (producer_byte_rate) and request_percentage caps.",
             "https://www.youtube.com/watch?v=8hcUBhLE6_U", "00:00", "Confluent, an IBM Company", "https://kafka.apache.org/44/operations/basic-kafka-operations/#quotas"),
            ("10.9.4", "Encryption at Rest, Envelope KMS Encryption & Network Isolation (AWS PrivateLink)",
             "Combining EBS/NVMe KMS volume encryption with AWS PrivateLink / VPC Endpoints so Kafka traffic never traverses the public internet and multi-VPC clients connect privately.",
             "https://www.youtube.com/watch?v=_mHLkFeTuFo", "00:00", "Amazon Web Services", "https://docs.aws.amazon.com/msk/latest/developerguide/msk-encryption.html"),
            ("10.9.5", "Cluster Governance & GitOps Topic Management: Terraform Kafka Provider & Self-Service",
             "Eliminating ad-hoc topic creation via declarative GitOps pipelines (Terraform Confluent/Kafka providers, JulieOps) enforcing partition limits, retention caps, and ACL reviews.",
             "https://www.youtube.com/watch?v=sr3udPmXJZ8", "00:00", "Titus Wachira", "https://registry.terraform.io/providers/confluentinc/confluent/latest/docs"),
        ],
    },
    {
        "num": "10.10",
        "title": "Observability, Capacity Planning & Performance Tuning",
        "desc": "Critical JMX broker health invariants, Prometheus/Burrow consumer lag forensics, Cruise Control automated rebalancing, capacity/OS hardware sizing, and kafka-producer-perf-test benchmarking.",
        "concepts": [
            ("10.10.1", "Broker Health Invariants: UnderReplicatedPartitions, OfflinePartitions & Request Idle %",
             "Alerting on P0 cluster invariants (UnderReplicatedPartitions, OfflinePartitionsCount, ActiveControllerCount, RequestHandlerAvgIdlePercent) via JMX and Prometheus Exporter.",
             "https://www.youtube.com/watch?v=aTipSaBHSaA", "00:00", "Interview Deep Dives", "https://kafka.apache.org/44/operations/monitoring/"),
            ("10.10.2", "Consumer Lag Forensics: Committed vs End Offsets, Burrow & Prometheus Lag Exporter",
             "Distinguishing transient traffic spikes from stalled consumer groups using offset lag, time-lag estimation, LinkedIn Burrow state evaluation, and Grafana dashboards.",
             "https://www.youtube.com/watch?v=3fsquXqgb5w", "00:00", "DevOps Hint", "https://github.com/linkedin/Burrow"),
            ("10.10.3", "Automated Partition Rebalancing & Self-Healing: Cruise Control & Reassignment Throttles",
             "Continuously balancing disk, CPU, network, and leader skew across brokers via LinkedIn Cruise Control anomaly detectors while throttling replication bandwidth.",
             "https://www.youtube.com/watch?v=ZUQuv8flHDY", "00:00", "The Lazy Senior", "https://github.com/linkedin/cruise-control"),
            ("10.10.4", "Capacity Sizing & OS Tuning: Partition Budgets, File Descriptors, XFS & vm.dirty_ratio",
             "Calculating broker counts, NVMe storage headroom (retention * RF * throughput), ulimit -n descriptors, vm.max_map_count, and page-cache writeback sysctl tuning.",
             "https://www.youtube.com/watch?v=aXkqUOGRAXg", "00:00", "The Interview Loop", "https://docs.confluent.io/platform/current/kafka/deployment.html"),
            ("10.10.5", "Benchmarking & Chaos Testing: kafka-producer-perf-test, Consumer Perf & Trogdor",
             "Measuring real p99 tail latency and throughput limits under acks=all and compression with kafka-producer-perf-test.sh and injecting broker/network faults via Trogdor.",
             "https://www.youtube.com/watch?v=tnD1NZ8C6Gk", "00:00", "Smart Data Camp", "https://kafka.apache.org/44/operations/monitoring/"),
        ],
    },
    {
        "num": "10.11",
        "title": "Production Architecture Patterns & Incident Runbooks",
        "desc": "Choreography vs orchestration and CQRS/Event Sourcing, scaling ordered per-key consumption with Parallel Consumer, rebalance storm triage, disk/ISR recovery, and zero-downtime KRaft migrations.",
        "concepts": [
            ("10.11.1", "Event-Driven Microservices: Choreography vs Orchestration, Event Sourcing & CQRS",
             "Choosing decentralized Kafka event choreography vs Temporal/Saga orchestrators, using Kafka as an immutable event-sourcing store, and projecting CQRS read models.",
             "https://www.youtube.com/watch?v=YbSC1OsLp20", "00:00", "Java Guides", "https://microservices.io/patterns/data/event-sourcing.html"),
            ("10.11.2", "Ordering vs Scalability: Per-Key Concurrency & Confluent Parallel Consumer",
             "Unlocking high-concurrency async/IO processing inside a single partition while preserving strict per-key or per-record ordering via Confluent Parallel Consumer.",
             "https://www.youtube.com/watch?v=mVYe_r0SBV8", "00:00", "Andrey Fadeev", "https://github.com/confluentinc/parallel-consumer"),
            ("10.11.3", "Rebalance Storm & Consumer Stall Runbook: max.poll.interval.ms & Worker Thread Pools",
             "Diagnosing zero-throughput consumer groups caught in endless rebalances by tuning max.poll.records, max.poll.interval.ms, GC pauses, and decoupling slow I/O onto bounded workers.",
             "https://www.youtube.com/watch?v=JDOonnR5ACk", "00:00", "Iamnikspatle", "https://docs.confluent.io/platform/current/clients/consumer.html"),
            ("10.11.4", "Disk Exhaustion & ISR Shrink Runbooks: Emergency Retention & Throttle Recovery",
             "Rescuing full-disk brokers without data corruption by temporarily lowering topic retention.bytes/ms, throttling catch-up replication, and recovering stuck ISR followers.",
             "https://www.youtube.com/watch?v=RwVi-erpfqU", "00:00", "vcloudlabs", "https://kafka.apache.org/44/configuration/broker-configs/"),
            ("10.11.5", "Zero-Downtime Upgrades & ZooKeeper-to-KRaft Dual-Write Migration Playbooks",
             "Executing rolling broker upgrades using inter.broker.protocol.version / metadata.version gates and migrating live ZooKeeper clusters cleanly to KRaft quorum.",
             "https://www.youtube.com/watch?v=gZfQE7apMZk", "00:00", "Confluent Developer", "https://kafka.apache.org/44/operations/kraft/#kraft_zk_migration"),
        ],
    },
]

KAFKA_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://kafka.apache.org/documentation/" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Apache Kafka Official Documentation</span><span class="res-source">Apache</span></a>
        <a class="res-link" href="https://www.youtube.com/watch?v=R873BlNVUB4" target="_blank" rel="noopener"><span class="res-icon">🎥</span><span class="res-title">Apache Kafka Crash Course (Hussein Nasser)</span><span class="res-source">Hussein Nasser</span></a>
        <a class="res-link" href="https://developer.confluent.io/" target="_blank" rel="noopener"><span class="res-icon">🎓</span><span class="res-title">Confluent Developer: Kafka Tutorials &amp; Patterns</span><span class="res-source">Confluent</span></a>
        <a class="res-link" href="https://www.confluent.io/resources/kafka-the-definitive-guide/" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Kafka: The Definitive Guide (O&#x27;Reilly / Confluent)</span><span class="res-source">O&#x27;Reilly</span></a>
        <a class="res-link" href="https://debezium.io/documentation/reference/stable/architecture.html" target="_blank" rel="noopener"><span class="res-icon">🔄</span><span class="res-title">Debezium Change Data Capture Architecture</span><span class="res-source">Debezium</span></a>
        <a class="res-link" href="https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html" target="_blank" rel="noopener"><span class="res-icon">📐</span><span class="res-title">Schema Evolution &amp; Compatibility Reference</span><span class="res-source">Confluent</span></a>
      </div>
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


def update_section_10(sec10_text, standalone=False):
    sec10_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec10_text,
        count=1
    )
    if standalone:
        sec10_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec10_new,
            count=1
        )
    else:
        if 'href="tech_kafka.html"' not in sec10_new:
            sec10_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_kafka.html">Dedicated Masterclass ↗</a>',
                sec10_new,
                count=1
            )
    sec10_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec10_new,
        count=1
    )
    sec10_new = re.sub(
        r'<div class="pct-text" data-pp-text="10">[^<]+</div>',
        '<div class="pct-text" data-pp-text="10">0 / 55</div>',
        sec10_new,
        count=1
    )
    sec10_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Apache Kafka Distributed Streaming: commit logs, sendfile() page cache &amp; KRaft quorum, ISR/ELR replication &amp; log compaction, idempotent EOS producers &amp; claim-check backpressure, CooperativeSticky/KIP-848/KIP-932 Share Groups, Schema Registry &amp; CSFLE data contracts, Kafka Connect/Debezium CDC &amp; Outbox, Kafka Streams RocksDB &amp; Flink, KIP-405 Tiered Storage &amp; MirrorMaker 2, TLS/SASL/ACL/Quotas, Prometheus/Cruise Control, and rebalance/disk/KRaft incident runbooks.</div>
    <div class="row"><b>Core Focus:</b> Zero-copy commit logs &amp; KRaft consensus, acks=all/ELR durability &amp; transactional EOS, Schema Registry compatibility &amp; Outbox CDC, stateful Streams topologies, KIP-405 Tiered Storage, and multi-tenant isolation.</div>
    <div class="row"><b>Production Trade-offs:</b> At-least-once idempotency vs transactional EOS latency overhead, partition parallelism vs rebalance duration, Consumer Groups vs KIP-932 Share Groups, local NVMe vs Tiered/Diskless storage, and Kafka Streams vs Apache Flink.</div>
  </div>
''',
        sec10_new,
        count=1
    )
    sec10_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        KAFKA_RESOURCES_HTML + '\n',
        sec10_new,
        count=1
    )
    subs_html = render_subsections_html(KAFKA_SUBSECTIONS)
    sub_start = sec10_new.find('<div class="subsection">')
    sub_end = sec10_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-10")
    return sec10_new[:sub_start] + subs_html + '\n' + sec10_new[sub_end:]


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


def expand_tech_kafka():
    p = os.path.join(ROOT, 'tech_kafka.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Distributed Streaming &middot; Masterclass 07 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">High-throughput Apache Kafka distributed streaming: commit log &amp; KRaft quorum, ISR/ELR replication &amp; compaction, idempotent EOS producers, CooperativeSticky/KIP-848/KIP-932 Share Groups, Schema Registry &amp; CSFLE, Connect/Debezium CDC &amp; Outbox, Kafka Streams RocksDB, KIP-405 Tiered Storage &amp; MirrorMaker 2, TLS/SASL/ACL/Quotas, Prometheus/Cruise Control, and incident runbooks.</p>',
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

    sec10_match = re.search(r'(<section class="section domain-section"[^>]*id="section-10"[\s\S]*?</section>)', html)
    if not sec10_match:
        raise ValueError("Could not find section-10 in tech_kafka.html")

    sec10_text = sec10_match.group(1)
    sec10_new = update_section_10(sec10_text, standalone=True)
    html = html.replace(sec10_text, sec10_new, 1)

    html = wire_standalone_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_kafka.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-kafka in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-kafka"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-kafka in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Commit log &amp; KRaft quorum, ISR/ELR &amp; compaction, EOS &amp; Share Groups (KIP-932), Schema Registry &amp; CSFLE, Debezium CDC &amp; Outbox, Kafka Streams, KIP-405 Tiered Storage, MirrorMaker 2, ACLs/Quotas &amp; Cruise Control.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">KRaft, EOS, Debezium CDC, Streams &amp; KIP-405</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-kafka in all_tech.html")

    # 2. Update Section 10 (Kafka) inside all_tech.html
    sec10_match = re.search(r'(<section class="section domain-section"[^>]*id="section-10"[\s\S]*?</section>)', html)
    if not sec10_match:
        raise ValueError("Could not find section-10 in all_tech.html")
    sec10_text = sec10_match.group(1)
    sec10_new = update_section_10(sec10_text, standalone=False)
    html = html.replace(sec10_text, sec10_new, 1)
    print("Updated section-10 in all_tech.html")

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
    expand_tech_kafka()
    expand_all_tech()
    print("Finished expanding Apache Kafka Masterclass!")
