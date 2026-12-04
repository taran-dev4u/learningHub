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


# 55 Concepts across 11 Subsections (3.1.1 to 3.11.5)
GCP_SUBSECTIONS = [
    {
        "num": "3.1",
        "title": "GCP Foundations, Resource Hierarchy & Cloud IAM",
        "desc": "Google global backbone & multi-region infrastructure, 4-tier resource hierarchy, IAM roles & Deny policies, Workload Identity Federation, and zero-trust data perimeters with VPC Service Controls.",
        "concepts": [
            ("3.1.1", "GCP Global Infrastructure: Regions, Zones, Edge Points of Presence & Google Backbone",
             "40+ regions and 120+ zones interconnected over Google's private Jupiter/B4 subsea fiber backbone, single-zone vs multi-zone vs dual/multi-region fault domains, and Cloud CDN edge PoPs.",
             "https://www.youtube.com/watch?v=_DNJn_DXfG8", "00:00", "IT Learning", "https://cloud.google.com/about/locations"),
            ("3.1.2", "Resource Hierarchy & Projects: Organization, Folders, Projects, Labels & Billing Accounts",
             "Four-tier containment tree (Organization -> Folders -> Projects -> Resources) with downward IAM/Org Policy inheritance, Project IDs vs Numbers, Billing Accounts, and FinOps cost-allocation labels.",
             "https://www.youtube.com/watch?v=x2z11Z-HsXU", "00:00", "TechTrapture", "https://cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy"),
            ("3.1.3", "Cloud IAM Internals: Principals, Basic/Predefined/Custom Roles, IAM Conditions & Deny Policies",
             "Least-privilege access modeling with Predefined vs Custom roles instead of broad Basic roles, CEL-based IAM Conditions (time/IP/resource tags), and Org/Folder/Project-level IAM Deny policies.",
             "https://www.youtube.com/watch?v=v7XxsM7oxJs", "00:00", "Rahul Wagh", "https://cloud.google.com/iam/docs/overview"),
            ("3.1.4", "Service Accounts & Zero-Trust Auth: Short-Lived Credentials, Impersonation & Workload Identity Federation",
             "Eliminating downloadable JSON service account keys via metadata server tokens, Service Account Impersonation, and OIDC/SAML Workload Identity Federation for GitHub Actions, AWS, and Azure workloads.",
             "https://www.youtube.com/watch?v=XcKT_0kFqBw", "00:00", "George Alonge", "https://cloud.google.com/iam/docs/workload-identity-federation"),
            ("3.1.5", "Enterprise Governance at Scale: Organization Policies, VPC Service Controls & Cloud Asset Inventory",
             "Preventative Organization Policy constraints (disable external IPs, restrict regions), VPC Service Controls security perimeters blocking data exfiltration from Cloud Storage/BigQuery, and Cloud Asset Inventory.",
             "https://www.youtube.com/watch?v=TD06WkY1zLs", "00:00", "Google Cloud Tech", "https://cloud.google.com/vpc-service-controls/docs/overview"),
        ],
    },
    {
        "num": "3.2",
        "title": "Google Cloud VPC Networking, Hybrid Connectivity & Cloud Load Balancing",
        "desc": "Global Andromeda SDN VPCs with regional subnets, Shared VPC hub-spoke architectures, Private Service Connect & Cloud Armor, Dedicated Interconnect/HA VPN, and anycast global load balancing.",
        "concepts": [
            ("3.2.1", "Global Andromeda VPC Architecture: Regional Subnets, Dynamic BGP Routing & Custom IP Ranges",
             "Unlike regional VPCs in other clouds, a single GCP VPC spans all regions globally while subnets remain regional; Andromeda SDN packet forwarding, secondary alias IP ranges, and firewall rule evaluation.",
             "https://www.youtube.com/watch?v=XLaFU1t9pM8", "00:00", "Tech Tutorials with Piyush", "https://cloud.google.com/vpc/docs/overview"),
            ("3.2.2", "Multi-Project Networking: Shared VPC (Host/Service Projects), VPC Peering & Network Connectivity Center",
             "Centralizing IPAM and firewall governance in a Shared VPC Host Project attached to Service Projects vs non-transitive VPC Network Peering and hub-and-spoke Network Connectivity Center topologies.",
             "https://www.youtube.com/watch?v=HAY19rbl7hc", "00:00", "Piw Course", "https://cloud.google.com/vpc/docs/shared-vpc"),
            ("3.2.3", "Private Access & Perimeter Security: Cloud NAT, Private Google Access, Private Service Connect (PSC) & Cloud Armor",
             "Outbound internet via Cloud NAT without public VM IPs, Private Google Access for Google APIs, Private Service Connect producer-consumer endpoints across VPCs, and Cloud Armor L7 DDoS/WAF protection.",
             "https://www.youtube.com/watch?v=L0lD-VgFItw", "00:00", "Rahul Wagh", "https://cloud.google.com/vpc/docs/private-service-connect"),
            ("3.2.4", "Hybrid Connectivity: Dedicated & Partner Interconnect, HA Cloud VPN (BGP) & Cloud Router",
             "99.99% SLA Dedicated Interconnect (10/100 Gbps colocation) and Partner Interconnect, 99.99% dual-tunnel HA Cloud VPN over IPSec, and dynamic ASN route exchange via Cloud Router BGP.",
             "https://www.youtube.com/watch?v=obBV6JA7S5s", "00:00", "Cloud Learning with me", "https://cloud.google.com/network-connectivity/docs/interconnect/concepts/overview"),
            ("3.2.5", "Global & Regional Load Balancing: Anycast Global HTTP(S) LB, Internal L7/L4 Passthrough LB & Cloud CDN",
             "Single global Anycast IP routing users to the closest healthy backend region via Envoy-based Global External Application Load Balancer, Internal L4/L7 load balancers, and edge Cloud CDN caching.",
             "https://www.youtube.com/watch?v=h8EqM6Xt3MA", "00:00", "Google Cloud Tech", "https://cloud.google.com/load-balancing/docs/load-balancing-overview"),
        ],
    },
    {
        "num": "3.3",
        "title": "GCP Compute: Compute Engine, Serverless Cloud Run & Cloud Functions",
        "desc": "Compute Engine families & Hyperdisk, Managed Instance Groups autoscaling, Cloud Run serverless containers, Cloud Run Jobs & Direct VPC Egress, and Cloud Run Functions Gen 2 with Eventarc.",
        "concepts": [
            ("3.3.1", "Compute Engine (GCE): Machine Families (E2/N2/C3/A3), Persistent Disks, Hyperdisk & Spot VMs",
             "Selecting E2 cost-optimized, N2/C3 Titanium-offloaded general compute, or A3 GPU VMs; Hyperdisk dynamic IOPS/throughput provisioning, live migration maintenance, and 60-91% discounted Spot VMs.",
             "https://www.youtube.com/watch?v=h6TwTx4Bup0", "00:00", "CodeLucky", "https://cloud.google.com/compute/docs/instances"),
            ("3.3.2", "Resilient VM Scaling: Managed Instance Groups (MIGs), Instance Templates, Stateful MIGs & Sole-Tenant Nodes",
             "Immutable Instance Templates powering regional multi-zone MIGs with auto-healing health checks, predictive CPU/LB autoscaling, rolling canary updates, and per-instance disks in Stateful MIGs.",
             "https://www.youtube.com/watch?v=mNJJKFHZuqo", "00:00", "AWS-Azure-GCP Beginner Tutorial", "https://cloud.google.com/compute/docs/instance-groups"),
            ("3.3.3", "Cloud Run Architecture: Serverless Containers, Concurrency, Scale-to-Zero, CPU Allocation & Sidecars",
             "Knative-compatible stateless container runtime handling up to 1,000 concurrent requests per instance, sub-second scale-to-zero cold starts, request-based vs always-allocated CPU billing, and multi-container sidecars.",
             "https://www.youtube.com/watch?v=zihPR6TeqjY", "00:00", "Google Cloud Tech", "https://cloud.google.com/run/docs/overview/what-is-cloud-run"),
            ("3.3.4", "Cloud Run Jobs, Direct VPC Egress & Multi-Region Traffic Splitting",
             "Executing bounded batch scripts to completion via Cloud Run Jobs, low-latency Direct VPC Egress without Serverless VPC Access connectors, and gradual percentage revision traffic splitting.",
             "https://www.youtube.com/watch?v=wCRA7HnZf0g", "00:00", "Google Cloud Tech", "https://cloud.google.com/run/docs/create-jobs"),
            ("3.3.5", "Cloud Run Functions (Gen 2) & Eventarc: CloudEvents, Pub/Sub Triggers & Workflow Orchestration",
             "Built atop Cloud Run and Eventarc for up to 60-minute HTTP timeouts, 32 GiB RAM, concurrency > 1, and CloudEvents triggers across 125+ Google Cloud sources and Cloud Audit Logs.",
             "https://www.youtube.com/watch?v=ATBDTTM-Ohk", "00:00", "Google Cloud Tech", "https://cloud.google.com/functions/docs/concepts/overview"),
        ],
    },
    {
        "num": "3.4",
        "title": "Google Cloud Storage (GCS) & File/Block Storage Systems",
        "desc": "Strongly consistent Cloud Storage buckets, storage classes & Autoclass, Bucket Lock WORM & CMEK encryption, Filestore/Cloud Storage FUSE/Parallelstore, and petabyte Storage Transfer Service.",
        "concepts": [
            ("3.4.1", "Cloud Storage (GCS) Architecture: Location Types (Region/Dual-Region/Multi-Region) & Strong Consistency",
             "Global flat-namespace object store offering immediate strong read-after-write consistency for all operations, single-region vs turbo-replicated dual-region vs geo-redundant multi-region buckets.",
             "https://www.youtube.com/watch?v=2DuF8-UIoU4", "00:00", "theAI Dev", "https://cloud.google.com/storage/docs/introduction"),
            ("3.4.2", "GCS Storage Classes & Lifecycle Automation: Standard, Nearline, Coldline, Archive & Autoclass",
             "Balancing storage GiB cost vs minimum storage durations (30d Nearline, 90d Coldline, 365d Archive) and retrieval fees, Object Lifecycle Management JSON rules, and hands-free ML-driven Autoclass.",
             "https://www.youtube.com/watch?v=gOKC4RBoV1k", "00:00", "TechTrapture", "https://cloud.google.com/storage/docs/storage-classes"),
            ("3.4.3", "GCS Security, Retention & Data Integrity: Uniform Bucket-Level Access, Signed URLs, CMEK & Bucket Lock (WORM)",
             "Enforcing Uniform Bucket-Level Access over legacy object ACLs, time-limited V4 Signed URLs, Cloud KMS Customer-Managed Encryption Keys, Object Versioning, and locked compliance retention policies.",
             "https://www.youtube.com/watch?v=X9RXk1oJOiQ", "00:00", "Nodematic Tutorials", "https://cloud.google.com/storage/docs/bucket-lock"),
            ("3.4.4", "Managed File & High-Performance Storage: Filestore (NFS), Cloud Storage FUSE & Parallelstore (Lustre)",
             "POSIX-compliant managed NFSv3/v4.1 Filestore tiers for GKE RWX volumes, mounting GCS buckets as local filesystems with Cloud Storage FUSE caching for ML training, and Lustre-based Parallelstore.",
             "https://www.youtube.com/watch?v=JuP3mEcZBGg", "00:00", "SAP on Cloud", "https://cloud.google.com/filestore/docs/overview"),
            ("3.4.5", "Large-Scale Data Migration: Storage Transfer Service, Transfer Appliance & Parallel Composite Uploads",
             "Serverless petabyte-scale replication from AWS S3, Azure Blob, or on-prem POSIX agents via Storage Transfer Service, offline encrypted Transfer Appliance, and parallel composite object chunking.",
             "https://www.youtube.com/watch?v=1oIw2mT_4-M", "00:00", "Google Cloud Tech", "https://cloud.google.com/storage-transfer/docs/overview"),
        ],
    },
    {
        "num": "3.5",
        "title": "GCP Relational, Distributed & NoSQL Databases",
        "desc": "Managed Cloud SQL, AlloyDB disaggregated PostgreSQL, Cloud Spanner TrueTime global transactions, Cloud Bigtable wide-column LSM storage, and Firestore/Memorystore real-time & caching tiers.",
        "concepts": [
            ("3.5.1", "Cloud SQL (PostgreSQL/MySQL/SQL Server): High Availability, Read Replicas, Auth Proxy & Private IP",
             "Regional HA primary/standby synchronous replication with automatic failover, cross-region read replicas, IAM database authentication via Cloud SQL Auth Proxy, and Private Services Access VPC peering.",
             "https://www.youtube.com/watch?v=NGkO5YMQctU", "00:00", "Google Cloud Tech", "https://cloud.google.com/sql/docs/introduction"),
            ("3.5.2", "AlloyDB for PostgreSQL: Disaggregated Storage/Compute, Columnar Engine & Vector Search Performance",
             "Google-engineered PostgreSQL decoupling compute from distributed log-structured storage (4x faster OLTP, 100x faster analytics via in-memory columnar engine) with ScaNN pgvector indexing.",
             "https://www.youtube.com/watch?v=o5pKfH0Tonw", "00:00", "Google Cloud Tech", "https://cloud.google.com/alloydb/docs/overview"),
            ("3.5.3", "Cloud Spanner Internals: TrueTime Atomic Clocks, Paxos Consensus, Interleaved Tables & External Consistency",
             "Breaking CAP trade-offs at global scale: GPS + atomic clock TrueTime bounded uncertainty, multi-region Paxos split groups, parent-child interleaved tables for locality, and strict external consistency.",
             "https://www.youtube.com/watch?v=QPpSzxs_8bc", "00:00", "Google Cloud Tech", "https://cloud.google.com/spanner/docs/overview"),
            ("3.5.4", "Cloud Bigtable Architecture: LSM-Tree Wide-Column Engine, Row Key Design, Tablet Splits & Hotspotting",
             "HBase-compatible petabyte NoSQL engine separating stateless compute nodes from Colossus SSTable storage; designing salted/reverse-timestamp row keys to eliminate single-tablet hotspotting.",
             "https://www.youtube.com/watch?v=SvN5n46gX84", "00:00", "GCP Study Hub", "https://cloud.google.com/bigtable/docs/overview"),
            ("3.5.5", "Firestore (Native/Datastore Mode) & Memorystore for Redis/Valkey: Real-Time Sync, Cluster Slots & Caching",
             "Serverless document database with offline mobile/web real-time listeners and ACID transactions vs sub-millisecond Memorystore for Redis Cluster & Valkey in-memory caching.",
             "https://www.youtube.com/watch?v=dObsPD-zXCg", "00:00", "WingsOfTechnology", "https://cloud.google.com/firestore/docs/overview"),
        ],
    },
    {
        "num": "3.6",
        "title": "Google Kubernetes Engine (GKE) & Cloud-Native Containers",
        "desc": "GKE Standard vs Autopilot clusters, VPC-native Dataplane V2 eBPF/Cilium networking, Workload Identity & Binary Authorization, multi-dimensional autoscaling, and Artifact Registry/Cloud Build.",
        "concepts": [
            ("3.6.1", "GKE Control Plane & Modes: GKE Standard vs Autopilot, Release Channels & Regional Multi-Zone Clusters",
             "Comparing node-managed GKE Standard against Google-managed pod-billed GKE Autopilot; Rapid/Regular/Stable release channels, control plane HA across 3 zones, and Container-Optimized OS.",
             "https://www.youtube.com/watch?v=6Zr0PlJRajE", "00:00", "TechTrapture", "https://cloud.google.com/kubernetes-engine/docs/concepts/autopilot-overview"),
            ("3.6.2", "GKE Networking: VPC-Native Alias IPs, Dataplane V2 (eBPF/Cilium), Gateway API & Multi-Cluster Ingress",
             "Direct pod-to-pod routability via secondary VPC Alias IPs without overlay NAT, eBPF-powered Dataplane V2 replacing kube-proxy iptables, Kubernetes Gateway API, and multi-region GKE Ingress.",
             "https://www.youtube.com/watch?v=W2NF8T_lVSQ", "00:00", "Google Developer Communities North America", "https://cloud.google.com/kubernetes-engine/docs/concepts/dataplane-v2"),
            ("3.6.3", "GKE Identity, Security & Supply Chain: Workload Identity, Binary Authorization & Shielded GKE Nodes",
             "Binding Kubernetes ServiceAccounts to IAM ServiceAccounts via Workload Identity Federation for GKE, cryptographic attestations with Binary Authorization, and vTPM-verified Shielded Nodes.",
             "https://www.youtube.com/watch?v=4OzbPaJCUr8", "00:00", "Google Cloud Tech", "https://cloud.google.com/kubernetes-engine/docs/how-to/workload-identity"),
            ("3.6.4", "GKE Autoscaling & Cost Efficiency: HPA, VPA, Cluster Autoscaler, Node Auto-Provisioning & Spot Pods",
             "Four-dimensional scaling: Horizontal/Vertical Pod Autoscalers paired with Cluster Autoscaler and Node Auto-Provisioning (NAP) dynamically creating right-sized Spot or GPU node pools.",
             "https://www.youtube.com/watch?v=vDTz16lA_HE", "00:00", "Google Cloud Tech", "https://cloud.google.com/kubernetes-engine/docs/concepts/cluster-autoscaler"),
            ("3.6.5", "Artifact Registry, Cloud Build & GKE Fleet Management: Multi-Cluster Config Sync & Policy Controller",
             "Regional Docker/OCI/language repositories with automated OS/language vulnerability scanning, Cloud Build remote runners, and GitOps Config Sync across GKE fleets.",
             "https://www.youtube.com/watch?v=712Y0KpeHok", "00:00", "Google Cloud Tech", "https://cloud.google.com/artifact-registry/docs/overview"),
        ],
    },
    {
        "num": "3.7",
        "title": "GCP Messaging, Event Streaming & API Management",
        "desc": "Global Cloud Pub/Sub delivery guarantees, Managed Service for Apache Kafka & schemas, Eventarc/Cloud Tasks/Scheduler, serverless Cloud Workflows, and Apigee enterprise API management.",
        "concepts": [
            ("3.7.1", "Cloud Pub/Sub Internals: Topics, Subscriptions, Pull vs Push, At-Least-Once vs Exactly-Once & Dead Letters",
             "Global serverless event bus decoupling producers and consumers, Pull vs StreamingPull vs Push HTTP subscriptions, regional exactly-once delivery, ordering keys, BigQuery/GCS direct subscriptions, and DLQs.",
             "https://www.youtube.com/watch?v=5NjH6ikuoLo", "00:00", "Google Cloud", "https://cloud.google.com/pubsub/docs/overview"),
            ("3.7.2", "Cloud Pub/Sub Lite, Managed Service for Apache Kafka & Schema Validation (Avro/Protobuf)",
             "Deploying fully managed Apache Kafka clusters inside your VPC with Private Service Connect vs regional Pub/Sub and enforcing Avro/Protobuf backward compatibility via Pub/Sub Schemas.",
             "https://www.youtube.com/watch?v=QE0RhsBLKn8", "00:00", "Google Cloud Tech", "https://cloud.google.com/managed-service-for-apache-kafka/docs/overview"),
            ("3.7.3", "Eventarc & Cloud Tasks vs Cloud Scheduler: CloudEvents Routing, Rate-Limited Queues & Cron Triggers",
             "Event-driven Pub/Sub vs Eventarc Audit Log routing, vs explicit task dispatch in Cloud Tasks (rate limits, retry backoff, future schedule) and cron orchestration via Cloud Scheduler.",
             "https://www.youtube.com/watch?v=B4v-2xjk1c8", "00:00", "CodeFlow Daily", "https://cloud.google.com/eventarc/docs/overview"),
            ("3.7.4", "Cloud Workflows & Application Integration: Serverless State Machines, Retries & Saga Orchestration",
             "Stateful YAML/JSON service orchestration across Cloud Run, HTTP APIs, and BigQuery with exponential retry policies, compensating Saga error handlers, and 1-year execution pauses.",
             "https://www.youtube.com/watch?v=bwg19N-w0LU", "00:00", "Google Cloud Architecture", "https://cloud.google.com/workflows/docs/overview"),
            ("3.7.5", "Apigee API Management & API Gateway: OAuth2/JWT Policies, Quota Rate Limiting, Analytics & Monetization",
             "Full-lifecycle enterprise API proxy layer (Apigee) for spike arrest, OAuth2/JWT mediation, GraphQL/REST transformation, developer portals, and API monetization vs lightweight API Gateway.",
             "https://www.youtube.com/watch?v=vGe38icp0n4", "00:00", "Google Cloud Tech", "https://cloud.google.com/apigee/docs/api-platform/get-started/what-apigee"),
        ],
    },
    {
        "num": "3.8",
        "title": "BigQuery, Data Analytics, Dataflow & Vertex AI Platform",
        "desc": "BigQuery Dremel & Capacitor internals, partitioning/clustering/Slots & BigLake, Cloud Dataflow Apache Beam streaming, Dataproc/Cloud Composer, and Vertex AI Gemini/Vector Search.",
        "concepts": [
            ("3.8.1", "BigQuery Internals: Dremel Execution Tree, Capacitor Columnar Storage, Colossus & Jupiter Network",
             "Serverless separation of petabit Jupiter-connected compute (Dremel multi-level shuffle tree) and Colossus distributed storage (Capacitor compressed columnar blocks) with zero cluster ops.",
             "https://www.youtube.com/watch?v=9kf3AF9EAVg", "00:00", "TechDataEngineer", "https://cloud.google.com/bigquery/docs/introduction"),
            ("3.8.2", "BigQuery Optimization & Governance: Partitioning, Clustering, Slots (Editions), BI Engine & BigLake",
             "Eliminating full-table scans using time/integer partitioning + 4-column clustering, On-Demand TiB billing vs Autoscaling Slot Editions, sub-second BI Engine cache, and Iceberg/GCS BigLake tables.",
             "https://www.youtube.com/watch?v=hwxn9Wxq5U4", "00:00", "SkillCurb", "https://cloud.google.com/bigquery/docs/partitioned-tables"),
            ("3.8.3", "Cloud Dataflow (Apache Beam): Unified Batch/Streaming DAGs, Watermarks, Windowing & Autoscaling",
             "Serverless Apache Beam runner executing PCollection pipelines with Streaming Engine, event-time watermarks, fixed/sliding/session windows, allowed lateness, and dynamic work rebalancing.",
             "https://www.youtube.com/watch?v=65lmwL7rSy4", "00:00", "Google Cloud Tech", "https://cloud.google.com/dataflow/docs/overview"),
            ("3.8.4", "Dataproc & Cloud Composer (Managed Airflow): Ephemeral Spark Clusters, Serverless Spark & DAG Orchestration",
             "Running job-scoped ephemeral Hadoop/Spark clusters backed by GCS instead of HDFS, Dataproc Serverless batches, and managed Apache Airflow 2 pipelines in Cloud Composer.",
             "https://www.youtube.com/watch?v=2Pp9iINCPfM", "00:00", "TechTrapture", "https://cloud.google.com/dataproc/docs/concepts/overview"),
            ("3.8.5", "Vertex AI & Gemini Enterprise: Feature Store, Model Registry, Vector Search, Pipelines & Grounding",
             "Unified ML/GenAI platform: Kubeflow-backed Vertex AI Pipelines, low-latency Feature Store, ScaNN-powered Vertex AI Vector Search for enterprise RAG, and Gemini grounding with Google Search/private data.",
             "https://www.youtube.com/watch?v=OHDeG-531qE", "00:00", "London School of Emerging Technology", "https://cloud.google.com/vertex-ai/docs/start/introduction-unified-platform"),
        ],
    },
    {
        "num": "3.9",
        "title": "GCP Security, KMS, Secret Manager & Zero-Trust Operations",
        "desc": "Cloud KMS/HSM/External Key Manager, Secret Manager & Private PKI, Security Command Center CSPM/ETD, Identity-Aware Proxy (IAP) BeyondCorp, and Confidential VMs with Assured Workloads.",
        "concepts": [
            ("3.9.1", "Cloud Key Management Service (KMS): CMEK, Cloud HSM, Cloud EKM External Keys & Key Rotation",
             "Envelope encryption hierarchy over Google-managed defaults: Customer-Managed Encryption Keys (CMEK), FIPS 140-2 Level 3 Cloud HSM, External Key Manager (EKM) sovereign hold, and automatic rotation.",
             "https://www.youtube.com/watch?v=WKZC93y-aWI", "00:00", "Google Cloud Tech", "https://cloud.google.com/kms/docs"),
            ("3.9.2", "Secret Manager & Certificate Authority Service (CAS): Versioned Secrets, Private PKI & Workload Rotation",
             "Centralized IAM-gated secret storage with immutable versions, automatic Pub/Sub rotation triggers, and scalable internal mTLS certificate issuance via Certificate Authority Service.",
             "https://www.youtube.com/watch?v=JIE89dneaGo", "00:00", "Google Cloud Tech", "https://cloud.google.com/secret-manager/docs/overview"),
            ("3.9.3", "Security Command Center (SCC): Posture Management, Vulnerability Findings, Event Threat Detection & Attack Paths",
             "Organization-wide CSPM & CWPP: Security Health Analytics misconfiguration checks, Event Threat Detection for cryptomining/exfiltration, Container Threat Detection, and Attack Path Simulation.",
             "https://www.youtube.com/watch?v=oL8nB5GHbd0", "00:00", "Google Cloud Tech", "https://cloud.google.com/security-command-center/docs/concepts-security-command-center-overview"),
            ("3.9.4", "Identity-Aware Proxy (IAP) & BeyondCorp Enterprise: Context-Aware Zero-Trust Access Without VPNs",
             "Enforcing identity + device posture authentication at Google's global edge before requests reach Cloud Run, GKE, App Engine, or SSH/RDP TCP-forwarded VMs without traditional corporate VPNs.",
             "https://www.youtube.com/watch?v=YLz3Xtf8LTc", "00:00", "Google Cloud Tech", "https://cloud.google.com/iap/docs/concepts-overview"),
            ("3.9.5", "Confidential Computing & Assured Workloads: AMD SEV-SNP / Intel TDX Memory Encryption & Compliance Controls",
             "Hardware-isolated encryption-in-use for Confidential VMs & Confidential GKE Nodes, paired with Assured Workloads enforcing FedRAMP/HIPAA/EU data residency and US/EU support personnel controls.",
             "https://www.youtube.com/watch?v=pv1E8Shrbvg", "00:00", "Google Cloud Tech", "https://cloud.google.com/assured-workloads/docs/overview"),
        ],
    },
    {
        "num": "3.10",
        "title": "GCP Observability, SRE & Disaster Recovery",
        "desc": "Cloud Monitoring & Managed Prometheus PromQL, Cloud Logging router sinks & Log Analytics, Cloud Trace/Profiler OpenTelemetry, Cloud DNS/Service Mesh, and multi-region DR planning.",
        "concepts": [
            ("3.10.1", "Cloud Monitoring & PromQL: Metrics Scopes, Uptime Checks, SLO Burn-Rate Alerts & Managed Prometheus",
             "Multi-project Metrics Scopes, error-budget burn-rate alerting policies for SRE golden signals, synthetic global uptime checks, and drop-in Google Cloud Managed Service for Prometheus.",
             "https://www.youtube.com/watch?v=xScfavWAeJk", "00:00", "Google Cloud Tech", "https://cloud.google.com/monitoring/docs/monitoring-overview"),
            ("3.10.2", "Cloud Logging & Log Analytics: Log Router Sinks, Exclusion Filters, BigQuery Analytics & Audit Logs",
             "High-volume log ingestion pipeline: Log Router filtering into Cloud Logging buckets, BigQuery for SQL analytics, GCS cold archives, Pub/Sub SIEM exports, and immutable Admin Activity Audit Logs.",
             "https://www.youtube.com/watch?v=3Wtbde9fB_Y", "00:00", "Google Cloud Tech", "https://cloud.google.com/logging/docs/overview"),
            ("3.10.3", "Cloud Trace, Cloud Profiler & Error Reporting: OpenTelemetry Distributed Tracing & Continuous Flamegraphs",
             "Capturing end-to-end microservice latency spans via OpenTelemetry SDKs, continuous low-overhead (<0.5% CPU) production flamegraphs in Cloud Profiler, and deduplicated stack-trace Error Reporting.",
             "https://www.youtube.com/watch?v=CjGv1bDy9rI", "00:00", "Google Cloud Tech", "https://cloud.google.com/trace/docs/overview"),
            ("3.10.4", "Cloud DNS & Traffic Director: Private DNS Zones, DNSSEC, Forwarding & Envoy-Based Service Mesh",
             "Anycast authoritative public DNS with DNSSEC, Private/Peering/Forwarding DNS zones for hybrid resolution, and global xDS control plane Cloud Service Mesh (Traffic Director) for Envoy/proxyless gRPC.",
             "https://www.youtube.com/watch?v=n4EI5jOveMk", "00:00", "Nodematic Tutorials", "https://cloud.google.com/dns/docs/overview"),
            ("3.10.5", "Multi-Region Reliability & DR: RPO/RTO Tiers, Active-Active Spanner/Cloud Run & Backup and DR Service",
             "Architecting cold, warm, and active-active topologies across GCP regions using Global HTTP(S) LB failover, Spanner multi-region configs, and centralized immutable Backup and DR Service.",
             "https://www.youtube.com/watch?v=AxGTdOpdBx4", "00:00", "Google Cloud Tech", "https://cloud.google.com/architecture/dr-scenarios-planning-guide"),
        ],
    },
    {
        "num": "3.11",
        "title": "GCP Infrastructure as Code (Terraform), Cloud Deploy & FinOps",
        "desc": "Terraform & Infrastructure Manager on GCP, Cloud Foundation Toolkit landing zones, Cloud Build & Cloud Deploy canary delivery, GKE Enterprise (Anthos) fleets, and FinOps CUDs optimization.",
        "concepts": [
            ("3.11.1", "Terraform on Google Cloud: google/google-beta Providers, GCS Remote State Locking & Infrastructure Manager",
             "Managing GCP resources declaratively with Terraform GCS backend native object locking, google vs google-beta provider resource maturity, and managed Cloud Build execution via Infrastructure Manager.",
             "https://www.youtube.com/watch?v=QM611eyKw7E", "00:00", "Cloud Advocate", "https://cloud.google.com/docs/terraform"),
            ("3.11.2", "Cloud Foundation Toolkit & Blueprints: Modular Landing Zones, Policy Validation & Terraform Vet",
             "Google-maintained Enterprise Foundations Blueprint (bootstrap -> org -> environments -> networks -> projects) paired with gcloud beta terraform vet to enforce Org Policies before apply.",
             "https://www.youtube.com/watch?v=hMotgYsA6OA", "00:00", "Google Cloud Architecture", "https://cloud.google.com/architecture/landing-zones"),
            ("3.11.3", "Cloud Build & Cloud Deploy: Declarative Delivery Pipelines, Skaffold Canary Rollouts & Rollbacks",
             "Serverless CI builds with Cloud Build triggers and managed continuous delivery to GKE and Cloud Run via Cloud Deploy delivery pipelines, promotion gates, Skaffold canary phases, and 1-click rollbacks.",
             "https://www.youtube.com/watch?v=L_1qbt-Iii0", "00:00", "TechTrapture", "https://cloud.google.com/deploy/docs/overview"),
            ("3.11.4", "GKE Enterprise (Anthos) & Hybrid Multi-Cloud: Fleet Management, Connect Gateway & Cloud Service Mesh",
             "Unifying multi-cluster, AWS/Azure, and bare-metal Kubernetes clusters into GKE Fleets with Connect Gateway authentication, Fleet-wide Config Sync, and managed Istio Cloud Service Mesh.",
             "https://www.youtube.com/watch?v=IUQZbUgCiWs", "00:00", "Google Cloud Tech", "https://cloud.google.com/kubernetes-engine/enterprise/docs/concepts/overview"),
            ("3.11.5", "GCP FinOps & Cost Engineering: Committed Use Discounts (CUDs), Active Assist Recommender & Billing BigQuery Export",
             "Maximizing unit economics: Sustained Use Discounts vs 1-3yr Spend-Based & Resource-Based CUDs, idle VM/disk rightsizing via Active Assist, Billing Budgets, and BigQuery detailed cost export.",
             "https://www.youtube.com/watch?v=ADvYbCf13vU", "00:00", "Google Cloud FinOps Lens", "https://cloud.google.com/architecture/framework/cost-optimization"),
        ],
    },
]

