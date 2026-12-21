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


# 55 Concepts across 11 Subsections (13.1.1 to 13.11.5)
REDIS_SUBSECTIONS = [
    {
        "num": "13.1",
        "title": "Redis Architecture, Event Loop, Protocol & Memory Model",
        "desc": "How Redis and Valkey achieve sub-millisecond tail latencies via single-threaded epoll/kqueue multiplexing, pipelined RESP2/RESP3 framing, jemalloc layout, fork Copy-on-Write, and lazy/active key expiration.",
        "concepts": [
            ("13.1.1", "Single-Threaded Event Loop & I/O Multiplexing (epoll/kqueue, aeEventLoop & I/O Threads)",
             "Why a single command-execution thread eliminates lock contention, how aeEventLoop polls thousands of non-blocking sockets via epoll/kqueue, and Redis 6+ multi-threaded socket I/O.",
             "https://www.youtube.com/watch?v=No8JvCwR5P8", "00:00", "Yatharth Verma", "https://redis.io/docs/latest/develop/get-started/data-store/"),
            ("13.1.2", "RESP2 & RESP3 Wire Protocol, Command Pipelining & RTT Elimination",
             "Length-prefixed RESP2 vs RESP3 push/map/attribute framing, batching commands into a single TCP write with pipelining, and eliminating round-trip network bottlenecks.",
             "https://www.youtube.com/watch?v=cNUC4qXZ_A8", "00:00", "PingToPrompt", "https://redis.io/docs/latest/develop/reference/protocol-spec/"),
            ("13.1.3", "Memory Allocator Internals (jemalloc), Fragmentation Ratio, redisObject & Listpack",
             "16-byte redisObject headers, jemalloc arena allocation, diagnosing mem_fragmentation_ratio > 1.5 vs < 1.0 swap risk, and compact listpack encodings for small structures.",
             "https://www.youtube.com/watch?v=h30k7YixrMo", "00:00", "Arpit Bhayani", "https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/memory-optimization/"),
            ("13.1.4", "Valkey, Redis Licensing Evolution & Fork Copy-on-Write (COW) Memory Overhead",
             "Open-source Linux Foundation Valkey 8+ evolution, multi-threaded I/O improvements, and why BGSAVE/BGREWRITEAOF fork() can double RAM under write churn via 4KB OS Copy-on-Write.",
             "https://www.youtube.com/watch?v=wWTjxLcMVsg", "00:00", "Anton Putra", "https://valkey.io/topics/"),
            ("13.1.5", "Key Expiration Internals: Lazy Expiration, Active Probabilistic Sampling & TTL Overhead",
             "How Redis expires millions of TTL keys without scanning the whole dict: lazy check-on-access paired with adaptive 10Hz 20-key random sampling loops.",
             "https://www.youtube.com/watch?v=h8BTnfnpZxk", "00:00", "Harun R.", "https://redis.io/docs/latest/commands/expire/"),
        ],
    },
    {
        "num": "13.2",
        "title": "Core In-Memory Data Structures & Encoding Internals",
        "desc": "Internal C representations, memory-compact encodings (SDS, listpack, quicklist, intset, skiplist), and Big-O guarantees across Strings, Hashes, Lists, Sets, and Sorted Sets.",
        "concepts": [
            ("13.2.1", "Strings (SDS Dynamic Strings), Atomic Counters (INCR/DECR) & Bitfields (SETBIT/BITFIELD)",
             "Why Simple Dynamic Strings store O(1) length and pre-allocate free space unlike C strings, binary-safe 512MB payloads, atomic counters, and dense DAU tracking via Bitmaps.",
             "https://www.youtube.com/watch?v=vg71BKWJQdw", "00:00", "Concept && Coding - by Shrayansh", "https://redis.io/docs/latest/develop/data-types/strings/"),
            ("13.2.2", "Hashes (listpack vs hashtable), Hash Field Expiration (HEXPIRE) & Object Compression",
             "Packing object fields efficiently with listpack thresholds, per-field TTL expiration with HEXPIRE (Redis 7.4+), and cutting key-metadata RAM overhead on millions of small objects.",
             "https://www.youtube.com/watch?v=U5NTQqRsBL8", "00:00", "PingToPrompt", "https://redis.io/docs/latest/commands/hexpire/"),
            ("13.2.3", "Lists (quicklist), Blocking Queues (BLPOP/BLMOVE) & Bounded Ring Buffers (LTRIM)",
             "Doubly-linked quicklists of compressed listpack nodes for O(1) LPUSH/RPOP queues, blocking worker consumers via BLPOP/BLMOVE, and capped activity feeds using LTRIM.",
             "https://www.youtube.com/watch?v=_jTTQyKpoHg", "00:00", "PingToPrompt", "https://redis.io/docs/latest/develop/data-types/lists/"),
            ("13.2.4", "Sets (intset vs hashtable) & Set Algebra (SINTER, SINTERCARD, SUNION, SDIFF)",
             "Compact sorted integer arrays (intset) promoting cleanly to hash tables, O(1) membership checks, and bounded cardinality intersections via SINTERCARD LIMIT.",
             "https://www.youtube.com/watch?v=PKdCppSNTGQ", "00:00", "Redis", "https://redis.io/docs/latest/develop/data-types/sets/"),
            ("13.2.5", "Sorted Sets (ZSET: Dual dict + skiplist O(log N)), Leaderboards & Lex Ranges",
             "Pairing a hash table (O(1) score lookup) with a probabilistic skiplist (O(log N) range queries) to power real-time leaderboards, delayed job queues, and ZRANGEBYLEX autocomplete.",
             "https://www.youtube.com/watch?v=MUKlxdBQZ7g", "00:00", "Redis", "https://redis.io/docs/latest/develop/data-types/sorted-sets/"),
        ],
    },
    {
        "num": "13.3",
        "title": "Probabilistic, Geospatial, Vector & Streaming Data Engines",
        "desc": "Persistent Redis Streams with consumer groups, fixed-12KB HyperLogLog cardinality, Bloom/Cuckoo/CMS probabilistic filters, Geohash proximity search, and HNSW Vector Search for AI.",
        "concepts": [
            ("13.3.1", "Redis Streams Internals: Radix Trees, Consumer Groups (XREADGROUP), PEL & XAUTOCLAIM",
             "Append-only message logs backed by radix trees + listpacks, parallel Consumer Groups tracking Pending Entries Lists (PEL), XACK commits, and dead-worker recovery via XAUTOCLAIM.",
             "https://www.youtube.com/watch?v=ACjZ_JlSc0Y", "00:00", "Runtime Atlas", "https://redis.io/docs/latest/develop/data-types/streams/"),
            ("13.3.2", "HyperLogLog (12KB Sparse/Dense Registers) & Cardinality Estimation at Scale",
             "Estimating billions of unique visitors in a fixed 12KB HyperLogLog with <0.81% standard error, PFADD/PFCOUNT/PFMERGE unions, and sparse-to-dense promotion.",
             "https://www.youtube.com/watch?v=MunL8nnwscQ", "00:00", "Redis", "https://redis.io/docs/latest/develop/data-types/probabilistic/hyperloglogs/"),
            ("13.3.3", "Probabilistic Filters: Bloom Filters, Cuckoo Filters, Count-Min Sketch & Top-K",
             "Sub-linear membership checks with zero false negatives (Bloom vs deletable Cuckoo filters), heavy-hitter frequency tracking via Count-Min Sketch, and Top-K streaming.",
             "https://www.youtube.com/watch?v=Z9_wrhdbSC4", "00:00", "Redis", "https://redis.io/docs/latest/develop/data-types/probabilistic/cuckoo-filter/"),
            ("13.3.4", "Geospatial Indexing: 52-Bit Geohash on Sorted Sets & GEOSEARCH Bounding Boxes",
             "Encoding latitude/longitude pairs into 52-bit interleaved Geohash scores inside a ZSET to run sub-millisecond radius and bounding-box GEOSEARCH proximity queries.",
             "https://www.youtube.com/watch?v=rAi1h7dltCk", "00:00", "Arpit Bhayani", "https://redis.io/docs/latest/develop/data-types/geospatial/"),
            ("13.3.5", "Redis Query Engine & Vector Search: JSON Documents, HNSW ANN & Hybrid RAG",
             "Indexing JSON/Hash fields with secondary inverted indexes and HNSW/FLAT vector graphs for sub-millisecond filtered similarity search, semantic caching, and agent RAG memory.",
             "https://www.youtube.com/watch?v=fKq4bwJyF4I", "00:00", "LazyOps", "https://redis.io/docs/latest/develop/ai/"),
        ],
    },
    {
        "num": "13.4",
        "title": "Caching Topologies, Eviction Policies & Consistency Patterns",
        "desc": "Read/write caching topologies, approximated LRU/LFU eviction internals, penetration/avalanche/stampede storms, XFetch/singleflight/CDC defenses, and RESP3 multi-tier L1+L2 caching.",
        "concepts": [
            ("13.4.1", "Caching Topologies: Cache-Aside (Lazy), Read-Through, Write-Through & Write-Behind",
             "Comparing app-managed Cache-Aside against Read-Through providers, synchronous Write-Through durability, asynchronous Write-Behind batching, and stale read-write races.",
             "https://www.youtube.com/watch?v=V1oGVbxD8mk", "00:00", "CodeLucky", "https://redis.io/docs/latest/develop/use-cases/"),
            ("13.4.2", "Eviction Policies & Memory Pressure: Approximated allkeys-lru, allkeys-lfu & volatile-ttl",
             "Avoiding global LRU linked-list overhead with randomized N-key sampling (maxmemory-samples), 24-bit Morris counter logarithmic LFU decay, and noeviction OOM behavior.",
             "https://www.youtube.com/watch?v=72eZWhx4mDs", "00:00", "Java Techie", "https://redis.io/docs/latest/develop/reference/eviction/"),
            ("13.4.3", "Cache Failure Modes: Penetration, Avalanche (Jittered TTLs) & Stampede / Thundering Herd",
             "Distinguishing missing-key DB floods (Penetration), synchronized mass expiration storms (Avalanche), and hot-key expiry under heavy concurrency (Stampede).",
             "https://www.youtube.com/watch?v=HpvokZchYKY", "00:00", "TheNextGenFreak", "https://redis.io/docs/latest/develop/data-types/probabilistic/bloom-filter/"),
            ("13.4.4", "Stampede & Consistency Defenses: Singleflight Mutexes, XFetch & Debezium CDC Invalidation",
             "Coalescing duplicate origin fetches with singleflight / Redis locks, mathematical Probabilistic Early Expiration (XFetch), short-TTL null sentinels, and Debezium CDC invalidation.",
             "https://www.youtube.com/watch?v=WMH_zBio1Mo", "00:00", "SaaS RTO", "https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/"),
            ("13.4.5", "Multi-Tier Caching (L1 + L2) & Server-Assisted CLIENT TRACKING Invalidations",
             "Eliminating network hops with in-process L1 caches kept coherent via Redis RESP3 CLIENT TRACKING (Default vs Prefix BCAST) push invalidation messages.",
             "https://www.youtube.com/watch?v=ILxO68z0OmQ", "00:00", "Salvatore Sanfilippo", "https://redis.io/docs/latest/develop/clients/client-side-caching/"),
        ],
    },
    {
        "num": "13.5",
        "title": "Persistence Mechanics: RDB Snapshots, AOF & Recovery",
        "desc": "RDB snapshot forks vs Multi-Part AOF durability logs, fsync latency trade-offs, hybrid RDB-AOF preambles, diskless replica sync, and cache vs durable store engineering.",
        "concepts": [
            ("13.5.1", "RDB Snapshots (BGSAVE Fork), Copy-on-Write Memory Spikes & Fast Binary Restarts",
             "Point-in-time compact binary RDB dumps for rapid restarts, sizing spare RAM for fork COW page duplication, and configuring save thresholds without blocking clients.",
             "https://www.youtube.com/watch?v=mi7RNK-NFKI", "00:00", "TheNextGenFreak", "https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/"),
            ("13.5.2", "Append-Only File (AOF), Multi-Part AOF (Redis 7+) & Recovery Startup Precedence",
             "Command-logged durability with Redis 7+ Multi-Part AOF (base + incr + manifest files) eliminating rewrite memory duplication, and startup recovery loading order.",
             "https://www.youtube.com/watch?v=r5qsVg1KvuU", "00:00", "Coditioning", "https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/"),
            ("13.5.3", "AOF fsync Policies (always, everysec, no) & no-appendfsync-on-rewrite Latency",
             "Balancing tail latency vs RPO across always, everysec (up to 1s loss), and OS-flushed no, plus preventing background disk I/O contention during rewrites.",
             "https://www.youtube.com/watch?v=1pfvz24BAUs", "00:00", "Coding with Raphael De Lio", "https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/"),
            ("13.5.4", "Hybrid RDB-AOF Preamble (aof-use-rdb-preamble) & BGREWRITEAOF Compaction Triggers",
             "Combining fast RDB binary snapshots for historical state with appended AOF deltas inside one file via aof-use-rdb-preamble yes and auto-aof-rewrite-percentage.",
             "https://www.youtube.com/watch?v=D3JW_3srUmQ", "00:00", "TheNextGenFreak", "https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/"),
            ("13.5.5", "Diskless Replication (repl-diskless-sync) & Ephemeral Cache vs Durable Store Trade-Offs",
             "Streaming RDB snapshots directly over sockets to replicas without touching slow local disks via repl-diskless-sync, and deciding when pure-cache nodes should disable persistence.",
             "https://www.youtube.com/watch?v=esbRryo0Ty8", "00:00", "Redis", "https://redis.io/docs/latest/operate/oss_and_stack/management/replication/"),
        ],
    },
    {
        "num": "13.6",
        "title": "Replication, Redis Sentinel & High Availability",
        "desc": "PSYNC2 partial resync, WAIT/WAITAOF synchronous boundaries, Sentinel SDOWN/ODOWN quorum failover, split-brain write guards, and Active-Active CRDT geo-replication.",
        "concepts": [
            ("13.6.1", "Primary-Replica Streaming: PSYNC2 Replication IDs, Offsets & repl-backlog-size",
             "Asynchronous replication via circular repl_backlog_buffer, how PSYNC2 replication IDs + offsets avoid expensive full RDB resyncs after brief disconnects or promotions.",
             "https://www.youtube.com/watch?v=XAayp0d7-qc", "00:00", "How Systems Flow", "https://redis.io/docs/latest/operate/oss_and_stack/management/replication/"),
            ("13.6.2", "Synchronous Durability Boundaries: WAIT, WAITAOF & CAP Trade-Offs Under Async Sync",
             "Blocking until N replicas acknowledge commands (WAIT) or persist to AOF (WAITAOF), understanding why async replication still allows brief acked-write loss on sudden failover.",
             "https://www.youtube.com/watch?v=NiLZb28Yibc", "00:00", "LearnCoachAssistWatch", "https://redis.io/docs/latest/commands/wait/"),
            ("13.6.3", "Redis Sentinel Architecture: Gossip, SDOWN vs ODOWN Quorum Voting & Failover",
             "Deploying odd-numbered Sentinel quorums (3 or 5), Subjective Down (SDOWN) vs Objective Down (ODOWN) leader election, replica priority selection, and client discovery.",
             "https://www.youtube.com/watch?v=sbzz3KRZbPU", "00:00", "Prepare-sh", "https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/"),
            ("13.6.4", "Split-Brain Prevention: min-replicas-to-write, min-replicas-max-lag & Client Refresh",
             "Halting writes on isolated zombie primaries using min-replicas-to-write and min-replicas-max-lag, fencing stale connections via CLIENT PAUSE, and Sentinel topology refresh.",
             "https://www.youtube.com/watch?v=qSw8IynysMQ", "00:00", "ZaheerZK", "https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/"),
            ("13.6.5", "Active-Active Geo-Replication (CRDTs) vs Cross-Region Replicas & DR Failover",
             "Conflict-Free Replicated Data Types (CRDTs) merging concurrent multi-region writes cleanly vs active-passive cross-region read replicas and RPO/RTO failover drills.",
             "https://www.youtube.com/watch?v=LGm4wyWVXFc", "00:00", "Redis", "https://redis.io/docs/latest/operate/rs/databases/active-active/"),
        ],
    },
    {
        "num": "13.7",
        "title": "Redis Cluster & Horizontal Sharding Internals",
        "desc": "16,384 CRC16 hash slot sharding, {hash} tags for multi-key atomicity, live slot resharding MOVED/ASK redirects, cluster failover coverage, and scaling via Valkey 8 / consistent hashing.",
        "concepts": [
            ("13.7.1", "Redis Cluster Architecture: 16,384 Hash Slots (CRC16), Gossip Bus & Epochs",
             "Partitioning keyspace across 16,384 CRC16(key) mod 16384 slots, full-mesh cluster bus port (+10000) gossip heartbeats, configEpoch ordering, and shared-nothing scale.",
             "https://www.youtube.com/watch?v=0G5_w2lX02o", "00:00", "System Design Lab", "https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/"),
            ("13.7.2", "Hash Tags ({user:123}:profile), CROSSSLOT Constraints & Multi-Key Atomic Routing",
             "Preventing CROSSSLOT errors in MGET, pipelines, transactions, and Lua scripts by hashing only the substring inside {...} braces—while avoiding single-slot hot spots.",
             "https://www.youtube.com/watch?v=96stlyO4xL0", "00:00", "Amazon Web Services", "https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/"),
            ("13.7.3", "Live Slot Migration & Resharding: IMPORTING/MIGRATING States & MOVED vs ASK Redirects",
             "Distinguishing permanent MOVED topology updates from per-key ASKING redirects during online slot migration, and non-blocking MIGRATE pipelines.",
             "https://www.youtube.com/watch?v=fYmTraPsAYg", "00:00", "CS AI Think Tinker Learn", "https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/"),
            ("13.7.4", "Cluster Failover, Slot Coverage (cluster-require-full-coverage) & Replica Migration",
             "Automatic shard failover via Raft-like epoch voting, partial availability vs strict consistency with cluster-require-full-coverage no, and orphan replica auto-migration.",
             "https://www.youtube.com/watch?v=fQvThToLRYE", "00:00", "Sravan kumar Ganga", "https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/#redis-cluster-and-docker"),
            ("13.7.5", "Scaling Beyond Single-Cluster Limits: Consistent Hashing, Envoy Proxy & Valkey 8",
             "Comparing client-side Ketama consistent hashing for stateless caches against Redis Cluster, Envoy Redis proxy sharding, and Valkey 8 multi-core throughput scaling.",
             "https://www.youtube.com/watch?v=a8kZdpHNoKw", "00:00", "Learn AWS in 1 Minute", "https://valkey.io/topics/cluster-spec/"),
        ],
    },
    {
        "num": "13.8",
        "title": "Atomicity, Lua Scripting, Functions & Distributed Locking",
        "desc": "Optimistic WATCH/MULTI/EXEC pipelines, atomic Lua scripts, Redis 7 Functions (FCALL), SET NX PX locks with fencing tokens, and Redlock consensus analysis.",
        "concepts": [
            ("13.8.1", "Redis Transactions (MULTI/EXEC), Optimistic Concurrency (WATCH CAS) & No-Rollback",
             "Queuing commands atomically inside MULTI/EXEC, implementing Compare-And-Set optimistic locking with WATCH, and why Redis intentionally does not roll back runtime type errors.",
             "https://www.youtube.com/watch?v=zVMP1IuiZB4", "00:00", "Oddly Yogi", "https://redis.io/docs/latest/develop/interact/transactions/"),
            ("13.8.2", "Server-Side Atomicity: Lua Scripts (EVAL/EVALSHA) & Deterministic Execution Rules",
             "Running multi-step read-modify-write logic atomically in the single event loop via EVALSHA, deterministic script replication, and avoiding blocking Lua loops.",
             "https://www.youtube.com/watch?v=uptxcaf2s_4", "00:00", "DevMonk", "https://redis.io/docs/latest/develop/interact/programmability/eval-intro/"),
            ("13.8.3", "Redis 7 Functions (FUNCTION LOAD / FCALL): Persistent Libraries & Cluster Safety",
             "Replacing ephemeral Lua script caches with replicated, named Redis 7 Functions persisted in RDB/AOF, tagged with no-writes flags for read-replica execution.",
             "https://www.youtube.com/watch?v=XVi80Rq8sVY", "00:00", "PingToPrompt", "https://redis.io/docs/latest/develop/interact/programmability/functions-intro/"),
            ("13.8.4", "Distributed Locks: SET NX PX, Atomic Lua Unlock, Lease Watchdogs & Fencing Tokens",
             "Safe single-instance locks via SET key token NX PX ttl with atomic Lua compare-and-delete, Redisson lease watchdogs, and monotonic fencing tokens against GC stalls.",
             "https://www.youtube.com/watch?v=qY4MfWv01pI", "00:00", "ByteMonk", "https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/"),
            ("13.8.5", "Redlock Algorithm & Consensus Controversy (Kleppmann vs Antirez) vs Etcd Leases",
             "Quorum lock acquisition across N independent masters, Martin Kleppmann's clock-jump & GC-pause critique vs Antirez's rebuttal, and when to choose etcd/ZooKeeper for correctness.",
             "https://www.youtube.com/watch?v=3ALTVtrEHLk", "00:00", "Tapan kumar Barik", "https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/"),
        ],
    },
    {
        "num": "13.9",
        "title": "Messaging, Real-Time Patterns & Client Optimization",
        "desc": "Sharded Pub/Sub vs Streams, Lua Token Bucket and ZSET rate limiters, session stores and idempotency keys, multiplexed client connection tuning, and output buffer OOM protection.",
        "concepts": [
            ("13.9.1", "Classic Pub/Sub vs Sharded Pub/Sub (SPUBLISH) vs Streams & Keyspace Notifications",
             "Why classic Pub/Sub drops offline messages and broadcasts to every cluster node, Redis 7 Sharded Pub/Sub slot routing (SPUBLISH), and Keyspace Notification CPU cost.",
             "https://www.youtube.com/watch?v=61EOtB1vm8k", "00:00", "shubham.patel03", "https://redis.io/docs/latest/develop/interact/pubsub/"),
            ("13.9.2", "Distributed Rate Limiting: Sliding Window Log (ZSET), Token Bucket Lua & Counters",
             "Implementing exact Sliding Window Logs via ZREMRANGEBYSCORE/ZCARD, burst-tolerant Token Buckets in atomic Lua, and memory-lean Sliding Window Counters.",
             "https://www.youtube.com/watch?v=LPtQguD8_K0", "00:00", "Real STEM", "https://redis.io/glossary/rate-limiting/"),
            ("13.9.3", "Session Stores, Idempotency Keys, Distributed Semaphores & Job Deduplication",
             "Architecting stateless microservice sessions, atomic Stripe-style Idempotency-Key state machines, and Redis-backed semaphore/deduplication guards with TTL leases.",
             "https://www.youtube.com/watch?v=iyCOblvKlAA", "00:00", "Runtime Theory", "https://redis.io/solutions/session-management/"),
            ("13.9.4", "Client Pool Sizing, Pipelining vs Multiplexing (Lettuce / StackExchange / redis-py)",
             "Why thread-safe multiplexed single connections outperform oversized connection pools in Redis, isolating blocking BLPOP/WATCH connections, and socket timeout hygiene.",
             "https://www.youtube.com/watch?v=U6D1em5GeJY", "00:00", "ZaheerZK", "https://redis.io/docs/latest/develop/clients/"),
            ("13.9.5", "Output Buffer Limits (client-output-buffer-limit), Slow Subscribers & OOM Guards",
             "Preventing slow Pub/Sub subscribers or stalled replication streams from exhausting RAM using hard/soft client-output-buffer-limit thresholds and TCP backlog tuning.",
             "https://www.youtube.com/watch?v=oT9vWBwrhLw", "00:00", "Coded Soul", "https://redis.io/docs/latest/develop/reference/clients/"),
        ],
    },
    {
        "num": "13.10",
        "title": "Security, Multi-Tenancy & Managed Cloud Architectures",
        "desc": "Granular Redis ACLs, TLS 1.3 mTLS and PrivateLink network isolation, multi-tenant key namespacing, AWS ElastiCache/MemoryDB and Azure Managed Redis, and Kubernetes StatefulSets.",
        "concepts": [
            ("13.10.1", "Redis ACLs (ACL SETUSER): Command Categories, Key Patterns & Least Privilege",
             "Replacing shared requirepass with per-service ACL users, command categories (+@read, +@write, -@dangerous), key globs (~svc:*), and ACL log auditing.",
             "https://www.youtube.com/watch?v=57SgF5iht8Y", "00:00", "Redis", "https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/"),
            ("13.10.2", "Transport & Network Isolation: TLS 1.3 mTLS, Protected Mode & PrivateLink",
             "Securing in-transit traffic with TLS 1.3 and mutual client certificates (tls-auth-clients), disabling dangerous commands (FLUSHALL, DEBUG), and PrivateLink VPC isolation.",
             "https://www.youtube.com/watch?v=8NQ3zQoN-I8", "00:00", "Learn AWS in 1 Minute", "https://redis.io/docs/latest/operate/oss_and_stack/management/security/encryption/"),
            ("13.10.3", "Multi-Tenant Key Namespacing, Memory Accounting & Preventing Noisy Neighbors",
             "Enforcing tenant prefixes, tracking per-prefix RAM via MEMORY USAGE sampling, isolating high-churn workloads onto dedicated shards, and capping per-tenant payloads.",
             "https://www.youtube.com/watch?v=BNt7WLj6_qI", "00:00", "vlogize", "https://redis.io/docs/latest/operate/oss_and_stack/management/security/"),
            ("13.10.4", "Cloud Managed Caching: AWS ElastiCache / MemoryDB, Azure Managed Redis & Valkey",
             "Comparing ElastiCache for Valkey Serverless against multi-AZ durable transaction-logged Amazon MemoryDB, Azure Managed Redis, and GCP Memorystore Cluster.",
             "https://www.youtube.com/watch?v=tiiayyst64Y", "00:00", "AWS Developers", "https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/WhatIs.html"),
            ("13.10.5", "Kubernetes Redis/Valkey Operations: StatefulSets, Operators & PodDisruptionBudgets",
             "Deploying HA Redis/Valkey on Kubernetes with StatefulSet stable ordinal DNS, anti-affinity across AZs, graceful preStop Sentinel/Cluster demotion, and PDBs.",
             "https://www.youtube.com/watch?v=pBxsIa9foL4", "00:00", "LazyOps", "https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/"),
        ],
    },
    {
        "num": "13.11",
        "title": "Observability, Linux Kernel Tuning & Production Runbooks",
        "desc": "SLOWLOG and LATENCY DOCTOR forensics, big-key/hot-key and Prometheus metrics, Linux overcommit/THP/NUMA tuning, hot-key storm mitigation, and OOM/fork/split-brain incident runbooks.",
        "concepts": [
            ("13.11.1", "Latency Forensics: SLOWLOG GET, LATENCY DOCTOR & Non-Blocking SCAN / UNLINK",
             "Hunting O(N) event-loop blockers (KEYS *, HGETALL on massive hashes, DEL) with SLOWLOG GET and LATENCY DOCTOR, and replacing blocking deletes with async UNLINK.",
             "https://www.youtube.com/watch?v=HIrlMqbApv0", "00:00", "Nick Janetakis", "https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/latency/"),
            ("13.11.2", "Keyspace & Big-Key Analysis: --bigkeys, --hotkeys (LFU) & Prometheus redis_exporter",
             "Scanning memory hogs safely with --bigkeys/--memkeys, discovering hot keys via LFU --hotkeys, and alerting on cache hit ratio, evicted_keys, and connected_clients.",
             "https://www.youtube.com/watch?v=kLdTsHNZxAE", "00:00", "System Sketch", "https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/memory-optimization/"),
            ("13.11.3", "Linux Kernel Tuning: vm.overcommit_memory=1, Disabling THP, somaxconn & NUMA",
             "Preventing silent BGSAVE fork failures with vm.overcommit_memory=1, eliminating 2MB COW latency spikes by disabling Transparent Huge Pages (THP), and tuning somaxconn.",
             "https://www.youtube.com/watch?v=F4YOIM6X1eg", "00:00", "NodeZero CS & Systems", "https://redis.io/docs/latest/operate/oss_and_stack/management/admin/"),
            ("13.11.4", "Hot-Key & Big-Key Storm Runbook: Read-Replica Sharding, L1 Caching & Key Splitting",
             "Relieving single-shard CPU saturation from viral hot keys via in-process L1 caching, key suffix replication (hot:0..N), and decomposing megabyte big keys into chunks.",
             "https://www.youtube.com/watch?v=sjByJcs4FrM", "00:00", "AppKoder Solutions", "https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/latency/"),
            ("13.11.5", "OOM, Fork Stall & Cluster Split-Brain Incident Playbooks: Failover & Cache Warmup",
             "Responding to OOM command rejections, stalled AOF/RDB forks, replica sync storms, and cold-cache database thundering herds during post-flush recovery.",
             "https://www.youtube.com/watch?v=GAf2cZ4jZsM", "00:00", "Incidentverse Tech", "https://redis.io/docs/latest/operate/oss_and_stack/management/troubleshooting/"),
        ],
    },
]

