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


# 55 Concepts across 11 Subsections (12.1.1 to 12.11.5)
POSTGRES_SUBSECTIONS = [
    {
        "num": "12.1",
        "title": "Relational Theory, Schema Design, Partitioning & Hybrid Modeling",
        "desc": "Foundational relational integrity, normalization vs materialized denormalization, declarative table partitioning with pruning, JSONB/UUIDv7 modeling, and PostGIS/pgvector/TimescaleDB extensions.",
        "concepts": [
            ("12.1.1", "Relational Theory & Integrity: Keys, Foreign Keys, CHECK, Exclusion Constraints & Domains",
             "Enforcing domain invariants directly in the storage engine with NOT NULL, UNIQUE, cascading Foreign Keys, CHECK constraints, custom DOMAINs, and GiST EXCLUDE USING interval checks.",
             "https://www.youtube.com/watch?v=qw--VYLpxG4&t=317s", "05:17", "freeCodeCamp.org", "https://www.postgresql.org/docs/current/ddl-constraints.html"),
            ("12.1.2", "Normalization (1NF-BCNF) vs Strategic Denormalization & Materialized Views",
             "Eliminating insertion/update anomalies across 1NF-BCNF versus controlled read-path denormalization, GENERATED ALWAYS AS STORED columns, and REFRESH MATERIALIZED VIEW CONCURRENTLY.",
             "https://www.youtube.com/watch?v=va-QO-dhilI", "00:00", "Anindita Das Bhattacharjee", "https://www.postgresql.org/docs/current/rules-materializedviews.html"),
            ("12.1.3", "Declarative Table Partitioning (Range, List, Hash), Pruning & Time-Series Retention",
             "Scaling multi-billion-row tables via native RANGE, LIST, and HASH partitioning, static/runtime partition pruning, and instant DROP/DETACH PARTITION retention without Vacuum I/O.",
             "https://www.youtube.com/watch?v=dKJyMj_P-XA", "00:00", "Microsoft Developer", "https://www.postgresql.org/docs/current/ddl-partitioning.html"),
            ("12.1.4", "Semi-Structured & Hybrid Data: JSONB Binary Storage, TOAST Compression, Arrays & UUIDv7",
             "Why JSONB pre-parses binary structures for GIN indexing unlike raw JSON text, avoiding random UUIDv4 B-Tree page splits with time-ordered UUIDv7 (PG 18+), and array containment operators.",
             "https://www.youtube.com/watch?v=wsBGpWBo0Ks", "00:00", "InterviewBuddies", "https://www.postgresql.org/docs/current/datatype-json.html"),
            ("12.1.5", "Geospatial, Vector & Time-Series Extensions: PostGIS, pgvector (HNSW) & TimescaleDB",
             "Running spatial R-Tree queries in PostGIS, high-dimensional semantic similarity search with pgvector HNSW/IVFFlat indexes, and compressed hypertable rollups with TimescaleDB.",
             "https://www.youtube.com/watch?v=Ua6LDIOVN1s", "00:00", "Tiger Data (creators of TimescaleDB)", "https://postgis.net/documentation/"),
        ],
    },
    {
        "num": "12.2",
        "title": "Storage Engine Internals: Slotted Pages, MVCC, WAL & Vacuuming",
        "desc": "On-disk 8KB heap slotted pages, Shared Buffers clock-sweep eviction, tuple xmin/xmax visibility and HOT updates, Write-Ahead Logging recovery, Autovacuum freeze mechanics, and bloat compaction.",
        "concepts": [
            ("12.2.1", "Physical Storage Internals: 8KB Slotted Pages, CTID, FSM/VM Maps & Shared Buffers",
             "Anatomy of an 8KB PostgreSQL page (PageHeaderData, line pointers, tuple heap), (block, offset) ctid addressing, TOAST >2KB out-of-line storage, and Shared Buffers clock-sweep eviction.",
             "https://www.youtube.com/watch?v=8-2yv4z0VZc", "00:00", "CMU Database Group", "https://www.postgresql.org/docs/current/storage-page-layout.html"),
            ("12.2.2", "Multi-Version Concurrency Control (MVCC): xmin/xmax Headers, Snapshots & HOT Updates",
             "Non-blocking readers and writers via copy-on-write tuple versions stamped with xmin/xmax transaction IDs, Heap-Only Tuple (HOT) same-page updates, and Snapshot isolation visibility rules.",
             "https://www.youtube.com/watch?v=Q56kljmIN14", "00:00", "Hussein Nasser", "https://www.postgresql.org/docs/current/mvcc.html"),
            ("12.2.3", "Write-Ahead Logging (WAL): ARIES Steal/No-Force, Checkpoints, Full-Page Writes & LSNs",
             "Sequential WAL persistence before dirty pages flush, 64-bit Log Sequence Numbers (LSN), torn-page protection via full_page_writes, checkpoint spreading, and crash REDO recovery.",
             "https://www.youtube.com/watch?v=XiH2LzjgWV4", "00:00", "New Horizons Bulgaria", "https://www.postgresql.org/docs/current/wal-intro.html"),
            ("12.2.4", "VACUUM & Autovacuum Internals: Dead Tuple Bloat, Visibility Map & XID Freeze",
             "Reclaiming dead tuples without table locks, setting Visibility Map all-visible bits for Index-Only Scans, per-table autovacuum scale tuning, and preventing 32-bit XID wraparound shutdown.",
             "https://www.youtube.com/watch?v=GsXIIMttPmI", "00:00", "AWS Events", "https://www.postgresql.org/docs/current/routine-vacuuming.html"),
            ("12.2.5", "Table & Index Bloat, pg_repack Online Compaction, Fillfactor & Subtransaction Traps",
             "Compacting bloated tables without VACUUM FULL exclusive locks via pg_repack, reserving free page space via fillfactor=70-80 for HOT updates, and avoiding >64 SAVEPOINT pg_subtrans stalls.",
             "https://www.youtube.com/watch?v=zR2pHXwWiog", "00:00", "Prateek Goel | GrowAsEngineers", "https://reorg.github.io/pg_repack/"),
        ],
    },
    {
        "num": "12.3",
        "title": "Concurrency Control, Locking & Zero-Downtime Migrations",
        "desc": "ACID isolation anomalies and SSI, PostgreSQL's 8-mode table/row lock conflict matrix, LWLocks and lock queue starvation, lock-safe zero-downtime DDL migrations, and transactional concurrency patterns.",
        "concepts": [
            ("12.3.1", "ACID Isolation Levels: Read Committed, Repeatable Read (SI) & Serializable (SSI)",
             "Why Read Uncommitted maps to Read Committed, per-statement vs per-transaction snapshots, write-skew anomalies, and Serializable Snapshot Isolation (SSI) SIREAD predicate tracking.",
             "https://www.youtube.com/watch?v=Mkz6mmt0sWc", "00:00", "Sri Tech Labs", "https://www.postgresql.org/docs/current/transaction-iso.html"),
            ("12.3.2", "PostgreSQL Lock Hierarchy: 8-Mode Table Locks, Row Locks (SKIP LOCKED) & Deadlocks",
             "The 8-level table lock compatibility matrix, row-level FOR UPDATE / FOR NO KEY UPDATE / SKIP LOCKED patterns, MultiXact IDs, and automatic cycle-detection deadlock victim rollback.",
             "https://www.youtube.com/watch?v=URwmzTeuHdk", "00:00", "Hussein Nasser", "https://www.postgresql.org/docs/current/explicit-locking.html"),
            ("12.3.3", "Lightweight Locks (LWLocks), Spinlocks, Lock Queue Starvation & pg_advisory_lock",
             "Internal shared-memory latches (ProcArrayLock, WALInsertLock), why a queued ACCESS EXCLUSIVE DDL request starves concurrent readers behind it, and application pg_advisory_lock.",
             "https://www.youtube.com/watch?v=UZUF76-w32U", "00:00", "JaneExplainsIT", "https://www.postgresql.org/docs/current/explicit-locking.html"),
            ("12.3.4", "Lock-Free Zero-Downtime DDL: lock_timeout, CONCURRENTLY, NOT VALID & Expand-Contract",
             "Preventing migration outages using SET lock_timeout, CREATE INDEX CONCURRENTLY two-phase scans, NOT VALID constraints with VALIDATE CONSTRAINT, and Expand-Contract rollouts.",
             "https://www.youtube.com/watch?v=-1aO6UznfI0", "00:00", "Xata", "https://www.postgresql.org/docs/current/sql-createindex.html"),
            ("12.3.5", "Transactional App Patterns: Optimistic Versioning, ON CONFLICT Upserts & Outbox Pattern",
             "Implementing atomic idempotency keys via INSERT ... ON CONFLICT DO NOTHING, optimistic row versioning (WHERE version = $1), and reliable Transactional Outbox event tables.",
             "https://www.youtube.com/watch?v=3unOa-OwOm8", "00:00", "Michael Olech Coding", "https://www.postgresql.org/docs/current/sql-insert.html"),
        ],
    },
    {
        "num": "12.4",
        "title": "Indexing Engines: B-Tree, GIN, GiST, BRIN & Full-Text Search",
        "desc": "Lehman-Yao B-Tree mechanics and covering indexes, specialized GIN/GiST/BRIN structures, partial and expression indexes, native full-text search with pg_trgm, and index bloat maintenance.",
        "concepts": [
            ("12.4.1", "B-Tree Index Internals: Lehman-Yao B-Trees, Composite Order, INCLUDE & Index-Only Scans",
             "Balanced high-fanout page splitting with sibling pointers, leftmost prefix selectivity, deduplication, INCLUDE non-key covering payloads, and Visibility Map Index-Only Scans.",
             "https://www.youtube.com/watch?v=a1Z40OC553Y", "00:00", "Hussein Nasser", "https://www.postgresql.org/docs/current/indexes-types.html"),
            ("12.4.2", "Specialized Index Engines: GIN, GiST (R-Tree/PostGIS), SP-GiST, BRIN & Hash",
             "Matching workload to index engine: GIN inverted posting lists, GiST lossy bounding boxes for ranges/PostGIS, 100x-smaller BRIN min/max summaries on append-only logs, and Hash equality.",
             "https://www.youtube.com/watch?v=8s35iHLGHww", "00:00", "JaneExplainsIT", "https://www.postgresql.org/docs/current/indexes-types.html"),
            ("12.4.3", "Partial Indexes, Expression Indexes & Filtered Uniqueness (WHERE deleted_at IS NULL)",
             "Shrinking index size and write overhead by 90% using partial WHERE predicates (active queues, soft-deletes) and indexing normalized functional expressions like lower(email).",
             "https://www.youtube.com/watch?v=zdTIrw38YpU", "00:00", "Prateek Goel | GrowAsEngineers", "https://www.postgresql.org/docs/current/indexes-partial.html"),
            ("12.4.4", "Full-Text Search Engine: tsvector, tsquery, GIN fastupdate, pg_trgm & Ranking",
             "Building multi-language stemmed search with generated tsvector columns, websearch_to_tsquery, GIN fastupdate pending-list tuning, ts_rank, and pg_trgm fuzzy ILIKE acceleration.",
             "https://www.youtube.com/watch?v=yA5spX5FWB4", "00:00", "Hands On Course Demo", "https://www.postgresql.org/docs/current/textsearch.html"),
            ("12.4.5", "Index Maintenance & Bloat Forensics: Unused Index Pruning & REINDEX CONCURRENTLY",
             "Measuring write amplification from redundant indexes via pg_stat_user_indexes (idx_scan = 0), invalid index cleanup after failed builds, and online rebuilding via REINDEX CONCURRENTLY.",
             "https://www.youtube.com/watch?v=meOrOHUsvh8", "00:00", "Refactorian", "https://www.postgresql.org/docs/current/sql-reindex.html"),
        ],
    },
    {
        "num": "12.5",
        "title": "Query Lifecycle, Cost-Based Optimizer & EXPLAIN Forensics",
        "desc": "Cost-Based Optimizer histograms and extended statistics, EXPLAIN (ANALYZE, BUFFERS) diagnostics, Nested Loop vs Hash vs Merge joins, lateral/window execution, and parallel query workers.",
        "concepts": [
            ("12.5.1", "Query Lifecycle & Cost-Based Optimizer: Parser, Rewriter, pg_statistic & CREATE STATISTICS",
             "SQL parse trees, view/rule rewriting, ANALYZE sampling into pg_statistic (MCVs, histograms), fixing correlated column misestimates via CREATE STATISTICS (dependencies, ndistinct), and GEQO.",
             "https://www.youtube.com/watch?v=wLpcVM9qxV0", "00:00", "Microsoft Developer", "https://www.postgresql.org/docs/current/planner-optimizer.html"),
            ("12.5.2", "Mastering EXPLAIN (ANALYZE, BUFFERS): Scan Types, Shared Hit/Read & Row Misestimates",
             "Reading actual vs estimated row ratios, shared hit/read/dirtied/written buffers, temp disk spills, Seq Scan vs Bitmap Heap Scan, and why filter loops expose hidden N+1 latency.",
             "https://www.youtube.com/watch?v=GmX8tjT7UcQ", "00:00", "InterviewBuddies", "https://www.postgresql.org/docs/current/using-explain.html"),
            ("12.5.3", "Join Execution Algorithms: Nested Loop, Hash Join (work_mem Batches) & Merge Join",
             "Choosing O(N*M) index Nested Loop for selective small outer sets, Hash Join (and multi-batch disk spill hazards when exceeding work_mem), and pre-sorted Merge Join for large datasets.",
             "https://www.youtube.com/watch?v=pJWCwfv983Q", "00:00", "The Magic of SQL", "https://www.postgresql.org/docs/current/planner-optimizer.html"),
            ("12.5.4", "Advanced SQL Execution: CTE Inlining, LATERAL Joins, Window Functions & GROUPING SETS",
             "PostgreSQL 12+ automatic CTE inlining vs AS MATERIALIZED fences, correlated top-N-per-group LATERAL subqueries, window frame evaluation, and multi-dimensional ROLLUP/CUBE.",
             "https://www.youtube.com/watch?v=Wu4ZNBlY5HY", "00:00", "Hasu Tube", "https://www.postgresql.org/docs/current/queries-with.html"),
            ("12.5.5", "Prepared Statements, Plan Caching (Generic vs Custom Plans) & Parallel Query Workers",
             "How Postgres switches from custom plans to a 6th generic plan (plan_cache_mode), inspecting slow queries via auto_explain, and scaling scans/joins across max_parallel_workers_per_gather.",
             "https://www.youtube.com/watch?v=ccEaTwwXlx0", "00:00", "PostgreSQL Europe", "https://www.postgresql.org/docs/current/parallel-query.html"),
        ],
    },
    {
        "num": "12.6",
        "title": "Replication, CDC & High Availability Architecture",
        "desc": "Physical WAL streaming and replication slots, logical pgoutput CDC and Debezium pipelines, Patroni + etcd leader lease consensus, and CloudNativePG Kubernetes operators.",
        "concepts": [
            ("12.6.1", "Physical Streaming Replication: WAL Sender/Receiver, Replication Slots & Sync vs Async",
             "Byte-for-byte WAL streaming via walsender/walreceiver, bounding slot WAL retention via max_slot_wal_keep_size, and synchronous_commit levels (off, local, remote_write, on, remote_apply).",
             "https://www.youtube.com/watch?v=9aFu7APZQmY", "00:00", "Hussein Nasser", "https://www.postgresql.org/docs/current/warm-standby.html"),
            ("12.6.2", "Logical Replication Internals: pgoutput Decoding, Publications/Subscriptions & Upgrades",
             "Decoding wal_level=logical records into row-level tuple streams, selective table/column Publications & Subscriptions, replica identity FULL/INDEX, and conflict handling.",
             "https://www.youtube.com/watch?v=OvSzLjkMmQo", "00:00", "Code with Lucian", "https://www.postgresql.org/docs/current/logical-replication.html"),
            ("12.6.3", "Change Data Capture (CDC): Debezium WAL Mining, Slot Lag & PG 17 Failover Slots",
             "Streaming Postgres tables into Kafka via Debezium pgoutput, keeping replication slots advancing on idle DBs with heartbeat queries, and preserving logical slots across failover (PG 17+).",
             "https://www.youtube.com/watch?v=9yP_75OBWis", "00:00", "BI Insights Inc", "https://debezium.io/documentation/reference/stable/connectors/postgresql.html"),
            ("12.6.4", "High Availability Consensus: Patroni + etcd Leader Leases, Watchdog Fencing & HAProxy",
             "Orchestrating automated failover in Patroni backed by etcd/Consul Raft consensus, Linux softdog/STONITH fencing to prevent split-brain writes, and HAProxy read/write routing.",
             "https://www.youtube.com/watch?v=RHwglGf_z40", "00:00", "Techno Tim", "https://patroni.readthedocs.io/en/latest/"),
            ("12.6.5", "Kubernetes-Native PostgreSQL: CloudNativePG (CNPG) Operator & Declarative Failover",
             "Running cloud-native Postgres directly via CloudNativePG Cluster CRDs without Patroni, PVC-backed rolling updates, primary-update self-healing, and Barman Cloud S3 archiving.",
             "https://www.youtube.com/watch?v=g59ki9z2SO8", "00:00", "Mischa van den Burg", "https://cloudnative-pg.io/documentation/current/"),
        ],
    },
    {
        "num": "12.7",
        "title": "Connection Pooling, Scaling & Distributed PostgreSQL",
        "desc": "PgBouncer transaction pooling, read-replica scaling and hot_standby_feedback, Citus horizontal sharding and FDWs, cloud serverless Postgres (Aurora/Neon), and distributed SQL trade-offs.",
        "concepts": [
            ("12.7.1", "Process-Per-Connection Limits & PgBouncer: Session, Transaction & Statement Pooling",
             "Why Postgres's process-per-connection model degrades past hundreds of active connections (ProcArray contention, RAM), sizing PgBouncer transaction pools, and prepared statement support.",
             "https://www.youtube.com/watch?v=nzX7yZRhRcU", "00:00", "Chirag Mahto", "https://www.pgbouncer.org/features.html"),
            ("12.7.2", "Read-Scaling Topologies: Read Replicas, Replication Lag & hot_standby_feedback",
             "Offloading read traffic safely across standbys, preventing read-your-own-writes staleness via LSN checks, and avoiding primary bloat vs query-cancel conflicts with hot_standby_feedback.",
             "https://www.youtube.com/watch?v=jVfqblDksRQ", "00:00", "Cybersecurity4all", "https://www.postgresql.org/docs/current/hot-standby.html"),
            ("12.7.3", "Horizontal Sharding: Citus Distributed Tables, Reference Tables & postgres_fdw",
             "Scaling past single-node write limits with Citus shard co-location, broadcasting small Reference tables for local joins, scatter-gather coordinator queries, and postgres_fdw federation.",
             "https://www.youtube.com/watch?v=Fcb9bJnA9_c", "00:00", "Jordan has no life", "https://docs.citusdata.com/en/stable/"),
            ("12.7.4", "Cloud-Native & Serverless Postgres: AWS Aurora Storage, Neon Branching & AlloyDB",
             "Decoupling compute from distributed log-structured storage in AWS Aurora, Neon's Pageserver + Safekeepers enabling scale-to-zero and instant copy-on-write DB branching, and AlloyDB.",
             "https://www.youtube.com/watch?v=gADuOgyVE64", "00:00", "The Data and AI Guy", "https://neon.tech/docs/introduction/architecture-overview"),
            ("12.7.5", "Multi-Master & Distributed SQL Trade-Offs: CockroachDB / YugabyteDB vs Native Postgres",
             "Comparing single-primary Postgres vertical/Citus scaling against Raft-replicated active-active distributed SQL engines (YugabyteDB, CockroachDB) on consensus write latency vs geo-resilience.",
             "https://www.youtube.com/watch?v=LCowYnqSdbo", "00:00", "Yugabyte", "https://www.postgresql.org/docs/current/high-availability.html"),
        ],
    },
    {
        "num": "12.8",
        "title": "Backup, Point-in-Time Recovery (PITR) & Disaster Recovery",
        "desc": "Physical vs logical backups, pgBackRest incremental WAL archiving, PITR recovery targets and timelines, zero-downtime pg_upgrade and logical major upgrades, and RPO/RTO snapshot math.",
        "concepts": [
            ("12.8.1", "Physical vs Logical Backups: pg_basebackup, Parallel pg_dump/pg_restore & Trade-Offs",
             "Why logical pg_dump snapshots do not scale to multi-TB RTO targets, using directory-format parallel pg_dump -Fd -j for selective schema restores, and physical pg_basebackup streaming.",
             "https://www.youtube.com/watch?v=tQkhbFl59wY", "00:00", "Prateek Goel | GrowAsEngineers", "https://www.postgresql.org/docs/current/backup.html"),
            ("12.8.2", "Enterprise PITR & Continuous WAL Archiving: pgBackRest Delta Restores & S3 Repos",
             "Streaming base backups and compressed archive_command WAL segments to S3/GCS via pgBackRest, executing fast differential/incremental backups, and delta-restoring corrupted nodes.",
             "https://www.youtube.com/watch?v=RkESdFnXo8I", "00:00", "mynoteoracledba", "https://pgbackrest.org/user-guide.html"),
            ("12.8.3", "Zero-Data-Loss DR Drills: Recovery Targets (time / lsn), Timelines & Automated Restore Tests",
             "Replaying WAL up to an exact pre-DROP timestamp via recovery_target_time, navigating Timeline ID forks after promotion, and automating continuous backup restore verification.",
             "https://www.youtube.com/watch?v=CFvT48l-G9M", "00:00", "Coded Intuition", "https://www.postgresql.org/docs/current/runtime-config-wal.html#RUNTIME-CONFIG-WAL-ARCHIVE-RECOVERY"),
            ("12.8.4", "Blue/Green Major Version Upgrades: pg_upgrade --link & Logical Replication Cutovers",
             "Minimizing downtime during major PostgreSQL upgrades using hardlink pg_upgrade --link (seconds) vs near-zero-downtime Logical Replication blue/green cutovers + sequence syncing.",
             "https://www.youtube.com/watch?v=nvmx84OZgXo", "00:00", "myDBA", "https://www.postgresql.org/docs/current/pgupgrade.html"),
            ("12.8.5", "Storage Snapshots vs WAL Streaming: EBS/ZFS Crash-Consistent Snapshots & RPO/RTO",
             "Taking atomic multi-volume EBS/ZFS snapshots safely (pg_backup_start/stop when spanning tablespaces), pairing snapshots with WAL archiving for seconds-level RPO, and cold-cache warm-up.",
             "https://www.youtube.com/watch?v=fVMIM3J25qg", "00:00", "GitBlamed", "https://www.postgresql.org/docs/current/backup-file.html"),
        ],
    },
    {
        "num": "12.9",
        "title": "Database Security, Multi-Tenancy & Compliance",
        "desc": "pg_hba.conf SCRAM-SHA-256 and TLS/mTLS auth, least-privilege roles and SECURITY DEFINER hardening, Row-Level Security multi-tenancy, pgaudit/pgcrypto/masking, and SQL injection defense.",
        "concepts": [
            ("12.9.1", "Authentication & Transport: pg_hba.conf, SCRAM-SHA-256, TLS 1.3 mTLS & IAM/OIDC",
             "Securing host-based authentication rules, migrating legacy MD5 hashes to SCRAM-SHA-256 salted challenge-response, enforcing verify-full TLS/mTLS certificates, and cloud IAM tokens.",
             "https://www.youtube.com/watch?v=dNz336v5mUQ", "00:00", "MoolaVidya Gurukulam", "https://www.postgresql.org/docs/current/auth-pg-hba-conf.html"),
            ("12.9.2", "Least-Privilege RBAC & Schema Ownership: Roles, Default Privileges & SECURITY DEFINER",
             "Separating migration-owner roles from narrow read/write app roles, locking down PG 15+ public schema CREATE grants, ALTER DEFAULT PRIVILEGES, and search_path pinning on SECURITY DEFINER.",
             "https://www.youtube.com/watch?v=mtPM3iZFE04", "00:00", "Microsoft Developer", "https://www.postgresql.org/docs/current/user-manag.html"),
            ("12.9.3", "Row-Level Security (RLS) Multi-Tenancy: USING / WITH CHECK, BYPASSRLS & Index Tuning",
             "Enforcing database-level tenant isolation with ALTER TABLE ... ENABLE ROW LEVEL SECURITY, session GUC policies (current_setting('app.tenant_id')), and composite tenant_id indexes.",
             "https://www.youtube.com/watch?v=vZT1Qx2xUCo", "00:00", "Microsoft Developer", "https://www.postgresql.org/docs/current/ddl-rowsecurity.html"),
            ("12.9.4", "Auditing, Encryption & Compliance: pgaudit, pgcrypto, KMS & Dynamic PII Masking",
             "Recording granular DDL/DML audit trails via pgaudit, envelope KMS storage encryption vs column pgcrypto, and anonymizing/masking production snapshots for staging environments.",
             "https://www.youtube.com/watch?v=h3BJd77iC5c", "00:00", "AWS Events", "https://www.postgresql.org/docs/current/pgcrypto.html"),
            ("12.9.5", "SQL Injection Defense, Role Connection Caps & Extension Supply-Chain Hardening",
             "Enforcing protocol-level bind parameters over string interpolation, bounding per-role connection/statement_timeout quotas, and restricting trusted extensions in multi-tenant environments.",
             "https://www.youtube.com/watch?v=pnYSSPQ6f1g", "00:00", "Elsamag Data | SQL, Power BI, PMO & Cyber", "https://www.postgresql.org/docs/current/sql-prepare.html"),
        ],
    },
    {
        "num": "12.10",
        "title": "Observability, Performance Diagnostics & Kernel Tuning",
        "desc": "pg_stat_statements and pg_stat_io telemetry, wait-event and blocking-tree forensics, memory and optimizer tuning, Linux HugePages/io_uring I/O tuning, and pgbench/Prometheus profiling.",
        "concepts": [
            ("12.10.1", "Query Telemetry: pg_stat_statements, pg_stat_io (PG 16+), Total Time & Cache Hit Ratio",
             "Hunting top CPU/I/O regressions by total_exec_time, mean/stddev latency, and shared_blks_read in pg_stat_statements alongside backend I/O counters in pg_stat_io.",
             "https://www.youtube.com/watch?v=U8UGTyJp-K4", "00:00", "pganalyze", "https://www.postgresql.org/docs/current/pgstatstatements.html"),
            ("12.10.2", "Wait-Event & Contention Diagnostics: pg_stat_activity, LWLock/IO Stalls & Blocking Trees",
             "Diagnosing real-time lock pileups and CPU/I/O saturation via pg_stat_activity wait_event_type/wait_event, pg_blocking_pids(), and long-running transaction detection.",
             "https://www.youtube.com/watch?v=1wltZ6EEEGc", "00:00", "ZaheerZK", "https://www.postgresql.org/docs/current/monitoring-stats.html"),
            ("12.10.3", "Memory & Optimizer Tuning: shared_buffers, work_mem, maintenance_work_mem & NVMe Costs",
             "Sizing shared_buffers (25% RAM) alongside OS page cache, bounding per-sort/hash work_mem against connection multipliers, effective_cache_size, and NVMe random_page_cost=1.1.",
             "https://www.youtube.com/watch?v=UMGaj8KJVmk", "00:00", "Postgres Conference", "https://www.postgresql.org/docs/current/runtime-config-resource.html"),
            ("12.10.4", "Linux Kernel, I/O & Storage Tuning: HugePages, vm.dirty_background_bytes, XFS & Async I/O",
             "Eliminating page-table TLB thrashing with Linux HugePages, smoothing checkpoint write spikes via vm.dirty_background_bytes, XFS/ext4 noatime mounts, and PG 18 Async I/O (io_uring).",
             "https://www.youtube.com/watch?v=pbgrioT2AjA", "00:00", "ItSlang", "https://www.postgresql.org/docs/current/kernel-resources.html"),
            ("12.10.5", "Continuous Profiling & Benchmarking: pgbench, pganalyze & Prometheus postgres_exporter",
             "Running reproducible TPC-B/custom workload benchmarks with pgbench (-c -j -T), scraping Prometheus postgres_exporter metrics, and correlating OS perf flamegraphs to SQL plans.",
             "https://www.youtube.com/watch?v=O0Xei_MRuYM", "00:00", "Tech on Target", "https://www.postgresql.org/docs/current/pgbench.html"),
        ],
    },
    {
        "num": "12.11",
        "title": "Production Database Architecture & Incident Runbooks",
        "desc": "SKIP LOCKED job queues, high-write COPY/UNNEST ingestion, connection storm and idle-in-transaction triage, XID wraparound and inactive slot rescue, and data corruption/amcheck recovery.",
        "concepts": [
            ("12.11.1", "Job Queues & Rate Limiters in Postgres: FOR UPDATE SKIP LOCKED & Advisory Locks",
             "Building transactional multi-worker job queues without external brokers using FOR UPDATE SKIP LOCKED, heartbeat visibility leases, and distributed locks via pg_try_advisory_xact_lock.",
             "https://www.youtube.com/watch?v=pPJIf8Vl2-o", "00:00", "Codeposito", "https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE"),
            ("12.11.2", "High-Write Ingestion & Time-Series Patterns: COPY, UNNEST Batching & Unlogged Tables",
             "Sustaining 100k+ rows/sec ingestion with binary COPY, multi-row UNNEST($1::text[], $2::int[]) batched prepared inserts, UNLOGGED staging tables, and partition drop retention.",
             "https://www.youtube.com/watch?v=qobveEdq9sw", "00:00", "pganalyze", "https://www.postgresql.org/docs/current/populate.html"),
            ("12.11.3", "Connection Storm, Lock-Queue Pileup & Idle-in-Transaction Triage Runbook",
             "Stopping cascading outages using idle_in_transaction_session_timeout, statement_timeout, PgBouncer pool queueing, and safely terminating blocking DDL/idle PIDs via pg_terminate_backend().",
             "https://www.youtube.com/watch?v=qFeiDfh3Dfw", "00:00", "The Insomniac Dev", "https://www.postgresql.org/docs/current/runtime-config-connection.html"),
            ("12.11.4", "XID Wraparound Emergency, Inactive Slot Disk-Full & Autovacuum Rescue Runbook",
             "Monitoring age(relfrozenxid) before 2B XID read-only lockouts, dropping orphaned replication slots choking pg_wal, and unblocking stuck Autovacuum workers via cost_limit tuning.",
             "https://www.youtube.com/watch?v=6byxVdMYsNU", "00:00", "Techtutorpro360", "https://www.postgresql.org/docs/current/routine-vacuuming.html#VACUUM-FOR-WRAPAROUND"),
            ("12.11.5", "Data Corruption, Checksums & Failover Playbook: pg_checksums, amcheck & Recovery",
             "Enabling data_checksums to catch silent bit-rot, validating B-Tree/heap structural integrity online with amcheck, isolating corrupted pages, and executing safe primary failover.",
             "https://www.youtube.com/watch?v=kNH94tmpUus", "00:00", "PostgreSQL Development Conference", "https://www.postgresql.org/docs/current/amcheck.html"),
        ],
    },
]

