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


# 55 Concepts across 11 Subsections (9.1.1 to 9.11.5)
CICD_SUBSECTIONS = [
    {
        "num": "9.1",
        "title": "CI/CD Foundations, Branching Models & Software Delivery Mechanics",
        "desc": "Core continuous integration and delivery paradigms, trunk-based branching with merge queues, automated semantic versioning, immutable build-once promotion, and monorepo vs polyrepo CI topologies.",
        "concepts": [
            ("9.1.1", "CI vs Continuous Delivery vs Continuous Deployment: Merge Gates, Release Candidates & Blast Radius",
             "Distinguishing automated mainline verification (CI), always-releasable artifact pipelines with manual approval gates (Continuous Delivery), and fully automated production releases (Continuous Deployment).",
             "https://www.youtube.com/watch?v=LNLKZ4Rvk8w", "00:00", "IBM Technology", "https://martinfowler.com/articles/continuousIntegration.html"),
            ("9.1.2", "Trunk-Based Development, Short-Lived Branches, Merge Queues & Stacked PRs",
             "Eliminating long-lived branch merge hell through daily mainline integration, short-lived pull requests, serialized GitHub/GitLab Merge Queues on high-velocity repos, and stacked diff workflows.",
             "https://www.youtube.com/watch?v=C1SXUjG7T9Q", "00:00", "Octopus Deploy", "https://trunkbaseddevelopment.com/"),
            ("9.1.3", "Semantic Versioning (SemVer), Conventional Commits & Automated Changelogs",
             "Mapping feat/fix/BREAKING CHANGE commit trailers to MAJOR.MINOR.PATCH version increments and automating release notes and Git tags via Release Please or semantic-release.",
             "https://www.youtube.com/watch?v=q3qE2nJRuYM", "00:00", "Julie Ng", "https://semver.org/"),
            ("9.1.4", "Build-Once-Promote-Everywhere Principle, Immutable Artifacts & Environment Parity",
             "Compiling a single immutable artifact in CI and promoting that exact digest across staging and production with externalized config, preventing rebuild drift between environments.",
             "https://www.youtube.com/watch?v=qWj0UcAYVtY", "00:00", "DevOpsAnalyst", "https://12factor.net/build-release-run"),
            ("9.1.5", "Monorepo vs Polyrepo CI Topologies: Path Filtering, Affected Graphs & Sparse Checkout",
             "Scaling monorepo pipelines by computing affected target graphs, filtering workflow triggers by changed paths, using git sparse-checkout, and coordinating cross-service release cadences.",
             "https://www.youtube.com/watch?v=JuVZvmAMgQI", "00:00", "Code with tkssharma", "https://turbo.build/repo/docs"),
        ],
    },
    {
        "num": "9.2",
        "title": "Hermetic Builds, Build Systems, Caching & Test Automation",
        "desc": "Deterministic hermetic toolchains (Nix Flakes), distributed monorepo build caching (Bazel/Turborepo/Nx), the automated testing pyramid, consumer-driven Pact contract testing, and parallel test sharding.",
        "concepts": [
            ("9.2.1", "Deterministic & Hermetic Builds: Lockfiles, Reproducible Toolchains & Nix Flakes",
             "Eliminating 'works on my machine' drift using pinned compiler/OS inputs, cryptographic lockfiles, isolated build sandboxes, and declarative Nix Flake environments.",
             "https://www.youtube.com/watch?v=JCeYq72Sko0", "00:00", "Vimjoyer", "https://nixos.org/manual/nix/stable/command-ref/new-cli/nix3-flake"),
            ("9.2.2", "Monorepo Build & Remote Caching Engines: Bazel Remote Execution, Turborepo & Nx",
             "Content-addressable build action caching across CI workers and developer laptops via Bazel Remote Execution, Turborepo, and Nx Cloud to skip unchanged rebuilds.",
             "https://www.youtube.com/watch?v=t3OJn4LseY4", "00:00", "The Automation Stack", "https://bazel.build/basics"),
            ("9.2.3", "Automated Testing Pyramid in CI: Unit, Testcontainers Integration & Smoke Gates",
             "Balancing millisecond unit tests, real database/broker Testcontainers integration suites, and lean post-deploy smoke checks for high signal without sluggish CI queues.",
             "https://www.youtube.com/watch?v=jKQs1s4ygxI", "00:00", "BazAI", "https://martinfowler.com/articles/practical-test-pyramid.html"),
            ("9.2.4", "Consumer-Driven Contract Testing (Pact), OpenAPI Diffing & Schema Compatibility Gates",
             "Replacing brittle shared E2E staging environments with Pact consumer expectations, provider verification, can-i-deploy broker gates, and OpenAPI/Protobuf breaking-change checks.",
             "https://www.youtube.com/watch?v=IetyhDr48RI", "00:00", "PactFlow", "https://docs.pact.io/"),
            ("9.2.5", "Parallel Test Sharding, Intelligent Test Selection & Flaky Test Quarantine",
             "Splitting large E2E/Playwright suites across parallel CI shards by historical timing, selecting impacted tests, isolating shared state, and quarantining flaky specs.",
             "https://www.youtube.com/watch?v=6hDOrLduGL4", "00:00", "Klytron — Systems & AI", "https://playwright.dev/docs/test-sharding"),
        ],
    },
    {
        "num": "9.3",
        "title": "GitHub Actions Architecture, Reusable Workflows & Runners at Scale",
        "desc": "Workflow DAGs and matrix concurrency, reusable workflow_call templates with mandatory SHA pinning, secretless OIDC cloud federation, autoscaling Kubernetes ARC runners, and BuildKit GHA caching.",
        "concepts": [
            ("9.3.1", "GitHub Actions Core: Events, Job DAGs (needs:), Matrix Builds & Concurrency Controls",
             "Anatomy of workflow YAML triggers, inter-job needs dependencies, cross-platform matrix strategies with fail-fast tuning, concurrency cancel-in-progress, and least-privilege GITHUB_TOKEN.",
             "https://www.youtube.com/watch?v=R8_veQiYBjI", "00:00", "TechWorld with Nana", "https://docs.github.com/en/actions/writing-workflows/quickstart"),
            ("9.3.2", "Reusable Workflows (workflow_call), Composite Actions & Mandatory Commit-SHA Pinning",
             "Eliminating YAML sprawl across microservices via centralized workflow_call templates and composite actions while pinning third-party actions to immutable 40-char commit SHAs.",
             "https://www.youtube.com/watch?v=lRypYtmbKMs", "00:00", "CoderDave", "https://docs.github.com/en/actions/sharing-automations/reusing-workflows"),
            ("9.3.3", "Secretless Cloud Federation: GitHub Actions OIDC (id-token: write) with AWS, Azure & GCP",
             "Replacing static cloud access keys with ephemeral OpenID Connect JWTs bound to repo/branch/environment subject claims and short-lived STS/Workload Identity credentials.",
             "https://www.youtube.com/watch?v=Io5UFJlEJKc", "00:00", "GitHub", "https://docs.github.com/en/actions/concepts/security/openid-connect"),
            ("9.3.4", "Ephemeral Self-Hosted Runners on Kubernetes: Actions Runner Controller (ARC) Scale Sets",
             "Deploying autoscaling ephemeral runner pods inside private VPCs via Kubernetes Actions Runner Controller (ARC) to access internal services without persistent runner drift.",
             "https://www.youtube.com/watch?v=lD0t-UgKfEo", "00:00", "Anton Putra", "https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners-with-actions-runner-controller/about-actions-runner-controller"),
            ("9.3.5", "Pipeline Acceleration: BuildKit GHA/Registry Caching, Dependency Caches & Artifacts",
             "Cutting container build times by 5-10x with BuildKit type=gha and registry cache backends, actions/cache key hashing, and scoped workflow artifact retention.",
             "https://www.youtube.com/watch?v=6zauXKuBBaU", "00:00", "ZaheerZK", "https://docs.docker.com/build/ci/github-actions/cache/"),
        ],
    },
    {
        "num": "9.4",
        "title": "Enterprise CI Engines: GitLab CI, Jenkins, Tekton & Dagger",
        "desc": "GitLab DAG and dynamic child pipelines, distributed Jenkins controller-agent scaling with JCasC, Declarative Jenkinsfiles and Shared Libraries, Kubernetes-native Tekton CRDs, and programmable Dagger pipelines.",
        "concepts": [
            ("9.4.1", "GitLab CI/CD Internals: .gitlab-ci.yml DAG (needs:), Child Pipelines & Review Apps",
             "Optimizing GitLab pipelines with Directed Acyclic Graph needs: execution, dynamic parent-child YAML generation, ephemeral merge-request Review Apps, and Runner executors.",
             "https://www.youtube.com/watch?v=qP8kir2GUgo", "00:00", "TechWorld with Nana", "https://docs.gitlab.com/ee/ci/"),
            ("9.4.2", "Jenkins Scale Architecture: Controller-Agent Topology, Ephemeral K8s Pods & JCasC",
             "Offloading all builds from the Jenkins controller onto ephemeral Kubernetes agent pods and managing controller state declaratively via Jenkins Configuration as Code (JCasC).",
             "https://www.youtube.com/watch?v=N52Bg-JcKKg", "00:00", "BECOME A TECH PRO", "https://www.jenkins.io/doc/book/architecting-for-scale/"),
            ("9.4.3", "Declarative Jenkinsfiles, Groovy Shared Libraries & Credential Isolation",
             "Standardizing multibranch pipelines with Declarative agent/stages/parallel/post blocks, centralizing org logic in versioned Groovy Shared Libraries, and masking bound credentials.",
             "https://www.youtube.com/watch?v=7KCS70sCoK0", "00:00", "TechWorld with Nana", "https://www.jenkins.io/doc/book/pipeline/syntax/"),
            ("9.4.4", "Cloud-Native CI with Kubernetes CRDs: Tekton Tasks, Pipelines, Workspaces & Triggers",
             "Running serverless containerized CI natively on Kubernetes using Tekton Tasks, PipelineRuns, PVC Workspaces, EventListeners, and Tekton Chains provenance.",
             "https://www.youtube.com/watch?v=7mvrpxz_BfE", "00:00", "DevOps & AI Toolkit", "https://tekton.dev/docs/"),
            ("9.4.5", "Code-Native & Hybrid CI Engines: Dagger Programmable Pipelines & Local-CI Parity",
             "Writing testable CI workflows in Go, Python, or TypeScript with Dagger and BuildKit so pipelines execute identically on a developer workstation and any CI vendor.",
             "https://www.youtube.com/watch?v=oosQ3z_9UEM", "00:00", "DevOps & AI Toolkit", "https://docs.dagger.io/"),
        ],
    },
    {
        "num": "9.5",
        "title": "Artifact Registries, Container Pipelines & Release Packaging",
        "desc": "Enterprise artifact registries and proxy caches, multi-stage Distroless OCI pipelines promoted by SHA-256 digest, binary and Helm OCI packaging, database expand-contract CI/CD, and registry retention governance.",
        "concepts": [
            ("9.5.1", "Enterprise Artifact Registries: JFrog Artifactory, Sonatype Nexus, GHCR & Proxy Caching",
             "Hosting private npm/PyPI/Maven/OCI repositories, proxying upstream registries to survive public outages, and organizing staging-to-release promotion repositories.",
             "https://www.youtube.com/watch?v=W8eBHd3BlOc", "00:00", "Sonatype", "https://help.sonatype.com/en/sonatype-nexus-repository.html"),
            ("9.5.2", "OCI Container Pipelines: Multi-Stage Buildx, Distroless Images & Digest (@sha256) Promotion",
             "Stripping compilers and shells via multi-stage builds into Distroless/Chainguard images, targeting amd64/arm64 with Buildx, and deploying immutable @sha256 digests.",
             "https://www.youtube.com/watch?v=_Q9KSFUZH0c", "00:00", "Depot", "https://docs.docker.com/build/building/multi-stage/"),
            ("9.5.3", "Binary & Chart Distribution: GoReleaser, PyPI/npm Provenance & Helm OCI Registries",
             "Automating cross-compiled binary releases, checksums, Homebrew taps, and pushing signed Helm charts natively as OCI artifacts to container registries.",
             "https://www.youtube.com/watch?v=JFhzuIffPCo", "00:00", "Code With Cypert", "https://goreleaser.com/intro/"),
            ("9.5.4", "Infrastructure & Database CI/CD: Terraform Gates & Zero-Downtime Expand-Contract Migrations",
             "Running Flyway/Liquibase/Prisma schema migrations safely in CI using backwards-compatible Expand-Migrate-Contract phases so old and new app replicas coexist cleanly.",
             "https://www.youtube.com/watch?v=cw5K2O4AHJc", "00:00", "Web Dev Cody", "https://www.prisma.io/dataguide/types/relational/expand-and-contract-pattern"),
            ("9.5.5", "Artifact Lifecycle Governance: Retention Policies, Tag Immutability & Garbage Collection",
             "Preventing mutable tag overwrites with registry immutability rules, pruning untagged/stale dev images via lifecycle policies, and running safe registry blob garbage collection.",
             "https://www.youtube.com/watch?v=1qw1oZH-OKg", "00:00", "MSFT WebCast", "https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html"),
        ],
    },
    {
        "num": "9.6",
        "title": "Progressive Delivery, Zero-Downtime Rollouts & Feature Management",
        "desc": "Kubernetes rolling updates with PDBs, Blue/Green traffic cutovers, automated canary metric analysis (Argo Rollouts/Flagger), dark traffic shadowing, and feature-flag release decoupling.",
        "concepts": [
            ("9.6.1", "Rolling Updates & Recreate Strategies: maxSurge, Readiness Probes & PodDisruptionBudgets",
             "Tuning maxSurge/maxUnavailable, preStop SIGTERM connection draining, readiness gating, and PodDisruptionBudgets (PDB) to guarantee capacity during rollouts and node drains.",
             "https://www.youtube.com/watch?v=e2HjRrmXMDw", "00:00", "Anton Putra", "https://kubernetes.io/docs/concepts/workloads/pods/disruptions/"),
            ("9.6.2", "Blue/Green Deployments: Instant Traffic Cutover, Parallel Readiness & Fast Rollbacks",
             "Running parallel active and idle production stacks, validating smoke tests on preview endpoints, switching load balancer/Service selectors atomically, and keeping warm rollback targets.",
             "https://www.youtube.com/watch?v=AWVTKBUnoIg", "00:00", "ByteByteGo", "https://martinfowler.com/bliki/BlueGreenDeployment.html"),
            ("9.6.3", "Canary Releases & Automated Metric Analysis: Argo Rollouts, Flagger & Prometheus Gates",
             "Shifting weighted Layer 7 traffic (1% -> 5% -> 25% -> 100%) while Argo Rollouts or Flagger continuously query Prometheus error rates and p99 latency to auto-promote or abort.",
             "https://www.youtube.com/watch?v=Z3E9newfGSw", "00:00", "Cloud + AI Architect", "https://argo-rollouts.readthedocs.io/en/stable/"),
            ("9.6.4", "Traffic Shadowing (Dark Mirroring), Ring Deployments & Blast-Radius Cell Architecture",
             "Asynchronously mirroring live production requests to shadow deployments via Istio/Envoy without impacting users, paired with progressive internal-to-global deployment rings.",
             "https://www.youtube.com/watch?v=zrMtDwUq1DE", "00:00", "Rammohan Pratapa", "https://istio.io/latest/docs/tasks/traffic-management/mirroring/"),
            ("9.6.5", "Feature Flags & Release Decoupling: OpenFeature, Dark Launches & Kill-Switch Hygiene",
             "Separating code deployment from feature activation with OpenFeature/LaunchDarkly targeting rules, instant circuit-breaker kill switches, and stale flag cleanup.",
             "https://www.youtube.com/watch?v=uPCSrWi9IV8", "00:00", "LaunchDarkly", "https://martinfowler.com/articles/feature-toggles.html"),
        ],
    },
    {
        "num": "9.7",
        "title": "DevSecOps, Software Supply Chain Security & Policy Gates",
        "desc": "Shift-left SAST/SCA scanning, pre-receive secret detection, CycloneDX/SPDX SBOM generation, SLSA provenance and Sigstore Cosign keyless signing, and dynamic Vault/OPA policy gates.",
        "concepts": [
            ("9.7.1", "Shift-Left Static & Composition Analysis: SAST (CodeQL, Semgrep) & SCA (Trivy, Snyk)",
             "Enforcing PR security gates with semantic AST code scanning (CodeQL, Semgrep) and Software Composition Analysis for transitive CVE and license compliance.",
             "https://www.youtube.com/watch?v=C5HH90H0Rg0", "00:00", "AppSec Decoded", "https://owasp.org/www-project-devsecops-guideline/"),
            ("9.7.2", "Secret Scanning & Pre-Receive Prevention: Gitleaks, TruffleHog & GitHub Push Protection",
             "Blocking API keys and private tokens before commits land using pre-commit Gitleaks, entropy/verification scanning via TruffleHog, and GitHub Push Protection.",
             "https://www.youtube.com/watch?v=vMhDkt5JNN0", "00:00", "GitHub", "https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning"),
            ("9.7.3", "Software Bill of Materials (SBOM): Syft/Trivy CycloneDX & SPDX Vulnerability Matching",
             "Generating standardized CycloneDX and SPDX dependency inventories on every container build so zero-day vulnerabilities (e.g., Log4Shell) can be queried instantly without rebuilding.",
             "https://www.youtube.com/watch?v=nVtvyWzR3oQ", "00:00", "Cloud + AI Architect", "https://trivy.dev/latest/docs/supply-chain/sbom/"),
            ("9.7.4", "Cryptographic Provenance & Signing: SLSA v1.0, Sigstore Cosign Keyless OIDC & Rekor",
             "Issuing non-falsifiable SLSA build provenance attestations, signing OCI artifacts keyless via OIDC and Sigstore Fulcio/Rekor transparency logs, and verifying signatures at admission.",
             "https://www.youtube.com/watch?v=hF95PiItWtM", "00:00", "NDC Conferences", "https://slsa.dev/spec/v1.0/"),
            ("9.7.5", "Dynamic Secrets, DAST & Policy Gates: HashiCorp Vault JWT Auth, ZAP & OPA/Kyverno",
             "Issuing short-lived dynamic Vault leases via CI JWT/OIDC auth, running staging DAST probes, and blocking unsigned or non-compliant images via OPA/Kyverno admission controllers.",
             "https://www.youtube.com/watch?v=ZPL3_mrIm6Y", "00:00", "Bryan Krausen", "https://developer.hashicorp.com/vault/docs"),
        ],
    },
    {
        "num": "9.8",
        "title": "GitOps Continuous Delivery: ArgoCD, Flux CD & Fleet Orchestration",
        "desc": "Pull-based OpenGitOps reconciliation principles, ArgoCD Application internals and sync waves, multi-cluster ApplicationSets, Flux CD GitOps Toolkit, and encrypted GitOps secret patterns.",
        "concepts": [
            ("9.8.1", "Push CI vs Pull GitOps Models: OpenGitOps Principles, Reconciliation & Drift Healing",
             "Eliminating external CI cluster-admin credentials by running in-cluster pull agents that continuously reconcile declarative Git state and heal manual kubectl drift.",
             "https://www.youtube.com/watch?v=f5EpcWp0THw", "00:00", "TechWorld with Nana", "https://opengitops.dev/"),
            ("9.8.2", "ArgoCD Architecture: Repo Server, Application CRD, Sync Waves, Hooks & RBAC",
             "Deep dive into ArgoCD controller reconciliation, Helm/Kustomize manifest rendering, ordered Sync Waves, PreSync/PostSync schema migration hooks, and project RBAC.",
             "https://www.youtube.com/watch?v=MeU5_k9ssrs", "00:00", "TechWorld with Nana", "https://argo-cd.readthedocs.io/en/stable/"),
            ("9.8.3", "Multi-Cluster & Multi-Tenant ArgoCD: ApplicationSets, App-of-Apps & PR Generators",
             "Templating fleet-wide deployments across dozens of Kubernetes clusters using ArgoCD ApplicationSet List, Cluster, Git, and Pull Request generators.",
             "https://www.youtube.com/watch?v=FS__bq6I4m0", "00:00", "Cloud With VarJosh", "https://argo-cd.readthedocs.io/en/stable/user-guide/application-set/"),
            ("9.8.4", "Flux CD GitOps Toolkit: Source/Kustomize/Helm Controllers & Image Automation",
             "Composing modular Flux controllers (source, kustomize, helm, notification) with automated OCI tag scanning and signed Git commit write-back.",
             "https://www.youtube.com/watch?v=PFLimPh5-wo", "00:00", "Techno Tim", "https://fluxcd.io/flux/"),
            ("9.8.5", "GitOps Secret Management: External Secrets Operator (ESO), Sealed Secrets & SOPS/Age",
             "Storing zero plaintext secrets in Git by syncing AWS/Vault/GCP secret stores via External Secrets Operator, asymmetric SealedSecrets, or KMS/Age SOPS encryption.",
             "https://www.youtube.com/watch?v=SyRZe5YVCVk", "00:00", "DevOps & AI Toolkit", "https://external-secrets.io/latest/"),
        ],
    },
    {
        "num": "9.9",
        "title": "Platform Engineering, Internal Developer Portals & Self-Service CI/CD",
        "desc": "Golden paths and standardized templates, Backstage Internal Developer Portals, ephemeral PR preview clusters with vCluster, multi-stage Kargo promotion, and engineering scorecards.",
        "concepts": [
            ("9.9.1", "Golden Paths & Paved Roads: Standardizing CI/CD Templates, Scaffolds & Guardrails",
             "Designing opinionated, opt-in Paved Roads that bundle CI, observability, security scanning, and Kubernetes manifests so product teams ship fast with built-in compliance.",
             "https://www.youtube.com/watch?v=pJk6y-PvOoM", "00:00", "Platform Engineering", "https://platformengineering.org/blog/what-is-platform-engineering"),
            ("9.9.2", "Internal Developer Portals (IDP): Backstage Software Templates, Catalog & TechDocs",
             "Building self-service service creation in Backstage with YAML Software Templates, unified service ownership catalogs, TechDocs, and Kubernetes plugin visibility.",
             "https://www.youtube.com/watch?v=A-3Ai--Z-Gs", "00:00", "DevOps & AI Toolkit", "https://backstage.io/docs/overview/what-is-backstage/"),
            ("9.9.3", "Ephemeral Environments on Demand: PR Preview Namespaces, vCluster & TTL Teardown",
             "Spinning up isolated per-PR Kubernetes environments using ArgoCD PR generators or vCluster virtual clusters with automated DNS, TLS, and TTL cleanup on merge/close.",
             "https://www.youtube.com/watch?v=Nzs6PVsp03I", "00:00", "DevOps & AI Toolkit", "https://www.vcluster.com/docs/vcluster/introduction/what-are-virtual-clusters"),
            ("9.9.4", "Environment Promotion Topologies: Folder-per-Env vs Kargo Multi-Stage GitOps Promotion",
             "Avoiding Git-branch promotion anti-patterns by separating CI from CD repositories and orchestrating dev -> stage -> prod Freight promotions and verification via Akuity Kargo.",
             "https://www.youtube.com/watch?v=og5JbumZpbs", "00:00", "Akuity", "https://docs.kargo.io/"),
            ("9.9.5", "Engineering Scorecards, Compliance Checks & Developer Experience (DevEx) Metrics",
             "Tracking production readiness maturity (OWNERS, SLOs, SBOMs, zero-critical CVEs) via IDP scorecards alongside SPACE/DevEx feedback loops to remove CI friction.",
             "https://www.youtube.com/watch?v=x9-OiwciuZ4", "00:00", "ZEN Software nl", "https://backstage.io/docs/features/software-catalog/"),
        ],
    },
    {
        "num": "9.10",
        "title": "Pipeline Observability, DORA Metrics & CI/CD FinOps",
        "desc": "Instrumenting DORA Four Keys, OpenTelemetry CI/CD trace spans, SLO error-budget post-deploy verification, Spot/cache runner FinOps optimization, and SOC2/SOX release audit trails.",
        "concepts": [
            ("9.10.1", "DORA Four Key Metrics: Deployment Frequency, Lead Time, Change Failure Rate & MTTR",
             "Measuring software delivery throughput and stability without vanity metrics by instrumenting deployment events, commit-to-prod lead time, incident CFR, and recovery MTTR.",
             "https://www.youtube.com/watch?v=lqsENcje41w", "00:00", "Harness", "https://dora.dev/guides/dora-metrics-four-keys/"),
            ("9.10.2", "OpenTelemetry CI/CD Tracing: Build Spans, Queue Wait Times & Bottleneck Flamegraphs",
             "Emitting W3C Traceparent spans across GitHub/GitLab/Jenkins steps into Jaeger/SigNoz to visualize runner queue latency, slow test targets, and critical-path bottlenecks.",
             "https://www.youtube.com/watch?v=7yh9JcE7zk0", "00:00", "SigNoz - Open Source Observability Platform", "https://opentelemetry.io/docs/concepts/signals/traces/"),
            ("9.10.3", "Post-Deploy Continuous Verification: Synthetic Probes & Error-Budget Burn Alerts",
             "Gating progressive rollouts on multi-window SLO burn-rate alerts and synthetic user journeys, halting deployments automatically when an error budget is exhausted.",
             "https://www.youtube.com/watch?v=cAEmJvymudw", "00:00", "CODE INERTIA", "https://sre.google/workbook/alerting-on-slos/"),
            ("9.10.4", "CI/CD FinOps & Runner Optimization: Spot/Preemptible Fleets, Cache ROI & Right-Sizing",
             "Slashing CI spend by 60-80% using spot/preemptible self-hosted runners with graceful interruption handling, tuning vCPU/RAM profiles, and pruning redundant workflow runs.",
             "https://www.youtube.com/watch?v=llZdMsjh5lY", "00:00", "DevOps Interview Cloud", "https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/about-self-hosted-runners"),
            ("9.10.5", "Immutable Release Audit Trails: Change Logs, SOX/SOC2 Separation of Duties & Evidence",
             "Satisfying enterprise compliance with automated PR peer approvals, protected production environment reviewers, linked ticket IDs, and immutable deployment attestation logs.",
             "https://www.youtube.com/watch?v=FyTTzYyuOLM", "00:00", "CheckmateITtech", "https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/reviewing-deployments"),
        ],
    },
    {
        "num": "9.11",
        "title": "Enterprise CI/CD Resilience, Security Hardening & Incident Runbooks",
        "desc": "Defending CI against pull_request_target and script injection attacks, recovering broken mainlines with git bisect and auto-revert, multi-region wave rollouts, control-plane DR, and live release incident runbooks.",
        "concepts": [
            ("9.11.1", "Securing CI Runners & Workflows: pull_request_target Traps, Script Injection & Egress",
             "Preventing forked-PR token theft and expression script injection (github.event.* context interpolation), locking runner network egress, and isolating untrusted PR checks from deploy credentials.",
             "https://www.youtube.com/watch?v=uygZQ4EBZYE", "00:00", "The Cyber Round", "https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions"),
            ("9.11.2", "Mainline Recovery: Automated git bisect, Auto-Revert Bots & Roll-Forward vs Rollback",
             "Pinpointing regression commits rapidly with `git bisect run`, configuring automated revert bots when post-merge suites fail, and deciding when to roll back vs roll forward.",
             "https://www.youtube.com/watch?v=uXrSw5s4rkc", "00:00", "DeployDevOps", "https://git-scm.com/docs/git-bisect"),
            ("9.11.3", "Multi-Region & Edge Deployment Orchestration: Staged Wave Rollouts & Bake Times",
             "Containing global outages by deploying across isolated regional waves (canary AZ -> secondary region -> primary regions) with mandatory soak/bake periods and health circuit breakers.",
             "https://www.youtube.com/watch?v=dNzDKUqehIw", "00:00", "CyberDefenderHub", "https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html"),
            ("9.11.4", "Disaster Recovery for CI/CD Control Planes: Backing Up Registries, Git & ArgoCD State",
             "Ensuring rapid recovery if CI/CD infrastructure fails by backing up cluster manifests via Velero, replicating OCI registries, mirroring Git repos, and storing declarative runner/controller specs.",
             "https://www.youtube.com/watch?v=zybLTQER0yY", "00:00", "That DevOps Guy", "https://velero.io/docs/main/"),
            ("9.11.5", "Production Release Incident Runbooks: Stuck Rollouts, Poisoned Caches & Hotfix Lanes",
             "Executing calm incident response for stuck Kubernetes Rollouts (`rollout undo`), flushing poisoned build caches, rotating leaked CI secrets, and shipping expedited hotfix lanes.",
             "https://www.youtube.com/watch?v=2sifrdPMJhY", "00:00", "DevOps Made Simple", "https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment"),
        ],
    },
]

