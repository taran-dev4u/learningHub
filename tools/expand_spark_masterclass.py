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


# 55 Concepts across 11 Subsections (11.1.1 to 11.11.5)
SPARK_SUBSECTIONS = [
    {
        "num": "11.1",
        "title": "Spark Architecture, Cluster Topologies & DAG Execution Engine",
        "desc": "Distributed runtime internals: Driver/Executor coordination, Cluster Managers (Kubernetes, YARN), DAG stage boundaries, decoupled Spark Connect gRPC execution, and dynamic resource allocation.",
        "concepts": [
            ("11.1.1", "Spark Cluster Architecture: Driver Program, Cluster Managers (K8s, YARN) & Executors",
             "How the Driver JVM runs SparkSession, DAGScheduler, and TaskScheduler while Cluster Managers (Kubernetes, YARN, Standalone) provision isolated Executor JVMs with dynamic allocation.",
             "https://www.youtube.com/watch?v=c3RfF-Q2o0I", "00:00", "DataCeps", "https://spark.apache.org/docs/latest/cluster-overview.html"),
            ("11.1.2", "Execution Hierarchy: Applications, Jobs, Stages, Tasks & Data Locality",
             "Mapping eager Actions to Jobs, splitting Jobs at wide shuffle boundaries into ShuffleMapStages and ResultStages, and scheduling parallel partition Tasks with PROCESS_LOCAL/NODE_LOCAL/RACK_LOCAL locality.",
             "https://www.youtube.com/watch?v=PZGUFnd0So4", "00:00", "Under the Hood Data", "https://spark.apache.org/docs/latest/job-scheduling.html"),
            ("11.1.3", "Narrow vs Wide Dependencies & Shuffle Mechanics (Sort Shuffle & BypassMergeSort)",
             "Why Narrow transformations pipeline in-memory within a single stage, whereas Wide dependencies (groupBy, join, repartition) materialize map-side sorted .data and .index files across disk and network.",
             "https://www.youtube.com/watch?v=JkirctZv6Nw", "00:00", "Arun Yadav", "https://spark.apache.org/docs/latest/rdd-programming-guide.html"),
            ("11.1.4", "Spark Connect (Client-Server gRPC) & Decoupled Spark 4.0 Architecture",
             "Thin client-server gRPC architecture separating IDEs, notebooks, and microservices from the Spark Driver JVM using unresolved Catalyst plans, eliminating driver OOM coupling across languages.",
             "https://www.youtube.com/watch?v=QoKWzrHVbgo", "00:00", "Apache Spark", "https://spark.apache.org/docs/latest/spark-connect-overview.html"),
            ("11.1.5", "Dynamic Resource Allocation, External Shuffle Service & Shuffle Tracking on K8s",
             "Scaling executor counts elastically between stages via spark.dynamicAllocation.enabled while preserving map output via External Shuffle Service or Kubernetes shuffleTracking.",
             "https://www.youtube.com/watch?v=T4BT-cdvEiE", "00:00", "Databricks", "https://spark.apache.org/docs/latest/job-scheduling.html#dynamic-resource-allocation"),
        ],
    },
    {
        "num": "11.2",
        "title": "Resilient Distributed Datasets (RDDs), Lineage & Shared Variables",
        "desc": "Core immutable distributed collection primitives, lazy DAG pipelining, fault recovery via lineage or checkpointing, Broadcast and Accumulator mechanics, and Kryo serialization.",
        "concepts": [
            ("11.2.1", "RDD Internals: Immutability, Partitioning, Compute() & Deterministic Lineage Graphs",
             "Understanding the five core properties of an RDD (partitions, compute function, dependencies, optional Hash/RangePartitioner, preferred locations) and lock-free parallel recovery.",
             "https://www.youtube.com/watch?v=zGS6LFg4RLo", "00:00", "The Learning Pipeline", "https://spark.apache.org/docs/latest/rdd-programming-guide.html"),
            ("11.2.2", "Lazy Transformations vs Eager Actions: Pipelining, reduceByKey vs groupByKey & collect()",
             "How lazy evaluation fuses chained maps/filters, why map-side combining in reduceByKey avoids shuffle bloat vs groupByKey, and why collect()/toPandas() crash the Driver.",
             "https://www.youtube.com/watch?v=rKkqSeU_idY", "00:00", "DE_With_Karim", "https://spark.apache.org/docs/latest/rdd-programming-guide.html"),
            ("11.2.3", "Fault Tolerance: Lineage Graph Recomputation vs Reliable Checkpointing (HDFS/S3)",
             "Recovering lost partitions by replaying narrow ancestor tasks vs truncating unbounded iterative or streaming lineage graphs onto durable storage via checkpoint() and localCheckpoint().",
             "https://www.youtube.com/watch?v=iNv90A44fpA", "00:00", "DataOrbitAI", "https://spark.apache.org/docs/latest/rdd-programming-guide.html"),
            ("11.2.4", "Shared Variables: Broadcast Variables (TorrentBroadcast) & Distributed Accumulators",
             "Distributing read-only lookup tables once per executor via BitTorrent-style chunking instead of per-task closure serialization, and handling speculative retries on Accumulators.",
             "https://www.youtube.com/watch?v=JB98Loobc7k", "00:00", "Ease With Data", "https://spark.apache.org/docs/latest/rdd-programming-guide.html"),
            ("11.2.5", "RDD Persistence & Serialization: StorageLevels (MEMORY_AND_DISK) & Kryo Serializer",
             "Comparing MEMORY_ONLY, MEMORY_AND_DISK, and DISK_ONLY caching, calling unpersist() cleanly, and cutting memory/network footprint with KryoSerializer.",
             "https://www.youtube.com/watch?v=5UMTnE_4v3Y", "00:00", "Data Architect Studio", "https://spark.apache.org/docs/latest/tuning.html#data-serialization"),
        ],
    },
    {
        "num": "11.3",
        "title": "DataFrames, Spark SQL, Catalyst Optimizer & Tungsten Engine",
        "desc": "Structured schema-aware processing, four-phase Catalyst query planning, Tungsten off-heap binary memory with Whole-Stage Codegen, Adaptive Query Execution (AQE), and Spark SQL analytics.",
        "concepts": [
            ("11.3.1", "Structured APIs: DataFrames, Typed Datasets, Encoders & Unified Spark SQL Engine",
             "Why untyped Row-based DataFrames and type-safe JVM Datasets compile into the identical Catalyst physical plan, leveraging compact binary Encoders to outperform raw RDD serialization.",
             "https://www.youtube.com/watch?v=nTYcvfmDLDE", "00:00", "Azurelib Academy", "https://spark.apache.org/docs/latest/sql-programming-guide.html"),
            ("11.3.2", "Catalyst Optimizer: Analysis, Logical Optimization, Physical Planning & CBO",
             "Four-stage tree transformation pipeline: Catalog schema resolution, rule-based optimizations (Predicate Pushdown, Column Pruning, Constant Folding), and Cost-Based Optimizer (CBO) physical selection.",
             "https://www.youtube.com/watch?v=1to11_o63F8", "00:00", "SMAC Academy", "https://spark.apache.org/docs/latest/sql-programming-guide.html"),
            ("11.3.3", "Tungsten Execution Engine: Off-Heap Binary Memory, Cache-Aware Layout & Codegen",
             "Eliminating JVM object overhead and GC pauses via byte-packed InternalRow storage, L1/L2/L3 cache-friendly pointer sorting, and Whole-Stage Codegen fusing operators into tight loops.",
             "https://www.youtube.com/watch?v=XourMIutDPc", "00:00", "OneStop Insightful Tech Log", "https://spark.apache.org/docs/latest/sql-performance-tuning.html"),
            ("11.3.4", "Adaptive Query Execution (AQE): Partition Coalescing, Join Switching & Skew Mitigation",
             "Runtime plan re-optimization between shuffle stages using live map statistics: coalescing tiny partitions, switching Sort-Merge Joins to Broadcast Hash Joins, and splitting skewed partitions.",
             "https://www.youtube.com/watch?v=164OKvwW8T8", "00:00", "Ease With Data", "https://spark.apache.org/docs/latest/sql-performance-tuning.html"),
            ("11.3.5", "Spark SQL Advanced Analytics: Window Functions, QUALIFY, Higher-Order Functions & EXPLAIN",
             "Partitioned ranking/rolling windows (ROWS/RANGE BETWEEN), filtering windows with QUALIFY, array transform()/filter() without explode(), and reading EXPLAIN FORMATTED plans.",
             "https://www.youtube.com/watch?v=csa15sd21jo", "00:00", "M Data Science", "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-window.html"),
        ],
    },
    {
        "num": "11.4",
        "title": "Distributed Joins, Shuffle Tuning & Data Skew Elimination",
        "desc": "Physical distributed join algorithms, avoiding Broadcast Nested Loop traps, partition sizing and Push-Based Shuffle, key salting for skew, and two-stage salted aggregations.",
        "concepts": [
            ("11.4.1", "Distributed Join Strategies: Broadcast Hash (BHJ), Shuffle Hash (SHJ) & Sort-Merge (SMJ)",
             "Physical join mechanics: autoBroadcastJoinThreshold (10 MB default), why Sort-Merge Join scales to multi-terabyte tables via external merge sort, and Shuffle Hash memory trade-offs.",
             "https://www.youtube.com/watch?v=lkTvchqa_Ck", "00:00", "Sumit Mittal", "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select-hints.html"),
            ("11.4.2", "Non-Equi & Cartesian Traps: Broadcast Nested Loop Join (BNLJ) & Cross-Join Explosion",
             "Why inequality/OR join predicates silently fall back to O(N*M) BroadcastNestedLoopJoin, triggering driver timeouts or executor OOMs, and rewriting range joins via bucketing or interval binning.",
             "https://www.youtube.com/watch?v=FfMoKQM6oLY", "00:00", "Afaque Ahmad", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#join-strategy-hints-for-sql-queries"),
            ("11.4.3", "Partition Sizing & Shuffle Tuning: coalesce() vs repartition() & Push-Based Shuffle",
             "Eliminating Small Files with maxRecordsPerFile, metadata-only coalesce() vs full-shuffle repartition(), sizing shuffle partitions to 128-200 MB, and Push-Based Shuffle.",
             "https://www.youtube.com/watch?v=PklT4Hm6u1w", "00:00", "Mastering Big Data Engineering", "https://spark.apache.org/docs/latest/configuration.html"),
            ("11.4.4", "Diagnosing & Fixing Data Skew: Key Salting, Null Isolation & AQE Skew Join",
             "Spotting 99%-stuck straggler tasks via p50 vs max task metrics in the Spark UI, applying deterministic N-way key salting with broadcast replication, and tuning AQE skew thresholds.",
             "https://www.youtube.com/watch?v=rZGsc5y8AQk", "00:00", "Afaque Ahmad", "https://spark.apache.org/docs/latest/sql-performance-tuning.html"),
            ("11.4.5", "Skewed Aggregations & Deduplication: Two-Stage Salted Aggregations & dropDuplicates",
             "Breaking single-partition bottlenecks on skewed groupBy/countDistinct keys via two-phase salted partial+final aggregation and understanding dropDuplicates() shuffle plans.",
             "https://www.youtube.com/watch?v=2oaTQl1YzCw", "00:00", "Ease With Data", "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution"),
        ],
    },
    {
        "num": "11.5",
        "title": "Memory Management, Spilling & Cluster Sizing",
        "desc": "Unified Execution vs Storage memory pools, executor heap/overhead/Python RSS anatomy, disk spill forensics, core-to-memory sizing and G1GC tuning, and multi-tenant scheduling pools.",
        "concepts": [
            ("11.5.1", "Unified Memory Management: Execution vs Storage Pools (spark.memory.fraction) & Eviction",
             "How Spark divides JVM heap (spark.memory.fraction=0.6, storageFraction=0.5) with dynamic borrowing: execution evicts cached blocks under pressure, never vice versa.",
             "https://www.youtube.com/watch?v=McMQ7yMaL9Q", "00:00", "Ease With Data", "https://spark.apache.org/docs/latest/tuning.html#memory-management-overview"),
            ("11.5.2", "Executor Pod Anatomy: Heap (Xmx), MemoryOverhead, Off-Heap & Python Worker RSS",
             "Budgeting container memory limits across JVM heap, spark.executor.memoryOverhead (10%+ for Netty/Direct buffers), Tungsten offHeap, and PySpark Python worker RSS to stop YARN/K8s OOMKills.",
             "https://www.youtube.com/watch?v=fyq2UzHX8y0", "00:00", "Data Architect Studio", "https://spark.apache.org/docs/latest/configuration.html#memory-behavior"),
            ("11.5.3", "Disk Spilling Forensics: UnsafeExternalSorter Spill Memory vs Disk & Local NVMe IOPS",
             "Interpreting Spill (Memory) vs Spill (Disk) deserialization amplification in the Spark UI, diagnosing slow NVMe scratch disks, and sizing partitions to eliminate spills.",
             "https://www.youtube.com/watch?v=uiZUUSAQ-3Q", "00:00", "Data Architect Studio", "https://spark.apache.org/docs/latest/configuration.html#shuffle-behavior"),
            ("11.5.4", "Executor Sizing & Concurrency Math: Fat vs Thin Executors, 5-Core Rule & G1GC Tuning",
             "Balancing HDFS/S3 I/O concurrency and GC pause overhead by sizing 4-5 cores per executor, 16-32 GB heap, avoiding tiny 1-core executors, and tuning -XX:+UseG1GC.",
             "https://www.youtube.com/watch?v=mA96gUESVZc", "00:00", "Afaque Ahmad", "https://spark.apache.org/docs/latest/running-on-kubernetes.html#executor-pod-garbage-collection"),
            ("11.5.5", "Speculative Execution, Fair vs FIFO Scheduler Pools & Multi-Tenant Governance",
             "Mitigating noisy-neighbor straggler nodes via spark.speculation (only on idempotent stages) and isolating concurrent notebook/API queries via FAIR scheduler pools.",
             "https://www.youtube.com/watch?v=BLT6eHcT-e8", "00:00", "supergloo", "https://spark.apache.org/docs/latest/job-scheduling.html#scheduling-within-an-application"),
        ],
    },
    {
        "num": "11.6",
        "title": "PySpark Optimization, Apache Arrow & Testing Engineering",
        "desc": "Zero-copy Apache Arrow PySpark UDFs, stateful applyInPandasWithState processing, cluster Python dependency packaging, built-in SQL alternatives, and pytest/Chispa test suites.",
        "concepts": [
            ("11.6.1", "PySpark Execution Internals: Py4J Bridge, Arrow Vectorized UDFs (@pandas_udf) & Pandas API",
             "Understanding the JVM-to-Python socket serialization tax of row-by-row Python UDFs, accelerating batch transfers 10x-100x with Apache Arrow (@pandas_udf), and scaling via pyspark.pandas.",
             "https://www.youtube.com/watch?v=N_e9S8wbX28", "00:00", "Databricks Events", "https://spark.apache.org/docs/latest/sql-pyspark-pandas-with-arrow.html"),
            ("11.6.2", "Python UDTFs & Custom Stateful Group Processing (applyInPandas / applyInPandasWithState)",
             "Vectorized grouped map transforms via applyInPandas, Python User-Defined Table Functions (UDTF), and arbitrary stateful streaming aggregations via applyInPandasWithState.",
             "https://www.youtube.com/watch?v=VPnlWSeVhr8", "00:00", "(PADS) Physics Aviation and Data Science", "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.GroupedData.applyInPandas.html"),
            ("11.6.3", "PySpark Dependency Packaging: Conda/venv Tarballs, PEX, Docker Images & --py-files",
             "Shipping reproducible Python libraries cleanly across worker nodes via conda-pack/venv --archives, self-contained PEX binaries, custom Kubernetes Dockerfiles, and spark.pyspark.python.",
             "https://www.youtube.com/watch?v=cdOZSPNvAmY", "00:00", "Webxtutor vlog", "https://spark.apache.org/docs/latest/submitting-applications.html"),
            ("11.6.4", "Native SQL Expressions vs Python UDF Traps & Avoiding Driver toPandas() OOMs",
             "Replacing slow Python UDFs with Catalyst-native pyspark.sql.functions (when, regexp_extract, transform) so Tungsten generates JVM bytecode, and using Arrow chunks instead of Driver OOM toPandas().",
             "https://www.youtube.com/watch?v=WvKvm3VQ15A", "00:00", "Minute to Know It", "https://spark.apache.org/docs/latest/sql-ref-functions-builtin.html"),
            ("11.6.5", "Unit & Integration Testing PySpark: pytest, assertDataFrameEqual & Chispa",
             "Building sub-second CI/CD PySpark test suites with session-scoped SparkSession fixtures, built-in assertDataFrameEqual / assertSchemaEqual (Spark 3.5+), and Chispa diff assertions.",
             "https://www.youtube.com/watch?v=TbWcCyP2MgE", "00:00", "Databricks", "https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html"),
        ],
    },
    {
        "num": "11.7",
        "title": "Columnar Storage Formats & Object-Store I/O Tuning",
        "desc": "Parquet Row Groups and Vectorized readers, ORC and Zstd/Snappy codecs, S3A Magic Committers, Dynamic Partition Pruning and bucketing, and columnar schema evolution.",
        "concepts": [
            ("11.7.1", "Columnar Storage Internals: Apache Parquet Row Groups, Pages & Vectorized Reader",
             "Parquet physical hierarchy (Row Groups, Column Chunks, Pages), min/max Footer statistics for predicate pushdown skipping, and columnar batch decoding in Spark's Vectorized reader.",
             "https://www.youtube.com/watch?v=BjssGRlSnfA", "00:00", "Learn Data with Mark", "https://spark.apache.org/docs/latest/sql-data-sources-parquet.html"),
            ("11.7.2", "Apache ORC & Compression Codecs: Zstandard (Zstd), Snappy, LZ4 & Dictionary Encoding",
             "Comparing Parquet vs ORC (Stripe Bloom filters), RLE/Dictionary/Bit-packing encodings, and choosing Zstd (smaller storage, fast decompression) vs Snappy/LZ4 on cloud object stores.",
             "https://www.youtube.com/watch?v=lQl_XSjv-1g", "00:00", "Uplatz", "https://spark.apache.org/docs/latest/sql-data-sources-orc.html"),
            ("11.7.3", "Cloud Object-Store Tuning (S3A / ABFSS / GCS): Magic Committers & Small Files Prevention",
             "Avoiding O(N) S3 rename bottlenecks with S3A Magic Committer (multipart staging without temp-dir copies), throttling listing overhead, and capping file sizes via maxRecordsPerFile.",
             "https://www.youtube.com/watch?v=HNJn-rubBc8", "00:00", "The AI Tool Vault", "https://hadoop.apache.org/docs/stable/hadoop-aws/tools/hadoop-aws/committers.html"),
            ("11.7.4", "Partitioning & Bucketing: Dynamic Partition Pruning (DPP) & Pre-Shuffled bucketBy()",
             "How Dynamic Partition Pruning pushes dimension broadcast filters into fact scans, avoiding high-cardinality directory over-partitioning, and eliminating shuffles via bucketBy().",
             "https://www.youtube.com/watch?v=s8Z8Gex7VFw", "00:00", "Afaque Ahmad", "https://spark.apache.org/docs/latest/sql-data-sources-hive-tables.html"),
            ("11.7.5", "Schema Evolution & Nested Columnar Data: Struct Pruning, mergeSchema & Variant Type",
             "Reading only requested nested struct subfields from Parquet, safely handling additive columns vs expensive global mergeSchema, and semi-structured JSON via Spark 4.0 VARIANT.",
             "https://www.youtube.com/watch?v=X8UyyNxCwro", "00:00", "Data Engineering with Subhadip", "https://spark.apache.org/docs/latest/sql-data-sources-parquet.html#schema-merging"),
        ],
    },
    {
        "num": "11.8",
        "title": "Open Lakehouse Formats: Iceberg, Delta Lake & Hudi on Spark",
        "desc": "ACID object-store transactions, Apache Iceberg hidden partitioning and compaction, Delta Lake MERGE and Deletion Vectors, Apache Hudi CoW vs MoR, and Z-Ordering/Liquid Clustering.",
        "concepts": [
            ("11.8.1", "Lakehouse Architecture: ACID Transactions, Optimistic Concurrency & Snapshot Time Travel",
             "Bringing database ACID guarantees, atomic commits, Optimistic Concurrency Control (OCC), and immutable snapshot time travel onto S3/ADLS/GCS object storage.",
             "https://www.youtube.com/watch?v=8B7Ol16SnOg", "00:00", "SalesOptecs Academy", "https://iceberg.apache.org/docs/latest/spark-getting-started/"),
            ("11.8.2", "Apache Iceberg with Spark: Hidden Partitioning, Partition Evolution & Compaction",
             "Eliminating derived partition columns with Iceberg transforms (days(ts), bucket(id)), evolving partition layouts zero-copy, and compacting files via rewrite_data_files.",
             "https://www.youtube.com/watch?v=KPI3YsmNzzg", "00:00", "Confluent Developer", "https://iceberg.apache.org/docs/latest/spark-writes/"),
            ("11.8.3", "Delta Lake with Spark: _delta_log Transaction Log, MERGE INTO & Deletion Vectors",
             "Managing CDC upserts with MERGE INTO, accelerating point deletes/updates without rewriting whole Parquet files via Deletion Vectors (Roaring bitmaps), and checkpointing _delta_log.",
             "https://www.youtube.com/watch?v=6eW2UwuT3Bw", "00:00", "Know With Radhey", "https://docs.delta.io/latest/delta-update.html"),
            ("11.8.4", "Apache Hudi with Spark: Copy-on-Write (CoW) vs Merge-on-Read (MoR) & Indexing",
             "Choosing CoW for read-optimized analytics vs MoR (base Parquet + Avro delta logs + async compaction) for low-latency streaming upserts using Bloom/Bucket/Record-level indexes.",
             "https://www.youtube.com/watch?v=0PHM9TCRGNQ", "00:00", "Soumil Shah", "https://hudi.apache.org/docs/table_types/"),
            ("11.8.5", "Physical Data Layout Optimization: Z-Ordering, Liquid Clustering & Vacuum Cleanup",
             "Co-locating multi-dimensional filter columns via Z-Ordering or incremental Hilbert-curve Liquid Clustering, and safely expiring old snapshots via VACUUM / expire_snapshots.",
             "https://www.youtube.com/watch?v=VKCY9jN_heA", "00:00", "DATA ACE", "https://docs.delta.io/latest/delta-clustering.html"),
        ],
    },
    {
        "num": "11.9",
        "title": "Spark Structured Streaming & Stateful Stream Processing",
        "desc": "Incremental unbounded tables, triggers and output modes, event-time watermarks, RocksDB stateful operators, stream-stream joins, and exactly-once WAL/checkpoint pipelines.",
        "concepts": [
            ("11.9.1", "Spark Structured Streaming: Unbounded Tables, Triggers (availableNow) & Output Modes",
             "Modeling streams as append-only unbounded DataFrames, trigger modes (processingTime, cost-saving availableNow incremental batch, Continuous mode), and Append/Update/Complete outputs.",
             "https://www.youtube.com/watch?v=qxKCqcxRawc", "00:00", "Ease With Data", "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html"),
            ("11.9.2", "Event-Time Processing: Watermarking (withWatermark), Late Data & Window Aggregations",
             "Bounding state memory on late-arriving out-of-order events with event-time watermarks (withWatermark) across tumbling, sliding, and dynamic session windows.",
             "https://www.youtube.com/watch?v=OetVYCJCDzE", "00:00", "Professor Py: Data Foundations", "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html"),
            ("11.9.3", "Stateful Operators & RocksDB StateStoreProvider: mapGroupsWithState & Changelog Sync",
             "Scaling million-key stateful streams off the JVM heap via RocksDBStateStoreProvider, changelog checkpointing to cut micro-batch latency, and custom session state via mapGroupsWithState.",
             "https://www.youtube.com/watch?v=8DaIDXvBtKA", "00:00", "Quantum Root", "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html"),
            ("11.9.4", "Stream-Stream Joins, Stream-Static Joins & Watermarked Streaming Deduplication",
             "Executing bounded-buffer stream-stream inner/outer joins using dual watermarks + time-range predicates, zero-state stream-static dimension joins, and dropDuplicatesWithinWatermark().",
             "https://www.youtube.com/watch?v=OWuVZ5QvuKM", "00:00", "M Data Science", "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#stream-stream-joins"),
            ("11.9.5", "Exactly-Once End-to-End Streaming: Kafka Offsets, WAL Checkpoints & Idempotent Sinks",
             "Achieving end-to-end exactly-once guarantees by pairing replayable sources (Kafka offsets), durable HDFS/S3 offset WAL + state checkpoints, and transactional Delta/Iceberg/foreachBatch sinks.",
             "https://www.youtube.com/watch?v=ec70A9MXCao", "00:00", "VerifyFix", "https://spark.apache.org/docs/latest/structured-streaming-kafka-integration.html"),
        ],
    },
    {
        "num": "11.10",
        "title": "Modern Acceleration, Kubernetes Operators & Serverless Engines",
        "desc": "C++/Rust native vectorized engines (Gluten/Velox/Photon/RAPIDS), Spark on Kubernetes with Volcano gang scheduling, cloud serverless Spark, unified catalogs, and distributed Ray/MLlib AI.",
        "concepts": [
            ("11.10.1", "Native Vectorized Engines: Databricks Photon (C++), Apache Gluten + Velox & RAPIDS GPU",
             "Bypassing JVM row-by-row overhead by offloading Catalyst physical plans onto SIMD C++/Rust vectorized engines (Velox via Apache Gluten, DataFusion Comet, Photon) or GPUs.",
             "https://www.youtube.com/watch?v=ukwjmiNsllg", "00:00", "Backfill", "https://gluten.apache.org/"),
            ("11.10.2", "Spark on Kubernetes: Spark Operator CRDs, Pod Templates, NVMe & Volcano Gang Scheduling",
             "Deploying declarative SparkApplication CRDs, tuning custom driver/executor podTemplates with local NVMe scratch volumes, and preventing multi-tenant resource deadlocks via Volcano.",
             "https://www.youtube.com/watch?v=w-YBh_WWDjI", "00:00", "Deep Dives on Apache Spark", "https://spark.apache.org/docs/latest/running-on-kubernetes.html"),
            ("11.10.3", "Cloud Serverless & Managed Spark: AWS Glue/EMR Serverless, Dataproc & Databricks",
             "Eliminating cluster sizing and idle cold-start waste using pre-warmed serverless worker pools across AWS EMR Serverless, AWS Glue, GCP Dataproc Serverless, and Databricks Serverless.",
             "https://www.youtube.com/watch?v=cNFLdD3pvVY", "00:00", "SOTT Academy", "https://docs.aws.amazon.com/emr/latest/EMR-Serverless-UserGuide/emr-serverless.html"),
            ("11.10.4", "Unified Metastore & Governance: Unity Catalog, Apache Polaris (Iceberg REST) & ACLs",
             "Replacing legacy Hive Metastore bottlenecks with open Iceberg REST catalogs (Apache Polaris, Unity Catalog) providing column lineage, fine-grained RBAC, and multi-engine interoperability.",
             "https://www.youtube.com/watch?v=_VISUbnPIaU", "00:00", "Snowflake Developers", "https://polaris.apache.org/"),
            ("11.10.5", "Distributed ML & AI with Spark: Spark MLlib, Ray on Spark (RayDP) & AI Batch Pipelines",
             "Scaling distributed feature pipelines and inference: Spark MLlib/TorchDistributor, bridging Spark DataFrames zero-copy into Ray clusters (RayDP) for distributed training and LLM chunking.",
             "https://www.youtube.com/watch?v=ELSrR1Geqg4", "00:00", "Anyscale", "https://spark.apache.org/docs/latest/ml-guide.html"),
        ],
    },
    {
        "num": "11.11",
        "title": "Spark UI Forensics, FinOps & Production Incident Runbooks",
        "desc": "Reading Spark UI DAGs and SQL plan metrics, History Server event-log flamegraphs, Spot/Preemptible graceful decommissioning, OOM/FetchFailedException runbooks, and Spark 4.0 production best practices.",
        "concepts": [
            ("11.11.1", "Spark UI Forensics: DAG Visualization, SQL Physical Plan Metrics, Skew & Spill",
             "Pinpointing bottlenecks in the Spark UI: reading SQL physical plan operators, comparing p50 vs max task durations, inspecting GC Time (>10% red flag), and tracking shuffle read/write.",
             "https://www.youtube.com/watch?v=iOUi_KF-sQ0", "00:00", "Data Architect Studio", "https://spark.apache.org/docs/latest/monitoring.html"),
            ("11.11.2", "Spark History Server, Event Log Tuning & Flame Graphs / Executor Thread Dumps",
             "Preventing bloated event logs from crashing the History Server via rolling event logs and compaction, analyzing executor flame graphs, and reading thread dumps on hung tasks.",
             "https://www.youtube.com/watch?v=JoQ8m-kM_ZY", "00:00", "Databricks", "https://spark.apache.org/docs/latest/monitoring.html#viewing-after-the-fact"),
            ("11.11.3", "Spark FinOps & Spot/Preemptible Resilience: Graceful Decommissioning & Shuffle Migration",
             "Running Spark 70% cheaper on Spot/Preemptible nodes without stage retries by enabling spark.decommission.enabled so SIGTERM triggers proactive shuffle and RDD block migration.",
             "https://www.youtube.com/watch?v=te9PaxKIabA", "00:00", "Databricks", "https://spark.apache.org/docs/latest/running-on-kubernetes.html#executor-decommissioning"),
            ("11.11.4", "Production Incident Runbook: Driver/Executor OOMKilled, FetchFailed & Metastore Lag",
             "Triaging live job failures: fixing Driver OOM (broadcast/collect/driver.maxResultSize), Executor OOM (overhead/skew), FetchFailedException (shuffle timeout/spot loss), and HMS partition storms.",
             "https://www.youtube.com/watch?v=gG8ZFGHiDfw", "00:00", "tech_with_raja", "https://spark.apache.org/docs/latest/configuration.html#networking"),
            ("11.11.5", "Production Pipeline Architecture & Spark 4.0 Playbook: Idempotent Backfills & SLAs",
             "Designing idempotent date-partitioned Spark pipelines (replaceWhere / dynamic overwrite), Spark 4.0 features (ANSI SQL default, VARIANT, SQL Pipe syntax, Python UDTFs), and SLA alerting.",
             "https://www.youtube.com/watch?v=7iqq_C6AXFI", "00:00", "Databricks", "https://spark.apache.org/releases/spark-release-4-0-0.html"),
        ],
    },
]

SPARK_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://spark.apache.org/docs/latest/" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Apache Spark Official Documentation</span><span class="res-source">Apache</span></a>
        <a class="res-link" href="https://spark.apache.org/docs/latest/sql-performance-tuning.html" target="_blank" rel="noopener"><span class="res-icon">⚡</span><span class="res-title">Spark SQL Performance Tuning &amp; AQE Guide</span><span class="res-source">Apache</span></a>
        <a class="res-link" href="https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html" target="_blank" rel="noopener"><span class="res-icon">🌊</span><span class="res-title">Structured Streaming Programming Guide</span><span class="res-source">Apache</span></a>
        <a class="res-link" href="https://iceberg.apache.org/docs/latest/spark-getting-started/" target="_blank" rel="noopener"><span class="res-icon">🧊</span><span class="res-title">Apache Iceberg + Spark Lakehouse Guide</span><span class="res-source">Iceberg</span></a>
        <a class="res-link" href="https://docs.delta.io/latest/delta-intro.html" target="_blank" rel="noopener"><span class="res-icon">🔺</span><span class="res-title">Delta Lake Architecture &amp; ACID Guide</span><span class="res-source">Delta Lake</span></a>
        <a class="res-link" href="https://www.youtube.com/watch?v=_C8kWso4ne4" target="_blank" rel="noopener"><span class="res-icon">🎥</span><span class="res-title">Apache Spark &amp; PySpark Full Course</span><span class="res-source">freeCodeCamp</span></a>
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


def update_section_11(sec11_text, standalone=False):
    sec11_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec11_text,
        count=1
    )
    if standalone:
        sec11_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec11_new,
            count=1
        )
    else:
        if 'href="tech_spark.html"' not in sec11_new:
            sec11_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_spark.html">Dedicated Masterclass ↗</a>',
                sec11_new,
                count=1
            )
    sec11_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec11_new,
        count=1
    )
    sec11_new = re.sub(
        r'<div class="pct-text" data-pp-text="11">[^<]+</div>',
        '<div class="pct-text" data-pp-text="11">0 / 55</div>',
        sec11_new,
        count=1
    )
    sec11_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Apache Spark Big Data Engine: Driver/Executor DAGs &amp; Spark Connect gRPC, RDD lineage &amp; Kryo, Catalyst 4-phase &amp; Tungsten AQE, Broadcast/Sort-Merge/BNLJ Joins, salting &amp; two-stage skew fixes, Unified Memory &amp; disk spill forensics, PySpark Arrow UDFs &amp; pytest/Chispa, Parquet/ORC/S3A Magic Committers, Iceberg/Delta/Hudi &amp; Liquid Clustering, Structured Streaming RocksDB &amp; watermarks, Gluten/Velox/Photon &amp; Volcano K8s, and Spot decommissioning &amp; OOM/FetchFailed runbooks.</div>
    <div class="row"><b>Core Focus:</b> Catalyst &amp; Tungsten Whole-Stage Codegen, Adaptive Query Execution (AQE), Broadcast vs Sort-Merge Joins, Unified Memory &amp; off-heap/Overhead sizing, Arrow @pandas_udf, Open Lakehouse ACID tables, and RocksDB watermarks.</div>
    <div class="row"><b>Production Trade-offs:</b> Shuffle network I/O vs broadcast memory, Python UDF serialization vs Arrow/built-in SQL, CoW vs MoR lakehouse writes, small-file explosion vs coalesce/repartition, and JVM Tungsten vs native Velox/Photon acceleration.</div>
  </div>