POSTGRES_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://www.postgresql.org/docs/current/" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">PostgreSQL Official Documentation</span><span class="res-source">PostgreSQL</span></a>
        <a class="res-link" href="https://www.interdb.jp/pg/" target="_blank" rel="noopener"><span class="res-icon">🔬</span><span class="res-title">The Internals of PostgreSQL (Hironobu Suzuki)</span><span class="res-source">InterDB</span></a>
        <a class="res-link" href="https://use-the-index-luke.com/" target="_blank" rel="noopener"><span class="res-icon">⚡</span><span class="res-title">Use The Index, Luke (SQL Indexing Guide)</span><span class="res-source">Markus Winand</span></a>
        <a class="res-link" href="https://15445.courses.cs.cmu.edu/" target="_blank" rel="noopener"><span class="res-icon">🎓</span><span class="res-title">CMU 15-445: Database Systems Internals</span><span class="res-source">Andy Pavlo / CMU</span></a>
        <a class="res-link" href="https://www.pgbouncer.org/features.html" target="_blank" rel="noopener"><span class="res-icon">🔌</span><span class="res-title">PgBouncer Connection Pooling Reference</span><span class="res-source">PgBouncer</span></a>
        <a class="res-link" href="https://pgbackrest.org/user-guide.html" target="_blank" rel="noopener"><span class="res-icon">💾</span><span class="res-title">pgBackRest Enterprise Backup &amp; PITR Guide</span><span class="res-source">pgBackRest</span></a>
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