CICD_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://www.youtube.com/watch?v=R8_veQiYBjI" target="_blank" rel="noopener"><span class="res-icon">🎥</span><span class="res-title">GitHub Actions CI/CD Complete Tutorial (Nana)</span><span class="res-source">TechWorld with Nana</span></a>
        <a class="res-link" href="https://docs.github.com/en/actions" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Official GitHub Actions Documentation &amp; Security Guides</span><span class="res-source">GitHub</span></a>
        <a class="res-link" href="https://argo-cd.readthedocs.io/en/stable/" target="_blank" rel="noopener"><span class="res-icon">🚀</span><span class="res-title">ArgoCD: Declarative GitOps &amp; ApplicationSets</span><span class="res-source">CNCF</span></a>
        <a class="res-link" href="https://martinfowler.com/articles/continuousIntegration.html" target="_blank" rel="noopener"><span class="res-icon">📝</span><span class="res-title">Martin Fowler: Continuous Integration &amp; Delivery</span><span class="res-source">Martin Fowler</span></a>
        <a class="res-link" href="https://slsa.dev/spec/v1.0/" target="_blank" rel="noopener"><span class="res-icon">🛡️</span><span class="res-title">SLSA Supply Chain Security Specification v1.0</span><span class="res-source">OpenSSF</span></a>
        <a class="res-link" href="https://dora.dev/guides/dora-metrics-four-keys/" target="_blank" rel="noopener"><span class="res-icon">📊</span><span class="res-title">DORA Four Keys Engineering Metrics Guide</span><span class="res-source">DORA</span></a>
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


