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


# 55 Concepts across 11 Subsections (4.1.1 to 4.11.5)
DE_SUBSECTIONS = [
    {
        "num": "4.1",
        "title": "Data Engineering Foundations, Storage Engines & File Formats",
        "desc": "Row-oriented OLTP vs columnar OLAP/HTAP storage internals, Parquet and ORC physical anatomy, Avro/Protobuf/Arrow Flight exchange formats, cloud object storage partitioning & small-file mitigation, and Medallion / Data Mesh / Kappa architectures.",
        "concepts": [
            ("4.1.1", "OLTP vs OLAP vs HTAP: Row-Oriented B-Trees, Columnar Storage & Vectorized Execution",
             "Row-store transactional point lookups & write amplification vs columnar projection pushdown, dictionary/RLE/bit-packing compression, SIMD vectorized execution, and hybrid HTAP architectures.",
             "https://www.youtube.com/watch?v=wdJejI0bZRQ", "00:00", "Ben Dicken", "https://clickhouse.com/docs/en/concepts/why-clickhouse-is-so-fast"),
            ("4.1.2", "Columnar File Formats Internals: Apache Parquet, ORC, Row Groups, Pages & Statistics Pruning",
             "Parquet footer schema & metadata, 128MB row groups, column chunks, dictionary/data pages, min-max zone maps, bloom filters, ZSTD/Snappy codecs, and ORC stripe index pruning.",
             "https://www.youtube.com/watch?v=O6-7nE4MvJo", "00:00", "Sriw World of Coding", "https://parquet.apache.org/docs/file-format/"),
            ("4.1.3", "Data Serialization & Exchange Formats: Apache Avro, Protobuf, Apache Arrow & Arrow Flight",
             "Schema-embedded row-oriented Avro vs compact Protobuf for Kafka streams, Apache Arrow zero-copy columnar in-memory IPC, and Arrow Flight / ADBC parallel high-throughput SQL transport.",
             "https://www.youtube.com/watch?v=TjSLAVFeh_Y", "00:00", "StreamNative", "https://arrow.apache.org/docs/format/Flight.html"),
            ("4.1.4", "Cloud Object Storage Engineering: S3/GCS/ADLS Consistency, Partition Layouts & Small-File Mitigation",
             "Strong read-after-write consistency on S3, prefix request scaling, Hive-style vs UUID-prefixed object layouts, multipart upload thresholds, and compaction strategies for the small-files problem.",
             "https://www.youtube.com/watch?v=F5NonL9ClJY", "00:00", "software-engineer-blog", "https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html"),
            ("4.1.5", "Modern Data Architectures: Medallion (Bronze/Silver/Gold), Data Mesh, Data Fabric & Lambda vs Kappa",
             "Raw/conformed/curated Medallion quality tiers, decentralized domain-owned Data Mesh with federated governance, active-metadata Data Fabric, and unifying batch/stream in Kappa architecture.",
             "https://www.youtube.com/watch?v=QRqiYRgrtBQ", "00:00", "Lazy Eval", "https://www.databricks.com/glossary/medallion-architecture"),
        ],
    },
    {
        "num": "4.2",
        "title": "Cloud Data Warehouses & Analytical Query Engines",
        "desc": "Decoupled cloud data warehouses (Snowflake micro-partitions, BigQuery Dremel/Capacitor slots, Redshift MPP sort/dist keys), real-time OLAP engines (ClickHouse MergeTree, Druid, Pinot), and embedded/federated DuckDB & Trino.",
        "concepts": [
            ("4.2.1", "Snowflake Architecture: Shared-Nothing Compute, Micro-Partitions, Clustering & Time Travel",
             "Separated Cloud Services, multi-cluster Virtual Warehouses, immutable 16MB micro-partitions, automatic clustering keys, zero-copy cloning, and Time Travel / Fail-safe retention.",
             "https://www.youtube.com/watch?v=UNBysn1M9Vg", "00:00", "Data Engineering Simplified", "https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions"),
            ("4.2.2", "Google BigQuery Internals: Dremel Execution Tree, Colossus, Capacitor & Slot Reservations",
             "Tree-based distributed shuffle over Jupiter petabit network, Capacitor columnar storage on Colossus, dynamic slot autoscaling vs reservations, time-unit partitioning, and BI Engine.",
             "https://www.youtube.com/watch?v=t2onLLQMWvc", "00:00", "Tech Excercise", "https://cloud.google.com/bigquery/docs/storage_overview"),
            ("4.2.3", "Amazon Redshift & Serverless Warehousing: MPP Slice Distribution, Sort Keys & AQUA Caching",
             "Leader/compute slice topology, KEY/EVEN/ALL/AUTO distribution styles avoiding broadcast storms, compound vs interleaved sort keys, Redshift Spectrum external tables, and Concurrency Scaling.",
             "https://www.youtube.com/watch?v=UZyrI0IY5hU", "00:00", "StackLessons", "https://docs.aws.amazon.com/redshift/latest/dg/c_high_level_system_architecture.html"),
            ("4.2.4", "Real-Time OLAP Engines: ClickHouse MergeTree, Apache Druid & Apache Pinot",
             "LSM-style MergeTree background part merges, sparse 8192-row primary index granules, Replacing/AggregatingMergeTree rollups, and sub-second user-facing Kafka ingestion in Druid and Pinot.",
             "https://www.youtube.com/watch?v=rJvDQSjmZCg", "00:00", "StarTree", "https://clickhouse.com/docs/en/engines/table-engines/mergetree-family/mergetree"),
            ("4.2.5", "In-Process & Federated Query Engines: DuckDB, Trino (Presto) & StarRocks",
             "Vectorized single-node DuckDB analytics directly over S3 Parquet/Iceberg, MPP federated Trino coordinator/worker pipelines, dynamic join filtering, and StarRocks high-concurrency lakehouse queries.",
             "https://www.youtube.com/watch?v=cu6AdmUkGOs", "00:00", "Starburst", "https://duckdb.org/docs/stable/guides/performance/overview"),
        ],
    },
    {
        "num": "4.3",
        "title": "Open Lakehouse Architecture & Table Formats",
        "desc": "Decoupled ACID metadata logs on object storage, Apache Iceberg snapshot/manifest trees & hidden partitioning, Delta Lake transaction logs & Liquid Clustering, Apache Hudi CoW/MoR indexing, and Polaris/Unity/Nessie catalogs & compaction.",
        "concepts": [
            ("4.3.1", "Lakehouse Paradigm: Decoupled Storage + ACID Metadata Logs & Optimistic Concurrency Control",
             "Combining low-cost cloud object storage with warehouse ACID guarantees, snapshot isolation, optimistic concurrency conflict resolution, and eliminating Hive Metastore directory-listing bottlenecks.",
             "https://www.youtube.com/watch?v=de0s2yEjhys", "00:00", "Bits to Bytes", "https://docs.databricks.com/en/lakehouse/index.html"),
            ("4.3.2", "Apache Iceberg Internals: Metadata Files, Manifest Lists, Hidden Partitioning & Puffin Indexes",
             "Three-tier metadata tree (metadata.json, manifest list, manifest files), non-breaking partition & schema evolution, copy-on-write vs merge-on-read delete files, and Puffin deletion vectors.",
             "https://www.youtube.com/watch?v=xfAYLAFCLvM", "00:00", "Starburst", "https://iceberg.apache.org/spec/"),
            ("4.3.3", "Delta Lake Internals: _delta_log Checkpoints, Liquid Clustering, UniForm & Deletion Vectors",
             "Ordered JSON commit log with 10-commit Parquet checkpoints, multi-dimensional Liquid Clustering replacing static partitions and Z-Order, Deletion Vectors for fast MERGE, and UniForm cross-format compatibility.",
             "https://www.youtube.com/watch?v=6aJgeQwNxOM", "00:00", "Code by Krishna", "https://docs.delta.io/latest/delta-intro.html"),
            ("4.3.4", "Apache Hudi Internals: Timeline, Copy-on-Write vs Merge-on-Read & Record-Level Indexing",
             "Event-ordered Hudi timeline states, Copy-on-Write vs Merge-on-Read base+log file layout, Bloom & Record-Level Indexes for high-velocity CDC upserts, and async clustering/compaction services.",
             "https://www.youtube.com/watch?v=BgphsU7jyxg", "00:00", "Modern Data, Drawn", "https://hudi.apache.org/docs/overview"),
            ("4.3.5", "Open Lakehouse Catalogs & Table Maintenance: Unity Catalog, Polaris, Nessie & Compaction Strategies",
             "Cross-engine governance via Apache Polaris REST catalog & Unity Catalog, Git-branching data with Nessie, bin-packing small files, Z-order/Hilbert sorting, and orphan snapshot expiration.",
             "https://www.youtube.com/watch?v=dXy09gmo5O0", "00:00", "OLake", "https://polaris.apache.org/"),
        ],
    },
    {
        "num": "4.4",
        "title": "Distributed Batch Processing with Apache Spark & PySpark",
        "desc": "Spark cluster topology & decoupled Spark Connect gRPC, narrow vs wide shuffle stages & AQE, Catalyst optimizer & Tungsten off-heap memory, PySpark Arrow UDFs & skew salting, and DPP/bucketing/Spark UI diagnostics.",
        "concepts": [
            ("4.4.1", "Spark Cluster Architecture & Spark Connect: Driver, Executors, YARN/K8s & Decoupled gRPC",
             "Driver DAGScheduler/TaskScheduler coordination, Executor core slots & JVM memory regions, Spark Connect decoupled client-server gRPC protocol, and Kubernetes dynamic executor allocation.",
             "https://www.youtube.com/watch?v=Ym__VaFML9g", "00:00", "Florian Roscheck", "https://spark.apache.org/docs/latest/cluster-overview.html"),
            ("4.4.2", "Spark Execution Model: Narrow vs Wide Dependencies, Sort Shuffle & Adaptive Query Execution (AQE)",
             "Pipelined narrow transformations vs stage-splitting wide shuffles, Sort-Based Shuffle vs BypassMergeSort, and AQE runtime partition coalescing, dynamic broadcast switching, and skew splitting.",
             "https://www.youtube.com/watch?v=eoOEqQ6xm3U", "00:00", "DE_With_Karim", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution"),
            ("4.4.3", "Catalyst Optimizer & Tungsten Engine: Logical/Physical Plans, Codegen & Unified Memory",
             "Unresolved to analyzed/optimized logical plans, Cost-Based Optimization (CBO), Tungsten off-heap UnsafeRow encoding, whole-stage Java codegen, and Execution vs Storage unified memory spills.",
             "https://www.youtube.com/watch?v=nKOxDjVpcvg", "00:00", "Sumit Mittal", "https://spark.apache.org/docs/latest/tuning.html"),
            ("4.4.4", "High-Performance PySpark: Arrow Vectorized UDFs, Join Strategies (BHJ/SMJ) & Skew Salting",
             "Eliminating row-at-a-time Py4J serialization with Apache Arrow Pandas UDFs, Broadcast Hash Join vs Sort-Merge Join vs Shuffle Hash Join, and deterministic key salting for skewed joins.",
             "https://www.youtube.com/watch?v=jnIFrmdesvs", "00:00", "Sriw World of Coding", "https://spark.apache.org/docs/latest/sql-pyspark-pandas-with-arrow.html"),
            ("4.4.5", "Batch Pipeline Tuning: Dynamic Partition Pruning, Bucketing, Caching & Spark UI Forensics",
             "Runtime Dynamic Partition Pruning (DPP) on star-schema joins, pre-shuffled join bucketing, MEMORY_AND_DISK spill troubleshooting, and diagnosing GC stalls & straggler tasks in Spark UI.",
             "https://www.youtube.com/watch?v=s8Z8Gex7VFw", "00:00", "Afaque Ahmad", "https://spark.apache.org/docs/latest/web-ui.html"),
        ],
    },
    {
        "num": "4.5",
        "title": "Data Ingestion, Change Data Capture (CDC) & Integration",
        "desc": "Incremental watermark & late-data ingestion, log-based CDC (Debezium/PostgreSQL WAL/MySQL Binlog), Airbyte/Fivetran/dlt ELT frameworks, Snowpipe & Databricks Auto Loader event ingestion, and Zero-ETL / Reverse ETL / unstructured pipelines.",
        "concepts": [
            ("4.5.1", "Ingestion Patterns: Batch Extract, Incremental Watermarks, Push vs Pull & Backfill Design",
             "Full snapshot vs high-watermark incremental loads, overlapping lookback windows for late-arriving records, API pagination & rate-limit backoff, and idempotent partition backfills.",
             "https://www.youtube.com/watch?v=ggLoL5gYpn8", "00:00", "Tech in Layers", "https://dlthub.com/docs/general-usage/incremental-loading"),
            ("4.5.2", "Log-Based Change Data Capture (CDC): Debezium, PostgreSQL WAL (pgoutput) & MySQL Binlog",
             "Why timestamp polling misses hard deletes and burdens OLTP; streaming database WAL/Binlog via Debezium, lock-free initial consistent snapshots, tombstone events, and Transactional Outbox.",
             "https://www.youtube.com/watch?v=nC2sOrcky90", "00:00", "InsydeTech", "https://debezium.io/documentation/reference/stable/architecture.html"),
            ("4.5.3", "Managed ELT & Open Ingestion Connectors: Airbyte, Fivetran, Meltano & dlt (data load tool)",
             "Connector protocol standardization, automatic schema drift evolution, state checkpoint cursors, cost-vs-control trade-offs of Fivetran vs Airbyte, and declarative Python pipelines with dlt.",
             "https://www.youtube.com/watch?v=niml1EsMy9o", "00:00", "BI Insights Inc", "https://docs.airbyte.com/understanding-airbyte/high-level-view"),
            ("4.5.4", "File & Event Auto-Ingestion: Snowpipe, Databricks Auto Loader (cloudFiles) & S3 Event Notifications",
             "Scalable incremental file discovery via SQS/EventBridge/PubSub without expensive LIST scans, RocksDB state tracking in Databricks Auto Loader, schema inference, and dead-letter rescue columns.",
             "https://www.youtube.com/watch?v=ECnAhtDJsHs", "00:00", "Data Mastery", "https://docs.databricks.com/en/ingestion/cloud-object-storage/auto-loader/index.html"),
            ("4.5.5", "Zero-ETL, Reverse ETL & Unstructured Data Pipelines",
             "Managed operational-to-warehouse replication (Aurora/DynamoDB Zero-ETL), Reverse ETL warehouse-to-CRM activation, and automated document parsing & embedding ingestion for enterprise AI.",
             "https://www.youtube.com/watch?v=zSA7ylHP6AY", "00:00", "IBM Technology", "https://docs.aws.amazon.com/redshift/latest/dg/zero-etl-using.html"),
        ],
    },
    {
        "num": "4.6",
        "title": "Data Modeling, SQL Engineering & Transformation with dbt",
        "desc": "Kimball dimensional modeling & bus matrices, Slowly Changing Dimensions (SCD 0-6) & Data Vault 2.0, dbt Core/Mesh incremental & Jinja patterns, dbt unit tests & MetricFlow semantic layer, and advanced analytical SQL query tuning.",
        "concepts": [
            ("4.6.1", "Dimensional Modeling: Kimball Star Schema, Snowflake Schema, Fact Grain & Bus Matrix",
             "Defining atomic fact table grain, transaction vs periodic-snapshot vs accumulating-snapshot facts, conformed dimensions, additive vs semi/non-additive measures, and the enterprise Bus Matrix.",
             "https://www.youtube.com/watch?v=92T0Jxwyymo", "00:00", "Keerti Purswani", "https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/"),
            ("4.6.2", "Slowly Changing Dimensions (SCD Types 0-6), Bridge Tables & Data Vault 2.0",
             "Overwrite (Type 1), valid_from/valid_to historical tracking (Type 2), hybrid Type 6, many-to-many bridge tables, and Data Vault 2.0 Hubs, Links & Satellites for regulated auditability.",
             "https://www.youtube.com/watch?v=1FZ7et0pN4c", "00:00", "Seattle Data Guy", "https://docs.getdbt.com/docs/build/snapshots"),
            ("4.6.3", "dbt Core & Mesh Architecture: Staging/Intermediate/Mart Layers, ref(), source() & Jinja Macros",
             "Modular DAG layering, incremental strategies (merge, delete+insert, insert_overwrite, microbatch), reusable Jinja macros/packages, and multi-project dbt Mesh public model contracts.",
             "https://www.youtube.com/watch?v=-9RzZRkHay4", "00:00", "Kahan Data Solutions", "https://docs.getdbt.com/docs/build/incremental-models"),
            ("4.6.4", "dbt Data Quality, Unit Testing, Snapshots & Semantic Layer (MetricFlow)",
             "Schema & singular tests, isolated SQL unit tests with mocked inputs, Type-2 dbt snapshots, enforced model contracts preventing breaking downstream schemas, and centralized MetricFlow metrics.",
             "https://www.youtube.com/watch?v=5byGFDDj9pg", "00:00", "dbt Labs", "https://docs.getdbt.com/docs/build/unit-tests"),
            ("4.6.5", "Advanced Analytical SQL Engineering: Window Functions, QUALIFY, Recursive CTEs & Query Plans",
             "ROWS vs RANGE window framing, gap-and-island sessionization, hierarchical WITH RECURSIVE traversals, idempotent MERGE upserts, and diagnosing join/spill bottlenecks via EXPLAIN ANALYZE.",
             "https://www.youtube.com/watch?v=rIcB4zMYMas", "00:00", "Maven Analytics", "https://www.postgresql.org/docs/current/tutorial-window.html"),
        ],
    },
    {
        "num": "4.7",
        "title": "Workflow Orchestration & DataOps Automation",
        "desc": "Apache Airflow internals & deferrable operators, data-interval scheduling & dynamic task mapping, Dagster Software-Defined Assets & IO managers, Prefect/Temporal/Step Functions, and DataOps Slim CI & Write-Audit-Publish patterns.",
        "concepts": [
            ("4.7.1", "Apache Airflow Architecture: Scheduler, DAGs, Operators, Sensors (Deferrable) & TaskFlow API",
             "Scheduler DAG parsing & metadata DB locking, Celery vs Kubernetes Executors, async triggerer-based Deferrable Operators preventing worker starvation, and clean Pythonic TaskFlow @task APIs.",
             "https://www.youtube.com/watch?v=-6LY0EAtNT0", "00:00", "DataMuscle", "https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html"),
            ("4.7.2", "Airflow Scheduling Semantics: Data Intervals, Logical Dates, Dynamic Task Mapping & Backfills",
             "data_interval_start/end semantics vs wall-clock execution, catchup & depends_on_past safety, runtime .expand() dynamic task mapping, dataset-aware scheduling, and partitioned backfills.",
             "https://www.youtube.com/watch?v=n34DdIWQx6M", "00:00", "Shubham Shrimant", "https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html"),
            ("4.7.3", "Software-Defined Assets & Declarative Orchestration: Dagster, Partitions & IO Managers",
             "Asset-centric vs task-centric orchestration, Dagster Software-Defined Assets (SDAs), multi-dimensional time/key partition backfills, freshness policies, IO Managers, and local unit testability.",
             "https://www.youtube.com/watch?v=L5kTxCM-tOk", "00:00", "Dagster", "https://docs.dagster.io/concepts/assets/software-defined-assets"),
            ("4.7.4", "Modern Workflow Engines: Prefect, Temporal & Cloud Orchestrators (Step Functions / Cloud Workflows)",
             "Dynamic Python-native Prefect flows & result caching, deterministic durable execution in Temporal for multi-day pipelines, and serverless AWS Step Functions Distributed Map orchestration.",
             "https://www.youtube.com/watch?v=xeUd9YDBkxg", "00:00", "Serverless Land", "https://docs.temporal.io/workflows"),
            ("4.7.5", "DataOps CI/CD: Slim CI, SQLFluff Linting, Ephemeral Staging Environments & Write-Audit-Publish",
             "Running state:modified+ dbt Slim CI against deferred prod manifests, SQLFluff automated linting, zero-copy branch clones (Snowflake/Nessie/lakeFS) for PRs, and Write-Audit-Publish (WAP) gates.",
             "https://www.youtube.com/watch?v=uotDffI33jg", "00:00", "Wisemuffin", "https://docs.getdbt.com/docs/deploy/continuous-integration"),
        ],
    },
    {
        "num": "4.8",
        "title": "Real-Time Streaming, Event Processing & CDC Pipelines",
        "desc": "Apache Kafka commit logs, KRaft & tiered storage, event-time watermarks & windowing, Apache Flink Chandy-Lamport checkpoints & RocksDB state, Spark Structured Streaming & RisingWave, and Schema Registry with end-to-end EOS.",
        "concepts": [
            ("4.8.1", "Apache Kafka Deep Dive for Data Engineers: Partitions, KRaft, Log Compaction & Tiered Storage",
             "Segmented append-only commit logs, key-hash ordering guarantees, KRaft controller quorum replacing ZooKeeper, compacted changelog topics, and KIP-405 S3 tiered storage.",
             "https://www.youtube.com/watch?v=Xg2XAg-71m0", "00:00", "Data platform with behrooz", "https://kafka.apache.org/documentation/#design"),
            ("4.8.2", "Stream Semantics: Event Time vs Processing Time, Watermarks, Late Data & Windowing",
             "Handling out-of-order network arrivals with bounded-out-of-orderness watermarks, allowed lateness & side outputs, and Tumbling, Hopping/Sliding, Session, and Global windows.",
             "https://www.youtube.com/watch?v=0qO_nDD7X6I", "00:00", "Vasily At Scale", "https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/"),
            ("4.8.3", "Stateful Stream Processing with Apache Flink: Chandy-Lamport Checkpoints, RocksDB & CEP",
             "Asynchronous barrier snapshotting (ABS) for low-latency exactly-once state, out-of-core RocksDB incremental checkpoints, Flink SQL temporal joins, and Complex Event Processing (CEP).",
             "https://www.youtube.com/watch?v=zkWa2ZDjwb4", "00:00", "Confluent, an IBM Company", "https://nightlies.apache.org/flink/flink-docs-stable/docs/learn-flink/fault_tolerance/"),
            ("4.8.4", "Spark Structured Streaming, Kafka Streams & Streaming Databases (RisingWave / Materialize)",
             "Micro-batch vs Continuous mode, Spark RocksDB state store, lightweight embedded Kafka Streams topologies, and incrementally maintained SQL materialized views in RisingWave.",
             "https://www.youtube.com/watch?v=BTCXmsKNqpM", "00:00", "Aleksi Partanen - Master Microsoft Fabric", "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html"),
            ("4.8.5", "Schema Registry, Exactly-Once End-to-End & Streaming-to-Lakehouse Sinks",
             "Avro/Protobuf backward/forward/full compatibility enforcement in Schema Registry, Kafka transactional EOS + two-phase commit Iceberg/Delta sinks, and streaming sink compaction.",
             "https://www.youtube.com/watch?v=qO-XHkpa0v4", "00:00", "Data Pipeline Diaries", "https://docs.confluent.io/platform/current/schema-registry/index.html"),
        ],
    },
    {
        "num": "4.9",
        "title": "Data Quality, Governance, Catalogs & Lineage",
        "desc": "Producer-consumer data contracts, automated validation frameworks (Great Expectations/Soda/Pandera), 5-pillar data observability & circuit breakers, OpenLineage & DataHub/OpenMetadata catalogs, and PII masking & GDPR compliance.",
        "concepts": [
            ("4.9.1", "Data Contracts, Schema Evolution & Breaking-Change Prevention",
             "Formalizing producer-consumer SLAs with ODCS/YAML contracts, CI schema compatibility gates, dead-letter quarantine tables, and treating analytical schemas as versioned APIs.",
             "https://www.youtube.com/watch?v=JJZ8GL25V0E", "00:00", "First Principles Data Engineering", "https://bitol-io.github.io/open-data-contract-standard/"),
            ("4.9.2", "Data Quality Testing Frameworks: Great Expectations, Soda, Pandera & Anomaly Monitors",
             "Declarative Expectation suites, SodaCL threshold checks, lightweight Python DataFrame schema contracts with Pandera, and automated distribution shift assertions.",
             "https://www.youtube.com/watch?v=F3yvXqzkDhU", "00:00", "JoanMedia", "https://docs.greatexpectations.io/docs/home/"),
            ("4.9.3", "Data Observability & Incident Management: Freshness, Volume, Schema Drift & Circuit Breakers",
             "Monitoring the five observability pillars (freshness, volume, distribution, schema, lineage), SLA alerting, and pipeline circuit breakers halting downstream gold-table corruption.",
             "https://www.youtube.com/watch?v=DrtwlCrOMwU", "00:00", "Learn Everyday", "https://openlineage.io/docs/"),
            ("4.9.4", "Metadata Catalogs & OpenLineage: DataHub, OpenMetadata, Amundsen & Column-Level Lineage",
             "OpenLineage/Marquez run-event collection across Spark, Airflow, and dbt; indexing active metadata graphs in DataHub and OpenMetadata for column-level blast-radius analysis.",
             "https://www.youtube.com/watch?v=Y3SiE8c_1jg", "00:00", "DataHub", "https://datahubproject.io/docs/features/"),
            ("4.9.5", "Data Privacy, PII Governance, Masking & Compliance (GDPR/CCPA/HIPAA)",
             "Automated PII classification tags, dynamic column-masking & row-level security (Unity Catalog/Snowflake), format-preserving tokenization, and Iceberg/Delta right-to-be-forgotten deletes.",
             "https://www.youtube.com/watch?v=SU1Heb_MCgw", "00:00", "DataBeli", "https://docs.snowflake.com/en/user-guide/security-column-intro"),
        ],
    },
    {
        "num": "4.10",
        "title": "Cloud Data Platforms, Security & FinOps Cost Engineering",
        "desc": "Managed cloud platforms (Databricks, Microsoft Fabric OneLake, AWS Glue/EMR), Terraform IaC for data platforms, PrivateLink/RBAC/ABAC/CMEK zero-trust security, warehouse & lakehouse FinOps, and multi-region disaster recovery.",
        "concepts": [
            ("4.10.1", "Managed Cloud Lakehouse Platforms: Databricks Lakehouse, Microsoft Fabric & AWS Glue/EMR",
             "Databricks Photon + Unity Catalog + Delta Live Tables, Microsoft Fabric OneLake + Direct Lake zero-copy mode, and AWS Glue / EMR Serverless job autoscaling.",
             "https://www.youtube.com/watch?v=MYjvj9mruaw", "00:00", "The Data Girl", "https://learn.microsoft.com/en-us/fabric/onelake/onelake-overview"),
            ("4.10.2", "Data Infrastructure as Code: Terraform for Warehouses, Unity Catalog, Kafka & Airflow",
             "Declaratively provisioning Snowflake roles/warehouses, BigQuery datasets, Databricks Unity Catalog grants, and Kafka topics via modular Terraform state and GitOps CI/CD.",
             "https://www.youtube.com/watch?v=pokRzIV1s6c", "00:00", "Surfalytics | Fast Track to Data Career", "https://registry.terraform.io/providers/Snowflake-Labs/snowflake/latest/docs"),
            ("4.10.3", "Data Platform Security: Network Isolation, Private Link, IAM RBAC/ABAC & Encryption (CMEK/HSM)",
             "Eliminating public internet egress with AWS PrivateLink & GCP PSC, short-lived OIDC workload identity, tag-based ABAC governance, and envelope Customer-Managed Encryption Keys (CMEK).",
             "https://www.youtube.com/watch?v=oaR-0wc5VsU", "00:00", "Tracesleuth", "https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html"),
            ("4.10.4", "Warehouse & Lakehouse FinOps: Compute Attribution, Auto-Suspend, Clustering ROI & Tiered Storage",
             "Chargeback query-tag attribution, Snowflake warehouse auto-suspend & resource monitors, BigQuery bytes-scanned & slot governance, clustering cost ROI, and S3 Intelligent-Tiering / VACUUM.",
             "https://www.youtube.com/watch?v=NvgdUI3w2iI", "00:00", "SystemDR - Scalable System Design ", "https://docs.snowflake.com/en/user-guide/cost-understanding-overall"),
            ("4.10.5", "Disaster Recovery, Multi-Region Replication & Data Sovereignty",
             "Designing RPO/RTO tiers for analytical estates, cross-region S3/Iceberg metadata & object replication, Snowflake failover groups, and EU/regional data residency controls.",
             "https://www.youtube.com/watch?v=UJYKc8VlPRg", "00:00", "Ops and Odds", "https://docs.snowflake.com/en/user-guide/replication-intro"),
        ],
    },
    {
        "num": "4.11",
        "title": "Modern Production Data Systems, AI Data Pipelines & Architecture Patterns",
        "desc": "Feature stores & point-in-time correct ASOF joins, unstructured multimodal RAG/vector ingestion with Ray Data, idempotent petabyte backfills, real-world FinTech/IoT/Clickstream architectures, and TPC-H/DE system design benchmarks.",
        "concepts": [
            ("4.11.1", "Feature Engineering Pipelines & Feature Stores: Feast, Tecton & Point-in-Time Correct Joins",
             "Dual online (Redis/DynamoDB) and offline (Iceberg/Snowflake) feature synchronization, streaming feature aggregations, and ASOF point-in-time joins eliminating training-serving leakage.",
             "https://www.youtube.com/watch?v=0InBN_a4cQQ", "00:00", "Alexander Sergeenko", "https://docs.feast.dev/"),
            ("4.11.2", "Unstructured & Multimodal AI Data Pipelines: Document Chunking, Vector Ingestion & Ray Data",
             "Distributed PDF/HTML extraction, semantic & structural chunking, GPU-accelerated batch embedding generation via Ray Data / Spark, and incremental vector index upserts with metadata filtering.",
             "https://www.youtube.com/watch?v=CzTHn-q9LVg", "00:00", "Beyond the Token", "https://docs.ray.io/en/latest/data/data.html"),
            ("4.11.3", "Idempotency, Reproducibility & Backfill Engineering at Petabyte Scale",
             "Deterministic partition overwrite (REPLACE WHERE / DELETE+INSERT), eliminating duplicate INSERT INTO retries, immutable raw bronze replayability, and rate-limited parallel backfills.",
             "https://www.youtube.com/watch?v=cSc_JIX77pY", "00:00", "software-engineer-blog", "https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview"),
            ("4.11.4", "End-to-End Architecture Blueprints: E-Commerce, FinTech Ledger, IoT Telemetry & AdTech Attribution",
             "Designing production systems: double-entry immutable FinTech ledgers, high-cardinality IoT time-series compaction, clickstream sessionization, and late-arriving AdTech conversion joins.",
             "https://www.youtube.com/watch?v=53tcAZ6Qda8", "00:00", "Aced (formerly Exponent)", "https://iceberg.apache.org/docs/latest/spark-writes/"),
            ("4.11.5", "Data Engineering Performance Benchmarking, Cost-Latency Trade-offs & System Design Interviews",
             "Interpreting TPC-H / TPC-DS benchmarks (Spark vs DuckDB vs Trino vs Polars), sizing compute from ingestion throughput, and navigating staff-level cost vs p99 latency trade-offs.",
             "https://www.youtube.com/watch?v=wKH0-zs2g_U", "00:00", "Coiled", "https://trino.io/docs/current/optimizer/cost-based-optimizations.html"),
        ],
    },
]

# Verify uniqueness invariants at import/build time
all_cids = [c[0] for sub in DE_SUBSECTIONS for c in sub["concepts"]]
all_vids = [c[3] for sub in DE_SUBSECTIONS for c in sub["concepts"]]
all_docs = [c[6] for sub in DE_SUBSECTIONS for c in sub["concepts"]]
assert len(all_cids) == 55 and len(set(all_cids)) == 55, "Duplicate or missing CIDs!"
assert len(all_vids) == 55 and len(set(all_vids)) == 55, "Duplicate YouTube URLs!"
assert len(all_docs) == 55 and len(set(all_docs)) == 55, "Duplicate Doc URLs!"
assert all("wikipedia.org" not in d for d in all_docs), "Wikipedia stub detected!"

DE_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://iceberg.apache.org/docs/latest/" rel="noopener" target="_blank"><span class="res-icon">🧊</span><span class="res-title">Apache Iceberg Official Documentation</span><span class="res-source">Apache Iceberg</span></a>
<a class="res-link" href="https://docs.delta.io/latest/index.html" rel="noopener" target="_blank"><span class="res-icon">🔺</span><span class="res-title">Delta Lake Architecture &amp; Guides</span><span class="res-source">Delta Lake</span></a>
<a class="res-link" href="https://spark.apache.org/docs/latest/" rel="noopener" target="_blank"><span class="res-icon">⚡</span><span class="res-title">Apache Spark Latest Documentation</span><span class="res-source">Apache Spark</span></a>
<a class="res-link" href="https://docs.getdbt.com/docs/introduction" rel="noopener" target="_blank"><span class="res-icon">🧱</span><span class="res-title">dbt Core &amp; Mesh Documentation</span><span class="res-source">dbt Labs</span></a>
<a class="res-link" href="https://airflow.apache.org/docs/apache-airflow/stable/index.html" rel="noopener" target="_blank"><span class="res-icon">🌀</span><span class="res-title">Apache Airflow Stable Documentation</span><span class="res-source">Apache Airflow</span></a>
<a class="res-link" href="https://docs.snowflake.com/en/" rel="noopener" target="_blank"><span class="res-icon">❄️</span><span class="res-title">Snowflake Cloud Data Platform Docs</span><span class="res-source">Snowflake</span></a>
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

        out.append('<div class="subsection">')
        out.append('<div class="subsection-head">')
        out.append(f'<span class="subsection-tag">{num}</span>')
        out.append(f'<h3>{html_lib.escape(title)}</h3>')
        out.append(f'<span style="font-size:11px;color:var(--text-faint);">{len(concepts)} concepts</span>')
        out.append('</div>')
        out.append(f'<div class="subsection-desc">{html_lib.escape(desc)}</div>')
        out.append('<ol class="concepts">')

        for cid, cname, cdesc, yurl, ytime, ychan, docurl in concepts:
            norm_name = re.sub(r'[^a-z0-9]+', ' ', cname.lower()).strip()

            start_s = "0"
            m = re.search(r'[?&]t=(\d+)s?', yurl)
            if m:
                start_s = m.group(1)

            out.append(f'<li data-cid="{cid}" data-name="{html_lib.escape(norm_name)}">')
            out.append('<div class="done-check" title="Mark as done"></div>')
            out.append('<div class="bookmark-star" title="Bookmark">☆</div>')
            out.append('<div>')
            out.append(f'<div class="cname">{html_lib.escape(cname)}</div>')
            out.append(f'<div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">{html_lib.escape(cdesc)}</div>')
            out.append('</div>')
            out.append(
                f'<div class="res-links">'
                f'<a class="video" href="{html_lib.escape(yurl)}" data-vtitle="{html_lib.escape(cname)}" '
                f'data-vchannel="{html_lib.escape(ychan)}" data-start="{start_s}" data-vdur="" '
                f'target="_blank" rel="noopener" title="Watch walkthrough: {html_lib.escape(cname)}">🎬YT</a>'
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')

        out.append('</ol>')
        out.append('</div>')
    return '\n'.join(out)


def build_section_4_inner(include_focus_bar=False):
    focus_bar = ""
    if include_focus_bar:
        focus_bar = '''<div class="domain-focus-bar">
<div class="domain-focus-badge">⚡ Track 4 of 4</div>
<div class="domain-focus-title">Data Engineering &amp; Lakehouse Architecture</div>
<div class="domain-focus-nav">
<button class="domain-focus-btn" onclick="navigateDomain(-1)" title="Previous Track">← Prev Track</button>
<button class="domain-focus-btn" onclick="switchDomain('all')" title="View All Tracks">View All (4)</button>
<button class="domain-focus-btn" onclick="navigateDomain(1)" title="Next Track">Next Track →</button>
<a class="domain-focus-link" href="tech_data_eng.html">Open Full Masterclass ↗</a>
</div>
</div>
'''

    banner = '''<div id="data-eng"></div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(192, 82%, 34%), hsl(222, 78%, 40%))">
<div class="num">4</div>
<div class="info">
<div class="label">Track 4 of 4</div>
<h2>4. Data Engineering &amp; Lakehouse Architecture</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="4">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="4"></div></div>
</div>
</div>
<div class="section-desc">
<div class="tagline">End-to-end production data engineering &amp; lakehouse systems: columnar storage internals (Parquet/ORC/Arrow), cloud data warehouses (Snowflake/BigQuery/Redshift/ClickHouse/DuckDB), open table formats (Iceberg/Delta/Hudi/Polaris), Apache Spark &amp; PySpark AQE/Tungsten tuning, log-based CDC &amp; auto-ingestion, Kimball/Data Vault &amp; dbt Core/Mesh, Airflow/Dagster/Temporal orchestration, Kafka/Flink/RisingWave streaming, data contracts &amp; OpenLineage governance, FinOps &amp; PrivateLink security, and feature stores, RAG pipelines &amp; petabyte backfills.</div>
<div class="row"><b>Core Focus:</b> Parquet/Arrow internals &amp; S3 small-file compaction, Iceberg manifest trees vs Delta Liquid Clustering vs Hudi MoR, Spark AQE/Arrow UDFs &amp; skew salting, Debezium WAL CDC, Kimball SCD2 &amp; dbt Slim CI/MetricFlow, Dagster SDAs vs Airflow Deferrable Operators, Flink Chandy-Lamport checkpoints, and OpenLineage/PII masking.</div>
<div class="row"><b>Decision Trade-offs:</b> Copy-on-Write vs Merge-on-Read lakehouse updates, Snowflake micro-partitions vs BigQuery slots vs DuckDB/Trino, Flink continuous state vs Spark micro-batching, Task-centric Airflow vs Asset-centric Dagster, and Zero-ETL vs Log-based Debezium CDC.</div>
</div>'''

    subs_html = render_subsections_html(DE_SUBSECTIONS)
    return f"{focus_bar}{banner}\n{DE_RESOURCES_HTML}\n{subs_html}\n"


def wire_progress_and_theme(html):
    if "querySelector('[data-pp-text]')" not in html:
        html = re.sub(
            r"(const txt = document\.getElementById\('overall-pct'\);\s*if \(txt\) txt\.textContent = done \+ ' / ' \+ total \+ ' \(' \+ pct \+ '%\)';)",
            r"""\1
    document.querySelectorAll('.section.domain-section').forEach(sec => {
      const items = sec.querySelectorAll('li[data-cid]');
      if (!items.length) return;
      let sDone = 0;
      items.forEach(li => { if (doneSet.has(li.getAttribute('data-cid'))) sDone++; });
      const sPct = Math.round((sDone / items.length) * 100);
      const pTxt = sec.querySelector('[data-pp-text]');
      if (pTxt) pTxt.textContent = sDone + ' / ' + items.length;
      const pFill = sec.querySelector('[data-pp-fill]');
      if (pFill) pFill.style.width = sPct + '%';
    });""",
            html,
            count=1
        )
    if "getElementById('theme-toggle')" not in html:
        html = html.replace(
            "  updateProgress();\n})();",
            """  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const navBtn = document.querySelector('[data-hub-theme]');
    if (navBtn) { navBtn.click(); return; }
  });

  updateProgress();
})();""",
            1
        )
    return html


def expand_tech_data_eng():
    p = os.path.join(ROOT, 'tech_data_eng.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Warehouses, Lakehouse, Spark, dbt, Airflow &amp; Streaming &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise data engineering &amp; lakehouse systems: columnar Parquet/Arrow internals, cloud warehouses (Snowflake, BigQuery, Redshift, ClickHouse, DuckDB), open table formats (Iceberg, Delta Lake, Hudi), Spark AQE/Tungsten tuning, Debezium CDC &amp; ingestion, Kimball/dbt Mesh modeling, Airflow/Dagster/Temporal orchestration, Kafka/Flink streaming, data contracts &amp; OpenLineage governance, FinOps/PrivateLink security, and AI feature/RAG pipelines.</p>',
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

    sec4_match = re.search(r'(<section class="section domain-section"[^>]*id="section-4"[\s\S]*?</section>)', html)
    if not sec4_match:
        raise ValueError("Could not find section-4 in tech_data_eng.html")
    sec4_open = re.match(r'<section class="section domain-section"[^>]*>', sec4_match.group(1)).group(0)
    sec4_new = f"{sec4_open}\n{build_section_4_inner(include_focus_bar=False)}</section>"
    html = html.replace(sec4_match.group(1), sec4_new, 1)

    html = wire_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_data_eng.html successfully (11 subsections, 55 concepts)!")


def expand_ai_data_hub():
    p = os.path.join(ROOT, 'ai_data.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-data-eng in Command Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-data-eng"[\s\S]*?)(?=\s*</div>\s*</section>)',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-data-eng in ai_data.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<h3 class="domain-card-title">[\s\S]*?</h3>',
        '<h3 class="domain-card-title">Data Engineering &amp; Lakehouse Architecture</h3>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Parquet/Arrow internals, Snowflake/BigQuery/ClickHouse/DuckDB, Iceberg/Delta/Hudi lakehouses, Spark AQE/Tungsten, Debezium CDC, Kimball/dbt Mesh, Airflow/Dagster/Temporal, Kafka/Flink streaming, OpenLineage, FinOps &amp; RAG/feature pipelines.</p>',
        new_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Iceberg, Spark, dbt, Airflow &amp; Flink</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-data-eng in ai_data.html")

    # 2. Update section-4 inside ai_data.html
    sec4_match = re.search(r'(<section class="section domain-section"[^>]*id="section-4"[\s\S]*?</section>)', html)
    if not sec4_match:
        raise ValueError("Could not find section-4 in ai_data.html")
    sec4_open = re.match(r'<section class="section domain-section"[^>]*>', sec4_match.group(1)).group(0)
    sec4_new = f"{sec4_open}\n{build_section_4_inner(include_focus_bar=True)}</section>"
    html = html.replace(sec4_match.group(1), sec4_new, 1)
    print("Updated section-4 in ai_data.html")

    # 3. Re-derive actual subsection and concept totals across ai_data.html
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed ai_data.html totals: {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">[^<]*AI &amp; Data Hub[^<]*</div>',
        f'<div class="edition">v4 · AI &amp; Data Hub · 4 Strategic Tracks · {total_subs} Subsections · {total_concepts} Concepts</div>',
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
        r'(<div class="stat"><div class="n">)\d+\+(</div><div class="l">Resources</div></div>)',
        r'\g<1>200+\g<2>',
        html
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        f'<span class="pct" id="overall-pct">0 / {total_concepts}</span>',
        html
    )
    html = re.sub(
        r'placeholder="Search \d+ AI, ML, Data Science &amp; Data Engineering concepts…"',
        f'placeholder="Search {total_concepts} AI, ML, Data Science &amp; Data Engineering concepts…"',
        html
    )

    html = wire_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved ai_data.html successfully!")


if __name__ == '__main__':
    expand_tech_data_eng()
    expand_ai_data_hub()
    print("Finished expanding Data Engineering & Lakehouse Architecture Masterclass!")