def update_section_12(sec12_text, standalone=False):
    sec12_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec12_text,
        count=1
    )
    if standalone:
        sec12_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec12_new,
            count=1
        )
    else:
        if 'href="tech_postgres.html"' not in sec12_new:
            sec12_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_postgres.html">Dedicated Masterclass ↗</a>',
                sec12_new,
                count=1
            )
    sec12_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec12_new,
        count=1
    )
    sec12_new = re.sub(
        r'<div class="pct-text" data-pp-text="12">[^<]+</div>',
        '<div class="pct-text" data-pp-text="12">0 / 55</div>',
        sec12_new,
        count=1
    )
    sec12_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Database Engineering &amp; PostgreSQL Internals: partitioning &amp; JSONB/UUIDv7/PostGIS/pgvector, 8KB slotted pages, MVCC &amp; HOT updates, WAL &amp; Autovacuum/pg_repack, 8-mode locking &amp; SSI, zero-downtime CONCURRENTLY/Expand-Contract DDL, B-Tree/GIN/GiST/BRIN/partial/FTS indexes, CBO histograms &amp; EXPLAIN (ANALYZE, BUFFERS), Physical/Logical CDC, Patroni &amp; CloudNativePG, PgBouncer/Citus/Aurora/Neon, pgBackRest PITR, SCRAM/RLS/pgaudit, pg_stat_statements/io_uring, and SKIP LOCKED/XID wraparound/amcheck runbooks.</div>
    <div class="row"><b>Core Focus:</b> Tuple xmin/xmax visibility &amp; HOT updates, ARIES WAL crash recovery, lock-free CONCURRENTLY migrations, Lehman-Yao B-Trees &amp; specialized GIN/GiST/BRIN indexes, CBO cardinality statistics, Patroni/CNPG HA, PgBouncer pooling, PITR &amp; kernel HugePages/io_uring tuning.</div>
    <div class="row"><b>Production Trade-offs:</b> Index write amplification vs read latency, synchronous_commit durability vs tail latency, transaction pooling vs prepared statements, Autovacuum I/O budget vs bloat, and single-primary/Citus scaling vs distributed Raft SQL.</div>
  </div>