def update_section_9(sec9_text, standalone=False):
    sec9_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec9_text,
        count=1
    )
    if standalone:
        sec9_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec9_new,
            count=1
        )
    else:
        if 'href="tech_cicd.html"' not in sec9_new:
            sec9_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_cicd.html">Dedicated Masterclass ↗</a>',
                sec9_new,
                count=1
            )
    sec9_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec9_new,
        count=1
    )
    sec9_new = re.sub(
        r'<div class="pct-text" data-pp-text="9">[^<]+</div>',
        '<div class="pct-text" data-pp-text="9">0 / 55</div>',
        sec9_new,
        count=1
    )
    sec9_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end CI/CD Pipelines &amp; DevOps Automation: trunk-based branching &amp; merge queues, SemVer &amp; monorepo CI, hermetic Nix/Bazel/Turborepo builds &amp; Pact contracts, GitHub Actions OIDC/ARC/BuildKit, GitLab/Jenkins/Tekton/Dagger, artifact registries &amp; Distroless/expand-contract packaging, Blue/Green/Canary/Shadow progressive delivery, DevSecOps SAST/SBOM/SLSA/Cosign, ArgoCD/Flux GitOps, Backstage/Kargo Golden Paths, DORA/OTel CI/FinOps, and production incident runbooks.</div>
    <div class="row"><b>Core Focus:</b> Reproducible build-once-promote-everywhere pipelines, secretless OIDC cloud auth, progressive traffic shifting with SLO gates, cryptographic supply-chain provenance, pull-based GitOps fleet reconciliation, and self-service platform engineering.</div>
    <div class="row"><b>Production Trade-offs:</b> Monorepo vs polyrepo CI topologies, GitHub Actions vs GitLab/Jenkins/Tekton/Dagger portability, push CI vs pull GitOps security boundaries, Ephemeral PR clusters vs shared staging, and rollback vs roll-forward recovery.</div>
  </div>