REDIS_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://redis.io/docs/latest/" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Redis Official Documentation</span><span class="res-source">Redis</span></a>
        <a class="res-link" href="https://redis.io/docs/latest/develop/data-types/" target="_blank" rel="noopener"><span class="res-icon">🧱</span><span class="res-title">Redis Data Types &amp; Internals Guide</span><span class="res-source">Redis</span></a>
        <a class="res-link" href="https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/" target="_blank" rel="noopener"><span class="res-icon">💾</span><span class="res-title">RDB &amp; AOF Persistence Specification</span><span class="res-source">Redis</span></a>
        <a class="res-link" href="https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/" target="_blank" rel="noopener"><span class="res-icon">🏛️</span><span class="res-title">Redis Cluster &amp; Hash Slots Architecture</span><span class="res-source">Redis</span></a>
        <a class="res-link" href="https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/" target="_blank" rel="noopener"><span class="res-icon">🔒</span><span class="res-title">Distributed Locks &amp; Redlock Pattern</span><span class="res-source">Redis</span></a>
        <a class="res-link" href="https://valkey.io/topics/" target="_blank" rel="noopener"><span class="res-icon">⚡</span><span class="res-title">Valkey Open-Source Documentation</span><span class="res-source">Linux Foundation</span></a>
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


def update_section_13(sec13_text, standalone=False):
    sec13_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec13_text,
        count=1
    )
    if standalone:
        sec13_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec13_new,
            count=1
        )
    else:
        if 'href="tech_redis.html"' not in sec13_new:
            sec13_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_redis.html">Dedicated Masterclass ↗</a>',
                sec13_new,
                count=1
            )
    sec13_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec13_new,
        count=1
    )
    sec13_new = re.sub(
        r'<div class="pct-text" data-pp-text="13">[^<]+</div>',
        '<div class="pct-text" data-pp-text="13">0 / 55</div>',
        sec13_new,
        count=1
    )
    sec13_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end In-Memory Caching with Redis &amp; Valkey: single-threaded epoll event loop &amp; RESP3 pipelining, jemalloc &amp; listpack/SDS/quicklist/skiplist encodings, Streams/HyperLogLog/Bloom/Geo/HNSW Vector Search, Cache-Aside &amp; XFetch/singleflight/CLIENT TRACKING stampede defense, RDB/Multi-Part AOF/Hybrid persistence, PSYNC2/WAIT/Sentinel HA, 16,384-slot Redis Cluster &amp; live resharding, Lua/Redis 7 Functions &amp; Redlock fencing, Sliding-Window Rate Limiters &amp; Sharded Pub/Sub, ACLs/TLS/PrivateLink/ElastiCache, and SLOWLOG/THP/hot-key/OOM runbooks.</div>
    <div class="row"><b>Core Focus:</b> SDS/listpack/skiplist/Streams internals, approximated LRU/LFU eviction, BGSAVE fork Copy-on-Write, PSYNC2 failover &amp; Sentinel quorum, CRC16 hash tags &amp; MOVED/ASK redirects, Lua/Functions, CLIENT TRACKING &amp; Linux THP/overcommit tuning.</div>
    <div class="row"><b>Production Trade-offs:</b> RAM cost &amp; COW fork headroom vs fsync durability, Redis Cluster hash-tag cross-slot limits vs consistent hashing, Redlock lease assumptions vs etcd consensus, and pure-cache eviction vs MemoryDB/AOF persistence.</div>
  </div>
