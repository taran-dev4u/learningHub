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


# 55 Concepts across 11 Subsections (8.1.1 to 8.11.5)
TERRAFORM_SUBSECTIONS = [
    {
        "num": "8.1",
        "title": "Terraform Core Architecture, HCL2 Foundations & Execution Lifecycle",
        "desc": "Declarative desired-state reconciliation, Core-to-Provider gRPC plugin architecture, HCL2 syntax & variable precedence, strict type constraints & custom validation, and the core init/validate/plan/apply/destroy CLI lifecycle.",
        "concepts": [
            ("8.1.1", "IaC Declarative Paradigm: Desired State, Idempotency & Immutable Infrastructure",
             "Desired-state declarative HCL vs imperative provisioning scripts, idempotent convergence, immutable server replacement vs in-place configuration drift, and environment reproducibility.",
             "https://www.youtube.com/watch?v=l5k1ai_GBDE", "00:00", "TechWorld with Nana", "https://developer.hashicorp.com/terraform/intro"),
            ("8.1.2", "Terraform Plugin Architecture: Core RPC Protocol, Providers, Provisioners & Lockfiles",
             "Separation between Terraform Core binary and out-of-process gRPC provider plugins (Plugin Framework / SDKv2), registry resolution, required_providers version constraints, and .terraform.lock.hcl checksums.",
             "https://www.youtube.com/watch?v=3_w9Wg6fHL0", "00:00", "HashiCorp, an IBM Company", "https://developer.hashicorp.com/terraform/plugin"),
            ("8.1.3", "HCL2 Syntax Foundations: Blocks, Arguments, Expressions, Locals & Output Masking",
             "HCL2 block taxonomy (terraform, provider, resource, data, variable, output, locals), variable precedence order (env TF_VAR_ -> tfvars -> CLI -var), and sensitive = true output redaction.",
             "https://www.youtube.com/watch?v=seZXHDoE5Bc", "00:00", "Cloud Champ", "https://developer.hashicorp.com/terraform/language/syntax/configuration"),
            ("8.1.4", "Strict Type Constraints & Input Validation: Primitives, Collections, Objects & Optional Attributes",
             "Primitive (string, number, bool) vs structural (object, tuple) and collection (list, set, map) types, optional(type, default) attributes, and multi-rule variable validation blocks.",
             "https://www.youtube.com/watch?v=hNZiZEQfV4Q", "00:00", "Code with Bisshwajit", "https://developer.hashicorp.com/terraform/language/expressions/type-constraints"),
            ("8.1.5", "The Core CLI Workflow: init, validate, fmt, plan (-out / -detailed-exitcode), apply & destroy",
             "Provider & backend initialization, static syntax checks (validate/fmt -check), deterministic binary plan files (plan -out=tfplan), CI exit code 2 drift signaling, and atomic apply/destroy.",
             "https://www.youtube.com/watch?v=P18Zg0LYR7o", "00:00", "TechnologyFirst", "https://developer.hashicorp.com/terraform/cli/commands"),
        ],
    },
    {
        "num": "8.2",
        "title": "Resource Dependency Graph, Meta-Arguments & HCL Expressions",
        "desc": "Directed Acyclic Graph (DAG) topological execution, count vs for_each index stability, dynamic nested blocks & comprehensions, built-in HCL2 functions (cidrsubnet, merge, flatten, try), and read-only data sources.",
        "concepts": [
            ("8.2.1", "Dependency Graph (DAG) Engine: Implicit Interpolation, depends_on & Graph Visualization",
             "How Terraform Core builds and topologically walks the resource DAG, implicit attribute-reference edges vs explicit depends_on ordering, cycle detection, and terraform graph DOT export.",
             "https://www.youtube.com/watch?v=v0Qt-ltvmXU", "00:00", "Rahul Wagh", "https://developer.hashicorp.com/terraform/language/resources/behavior#dependencies"),
            ("8.2.2", "Iteration & Conditional Provisioning: count Index Pitfalls vs for_each Map/Set Stability",
             "Avoiding catastrophic list-index shifts when removing middle elements under count, keyed map/set resource addressing with for_each, and conditional toggle idioms (count = var.enabled ? 1 : 0).",
             "https://www.youtube.com/watch?v=4qO7WK6D3cA", "00:00", "Rahul Wagh", "https://developer.hashicorp.com/terraform/language/meta-arguments/for_each"),
            ("8.2.3", "Dynamic Blocks, Splat Expressions ([*]) & for List/Map Comprehensions",
             "Generating repeatable nested blocks (security group rules, tags) with dynamic/for_each/iterator, filtering/transforming collections via [for k, v in ... : ... if ...], and splat projections.",
             "https://www.youtube.com/watch?v=s-Q5oTVVC_o", "00:00", "Rahul Wagh", "https://developer.hashicorp.com/terraform/language/expressions/dynamic-blocks"),
            ("8.2.4", "Built-In HCL Functions: merge(), flatten(), cidrsubnet(), coalesce(), try() & templatestring",
             "Calculating non-overlapping VPC/subnet CIDRs with cidrsubnet(), reshaping nested module inputs with flatten()/merge(), safe fallback handling via try()/can()/coalesce(), and templatefile() rendering.",
             "https://www.youtube.com/watch?v=g1tuGDfe6gY", "00:00", "Cloud Technology Consulting with JP", "https://developer.hashicorp.com/terraform/language/functions"),
            ("8.2.5", "Data Sources, Cross-Stack Read Patterns & Avoiding terraform_remote_state Coupling",
             "Querying existing cloud resources read-only (aws_ami, aws_caller_identity), why terraform_remote_state leaks state IAM privileges, and loose coupling via SSM Parameter Store or data lookups.",
             "https://www.youtube.com/watch?v=dMRrjz7E5XI", "00:00", "PythonDevOps", "https://developer.hashicorp.com/terraform/language/data-sources"),
        ],
    },
    {
        "num": "8.3",
        "title": "State Internals, Remote Backends, Locking & Concurrency",
        "desc": "terraform.tfstate v4 JSON schema & lineage, refresh-only drift reconciliation, S3/GCS/Azure remote state with distributed locking (S3 native lockfile & DynamoDB), ephemeral/write-only secret safety, and workspace vs directory isolation.",
        "concepts": [
            ("8.3.1", "State File Internals: terraform.tfstate v4 Schema, Lineage, Serial & Resource Addressing",
             "How state maps HCL addresses to real cloud resource IDs, lineage UUID collision guards, monotonic serial increments, attribute caching, and dependency metadata stored inside state JSON.",
             "https://www.youtube.com/watch?v=VJzOeUpVqS4", "00:00", "THE LAST PACKET", "https://developer.hashicorp.com/terraform/language/state"),
            ("8.3.2", "Refresh, Plan & Drift Mechanics: -refresh-only, -refresh=false & State Sync Pipelines",
             "In-memory state refresh before planning, safely reconciling out-of-band console edits with terraform apply -refresh-only, and speeding up massive read-heavy plans using -refresh=false.",
             "https://www.youtube.com/watch?v=tHPQZkx5QzQ", "00:00", "Ajeet Kumar", "https://developer.hashicorp.com/terraform/cli/commands/plan"),
            ("8.3.3", "Remote Backends & Distributed Locking: S3 (use_lockfile / DynamoDB), GCS & Azure Blob",
             "Centralized remote state with versioning & KMS encryption, native S3 conditional-write locking (use_lockfile = true in 1.10+) vs DynamoDB LockID, GCS object locks, and Azure Blob leases.",
             "https://www.youtube.com/watch?v=MxdvSgoWK7E", "00:00", "Rahul Wagh", "https://developer.hashicorp.com/terraform/language/backend/s3"),
            ("8.3.4", "Sensitive State Protection: KMS Encryption, Ephemeral Resources (1.10+) & Write-Only Arguments",
             "Eliminating plaintext credentials from state files using ephemeral variables/outputs/resources (Terraform 1.10+) and write-only resource attributes (1.11+), plus KMS envelope encryption and least-privilege IAM.",
             "https://www.youtube.com/watch?v=BmEUbr9PN4Q", "00:00", "Zeal Vora", "https://developer.hashicorp.com/terraform/language/manage-sensitive-data/ephemeral"),
            ("8.3.5", "Environment Isolation Topologies: Workspaces vs Directory-Separated Root Modules & Partial Configs",
             "Trade-offs between CLI workspaces (shared backend & code, high blast radius) vs directory-per-environment roots (dev/staging/prod), partial backend configs (-backend-config), and IAM boundaries.",
             "https://www.youtube.com/watch?v=o3eKBf-WdY8", "00:00", "Naveed Kumbhar | DevOps & SRE", "https://developer.hashicorp.com/terraform/language/state/workspaces"),
        ],
    },
    {
        "num": "8.4",
        "title": "Reusable Module Engineering, Composition & Registry Governance",
        "desc": "Standard module anatomy & dependency inversion, semantic version pinning across registries & Git monorepos, facade & factory module composition patterns, proxy provider configuration_aliases, and automated terraform-docs & release pipelines.",
        "concepts": [
            ("8.4.1", "Standard Module Structure: Root vs Child Modules, Clean Contracts & Dependency Inversion",
             "Canonical main.tf/variables.tf/outputs.tf/versions.tf layout, encapsulating internal resources behind narrow outputs, passing data dependencies as inputs instead of hardcoding lookups inside child modules.",
             "https://www.youtube.com/watch?v=j0SNRZM-CzY", "00:00", "Carl Lindberg", "https://developer.hashicorp.com/terraform/language/modules"),
            ("8.4.2", "Module Sources & Semantic Versioning: Public Registry, Private Git Tags, Monorepos & Ref Pinning",
             "Consuming Terraform Registry modules (~> 5.0), pinning immutable Git tags/commit SHAs (?ref=v2.1.0), monorepo subdirectory syntax (//modules/vpc), and private module registry governance.",
             "https://www.youtube.com/watch?v=aTWJlWkp7pY", "00:00", "NimbusDevOps", "https://developer.hashicorp.com/terraform/language/modules/sources"),
            ("8.4.3", "Composition Patterns: Facade Modules, Object Inputs, Submodules & Factory Loops",
             "Keeping modules flat and composable rather than deeply nested, combining independent building-block modules in root stacks, optional object defaults, and for_each module factories.",
             "https://www.youtube.com/watch?v=DBjBcNotPBQ", "00:00", "Azure Terraformer", "https://developer.hashicorp.com/terraform/language/modules/develop/composition"),
            ("8.4.4", "Provider Configuration Inside Modules: proxy configuration_aliases & Cross-Account Delegation",
             "Why child modules must never declare provider blocks directly (breaking count/for_each), using required_providers configuration_aliases, and passing aliased multi-region or multi-account providers.",
             "https://www.youtube.com/watch?v=AysD_vp-nHA", "00:00", "THE LAST PACKET", "https://developer.hashicorp.com/terraform/language/modules/develop/providers"),
            ("8.4.5", "Module Documentation & Release Automation: terraform-docs, Semantic Release & Breaking Upgrades",
             "Auto-generating README input/output/provider tables via terraform-docs in pre-commit/CI, conventional-commit SemVer tagging, CHANGELOG generation, and safe major-version upgrade paths.",
             "https://www.youtube.com/watch?v=yNLJwwgev5M", "00:00", "RepoRadar", "https://terraform-docs.io/user-guide/introduction/"),
        ],
    },
    {
        "num": "8.5",
        "title": "Lifecycle Hooks, Refactoring, Brownfield Import & State Surgery",
        "desc": "Zero-downtime lifecycle rules (create_before_destroy, prevent_destroy, ignore_changes, replace_triggered_by), preconditions/postconditions & check assertions, declarative moved & removed blocks, declarative import codegen, and surgical CLI state repair.",
        "concepts": [
            ("8.5.1", "Resource Lifecycle Rules: create_before_destroy, prevent_destroy, ignore_changes & replace_triggered_by",
             "Zero-downtime blue/green resource replacement via create_before_destroy, hard database deletion locks (prevent_destroy), ignoring autoscaler/external tags, and cascading replacement via replace_triggered_by.",
             "https://www.youtube.com/watch?v=GkrudbuWkco", "00:00", "Zain Entrepreneur", "https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle"),
            ("8.5.2", "Preconditions, Postconditions & Check Blocks (1.5+): Continuous Infrastructure Assertions",
             "Fail-fast resource/output precondition and postcondition contracts that halt unsafe applies vs non-blocking check { data ... assert { ... } } blocks for continuous post-apply health verification.",
             "https://www.youtube.com/watch?v=fbeG8oPJW-E", "00:00", "DevOps in Practice", "https://developer.hashicorp.com/terraform/language/expressions/custom-conditions"),
            ("8.5.3", "Declarative Refactoring: moved Blocks (1.1+) & removed Blocks (1.7+) Without Destruction",
             "Safely renaming resources or extracting modules via moved { from = ... to = ... } and dropping resources from state without cloud deletion via removed { from = ... lifecycle { destroy = false } }.",
             "https://www.youtube.com/watch?v=4iwULqoBCk4", "00:00", "Merge Ready", "https://developer.hashicorp.com/terraform/language/modules/develop/refactoring"),
            ("8.5.4", "Brownfield Adoption: Declarative import Blocks (1.5+) & -generate-config-out Automation",
             "Bringing click-ops cloud infrastructure under IaC using plan-reviewed import { to = ... id = ... } blocks and auto-synthesizing starter HCL with terraform plan -generate-config-out=generated.tf.",
             "https://www.youtube.com/watch?v=TJlbXUKgBHg", "00:00", "TeKanAid - Platform Engineering and AI", "https://developer.hashicorp.com/terraform/language/import"),
            ("8.5.5", "Surgical CLI State Recovery: state list/show/mv/rm, force-unlock & Targeted -replace",
             "Inspecting state addresses with state list/show, repairing broken states via state pull/push, detaching resources with state rm, breaking stuck locks with force-unlock, and replacing tainted nodes via -replace.",
             "https://www.youtube.com/watch?v=6tcR4TxVRTM", "00:00", "ProgrammingKnowledge", "https://developer.hashicorp.com/terraform/cli/commands/state"),
        ],
    },
    {
        "num": "8.6",
        "title": "Multi-Cloud Providers, Kubernetes/Helm & Cloud Foundation Patterns",
        "desc": "Multi-region & cross-account provider aliases, AWS/Azure (azurerm vs azapi)/GCP provider idioms, separating Kubernetes cluster vs Helm workload state, terraform_data vs provisioner anti-patterns, and Packer + cloud-init immutable golden images.",
        "concepts": [
            ("8.6.1", "Provider Lifecycle, Aliases, Default Tags & Multi-Region/Multi-Account STS AssumeRole",
             "Configuring provider default_tags for automated FinOps attribution, orchestrating multi-region failover with provider aliases, and cross-account AWS STS assume_role / GCP impersonation.",
             "https://www.youtube.com/watch?v=SLB_c_ayRMo", "00:00", "freeCodeCamp.org", "https://developer.hashicorp.com/terraform/language/providers/configuration"),
            ("8.6.2", "AWS, Azure & GCP Provider Idioms: azurerm vs azapi, google-beta & IAM Policy Builders",
             "Handling day-zero cloud API features using Azure azapi alongside azurerm, GCP google-beta preview resources, and composable iam_policy_document data sources over raw JSON heredocs.",
             "https://www.youtube.com/watch?v=ptetbW0C0P8", "00:00", "Nubenetes", "https://learn.microsoft.com/en-us/azure/developer/terraform/overview"),
            ("8.6.3", "Managing Kubernetes & Helm via Terraform: Cluster vs Workload State Separation Traps",
             "Why provisioning EKS/GKE/AKS and kubernetes_manifest/helm_release in one state causes circular plan failures on bootstrap, and cleanly splitting cluster infrastructure from GitOps add-ons.",
             "https://www.youtube.com/watch?v=Qq1cfVw1Mx4", "00:00", "Anais Urlichs", "https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs"),
            ("8.6.4", "Cloud-Agnostic vs Cloud-Native IaC: terraform_data, null_resource, local-exec & Provisioner Anti-Patterns",
             "Replacing legacy null_resource with built-in terraform_data (1.4+) triggers_replace/input, why remote-exec/local-exec provisioners break state guarantees, and idempotent alternatives.",
             "https://www.youtube.com/watch?v=brb1by-MBtw", "00:00", "Fierem", "https://developer.hashicorp.com/terraform/language/resources/terraform-data"),
            ("8.6.5", "Immutable Golden Images & Hybrid Pipelines: Packer + Terraform + cloud-init / User Data",
             "Baking hardened OS AMIs/VHDs with HashiCorp Packer, passing baked AMI IDs into Terraform ASGs/Launch Templates, and minimal runtime bootstrapping via cloud-init user_data.",
             "https://www.youtube.com/watch?v=uNuXAXvSjAc", "00:00", "Sandip Das", "https://developer.hashicorp.com/packer/docs"),
        ],
    },
    {
        "num": "8.7",
        "title": "Terragrunt, Stacks & Multi-Environment DRY Orchestration",
        "desc": "Terragrunt DRY backend/provider generation, cross-module DAG dependency & run-all execution, Terragrunt Stacks & catalogs, HCP Terraform Stacks deferred changes, and OpenTofu/Pulumi/CDK/Crossplane ecosystem comparisons.",
        "concepts": [
            ("8.7.1", "Terragrunt Architecture: DRY Backend Generation, Provider Injection & Hierarchical locals",
             "Eliminating repetitive backend.tf and provider.tf boilerplate across dozens of roots using root.hcl generate blocks, find_in_parent_folders(), and read_terragrunt_config() inheritance.",
             "https://www.youtube.com/watch?v=-frSsUOYFuA", "00:00", "Lionel Gurret", "https://terragrunt.gruntwork.io/docs/"),
            ("8.7.2", "Cross-Module DAG Orchestration: dependency Blocks, Mock Outputs & terragrunt run-all",
             "Wiring outputs between decoupled Terragrunt units with dependency blocks and mock_outputs for clean plan-only runs, and parallelizing multi-stack applies via terragrunt run-all apply.",
             "https://www.youtube.com/watch?v=5kbHMlwi290", "00:00", "env zero", "https://terragrunt.gruntwork.io/docs/features/execute-terraform-commands-on-multiple-modules-at-once/"),
            ("8.7.3", "Terragrunt Stacks & Unit Catalogs: Scaling Environments Across Dev, Staging & Production",
             "Composing versioned infrastructure unit catalogs and explicit terragrunt.stack.hcl blueprints to stamp out identical dev/stage/prod topologies with minimal duplication.",
             "https://www.youtube.com/watch?v=pJt4PKx4Wro", "00:00", "academeez", "https://terragrunt.gruntwork.io/docs/features/stacks/"),
            ("8.7.4", "Terraform Stacks (HCP) & Component Orchestration: Multi-Region Deferred Changes",
             "Native Terraform Stacks (.tfcomponent.hcl / .tfdeploy.hcl) coordinating linked components, multi-region deployments, and deferred provider plans when upstream cluster endpoints do not yet exist.",
             "https://www.youtube.com/watch?v=UPQowCwlnWc", "00:00", "HashiCorp, an IBM Company", "https://developer.hashicorp.com/terraform/language/stacks"),
            ("8.7.5", "Alternative IaC Ecosystems: OpenTofu (State Encryption & Early Eval), Pulumi, AWS CDK & Crossplane",
             "Comparing MPL-licensed OpenTofu (client-side state encryption, early variable evaluation in backends/for_each) against HashiCorp BSL Terraform, general-purpose Pulumi/CDK, and K8s Crossplane.",
             "https://www.youtube.com/watch?v=673aAI5F6TA", "00:00", "EngStreets", "https://opentofu.org/docs/"),
        ],
    },
    {
        "num": "8.8",
        "title": "CI/CD GitOps Automation, Runners & Enterprise Platforms",
        "desc": "Speculative PR plans & artifact-pinned applies, secretless GitHub Actions & GitLab OIDC cloud auth, Atlantis/Spacelift/env0/Scalr orchestrators, HCP Terraform workspaces & private agents, and Kubernetes-native Tofu/Crossplane controllers.",
        "concepts": [
            ("8.8.1", "PR-Driven IaC GitOps: Speculative Plans, Plan Artifact Persistence & Merge-Gated Applies",
             "Posting formatted plan diffs on pull requests, persisting exact .tfplan artifacts (or re-validating on merge) to prevent TOCTOU race conditions, and protecting main with required approvals.",
             "https://www.youtube.com/watch?v=AV0VG3cBntw", "00:00", "Java Home Cloud", "https://developer.hashicorp.com/terraform/tutorials/automation/github-actions"),
            ("8.8.2", "Secretless Cloud Authentication in CI: GitHub Actions & GitLab OIDC Federation",
             "Eliminating static IAM Access Keys by exchanging short-lived signed OIDC JWTs for scoped AWS STS, Azure Federated Identity, or GCP Workload Identity Federation tokens.",
             "https://www.youtube.com/watch?v=GowFk_5Rx_I", "00:00", "CloudScalr", "https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws"),
            ("8.8.3", "Self-Hosted IaC Orchestrators: Atlantis Pull Request Automation, Spacelift, env0 & Scalr",
             "Running PR-locked `atlantis plan` / `atlantis apply` workflows inside your own VPC vs commercial TACOS platforms (Spacelift, env0, Scalr) offering RBAC, stack dependencies, and drift scheduling.",
             "https://www.youtube.com/watch?v=sV9IBczE3IA", "00:00", "EasyDeploy Technologies Pvt Ltd", "https://www.runatlantis.io/docs/"),
            ("8.8.4", "HCP Terraform (Terraform Cloud) & Enterprise: Run Triggers, Private Agents & Variable Sets",
             "Remote execution workspaces, cross-workspace Run Triggers, shared organizational Variable Sets, self-hosted private agents for internal networks, and audit trails.",
             "https://www.youtube.com/watch?v=wGthv5gkuXk", "00:00", "Automation Creations", "https://developer.hashicorp.com/terraform/cloud-docs"),
            ("8.8.5", "Kubernetes-Native IaC GitOps: Tofu Controller / Weave TF-Controller & Crossplane Reconciliation",
             "Continuous Kubernetes control-loop reconciliation of Terraform/OpenTofu modules via Flux Tofu Controller vs native K8s CRDs in Crossplane eliminating external state files.",
             "https://www.youtube.com/watch?v=-ufEukY4DxM", "00:00", "CyberDefenderHub", "https://docs.crossplane.io/latest/"),
        ],
    },
    {
        "num": "8.9",
        "title": "IaC Security, Supply Chain & Policy as Code (OPA / Sentinel)",
        "desc": "Shift-left static scanners (TFLint, Trivy, Checkov), Open Policy Agent (OPA / Rego) plan JSON evaluation, HashiCorp Sentinel enforcement levels, Vault dynamic secrets & zero-secret state, and provider GPG/mirror supply-chain hardening.",
        "concepts": [
            ("8.9.1", "Static Security & Linting Pipelines: TFLint, Trivy (tfsec), Checkov & pre-commit Hooks",
             "Catching provider-specific invalid SKUs/types via TFLint and scanning HCL + plan files for misconfigurations (public S3, unencrypted EBS, wildcard IAM) using Checkov and Trivy.",
             "https://www.youtube.com/watch?v=ao6lDslxnoM", "00:00", "Oluwaseun Alausa", "https://github.com/terraform-linters/tflint"),
            ("8.9.2", "Policy as Code with Open Policy Agent (OPA / Rego) & Conftest Over Plan JSON",
             "Converting binary plans via terraform show -json tfplan and evaluating Rego deny/warn rules with Conftest or OPA to enforce tagging, approved regions, and network blast-radius guardrails.",
             "https://www.youtube.com/watch?v=DpUDYbFK4IE", "00:00", "Ned in the Cloud", "https://www.openpolicyagent.org/docs/latest/terraform/"),
            ("8.9.3", "HashiCorp Sentinel Policy Framework: Advisory, Soft-Mandatory & Hard-Mandatory Guardrails",
             "Writing Sentinel policies inside HCP Terraform / Enterprise across tfplan/v2, tfconfig/v2, and tfstate/v2 imports with advisory logging, soft-mandatory overrides, and hard-mandatory blocks.",
             "https://www.youtube.com/watch?v=lZMkAZz1ZvQ", "00:00", "HashiCorp, an IBM Company", "https://developer.hashicorp.com/sentinel/docs"),
            ("8.9.4", "Secrets Management Patterns: HashiCorp Vault, AWS Secrets Manager & Zero-Secret State Design",
             "Issuing short-lived dynamic DB/cloud leases via Vault Terraform provider, bootstrapping KMS-encrypted secrets without exposing values in HCL, and combining with ephemeral resources.",
             "https://www.youtube.com/watch?v=FQE_gyEwu0Q", "00:00", "KodeKloud", "https://developer.hashicorp.com/vault/docs"),
            ("8.9.5", "Provider Supply-Chain Security: GPG Signature Verification, Private Mirrors & .terraform.lock.hcl",
             "Committing cross-platform .terraform.lock.hcl hashes (terraform providers lock -platform=...), verifying HashiCorp/partner GPG signatures, and air-gapped filesystem/network provider mirrors.",
             "https://www.youtube.com/watch?v=tN7AhIpsSfc", "00:00", "Ned in the Cloud", "https://developer.hashicorp.com/terraform/cli/config/config-file#provider-installation"),
        ],
    },
    {
        "num": "8.10",
        "title": "Testing, Validation, Cost Estimation & Drift Observability",
        "desc": "Native HCL .tftest.hcl integration testing, zero-cost unit tests with mock_provider & overrides (1.7+), real-cloud Go testing with Terratest, FinOps Infracost PR diffs, and automated drift detection & remediation pipelines.",
        "concepts": [
            ("8.10.1", "Native HCL Testing Framework (1.6+): .tftest.hcl Files, run Blocks & Assert Conditions",
             "Writing declarative unit (command = plan) and integration (command = apply) tests in *.tftest.hcl with chained run blocks, assert expressions, expect_failures, and automatic teardown.",
             "https://www.youtube.com/watch?v=o5mtHtfR45Q", "00:00", "Learn with GVR", "https://developer.hashicorp.com/terraform/language/tests"),
            ("8.10.2", "Zero-Cost Unit Testing: Mock Providers, Override Blocks & Ephemeral Test Fixtures",
             "Simulating computed cloud outputs (ARNs, IDs, IPs) via mock_provider and override_resource/override_data blocks (Terraform 1.7+) to validate complex module logic in milliseconds with zero cloud spend.",
             "https://www.youtube.com/watch?v=EFeYNxsVXI8", "00:00", "Merge Ready", "https://developer.hashicorp.com/terraform/language/tests/mocking"),
            ("8.10.3", "Real-Cloud Integration Testing: Terratest (Go) Parallel Suites & Ephemeral Sandboxes",
             "Using Gruntwork Terratest in Go (t.Parallel(), defer terraform.Destroy, http_helper/aws assertions) to provision real ephemeral cloud sandboxes and verify live network/API behavior.",
             "https://www.youtube.com/watch?v=fwa4IoJVaDE", "00:00", "The Automation Stack", "https://terratest.gruntwork.io/docs/"),
            ("8.10.4", "Automated FinOps in PRs: Infracost Diffs, Budget Thresholds & Usage File Modeling",
             "Parsing HCL and plan JSON with Infracost in CI pull requests to display monthly cost deltas, model usage-based resources (NAT gateway GB, DynamoDB RCU), and fail PRs exceeding budget policies.",
             "https://www.youtube.com/watch?v=l0x2ItInMRY", "00:00", "Pablo's Spot", "https://www.infracost.io/docs/"),
            ("8.10.5", "Continuous Drift Detection & Remediation: Scheduled Exit-Code Checks, Driftctl & Auto-PRs",
             "Running scheduled `terraform plan -detailed-exitcode` / `-refresh-only` workflows in GitHub Actions or HCP Health Assessments, alerting Slack/PagerDuty, and opening automated remediation PRs.",
             "https://www.youtube.com/watch?v=nRgNIy-SDEw", "00:00", "Tech Tutorials with Piyush", "https://developer.hashicorp.com/terraform/tutorials/state/resource-drift"),
        ],
    },
    {
        "num": "8.11",
        "title": "Enterprise Landing Zones, Blast Radius & Production Architecture",
        "desc": "Layered blast-radius state boundaries, multi-account AWS/Azure/GCP Landing Zones, large-state performance tuning (-parallelism & state splitting), zero-downtime blue/green migrations, and production incident state-recovery runbooks.",
        "concepts": [
            ("8.11.1", "Designing Blast-Radius Boundaries: Monolith vs Layered State (Network, Data, Compute, App)",
             "Splitting infrastructure by rate-of-change and risk (core VPC/IAM -> stateful RDS/KMS -> EKS/compute -> apps) so a bad app deploy never risks destroying foundational networking or databases.",
             "https://www.youtube.com/watch?v=aYRG_jvtn4o", "00:00", "HashiCorp, an IBM Company", "https://www.terraform-best-practices.com/"),
            ("8.11.2", "Multi-Account Landing Zones: AWS Control Tower/AFT, Azure LZ & GCP Cloud Foundation Toolkit",
             "Vending governed cloud accounts at scale using AWS Account Factory for Terraform (AFT), Azure Landing Zones (ALZ) Management Groups, and GCP Cloud Foundation Toolkit blueprints.",
             "https://www.youtube.com/watch?v=Tjx1DMYw28c", "00:00", "Cloud Explainers", "https://docs.aws.amazon.com/controltower/latest/userguide/taf-account-factory-terraform.html"),
            ("8.11.3", "Large-State Performance Tuning: -parallelism, Provider Rate Limits, Splitting State & Targeted Plans",
             "Diagnosing sluggish 500+ resource plans, tuning -parallelism=N against cloud API throttling (429 backoff), disabling unnecessary refresh, and decomposing oversized state files into bounded stacks.",
             "https://www.youtube.com/watch?v=sqarHjWIndc", "00:00", "Stackdrawn", "https://developer.hashicorp.com/terraform/cli/commands/apply#parallelism-n"),
            ("8.11.4", "Zero-Downtime Infrastructure Migrations: Blue/Green Networking, DB Cutovers & Alias Swaps",
             "Executing live production migrations (VPC CIDR changes, RDS engine upgrades, load balancer swaps) using parallel green modules, weighted Route53/DNS cutovers, and safe state cleanup.",
             "https://www.youtube.com/watch?v=F0STBUxjtUo", "00:00", "DevOps Mind", "https://developer.hashicorp.com/terraform/tutorials/state/state-cli"),
            ("8.11.5", "Production Incident Runbooks: Corrupted State Recovery, Circular Dependencies & Lock Contention",
             "Recovering from mid-apply crashes or corrupted serials via S3 object versioning + state push, breaking resource dependency cycles with intermediary data/locals, and auditing stale locks before force-unlock.",
             "https://www.youtube.com/watch?v=gAZtVP7I-GM", "00:00", "AS Technologies", "https://developer.hashicorp.com/terraform/cli/commands/force-unlock"),
        ],
    },
]

