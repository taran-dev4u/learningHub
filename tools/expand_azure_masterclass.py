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


# 55 Concepts across 11 Subsections (2.1.1 to 2.11.5)
AZURE_SUBSECTIONS = [
    {
        "num": "2.1",
        "title": "Azure Foundations, Resource Governance & Entra ID (IAM)",
        "desc": "Global regions and availability zones, ARM resource hierarchy, Microsoft Entra ID service principals and RBAC, passwordless Managed Identities, and enterprise governance via Azure Policy & Landing Zones.",
        "concepts": [
            ("2.1.1", "Azure Global Infrastructure: Regions, Availability Zones, Region Pairs & Geographies",
             "Geographies for data residency, 3+ physically isolated Availability Zones per supported region with <2ms fiber RTT, subscription logical-to-physical zone mapping, and paired-region sequential maintenance & geo-replication.",
             "https://www.youtube.com/watch?v=4nDRvZR2EjU", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/reliability/regions-overview"),
            ("2.1.2", "Resource Hierarchy & ARM: Tenants, Management Groups, Subscriptions & Resource Groups",
             "Four-level governance scope (Tenant Root -> Management Groups up to 6 levels -> Subscriptions as billing/quota boundaries -> Resource Groups), Azure Resource Manager (ARM) control plane validation, and policy inheritance.",
             "https://www.youtube.com/watch?v=sXurr46f3HA", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-setup-guide/organize-resources"),
            ("2.1.3", "Microsoft Entra ID (Azure AD): Users, Groups, App Registrations, Service Principals & RBAC",
             "Entra tenant directory plane vs ARM data/control plane, multi-tenant App Registrations vs local Service Principals, Azure RBAC role assignments (Security Principal + Role Definition + Scope), and ABAC conditions.",
             "https://www.youtube.com/watch?v=WVNvoiA_ktw", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/entra/fundamentals/whatis"),
            ("2.1.4", "Passwordless Auth & Zero Trust: Managed Identities (System/User), Workload Identity & PIM",
             "Eliminating hardcoded secrets with IMDS-backed System-Assigned (lifecycle-coupled) vs User-Assigned (shared) Managed Identities, OIDC Workload Identity Federation for GitHub/AKS, and Just-In-Time Privileged Identity Management (PIM).",
             "https://www.youtube.com/watch?v=rC1TV0_sIrM", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview"),
            ("2.1.5", "Governance at Scale: Azure Policy, Initiatives, Resource Locks, Resource Graph & Landing Zones",
             "Declarative JSON guardrails with Deny/Audit/DeployIfNotExists/Modify effects, Policy Initiatives, CanNotDelete vs ReadOnly resource locks, KQL cross-subscription querying via Resource Graph, and Cloud Adoption Framework Landing Zones.",
             "https://www.youtube.com/watch?v=4wGns611G4w", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/governance/policy/overview"),
        ],
    },
    {
        "num": "2.2",
        "title": "Azure Virtual Networks (VNet), Hybrid Connectivity & Traffic Management",
        "desc": "Software-defined VNet topologies, NSG/Azure Firewall segmentation, Private Link private endpoints, ExpressRoute & Virtual WAN hybrid routing, and Layer 4/Layer 7/Global load balancing.",
        "concepts": [
            ("2.2.1", "VNet Architecture: CIDR Planning, Subnets, Route Tables (UDRs) & Virtual Network Peering",
             "Non-overlapping RFC 1918 CIDR design (5 Azure reserved IPs per subnet), system routes vs User-Defined Routes (0.0.0.0/0 NVA forcing), global/regional non-transitive VNet Peering, and Gateway Transit.",
             "https://www.youtube.com/watch?v=nDtCSQyG_I8", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-overview"),
            ("2.2.2", "Network Security: NSGs, Application Security Groups (ASGs) & Azure Firewall (IDPS/FQDN)",
             "5-tuple stateful Network Security Groups evaluated at NIC/Subnet boundaries, logical workload grouping with ASGs, and managed stateful Azure Firewall Premium for L7 FQDN filtering, TLS inspection, and IDPS.",
             "https://www.youtube.com/watch?v=JiUerkqyW0g", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/firewall/overview"),
            ("2.2.3", "Private Connectivity: Service Endpoints vs Azure Private Link & Private Endpoints (DNS Zones)",
             "Why Service Endpoints keep public IPs over Azure backbone vs Private Link projecting a dedicated VNet NIC IP into PaaS/custom services, plus privatelink.* Azure Private DNS Zones split-horizon resolution.",
             "https://www.youtube.com/watch?v=57ZwdztCx2w", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/private-link/private-link-overview"),
            ("2.2.4", "Hybrid & Hub-Spoke Topologies: ExpressRoute, VPN Gateway, Virtual WAN & Azure Bastion",
             "Dedicated private fiber ExpressRoute (Private vs Microsoft peering, BGP + BFD), IPSec S2S/P2S VPN Gateway, Virtual WAN automated any-to-any hub routing, and zero-public-IP SSH/RDP access via Azure Bastion.",
             "https://www.youtube.com/watch?v=oevwZZ1YFS0", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/expressroute/expressroute-introduction"),
            ("2.2.5", "Global & Regional Load Balancing: Azure Load Balancer (L4), Application Gateway (L7 WAF) & Front Door",
             "Ultra-low latency L4 Azure Load Balancer (Standard zone-redundant, outbound SNAT/NAT Gateway), regional L7 Application Gateway (URL/host routing, TLS offload, OWASP WAF), and global anycast edge Azure Front Door.",
             "https://www.youtube.com/watch?v=DHiZbIks9i0", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview"),
        ],
    },
    {
        "num": "2.3",
        "title": "Azure Compute: Virtual Machines, App Service & Serverless Functions",
        "desc": "VM SKU families and Managed Disks, Fault/Update Domains and VMSS Flex scaling, App Service blue-green slots and ASE v3, Azure Functions hosting plans, and stateful Durable Functions.",
        "concepts": [
            ("2.3.1", "Azure Virtual Machines: VM Families, Managed Disks, Proximity Placement & Spot VMs",
             "Compute sizing across B/D/E/F/L/N families, Premium SSD v2 vs Ultra Disks IOPS/throughput decoupling, Proximity Placement Groups for ultra-low inter-VM latency, and Spot VM eviction handling.",
             "https://www.youtube.com/watch?v=KRBFVqgxyo4", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/virtual-machines/overview"),
            ("2.3.2", "Resilient VM Scaling: Availability Sets (Fault/Update Domains) & VM Scale Sets (VMSS Flex)",
             "Rack-isolated Fault Domains & planned-reboot Update Domains vs Availability Zones, VMSS Uniform vs Flexible Orchestration (mixing Spot & On-Demand), and predictive/metric-driven autoscale rules.",
             "https://www.youtube.com/watch?v=2BrckSF7ICI", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/virtual-machine-scale-sets/overview"),
            ("2.3.3", "Azure App Service: App Service Plans, Deployment Slots, VNet Integration & ASE v3",
             "Managed PaaS web hosting, zero-downtime staging-to-production Deployment Slots with warmup probes, Regional VNet Integration + Private Endpoints, and single-tenant App Service Environment (ASE v3).",
             "https://www.youtube.com/watch?v=LxfCMQBn9MQ", "00:00", "Microsoft Learn", "https://learn.microsoft.com/en-us/azure/app-service/overview"),
            ("2.3.4", "Azure Functions: Hosting Plans (Consumption, Flex Consumption, Premium), Triggers & Bindings",
             "Scale-to-zero Consumption vs Flex Consumption (fast cold-start + VNet) vs always-warm Elastic Premium plans, declarative input/output bindings, and Scale Controller event polling.",
             "https://www.youtube.com/watch?v=B0vg8Bxbw3c", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-functions/functions-overview"),
            ("2.3.5", "Durable Functions & Stateful Workflows: Orchestrator Patterns, Fan-Out/Fan-In & Logic Apps",
             "Deterministic event-sourced replay via Durable Task Framework (Function Chaining, Fan-Out/Fan-In, Async HTTP APIs, Human Interaction), Entity Actors, and low-code B2B/SaaS workflows in Azure Logic Apps.",
             "https://www.youtube.com/watch?v=SJTnCGPo6qk", "00:00", "Nick Proud", "https://learn.microsoft.com/en-us/azure/azure-functions/durable/durable-functions-overview"),
        ],
    },
    {
        "num": "2.4",
        "title": "Azure Storage & Enterprise Data Lakes",
        "desc": "Storage redundancy guarantees (LRS to RA-GZRS), Blob tiers and immutability, ADLS Gen2 hierarchical namespaces, SMB/NFS Azure Files & NetApp Files, and Zero-Trust storage security.",
        "concepts": [
            ("2.4.1", "Azure Storage Accounts & Redundancy: LRS, ZRS, GRS, GZRS & RA-GZRS Replication",
             "Synchronous 3-copy single-datacenter LRS vs 3-AZ ZRS (12 9s durability) vs asynchronous cross-region paired replication (GRS/GZRS) and read-access secondary endpoints (RA-GRS/RA-GZRS).",
             "https://www.youtube.com/watch?v=y2rfyV2sQag", "00:00", "DevOps Simplified", "https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy"),
            ("2.4.2", "Azure Blob Storage: Hot, Cool, Cold, Archive Tiers, Lifecycle Policies & Immutable Storage",
             "Storage vs transaction cost optimization across Hot, Cool (30-day min), Cold (90-day min), and offline Archive (180-day min) tiers, automated Lifecycle Management rules, soft delete, and WORM legal holds.",
             "https://www.youtube.com/watch?v=YnFkgLxqrKQ", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-overview"),
            ("2.4.3", "Azure Data Lake Storage Gen2 (ADLS): Hierarchical Namespaces, POSIX ACLs & ABFS Driver",
             "Enabling Hierarchical Namespace (HNS) for atomic O(1) directory renames and deletes instead of O(N) flat-blob prefix scans, fine-grained POSIX ACLs, and high-throughput abfss:// analytics access.",
             "https://www.youtube.com/watch?v=NHn5GAkvlwg", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction"),
            ("2.4.4", "Azure Files & NetApp Files: SMB/NFSv4.1 Cloud Shares, AD Integration & Azure File Sync",
             "Managed multi-protocol SMB 3.1.1 & NFS 4.1 file shares with Entra Kerberos/AD DS ACLs, cloud tiering via Azure File Sync, and bare-metal sub-millisecond Azure NetApp Files for SAP/HPC.",
             "https://www.youtube.com/watch?v=LWKkva4ksdg", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/storage/files/storage-files-introduction"),
            ("2.4.5", "Storage Security & Data Movement: SAS Tokens, Entra RBAC, Customer-Managed Keys & AzCopy",
             "Disabling shared key access in favor of Entra ID RBAC + User Delegation SAS tokens, Storage Firewall + Private Endpoints, Key Vault Customer-Managed Keys (CMK), and high-parallelism AzCopy transfers.",
             "https://www.youtube.com/watch?v=iIUF2E-Ogaw", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/storage/common/storage-security-guide"),
        ],
    },
    {
        "num": "2.5",
        "title": "Azure Relational & Distributed NoSQL Databases",
        "desc": "Azure SQL vCore/Serverless/Hyperscale internals, SQL Managed Instance HA, Cosmos DB partitioning and Request Units, five tunable consistency models, and managed PostgreSQL & Redis.",
        "concepts": [
            ("2.5.1", "Azure SQL Database: vCore vs DTU, Serverless Auto-Pause, Elastic Pools & Hyperscale",
             "Compute-storage separation in Hyperscale (Page Servers + RBPEX cache + Log Service up to 100TB with rapid scale-out read replicas), Elastic Pools for multi-tenant SaaS sharing, and Serverless per-second auto-pause.",
             "https://www.youtube.com/watch?v=S674gxeQr1s", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview"),
            ("2.5.2", "Azure SQL Managed Instance & SQL HA: Zone-Redundant Failover Groups & Active Geo-Replication",
             "Near-100% SQL Server instance compatibility (SQL Agent, Service Broker, cross-DB queries) inside VNet subnets, Always On availability group HA, Active Geo-Replication, and Auto-Failover Groups.",
             "https://www.youtube.com/watch?v=-HTYxfXW3Fo", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/sql-managed-instance-paas-overview"),
            ("2.5.3", "Azure Cosmos DB Core Architecture: Multi-Model APIs, Partition Keys, RUs & Change Feed",
             "Single-digit millisecond SLA across NoSQL/MongoDB/Cassandra/Gremlin/Table APIs, physical vs logical partition key cardinality (20GB limit, avoiding hot partitions), Request Unit (RU/s) budgeting, and event-driven Change Feed.",
             "https://www.youtube.com/watch?v=RbH5F_3w47E", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/cosmos-db/introduction"),
            ("2.5.4", "Cosmos DB Five Consistency Levels: Strong, Bounded Staleness, Session, Consistent Prefix & Eventual",
             "PACELC trade-offs across 5 tunable models: linearizable Strong (2x RU reads), Bounded Staleness (K versions / T seconds lag), read-your-own-writes Session (default), ordered Consistent Prefix, and Eventual.",
             "https://www.youtube.com/watch?v=t1--kZjrG-o", "00:00", "Azure Cosmos DB", "https://learn.microsoft.com/en-us/azure/cosmos-db/consistency-levels"),
            ("2.5.5", "Managed Open-Source Databases & Caching: Azure Database for PostgreSQL Flexible Server & Azure Managed Redis",
             "Zone-redundant PostgreSQL Flexible Server (PgBouncer, pgvector, Burstable/General/Memory-Optimized SKUs) paired with Azure Managed Redis (Enterprise/Cluster active geo-replication, RediSearch & vector similarity).",
             "https://www.youtube.com/watch?v=aP-kn76-emI", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/overview"),
        ],
    },
    {
        "num": "2.6",
        "title": "Azure Containers & Kubernetes Service (AKS)",
        "desc": "AKS control plane and node pools, CNI Overlay and Cilium eBPF networking, Entra Workload Identity and Key Vault CSI secrets, serverless Container Apps with KEDA, and ACR geo-replication.",
        "concepts": [
            ("2.6.1", "Azure Kubernetes Service (AKS) Architecture: Managed Control Plane, System vs User Node Pools & HA",
             "Free vs Uptime-SLA (99.95% AZ) managed control plane, isolating kube-system pods onto System Node Pools, scaling stateless/GPU/Spot User Node Pools across Availability Zones, and Node Autoprovisioning (Karpenter).",
             "https://www.youtube.com/watch?v=gksFrKiZjMc", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/aks/what-is-aks"),
            ("2.6.2", "AKS Networking Models: Kubenet, Azure CNI Overlay, CNI Powered by Cilium & Gateway API",
             "Preventing VNet IP exhaustion with Azure CNI Overlay (private pod CIDR + VNet nodes), eBPF high-performance kube-proxy replacement & NetworkPolicy enforcement via Cilium, and Managed Gateway API / AGIC ingress.",
             "https://www.youtube.com/watch?v=6TZsd4toIbg", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/aks/concepts-network"),
            ("2.6.3", "AKS Identity, Secrets & Policy: Entra Workload Identity, Key Vault CSI Driver & Azure Policy",
             "Federating Kubernetes ServiceAccount OIDC tokens directly to Entra Managed Identities (replacing deprecated aad-pod-identity), mounting Key Vault secrets via Secrets Store CSI Driver, and OPA Gatekeeper policy guardrails.",
             "https://www.youtube.com/watch?v=Xr6mHiki9yc", "00:00", "Azure Kubernetes Service (AKS)", "https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview"),
            ("2.6.4", "Azure Container Apps (ACA): Serverless Microservices, Dapr Sidecars & KEDA Event Autoscaling",
             "Kubernetes-powered PaaS without cluster management: scale-to-zero HTTP/event workloads via KEDA (Service Bus/Kafka/HTTP), Dapr pub/sub & state sidecars, traffic-splitting revisions, and GPU serverless workloads.",
             "https://www.youtube.com/watch?v=0HwQfsa03K8", "00:00", "Microsoft DevRadio", "https://learn.microsoft.com/en-us/azure/container-apps/overview"),
            ("2.6.5", "Azure Container Registry (ACR) & Container Instances (ACI): Geo-Replication, ACR Tasks & Bursting",
             "Premium OCI artifact registries with multi-region geo-replication, Private Link, automated OS/base-image patch rebuilds via ACR Tasks, Artifact Streaming, and AKS Virtual Nodes bursting to serverless ACI.",
             "https://www.youtube.com/watch?v=OL9T6ovxzAE", "00:00", "Microsoft Learn", "https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro"),
        ],
    },
    {
        "num": "2.7",
        "title": "Azure Messaging, Event Streaming & API Management",
        "desc": "Enterprise Service Bus queues and FIFO sessions, Event Hubs Kafka-compatible high-throughput ingestion, reactive Event Grid routing, messaging selection patterns, and APIM gateway governance.",
        "concepts": [
            ("2.7.1", "Azure Service Bus: Enterprise Queues, Topics/Subscriptions, Sessions (FIFO) & Dead-Lettering",
             "AMQP 1.0 enterprise broker: point-to-point Queues vs filtered pub/sub Topics, ordered FIFO message Sessions, Peek-Lock at-least-once leases, duplicate detection, and Dead-Letter Queue (DLQ) poison-message isolation.",
             "https://www.youtube.com/watch?v=HrK1UlPBkEY", "00:00", "Nick Chapsas", "https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview"),
            ("2.7.2", "Azure Event Hubs: Partitioned Kafka-Compatible Ingestion, Consumer Groups & Capture to ADLS",
             "Append-only partitioned telemetry stream handling millions of events/sec, partition key ordering, independent Consumer Groups with checkpoint offsets, Kafka protocol head-end compatibility, and zero-code ADLS Capture.",
             "https://www.youtube.com/watch?v=358TuU88Nvg", "00:00", "Azure Messaging & Stream Processing - \"Subscribe!\"", "https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-about"),
            ("2.7.3", "Azure Event Grid: Reactive Event Routing, System Topics, CloudEvents & Pull/Push Delivery",
             "Serverless event broker for discrete state-change notifications (BlobCreated, ResourceWriteSuccess), CNCF CloudEvents v1.0 schema, subject/attribute filtering, and webhook push retries or MQTT/HTTP pull delivery.",
             "https://www.youtube.com/watch?v=TujzkSxJzIA", "00:00", "Adam Marczak - Azure for Everyone", "https://learn.microsoft.com/en-us/azure/event-grid/overview"),
            ("2.7.4", "Azure Storage Queues vs Service Bus vs Event Hubs vs Event Grid: Architectural Decision Matrix",
             "Choosing the right primitive: Commands/transactions with DLQ & ordering (Service Bus) vs 64KB simple backlog (Storage Queues) vs high-throughput time-series streams (Event Hubs) vs reactive pub/sub discrete events (Event Grid).",
             "https://www.youtube.com/watch?v=MQrDqIj2GXY", "00:00", "Azure Counsel", "https://learn.microsoft.com/en-us/azure/event-grid/compare-messaging-services"),
            ("2.7.5", "Azure API Management (APIM): Gateways, Policies (Rate Limit/JWT), Developer Portal & GenAI Gateway",
             "Centralized API facade with inbound/outbound XML policies (validate-jwt, rate-limit-by-key, Azure OpenAI token-limit/semantic caching), VNet internal mode, Developer Portal, and containerized Self-Hosted Gateways.",
             "https://www.youtube.com/watch?v=PXtFq5wmGt0", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts"),
        ],
    },
    {
        "num": "2.8",
        "title": "Azure Data Analytics, Fabric, Databricks & AI Services",
        "desc": "Microsoft Fabric & OneLake lakehouse unification, Azure Databricks Unity Catalog & Photon, Data Factory & Synapse pipelines, Azure AI Foundry / OpenAI resiliency, and Azure AI Search hybrid RAG.",
        "concepts": [
            ("2.8.1", "Microsoft Fabric & OneLake: Lakehouse Architecture, Delta Parquet, Direct Lake & Capacities",
             "Unified SaaS analytics platform sharing a single OneLake Delta-Parquet copy across Spark, Warehouse, Real-Time Intelligence, and Power BI Direct Lake mode (zero-copy memory loading) governed by F-SKU capacities.",
             "https://www.youtube.com/watch?v=GbxVsi94DrE", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview"),
            ("2.8.2", "Azure Databricks: Unity Catalog, Photon Vectorized Engine, Medallion Lakehouse & VNet Injection",
             "Control-plane vs VNet-injected data-plane architecture, C++ vectorized Photon engine, Bronze/Silver/Gold Delta Lake medallion pipelines, and centralized Unity Catalog fine-grained ACLs, lineage & audit logging.",
             "https://www.youtube.com/watch?v=p73ud9kjujI", "00:00", "Sunny Savita", "https://learn.microsoft.com/en-us/azure/databricks/introduction/"),
            ("2.8.3", "Azure Data Factory (ADF) & Synapse Analytics: Integration Runtimes, Mapping Data Flows & Serverless SQL",
             "Orchestrating hybrid ETL/ELT pipelines using Azure, Self-Hosted (on-prem private network), and Managed VNet Integration Runtimes, Spark-backed Mapping Data Flows, and pay-per-TB Synapse Serverless SQL queries.",
             "https://www.youtube.com/watch?v=weiHOeje-QA", "00:00", "Adam Marczak - Azure for Everyone", "https://learn.microsoft.com/en-us/azure/data-factory/introduction"),
            ("2.8.4", "Azure AI Foundry & Azure OpenAI Service: Managed Endpoints, PTU vs PayGo, Content Safety & Private RAG",
             "Enterprise LLM hosting with Entra RBAC, Private Endpoints, Provisioned Throughput Units (PTU) for deterministic latency vs Global/DataZone Standard PayGo, APIM spillover routing, and Azure AI Content Safety guardrails.",
             "https://www.youtube.com/watch?v=HnUNi1RMMTA", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/ai-services/openai/overview"),
            ("2.8.5", "Azure AI Search & Document Intelligence: Hybrid Vector + BM25 Semantic Ranking & Indexer Pipelines",
             "Production RAG retrieval combining HNSW vector similarity with BM25 lexical search via Reciprocal Rank Fusion (RRF), L2 transformer Semantic Ranker reranking, document chunking skillsets, and document-level ACL trimming.",
             "https://www.youtube.com/watch?v=RwF7iPnIbOw", "00:00", "Cloud + AI Architect", "https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search"),
        ],
    },
    {
        "num": "2.9",
        "title": "Azure Security, Key Vault, Defender & Sentinel",
        "desc": "Key Vault and Managed HSM secret lifecycle, Defender for Cloud CSPM/CWPP posture, Microsoft Sentinel KQL SIEM/SOAR automation, DDoS/WAF/Confidential Compute, and Entra Conditional Access.",
        "concepts": [
            ("2.9.1", "Azure Key Vault & Managed HSM: Secrets, Keys, Certificates, Rotation & Private Endpoint Access",
             "RBAC data-plane permissions vs legacy access policies, FIPS 140-3 Level 3 Managed HSM for CMK BYOK, automated TLS certificate renewal, soft-delete + purge protection, and Private Link isolation.",
             "https://www.youtube.com/watch?v=kP7KpfToMkg", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/key-vault/general/overview"),
            ("2.9.2", "Microsoft Defender for Cloud: CSPM Secure Score, CWPP Container/VM Agents & Multi-Cloud Security",
             "Cloud Security Posture Management (CSPM) attack-path analysis & Secure Score across Azure/AWS/GCP, Just-in-Time VM access, agentless vulnerability scanning, and Cloud Workload Protection (CWPP) for Storage/SQL/AKS.",
             "https://www.youtube.com/watch?v=eWcoMi_nQt4", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction"),
            ("2.9.3", "Microsoft Sentinel (Cloud SIEM/SOAR): Data Connectors, KQL Analytics Rules & Automated Playbooks",
             "Cloud-native SIEM built on Log Analytics: ingesting Entra/Defender/firewall telemetry, scheduled KQL threat detection rules, MITRE ATT&CK entity graphs, and Logic Apps SOAR automated containment playbooks.",
             "https://www.youtube.com/watch?v=rE-qgIgDCq8", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/sentinel/overview"),
            ("2.9.4", "Azure DDoS Protection, Web Application Firewall (WAF) & Confidential Computing (SEV-SNP/TDX)",
             "Volumetric L3/L4 Azure DDoS Network/IP Protection with adaptive tuning, L7 OWASP CRS WAF bot/SQLi mitigation on Front Door/App Gateway, and hardware-encrypted memory enclaves (AMD SEV-SNP / Intel TDX).",
             "https://www.youtube.com/watch?v=q8DuY7zYfS4", "00:00", "Microsoft Azure", "https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-overview"),
            ("2.9.5", "Microsoft Entra Conditional Access, MFA Enforcement & Identity Protection Risk Policies",
             "Zero-Trust policy decision engine evaluating user/sign-in risk, device compliance (Intune), location, and auth strength (FIDO2 passkeys) before issuing tokens, plus token protection & Continuous Access Evaluation (CAE).",
             "https://www.youtube.com/watch?v=DFwERh9Xxk0", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview"),
        ],
    },
    {
        "num": "2.10",
        "title": "Azure Observability, Reliability & Disaster Recovery",
        "desc": "Azure Monitor metrics & Data Collection Rules, Log Analytics KQL pipelines, Application Insights with OpenTelemetry, Azure Backup & Site Recovery RPO/RTO patterns, and Chaos Studio fault injection.",
        "concepts": [
            ("2.10.1", "Azure Monitor Architecture: Platform Metrics, Activity Logs, Azure Monitor Agent (AMA) & DCRs",
             "Unified telemetry pipeline: real-time time-series Platform Metrics, Subscription Activity Logs, Resource Diagnostic Settings, and unified Azure Monitor Agent (AMA) filtering/routing via Data Collection Rules (DCRs).",
             "https://www.youtube.com/watch?v=Z1zDlXCwI9k", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-monitor/overview"),
            ("2.10.2", "Log Analytics Workspaces & KQL: Kusto Query Language Aggregations, Joins & Alert Processing Rules",
             "Analytics vs Basic vs Auxiliary log table tiers for cost control, high-speed KQL pipeline queries (`where`, `summarize`, `join`, `render`), Action Groups, and Alert Processing Rules for maintenance suppression.",
             "https://www.youtube.com/watch?v=Pl8n6GaWEo0", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-query-overview"),
            ("2.10.3", "Application Insights & OpenTelemetry: Distributed Tracing, Application Map, Live Metrics & Smart Detection",
             "Azure Monitor OpenTelemetry Distro auto-instrumentation, W3C TraceContext end-to-end dependency correlation across microservices, Application Map bottleneck detection, tail-based sampling, and Live Metrics Stream.",
             "https://www.youtube.com/watch?v=YlbQZCJjRZU", "00:00", "Milan Jovanović", "https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview"),
            ("2.10.4", "Business Continuity & DR: Azure Backup, Azure Site Recovery (ASR) & RPO/RTO Architecture Patterns",
             "Immutable Recovery Services & Backup Vaults for ransomware-resilient snapshots vs continuous block replication via Azure Site Recovery (ASR) across regions, recovery plans, non-disruptive DR drills, and RPO/RTO SLAs.",
             "https://www.youtube.com/watch?v=8fvO3WArG-Y", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview"),
            ("2.10.5", "Chaos Engineering & Resiliency: Azure Chaos Studio Fault Injection & Well-Architected Reliability Review",
             "Controlled fault-injection experiments (AKS pod kills, NSG blackholes, Key Vault throttling, Cosmos DB failovers) with target permissions and automated stop criteria to validate composite SLAs before outages hit.",
             "https://www.youtube.com/watch?v=IkEQm6m46Ow", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview"),
        ],
    },
    {
        "num": "2.11",
        "title": "Azure Infrastructure as Code (Bicep/Terraform), DevOps & FinOps",
        "desc": "Bicep declarative IaC and Deployment Stacks, Terraform azurerm/azapi with Entra OIDC, Azure DevOps & GitHub Actions delivery, Azure Arc hybrid fleet control, and Azure FinOps cost engineering.",
        "concepts": [
            ("2.11.1", "Azure Resource Manager (ARM) Templates vs Bicep: Declarative DSL, Modules, What-If & Template Specs",
             "Transpiling clean Bicep DSL to ARM JSON with zero-day resource API support, Azure Container Registry private Bicep modules, pre-flight What-If drift previews, Template Specs, and Deployment Stacks lifecycle ownership.",
             "https://www.youtube.com/watch?v=_yvb6NVx61Y", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview"),
            ("2.11.2", "Terraform on Azure: azurerm/azapi Providers, Remote State in Blob Storage & Entra OIDC Federation",
             "Combining azurerm stability with azapi zero-day ARM schema coverage, Blob Storage remote backend with blob lease locking, and secretless CI/CD authentication using Entra Workload Identity OIDC.",
             "https://www.youtube.com/watch?v=JKVkblsp3cM", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/developer/terraform/overview"),
            ("2.11.3", "Azure DevOps & GitHub Actions: YAML Pipelines, Environments, Federated Service Connections & OIDC",
             "Multi-stage YAML CI/CD with approval gates and Workload Identity Federation (no expiring client secrets), Managed DevOps Pools, and progressive Blue/Green or Canary rollouts to App Service and AKS.",
             "https://www.youtube.com/watch?v=FeSMRFkaRIU", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/devops/pipelines/get-started/what-is-azure-pipelines"),
            ("2.11.4", "Azure Arc & Hybrid Multi-Cloud: Arc-Enabled Servers, Kubernetes GitOps & Custom Locations",
             "Projecting on-premises, AWS, and GCP VMs and Kubernetes clusters into ARM as first-class resources with Azure Policy, Flux v2 GitOps cluster configs, Defender for Cloud, and Arc-enabled data services.",
             "https://www.youtube.com/watch?v=lF3ok3FU5IE", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/azure-arc/overview"),
            ("2.11.5", "Azure FinOps & Cost Optimization: Cost Management Budgets, Advisor, Reservations vs Azure Savings Plans",
             "Eliminating cloud waste: tagging/Cost Analysis, automated budget alerts, Azure Hybrid Benefit BYOL licensing, 1-3yr specific Reserved Instances vs flexible cross-family Azure Savings Plans for Compute, and Spot capacity.",
             "https://www.youtube.com/watch?v=lBnKBV2r6lI", "00:00", "John Savill's Technical Training", "https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/overview-cost-management"),
        ],
    },
]

AZURE_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://learn.microsoft.com/en-us/azure/" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">Microsoft Learn: Azure Documentation Hub</span><span class="res-source">Microsoft</span></a>
<a class="res-link" href="https://learn.microsoft.com/en-us/azure/architecture/" rel="noopener" target="_blank"><span class="res-icon">🏛️</span><span class="res-title">Azure Architecture Center &amp; Reference Topologies</span><span class="res-source">Microsoft</span></a>
<a class="res-link" href="https://learn.microsoft.com/en-us/azure/well-architected/" rel="noopener" target="_blank"><span class="res-icon">📐</span><span class="res-title">Azure Well-Architected Framework</span><span class="res-source">Microsoft</span></a>
<a class="res-link" href="https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/" rel="noopener" target="_blank"><span class="res-icon">🧭</span><span class="res-title">Cloud Adoption Framework &amp; Landing Zones</span><span class="res-source">Microsoft</span></a>
<a class="res-link" href="https://www.youtube.com/playlist?list=PLlVtbbG169nGccbp8VSpAozu3w9xSQJoY" rel="noopener" target="_blank"><span class="res-icon">🎥</span><span class="res-title">John Savill's Azure Master Class v3 Playlist</span><span class="res-source">YouTube</span></a>
<a class="res-link" href="https://learn.microsoft.com/en-us/azure/architecture/aws-professional/services" rel="noopener" target="_blank"><span class="res-icon">🗺️</span><span class="res-title">Azure vs AWS Service Comparison Map</span><span class="res-source">Microsoft</span></a>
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
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Microsoft Learn Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')

        out.append('</ol>')
        out.append('</div>')
    return '\n'.join(out)


def update_section_2(sec2_text, standalone=False):
    sec2_new = sec2_text

    if standalone:
        # Clean stray focus-bar-right block and fix missing domain-focus-bar wrapper
        sec2_new = re.sub(
            r'<div id="azure"></div>\s*(?:<div class="domain-focus-bar">[\s\S]*?</div>\s*)?(?:<div class="focus-bar-right">[\s\S]*?</div>\s*</div>)?',
            '''<div id="azure"></div>
<div class="domain-focus-bar">
<div class="focus-bar-left">
<span class="focus-bar-pill">Domain 2 of 16</span>
<span class="focus-bar-title">Microsoft Azure Cloud</span>
<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>
</div>
</div>
''',
            sec2_new,
            count=1
        )
    else:
        sec2_new = re.sub(
            r'<span class="focus-bar-stats">[^<]+</span>',
            '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
            sec2_new,
            count=1
        )

    sec2_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec2_new,
        count=1
    )
    sec2_new = re.sub(
        r'<div class="pct-text" data-pp-text="2">[^<]+</div>',
        '<div class="pct-text" data-pp-text="2">0 / 55</div>',
        sec2_new,
        count=1
    )
    sec2_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
<div class="tagline">Enterprise Microsoft Azure architecture: Entra ID zero-trust governance, hub-spoke VNet &amp; Private Link networking, VMSS/App Service/Functions compute, ADLS Gen2 storage, SQL Hyperscale &amp; Cosmos DB, AKS &amp; Container Apps, Service Bus/Event Hubs/APIM, Microsoft Fabric &amp; Azure OpenAI, Sentinel security, OpenTelemetry observability, and Bicep/Terraform/Arc IaC.</div>
<div class="row"><b>Core Focus:</b> Management groups &amp; Azure Policy, Managed Identities &amp; Entra OIDC, Private Endpoints DNS, Cosmos DB 5 consistency levels, AKS Cilium + Workload Identity, Event Grid vs Service Bus vs Event Hubs, and Log Analytics KQL.</div>
<div class="row"><b>Production Trade-offs:</b> Service Endpoints vs Private Link NICs, Consumption vs Flex/Premium Functions, AKS vs Azure Container Apps, Strong vs Session consistency RU cost, and Bicep Deployment Stacks vs Terraform + azapi.</div>
</div>
''',
        sec2_new,
        count=1
    )
    sec2_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        AZURE_RESOURCES_HTML + '\n',
        sec2_new,
        count=1
    )

    subs_html = render_subsections_html(AZURE_SUBSECTIONS)
    sub_start = sec2_new.find('<div class="subsection">')
    sub_end = sec2_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-2")
    return sec2_new[:sub_start] + subs_html + '\n' + sec2_new[sub_end:]


def expand_tech_azure():
    p = os.path.join(ROOT, 'tech_azure.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Enterprise Cloud Architecture &middot; Masterclass 02 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise Microsoft Azure cloud architecture: Entra ID &amp; Managed Identities, VNet &amp; Private Link networking, VMSS, App Service &amp; Durable Functions, ADLS Gen2, SQL Hyperscale &amp; Cosmos DB, AKS &amp; Container Apps, Service Bus/Event Hubs/APIM, Fabric &amp; Azure OpenAI, Defender/Sentinel, Azure Monitor KQL &amp; Bicep/Terraform/FinOps.</p>',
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

    sec2_match = re.search(r'(<section class="section domain-section"[^>]*id="section-2"[\s\S]*?</section>)', html)
    if not sec2_match:
        raise ValueError("Could not find section-2 in tech_azure.html")
    sec2_text = sec2_match.group(1)
    sec2_new = update_section_2(sec2_text, standalone=True)
    html = html.replace(sec2_text, sec2_new, 1)

    # Wire #theme-toggle cleanly to shared navbar theme button if not already wired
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
    print("Saved tech_azure.html successfully!")


def expand_cloud_hub():
    p = os.path.join(ROOT, 'cloud_aws_azure.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-azure in Multi-Cloud Command Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-azure"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-azure in cloud_aws_azure.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Entra ID &amp; Managed Identities, VNet &amp; Private Link, VMSS/App Service/Functions, ADLS Gen2, SQL Hyperscale &amp; Cosmos DB, AKS &amp; Container Apps, Service Bus/Event Hubs/APIM, Fabric, AI Foundry, Sentinel &amp; Bicep.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Entra ID, Networking, AKS, Cosmos DB, Fabric &amp; AI</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-azure in cloud_aws_azure.html")

    # 2. Update section-2 inside cloud_aws_azure.html
    sec2_match = re.search(r'(<section class="section domain-section"[^>]*id="section-2"[\s\S]*?</section>)', html)
    if not sec2_match:
        raise ValueError("Could not find section-2 in cloud_aws_azure.html")
    sec2_text = sec2_match.group(1)
    sec2_new = update_section_2(sec2_text, standalone=False)
    html = html.replace(sec2_text, sec2_new, 1)
    print("Updated section-2 in cloud_aws_azure.html")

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
    expand_tech_azure()
    expand_cloud_hub()
    print("Finished expanding Microsoft Azure Cloud Architecture Masterclass!")