''',
        sec13_new,
        count=1
    )
    sec13_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        REDIS_RESOURCES_HTML + '\n',
        sec13_new,
        count=1
    )
    subs_html = render_subsections_html(REDIS_SUBSECTIONS)
    sub_start = sec13_new.find('<div class="subsection">')
    sub_end = sec13_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-13")
    return sec13_new[:sub_start] + subs_html + '\n' + sec13_new[sub_end:]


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


def expand_tech_redis():
    p = os.path.join(ROOT, 'tech_redis.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Caching &amp; In-Memory Data &middot; Masterclass 10 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Ultra-low-latency Redis &amp; Valkey engineering: epoll event loop &amp; RESP3 pipelining, jemalloc &amp; listpack/SDS/skiplist encodings, Streams/HyperLogLog/Bloom/Geo/HNSW Vector Search, Cache-Aside &amp; XFetch/CLIENT TRACKING stampede defense, RDB/Multi-Part AOF/Hybrid persistence, PSYNC2/Sentinel HA, 16,384-slot Cluster resharding, Lua/Functions &amp; Redlock, Rate Limiters/Sharded Pub/Sub, ACLs/TLS/ElastiCache, and SLOWLOG/THP/hot-key runbooks.</p>',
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

    sec13_match = re.search(r'(<section class="section domain-section"[^>]*id="section-13"[\s\S]*?</section>)', html)
    if not sec13_match:
        raise ValueError("Could not find section-13 in tech_redis.html")

    sec13_text = sec13_match.group(1)
    sec13_new = update_section_13(sec13_text, standalone=True)
    html = html.replace(sec13_text, sec13_new, 1)

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_redis.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-redis in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-redis"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-redis in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Event loop &amp; RESP3, jemalloc/listpack/skiplist, Streams/Bloom/HNSW Vectors, LRU/LFU &amp; XFetch/CLIENT TRACKING, RDB/Multi-Part AOF, Sentinel &amp; 16k-slot Cluster, Lua/Functions &amp; Redlock, ACLs/TLS &amp; THP tuning.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Event Loop, Cluster, Redlock, Vectors &amp; Tuning</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-redis in all_tech.html")

    # 2. Update Section 13 (Redis) inside all_tech.html
    sec13_match = re.search(r'(<section class="section domain-section"[^>]*id="section-13"[\s\S]*?</section>)', html)
    if not sec13_match:
        raise ValueError("Could not find section-13 in all_tech.html")
    sec13_text = sec13_match.group(1)
    sec13_new = update_section_13(sec13_text, standalone=False)
    html = html.replace(sec13_text, sec13_new, 1)
    print("Updated section-13 in all_tech.html")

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
    expand_tech_redis()
    expand_all_tech()
    print("Finished expanding Redis & In-Memory Caching Masterclass!")