TERRAFORM_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://developer.hashicorp.com/terraform/docs" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">Official Terraform Documentation &amp; Language Spec</span><span class="res-source">HashiCorp</span></a>
<a class="res-link" href="https://www.youtube.com/watch?v=SPcwo0Gq9T8" rel="noopener" target="_blank"><span class="res-icon">🎥</span><span class="res-title">HashiCorp Terraform Associate (003) Full Course</span><span class="res-source">freeCodeCamp</span></a>
<a class="res-link" href="https://opentofu.org/docs/" rel="noopener" target="_blank"><span class="res-icon">🔓</span><span class="res-title">OpenTofu Documentation &amp; State Encryption</span><span class="res-source">OpenTofu</span></a>
<a class="res-link" href="https://terragrunt.gruntwork.io/docs/" rel="noopener" target="_blank"><span class="res-icon">🧩</span><span class="res-title">Terragrunt DRY Orchestration &amp; Stacks Docs</span><span class="res-source">Gruntwork</span></a>
<a class="res-link" href="https://www.terraform-best-practices.com/" rel="noopener" target="_blank"><span class="res-icon">📝</span><span class="res-title">Terraform Best Practices (Anton Babenko)</span><span class="res-source">Community</span></a>
<a class="res-link" href="https://registry.terraform.io/" rel="noopener" target="_blank"><span class="res-icon">📦</span><span class="res-title">Terraform Registry: Official Providers &amp; Modules</span><span class="res-source">HashiCorp</span></a>
</div>
</div>
</div>'''


def render_subsections_html():
    out = []
    for sub in TERRAFORM_SUBSECTIONS:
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
        for cid, cname, cdesc, vid, vtime, vchannel, doc in concepts:
            clean_name = re.sub(r'[^a-zA-Z0-9]+', ' ', cname).lower().strip()
            start_s = "0"
            m = re.search(r'[?&]t=(\d+)s?', vid)
            if m:
                start_s = m.group(1)
            out.append(f'<li data-cid="{cid}" data-name="{html_lib.escape(clean_name)}">')
            out.append('<div class="done-check" title="Mark as done"></div>')
            out.append('<div class="bookmark-star" title="Bookmark">☆</div>')
            out.append('<div>')
            out.append(f'<div class="cname">{html_lib.escape(cname)}</div>')
            out.append(f'<div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">{html_lib.escape(cdesc)}</div>')
            out.append('</div>')
            out.append(
                f'<div class="res-links">'
                f'<a class="video" data-start="{start_s}" data-vchannel="{html_lib.escape(vchannel)}" '
                f'data-vdur="" data-vtitle="{html_lib.escape(cname)}" href="{html_lib.escape(vid)}" '
                f'rel="noopener" target="_blank" title="Watch walkthrough: {html_lib.escape(cname)}">🎬YT</a>'
                f'<a href="{html_lib.escape(doc)}" rel="noopener" target="_blank" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')
        out.append('</ol>\n</div>')
    return '\n'.join(out)


def update_section_8(sec8_text, standalone=False):
    sec8_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec8_text,
        count=1
    )
    if standalone:
        sec8_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec8_new,
            count=1
        )
    else:
        if 'href="tech_terraform.html"' not in sec8_new:
            sec8_new = re.sub(
                r'(<button[^>]*onclick="navigateDomain\(1\)"[^>]*>Next Domain →</button>)',
                r'\1\n<a class="focus-btn masterclass-btn" href="tech_terraform.html">Dedicated Masterclass ↗</a>',
                sec8_new,
                count=1
            )
    sec8_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec8_new,
        count=1
    )
    sec8_new = re.sub(
        r'<div class="pct-text" data-pp-text="8">[^<]+</div>',
        '<div class="pct-text" data-pp-text="8">0 / 55</div>',
        sec8_new,
        count=1
    )
    sec8_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Infrastructure as Code (IaC) with Terraform &amp; OpenTofu: HCL2 type system &amp; core RPC plugin lifecycle, DAG dependency graphs &amp; for_each/dynamic comprehensions, remote state backends &amp; S3 native/DynamoDB locking, ephemeral &amp; write-only secrets, modular composition &amp; semantic versioning, lifecycle/check/moved/removed/import refactoring, Terragrunt &amp; Terraform Stacks, OIDC CI/CD &amp; Atlantis/HCP/Crossplane, OPA/Sentinel/Checkov/TFLint security, native .tftest.hcl mocks &amp; Infracost, and multi-account landing zones.</div>
    <div class="row"><b>Core Focus:</b> Desired-state DAG reconciliation, remote state locking &amp; zero-secret ephemeral resources, clean reusable module boundaries, declarative moved/removed/import refactoring, Policy as Code guardrails, and layered blast-radius state architecture.</div>
    <div class="row"><b>Production Trade-offs:</b> Workspaces vs directory-isolated roots, count vs for_each index stability, Terragrunt/Terraform Stacks vs monolith roots, OpenTofu client-side encryption vs HCP Terraform, and mocked .tftest.hcl unit tests vs live Terratest sandboxes.</div>
  </div>
''',
        sec8_new,
        count=1
    )
    sec8_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        TERRAFORM_RESOURCES_HTML + '\n',
        sec8_new,
        count=1
    )
    subs_html = render_subsections_html()
    sub_start = sec8_new.find('<div class="subsection">')
    sub_end = sec8_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-8")
    return sec8_new[:sub_start] + subs_html + '\n' + sec8_new[sub_end:]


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