GCP_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://cloud.google.com/docs" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">Google Cloud Documentation Hub</span><span class="res-source">Google</span></a>
<a class="res-link" href="https://cloud.google.com/architecture" rel="noopener" target="_blank"><span class="res-icon">🏛️</span><span class="res-title">Google Cloud Architecture Center</span><span class="res-source">Google</span></a>
<a class="res-link" href="https://cloud.google.com/architecture/framework" rel="noopener" target="_blank"><span class="res-icon">📐</span><span class="res-title">Google Cloud Architecture Framework</span><span class="res-source">Google</span></a>
<a class="res-link" href="https://cloud.google.com/spanner/docs/whitepapers" rel="noopener" target="_blank"><span class="res-icon">📄</span><span class="res-title">Google Cloud Spanner: TrueTime &amp; Paxos Whitepaper</span><span class="res-source">Google</span></a>
<a class="res-link" href="https://cloud.google.com/kubernetes-engine/docs/best-practices" rel="noopener" target="_blank"><span class="res-icon">☸️</span><span class="res-title">Google Kubernetes Engine (GKE) Best Practices</span><span class="res-source">Google</span></a>
<a class="res-link" href="https://www.youtube.com/watch?v=jpno8FSqpc8" rel="noopener" target="_blank"><span class="res-icon">🎥</span><span class="res-title">Google Cloud Associate Cloud Engineer Full Course</span><span class="res-source">freeCodeCamp</span></a>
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
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Google Cloud Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')

        out.append('</ol>')
        out.append('</div>')
    return '\n'.join(out)