''',
        sec12_new,
        count=1
    )
    sec12_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        POSTGRES_RESOURCES_HTML + '\n',
        sec12_new,
        count=1
    )
    subs_html = render_subsections_html(POSTGRES_SUBSECTIONS)
    sub_start = sec12_new.find('<div class="subsection">')
    sub_end = sec12_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-12")
    return sec12_new[:sub_start] + subs_html + '\n' + sec12_new[sub_end:]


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


def expand_tech_postgres():
    p = os.path.join(ROOT, 'tech_postgres.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Database Engineering &amp; Internals &middot; Masterclass 09 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Deep PostgreSQL &amp; database engineering: partitioning &amp; JSONB/UUIDv7/PostGIS/pgvector, 8KB slotted pages, MVCC &amp; HOT updates, WAL &amp; Autovacuum/pg_repack, locking &amp; SSI, zero-downtime DDL, B-Tree/GIN/GiST/BRIN/partial/FTS indexes, CBO &amp; EXPLAIN, Physical/Logical CDC, Patroni/CNPG HA, PgBouncer/Citus/Aurora/Neon, PITR, SCRAM/RLS/pgaudit, io_uring tuning &amp; incident runbooks.</p>',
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

    sec12_match = re.search(r'(<section class="section domain-section"[^>]*id="section-12"[\s\S]*?</section>)', html)
    if not sec12_match:
        raise ValueError("Could not find section-12 in tech_postgres.html")

    sec12_text = sec12_match.group(1)
    sec12_new = update_section_12(sec12_text, standalone=True)
    html = html.replace(sec12_text, sec12_new, 1)

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_postgres.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-postgres in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-postgres"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-postgres in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Slotted 8KB pages, MVCC/HOT, WAL &amp; Autovacuum/pg_repack, Locking/SSI, Zero-Downtime DDL, B-Tree/GIN/GiST/BRIN/FTS, EXPLAIN CBO, Patroni/CNPG, PgBouncer/Citus/Neon, PITR, RLS &amp; io_uring tuning.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">MVCC, WAL, Locking, Indexes, Patroni &amp; PITR</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-postgres in all_tech.html")

    # 2. Update Section 12 (PostgreSQL) inside all_tech.html
    sec12_match = re.search(r'(<section class="section domain-section"[^>]*id="section-12"[\s\S]*?</section>)', html)
    if not sec12_match:
        raise ValueError("Could not find section-12 in all_tech.html")
    sec12_text = sec12_match.group(1)
    sec12_new = update_section_12(sec12_text, standalone=False)
    html = html.replace(sec12_text, sec12_new, 1)
    print("Updated section-12 in all_tech.html")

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
    expand_tech_postgres()
    expand_all_tech()
    print("Finished expanding PostgreSQL & Database Engineering Masterclass!")