''',
        sec9_new,
        count=1
    )
    sec9_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        CICD_RESOURCES_HTML + '\n',
        sec9_new,
        count=1
    )
    subs_html = render_subsections_html(CICD_SUBSECTIONS)
    sub_start = sec9_new.find('<div class="subsection">')
    sub_end = sec9_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-9")
    return sec9_new[:sub_start] + subs_html + '\n' + sec9_new[sub_end:]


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


def expand_tech_cicd():
    p = os.path.join(ROOT, 'tech_cicd.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">DevOps Automation &middot; Masterclass 05 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise CI/CD &amp; DevOps Automation: trunk-based branching &amp; merge queues, SemVer &amp; monorepo CI, Nix/Bazel/Turborepo hermetic builds &amp; Pact contracts, GitHub Actions OIDC/ARC/BuildKit, GitLab/Jenkins/Tekton/Dagger, artifact registries &amp; Distroless/expand-contract packaging, Blue/Green/Canary/Shadow delivery, SAST/SBOM/SLSA/Cosign DevSecOps, ArgoCD/Flux GitOps, Backstage/Kargo Golden Paths, DORA/OTel/FinOps, and incident runbooks.</p>',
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

    sec9_match = re.search(r'(<section class="section domain-section"[^>]*id="section-9"[\s\S]*?</section>)', html)
    if not sec9_match:
        raise ValueError("Could not find section-9 in tech_cicd.html")

    sec9_text = sec9_match.group(1)
    sec9_new = update_section_9(sec9_text, standalone=True)
    html = html.replace(sec9_text, sec9_new, 1)

    html = wire_standalone_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_cicd.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-cicd in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-cicd"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-cicd in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Trunk-based CI &amp; merge queues, Nix/Bazel/Pact, GitHub Actions OIDC/ARC, GitLab/Jenkins/Tekton/Dagger, Blue/Green &amp; Canary, SAST/SBOM/SLSA/Cosign, ArgoCD/Flux GitOps, Backstage/Kargo, DORA/OTel &amp; incident runbooks.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">GitHub Actions, BuildKit, Canary, SLSA, GitOps &amp; DORA</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-cicd in all_tech.html")

    # 2. Update Section 9 (CI/CD) inside all_tech.html
    sec9_match = re.search(r'(<section class="section domain-section"[^>]*id="section-9"[\s\S]*?</section>)', html)
    if not sec9_match:
        raise ValueError("Could not find section-9 in all_tech.html")
    sec9_text = sec9_match.group(1)
    sec9_new = update_section_9(sec9_text, standalone=False)
    html = html.replace(sec9_text, sec9_new, 1)
    print("Updated section-9 in all_tech.html")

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
    expand_tech_cicd()
    expand_all_tech()
    print("Finished expanding CI/CD Masterclass!")