def update_section_3(sec3_text, standalone=False):
    sec3_new = sec3_text

    if standalone:
        sec3_new = re.sub(
            r'<div id="gcp"></div>[\s\S]*?(?=<div class="section-banner")',
            '''<div id="gcp"></div>
<div class="domain-focus-bar">
<div class="focus-bar-left">
<span class="focus-bar-pill">Domain 3 of 16</span>
<span class="focus-bar-title">Google Cloud Platform (GCP)</span>
<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>
</div>
</div>
''',
            sec3_new,
            count=1
        )
    else:
        sec3_new = re.sub(
            r'<span class="focus-bar-stats">[^<]+</span>',
            '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
            sec3_new,
            count=1
        )

    sec3_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec3_new,
        count=1
    )
    sec3_new = re.sub(
        r'<div class="pct-text" data-pp-text="3">[^<]+</div>',
        '<div class="pct-text" data-pp-text="3">0 / 55</div>',
        sec3_new,
        count=1
    )
    sec3_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
<div class="tagline">Enterprise Google Cloud Platform (GCP) architecture: Resource Hierarchy &amp; Workload Identity Federation, VPC Service Controls, Global Andromeda VPC &amp; Private Service Connect, Compute Engine/Cloud Run/Eventarc, GCS &amp; Filestore, AlloyDB &amp; Cloud Spanner TrueTime, GKE Autopilot &amp; Dataplane V2, Pub/Sub &amp; Apigee, BigQuery/Dataflow/Vertex AI, Cloud KMS/SCC/IAP, OpenTelemetry Observability, and Terraform/Cloud Deploy/FinOps.</div>
<div class="row"><b>Core Focus:</b> Global VPC vs Shared VPC, Workload Identity Federation, Cloud Run concurrency &amp; Direct VPC egress, Spanner TrueTime &amp; Bigtable row keys, GKE Dataplane V2 (eBPF/Cilium), BigQuery Dremel/Capacitor &amp; Slots, and Cloud KMS/IAP zero-trust.</div>
<div class="row"><b>Production Trade-offs:</b> GKE Autopilot vs Standard vs Cloud Run, Cloud SQL vs AlloyDB vs Cloud Spanner, Shared VPC vs VPC Peering vs Private Service Connect, Pub/Sub vs Managed Kafka, and Spend-Based vs Resource-Based CUDs.</div>
</div>
''',
        sec3_new,
        count=1
    )
    sec3_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        GCP_RESOURCES_HTML + '\n',
        sec3_new,
        count=1
    )

    subs_html = render_subsections_html(GCP_SUBSECTIONS)
    sub_start = sec3_new.find('<div class="subsection">')
    sub_end = sec3_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-3")
    return sec3_new[:sub_start] + subs_html + '\n' + sec3_new[sub_end:]


def expand_tech_gcp():
    p = os.path.join(ROOT, 'tech_gcp.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Enterprise Cloud Architecture &middot; Masterclass 03 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise Google Cloud Platform (GCP) architecture: Resource Hierarchy &amp; IAM Workload Identity, Andromeda Global VPC &amp; Private Service Connect, Compute Engine, Cloud Run &amp; Eventarc, GCS, AlloyDB &amp; Cloud Spanner TrueTime, GKE Autopilot &amp; Dataplane V2, Pub/Sub &amp; Apigee, BigQuery, Dataflow &amp; Vertex AI, Cloud KMS/SCC/IAP, OpenTelemetry &amp; Terraform/Cloud Deploy/FinOps.</p>',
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

    sec3_match = re.search(r'(<section class="section domain-section"[^>]*id="section-3"[\s\S]*?</section>)', html)
    if not sec3_match:
        raise ValueError("Could not find section-3 in tech_gcp.html")
    sec3_text = sec3_match.group(1)
    sec3_new = update_section_3(sec3_text, standalone=True)
    html = html.replace(sec3_text, sec3_new, 1)

    if "getElementById('theme-toggle')" not in html:
        html = html.replace(
            '  updateProgress();\n})();',
            '''  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const navBtn = document.querySelector('[data-hub-theme]');
    if (navBtn) { navBtn.click(); return; }
  });

  updateProgress();
})();''',
            1
        )

    atomic_write(p, html)
    print("Saved tech_gcp.html successfully!")


def expand_cloud_hub():
    p = os.path.join(ROOT, 'cloud_aws_azure.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-gcp in Multi-Cloud Command Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-gcp"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-gcp in cloud_aws_azure.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Cloud IAM &amp; Workload Identity, Andromeda Global VPC &amp; Private Service Connect, GCE/Cloud Run/Eventarc, GCS, AlloyDB &amp; Cloud Spanner, GKE Dataplane V2, Pub/Sub &amp; Apigee, BigQuery/Dataflow/Vertex AI, KMS/SCC/IAP &amp; Terraform.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">GKE, Cloud Run, Spanner, BigQuery, Vertex AI &amp; VPC</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-gcp in cloud_aws_azure.html")

    # 2. Update section-3 inside cloud_aws_azure.html
    sec3_match = re.search(r'(<section class="section domain-section"[^>]*id="section-3"[\s\S]*?</section>)', html)
    if not sec3_match:
        raise ValueError("Could not find section-3 in cloud_aws_azure.html")
    sec3_text = sec3_match.group(1)
    sec3_new = update_section_3(sec3_text, standalone=False)
    html = html.replace(sec3_text, sec3_new, 1)
    print("Updated section-3 in cloud_aws_azure.html")

    # 3. Re-derive actual subsection and concept totals across cloud_aws_azure.html
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed cloud_aws_azure.html totals: {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">[^<]*Cloud Platforms Hub[^<]*</div>',
        f'<div class="edition">v4 · Cloud Platforms Hub · AWS · Azure · GCP · {total_subs} Subsections · {total_concepts} Concepts</div>',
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
        r'placeholder="Search \d+ cloud architecture concepts…"',
        f'placeholder="Search {total_concepts} cloud architecture concepts…"',
        html
    )

    atomic_write(p, html)
    print("Saved cloud_aws_azure.html successfully!")


if __name__ == '__main__':
    expand_tech_gcp()
    expand_cloud_hub()
    print("Finished expanding Google Cloud Platform (GCP) Architecture Masterclass!")