def expand_tech_terraform():
    p = os.path.join(ROOT, 'tech_terraform.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Infrastructure as Code &middot; Masterclass 06 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Enterprise IaC with Terraform &amp; OpenTofu: HCL2 type system &amp; plugin RPC lifecycle, DAG dependency graphs &amp; for_each/dynamic comprehensions, remote state &amp; S3/DynamoDB locking, ephemeral &amp; write-only secrets, reusable modules &amp; semantic versioning, moved/removed/import/check refactoring, Terragrunt &amp; Terraform Stacks, OIDC CI/CD &amp; Atlantis/HCP/Crossplane, OPA/Sentinel/Checkov/TFLint, native .tftest.hcl mocks &amp; Infracost, and multi-account landing zones.</p>',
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

    sec8_match = re.search(r'(<section class="section domain-section"[^>]*id="section-8"[\s\S]*?</section>)', html)
    if not sec8_match:
        raise ValueError("Could not find section-8 in tech_terraform.html")
    sec8_new = update_section_8(sec8_match.group(1), standalone=True)
    html = html.replace(sec8_match.group(1), sec8_new, 1)

    html = wire_standalone_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_terraform.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-terraform in Domain Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-terraform"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-terraform in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">HCL2 &amp; DAGs, for_each/dynamic/functions, S3/DynamoDB locking, ephemeral secrets, modules &amp; aliases, moved/removed/import/check, Terragrunt &amp; Stacks, OpenTofu, OIDC/Atlantis/HCP, OPA/Sentinel/Checkov, .tftest.hcl mocks, Infracost &amp; landing zones.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">HCL2, State Locking, Modules, Terragrunt, OPA &amp; Testing</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-terraform in all_tech.html")

    # 2. Update section-8 in all_tech.html
    sec8_match = re.search(r'(<section class="section domain-section"[^>]*id="section-8"[\s\S]*?</section>)', html)
    if not sec8_match:
        raise ValueError("Could not find section-8 in all_tech.html")
    sec8_new = update_section_8(sec8_match.group(1), standalone=False)
    html = html.replace(sec8_match.group(1), sec8_new, 1)
    print("Updated section-8 in all_tech.html")

    # 3. Re-derive exact subsection and concept totals across all_tech.html
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed all_tech.html totals: {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">v4 &bull; All-in-One Tech &amp; Engineering Portal &bull; 13 Disciplines &bull; \d+ Subsections &bull; \d+ Concepts</div>',
        f'<div class="edition">v4 &bull; All-in-One Tech &amp; Engineering Portal &bull; 13 Disciplines &bull; {total_subs} Subsections &bull; {total_concepts} Concepts</div>',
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
    expand_tech_terraform()
    expand_all_tech()
    print("Finished expanding Terraform Masterclass!")