''',
        sec11_new,
        count=1
    )
    sec11_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        SPARK_RESOURCES_HTML + '\n',
        sec11_new,
        count=1
    )
    subs_html = render_subsections_html(SPARK_SUBSECTIONS)
    sub_start = sec11_new.find('<div class="subsection">')
    sub_end = sec11_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-11")
    return sec11_new[:sub_start] + subs_html + '\n' + sec11_new[sub_end:]


def repair_spark_inline_script(html):
    # Cleanly replace the updateProgress + check-click + theme-toggle wiring in tech_spark.html
    # First remove any nested themeBtn inside chk.addEventListener from previous script
    html = re.sub(
        r"""saveDone\(\);\s*const themeBtn = document\.getElementById\('theme-toggle'\);[\s\S]*?updateProgress\(\);\s*\}\);""",
        """saveDone();
        updateProgress();
      });""",
        html,
        count=1
    )
    # Ensure updateProgress syncs [data-pp-text] and [data-pp-fill] as well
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
    # Register #theme-toggle cleanly once right before final updateProgress(); })();
    if "const themeBtn = document.getElementById('theme-toggle');" not in html:
        html = re.sub(
            r"\n\s*updateProgress\(\);\s*\n\}\)\(\);",
            """\n  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const navBtn = document.querySelector('[data-hub-theme]');
      if (navBtn) { navBtn.click(); return; }
      const themes = ['light', 'dark', 'black'];
      const cur = document.documentElement.getAttribute('data-theme') || 'light';
      const next = themes[(themes.indexOf(cur) + 1) % themes.length];
      document.documentElement.classList.toggle('dark', next !== 'light');
      document.documentElement.classList.toggle('light', next === 'light');
      document.documentElement.classList.toggle('black', next === 'black');
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('learning_hub_theme', next); } catch (e) {}
    });
  }

  updateProgress();
})();""",
            html,
            count=1
        )
    return html


def expand_tech_spark():
    p = os.path.join(ROOT, 'tech_spark.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Distributed In-Memory Cluster Computing &middot; Masterclass 08 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">High-performance Apache Spark cluster computing: Driver/Executor DAGs &amp; Spark Connect, RDD lineage &amp; Kryo, Catalyst &amp; Tungsten AQE, Join/Skew/Memory tuning, PySpark Arrow &amp; pytest/Chispa, Parquet/ORC/S3A, Iceberg/Delta/Hudi lakehouses, Structured Streaming RocksDB, Gluten/Velox/Photon &amp; Volcano K8s, and Spot/OOM/Spark 4.0 runbooks.</p>',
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

    sec11_match = re.search(r'(<section class="section domain-section"[^>]*id="section-11"[\s\S]*?</section>)', html)
    if not sec11_match:
        raise ValueError("Could not find section-11 in tech_spark.html")

    sec11_text = sec11_match.group(1)
    sec11_new = update_section_11(sec11_text, standalone=True)
    html = html.replace(sec11_text, sec11_new, 1)

    html = repair_spark_inline_script(html)
    atomic_write(p, html)
    print("Saved tech_spark.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-spark in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-spark"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-spark in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Driver/Executor &amp; Spark Connect, RDD/Kryo, Catalyst &amp; Tungsten AQE, Join/Skew/Memory tuning, PySpark Arrow/pytest, Parquet/S3A, Iceberg/Delta/Hudi, Structured Streaming RocksDB, Velox/K8s &amp; Spark 4.0.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Catalyst, Tungsten, AQE, Lakehouses &amp; Streaming</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-spark in all_tech.html")

    # 2. Update Section 11 (Spark) inside all_tech.html
    sec11_match = re.search(r'(<section class="section domain-section"[^>]*id="section-11"[\s\S]*?</section>)', html)
    if not sec11_match:
        raise ValueError("Could not find section-11 in all_tech.html")
    sec11_text = sec11_match.group(1)
    sec11_new = update_section_11(sec11_text, standalone=False)
    html = html.replace(sec11_text, sec11_new, 1)
    print("Updated section-11 in all_tech.html")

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
    expand_tech_spark()
    expand_all_tech()
    print("Finished expanding Apache Spark Masterclass!")
