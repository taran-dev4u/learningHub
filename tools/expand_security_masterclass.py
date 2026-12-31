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


# 55 Concepts across 11 Subsections (19.1.1 to 19.11.5)
SEC_SUBSECTIONS = [
    {
        "num": "19.1",
        "title": "Security Foundations, Threat Modeling & Zero-Trust Architecture",
        "desc": "CIA triad, least privilege and defense in depth, STRIDE threat modeling and attack trees, NIST SP 800-207 Zero-Trust architecture, CVSS v4.0/EPSS/KEV risk scoring, and Secure SDLC gates.",
        "concepts": [
            ("19.1.1", "Security Principles: CIA Triad, Least Privilege, Defense in Depth & Fail-Safe Defaults",
             "Designing layered controls so no single bypass breaks confidentiality, integrity, or availability; denying by default, minimizing blast radius, and enforcing complete mediation.",
             "https://www.youtube.com/watch?v=kPPFNrlN3zo", "00:00", "IBM Technology", "https://owasp.org/www-project-developer-guide/"),
            ("19.1.2", "Threat Modeling Methodologies: STRIDE, Attack Trees & Data Flow Diagrams",
             "Systematically enumerating Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, and Elevation of Privilege across trust boundaries before writing code.",
             "https://www.youtube.com/watch?v=rEnJYNkUde0", "00:00", "Netsec Explained", "https://owasp.org/www-community/Threat_Modeling_Process"),
            ("19.1.3", "Zero-Trust Architecture (NIST SP 800-207): BeyondCorp, IAP & Microsegmentation",
             "Replacing implicit perimeter VPN trust with continuous per-request device posture verification, identity-aware proxies (IAP), mTLS workloads, and microsegmented east-west policies.",
             "https://www.youtube.com/watch?v=5Kq64vOgE10", "00:00", "The CISO Perspective", "https://csrc.nist.gov/pubs/sp/800/207/final"),
            ("19.1.4", "Vulnerability Taxonomy & Risk Scoring: CVSS v4.0, EPSS, CWE & KEV",
             "Prioritizing real-world patching beyond raw CVSS base severity using FIRST EPSS exploitation probability, CISA Known Exploited Vulnerabilities (KEV), and reachability context.",
             "https://www.youtube.com/watch?v=PJw14Wj9wBQ", "00:00", "SecuForge", "https://www.first.org/cvss/v4.0/specification-document"),
            ("19.1.5", "Secure SDLC (SSDLC): Security Champions, Design Reviews & OpenSSF Scorecards",
             "Embedding threat modeling, automated dependency/SAST guardrails, and OpenSSF Scorecard hygiene into engineering workflows without slowing developer velocity.",
             "https://www.youtube.com/watch?v=EWDpGKFTG_w", "00:00", "Cyber Technology", "https://openssf.org/projects/scorecard/"),
        ],
    },
    {
        "num": "19.2",
        "title": "Applied Cryptography, PKI & Transport Security (TLS 1.3)",
        "desc": "AEAD ciphers (AES-GCM, ChaCha20-Poly1305), Argon2id password KDFs & HMAC timing-safe checks, Ed25519/ECDHE forward secrecy, TLS 1.3 & X.509 PKI/mTLS, and NIST Post-Quantum Cryptography.",
        "concepts": [
            ("19.2.1", "Symmetric & Authenticated Encryption: AES-GCM, ChaCha20-Poly1305 & Nonce Reuse",
             "Why unauthenticated AES-CBC/ECB fails against padding-oracle and tampering attacks, using AEAD ciphers (AES-256-GCM, XChaCha20-Poly1305), and why IV/nonce reuse is catastrophic.",
             "https://www.youtube.com/watch?v=6N3UdLOYAJM", "00:00", "Cipher Talks", "https://cryptography.io/en/latest/hazmat/primitives/aead/"),
            ("19.2.2", "Hashing, Password KDFs & MACs: SHA-256, Argon2id, HMAC & Timing-Safe Compare",
             "Separating fast integrity hashes (SHA-256/BLAKE3) from memory-hard password KDFs (Argon2id/scrypt), authenticating payloads via HMAC, and preventing side-channel leaks with constant-time compare.",
             "https://www.youtube.com/watch?v=doN3lzzNEIM", "00:00", "Practical Networking", "https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html"),
            ("19.2.3", "Asymmetric Crypto & Key Exchange: RSA-OAEP, Ed25519 Signatures & ECDHE",
             "Achieving Perfect Forward Secrecy via ephemeral Elliptic-Curve Diffie-Hellman (ECDHE X25519) so past traffic stays secret even if a server key leaks, plus fast Ed25519 signing.",
             "https://www.youtube.com/watch?v=1w6SFzmln0Q", "00:00", "Practical Networking", "https://datatracker.ietf.org/doc/html/rfc8032"),
            ("19.2.4", "TLS 1.3 Internals & PKI: 1-RTT Handshake, X.509 Chains, ACME & mTLS",
             "Pruning legacy weak ciphers in TLS 1.3 for 1-RTT handshakes, validating X.509 SANs and intermediate CAs, automating short-lived certs via ACME/cert-manager, and mutual TLS.",
             "https://www.youtube.com/watch?v=j9QmMEWmcfo", "00:00", "ByteByteGo", "https://datatracker.ietf.org/doc/html/rfc8446"),
            ("19.2.5", "Post-Quantum Cryptography (NIST PQC): ML-KEM (Kyber), ML-DSA & Hybrid TLS",
             "Defending against Harvest-Now-Decrypt-Later quantum threats using NIST-standardized lattice algorithms (FIPS 203 ML-KEM, FIPS 204 ML-DSA) and X25519+ML-KEM768 hybrid key exchange.",
             "https://www.youtube.com/watch?v=Pmr1TkvmSs4", "00:00", "Hello Coder", "https://csrc.nist.gov/projects/post-quantum-cryptography"),
        ],
    },
    {
        "num": "19.3",
        "title": "Identity, Authentication, Federation & Access Control",
        "desc": "WebAuthn/FIDO2 Passkeys, OAuth 2.1 + PKCE & SAML 2.0 SSO traps, HttpOnly/JWT/DPoP session security, RBAC/ABAC/Zanzibar ReBAC/Cedar, and SPIFFE/SPIRE secretless workload identity.",
        "concepts": [
            ("19.3.1", "Passwordless Auth & MFA: WebAuthn / FIDO2 Passkeys, TOTP & Hardware Keys",
             "Why SMS/email OTPs fall to SIM-swapping and AiTM phishing proxies, and how origin-bound FIDO2/WebAuthn asymmetric Passkeys deliver cryptographic phishing resistance.",
             "https://www.youtube.com/watch?v=7BnaocCjyuM", "00:00", "NosisTech", "https://webauthn.guide/"),
            ("19.3.2", "OAuth 2.1, OIDC & Enterprise SAML 2.0: PKCE, Device Flows & SSO Traps",
             "Securing delegated authorization with PKCE (code_verifier/S256), validating OIDC id_token nonces and state CSRF guards, and avoiding SAML XML signature wrapping bugs.",
             "https://www.youtube.com/watch?v=h_1JAh3JPkI", "00:00", "Jan Goebel", "https://oauth.net/2.1/"),
            ("19.3.3", "Session & Token Security: HttpOnly Cookies, JWT JWKS Rotation & DPoP Binding",
             "Enforcing alg allowlists and kid-based JWKS rotation, short-TTL access tokens with refresh reuse detection, BFF HttpOnly cookies, and OAuth 2.0 DPoP sender-constrained proofs.",
             "https://www.youtube.com/watch?v=OfynggDEoZ8", "00:00", "NosisTech", "https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html"),
            ("19.3.4", "Fine-Grained Authorization: RBAC, ABAC, Google Zanzibar (OpenFGA) & Cedar",
             "Scaling beyond flat roles with attribute policies (OPA/AWS Cedar) and relationship-based authorization graphs (Google Zanzibar / OpenFGA / SpiceDB) for multi-tenant hierarchies.",
             "https://www.youtube.com/watch?v=NucGnIL-lD4", "00:00", "AuthZed", "https://openfga.dev/docs/concepts"),
            ("19.3.5", "Workload Identity & Secretless Auth: SPIFFE/SPIRE, IAM Roles & OIDC Federation",
             "Eliminating static API keys between microservices by issuing attested, auto-rotating short-lived X.509/JWT SVIDs via SPIFFE/SPIRE and cloud OIDC workload federation.",
             "https://www.youtube.com/watch?v=NtfJksbTy9s", "00:00", "CodersSecret", "https://spiffe.io/docs/latest/spiffe-about/overview/"),
        ],
    },
    {
        "num": "19.4",
        "title": "Secrets Management, KMS & Cryptographic Key Lifecycle",
        "desc": "Cloud KMS envelope encryption (DEKs/KEKs/HSMs), HashiCorp Vault dynamic DB leases & Transit encryption, Kubernetes ESO & KMS v2, GitHub Push Protection/Gitleaks, and compromised key revocation runbooks.",
        "concepts": [
            ("19.4.1", "Envelope Encryption & Cloud KMS: DEKs vs KEKs, HSMs, CMEK/BYOK & Rotation",
             "Encrypting large payloads locally with fast symmetric Data Encryption Keys (DEKs) wrapped by Cloud KMS/HSM Key Encryption Keys (KEKs), enabling zero-downtime key rotation and audit trails.",
             "https://www.youtube.com/watch?v=OPCzAwY3Wj4", "00:00", "CloudWolf AWS", "https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html"),
            ("19.4.2", "Dynamic Secrets & HashiCorp Vault: Ephemeral DB Leases & Transit Encryption",
             "Replacing shared static database passwords with Vault-minted per-pod ephemeral credentials that auto-expire via TTL leases, plus Encryption-as-a-Service via Vault Transit.",
             "https://www.youtube.com/watch?v=AvnQ9WJ5jrc", "00:00", "R3ap3rPy", "https://developer.hashicorp.com/vault/docs/concepts/lease"),
            ("19.4.3", "Kubernetes Secrets Security: External Secrets Operator, KMS v2 & Sealed Secrets",
             "Why base64 Kubernetes Secrets in etcd are plaintext without EncryptionConfiguration KMS v2, syncing secrets from AWS Secrets Manager/Vault via ESO, or encrypting Git manifests with SealedSecrets/SOPS.",
             "https://www.youtube.com/watch?v=SyRZe5YVCVk", "00:00", "DevOps & AI Toolkit", "https://external-secrets.io/latest/"),
            ("19.4.4", "Secret Scanning & Pre-Commit Prevention: GitHub Push Protection, Gitleaks & TruffleHog",
             "Catching leaked tokens at commit/push time with pre-commit Gitleaks and GitHub Push Protection, plus TruffleHog entropy/live-verification scans across legacy Git history.",
             "https://www.youtube.com/watch?v=vMhDkt5JNN0", "00:00", "GitHub", "https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection"),
            ("19.4.5", "Break-Glass Secret Revocation & Compromised Credential Rotation Runbooks",
             "Executing dual-key zero-downtime secret rotation, revoking active STS/IAM sessions via iam:RevokeOldestSessions, scrubbing leaked commits with git filter-repo, and auditing CloudTrail abuse.",
             "https://www.youtube.com/watch?v=dyTfh874d8g", "00:00", "Watchpost Security", "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_control-access_revoke-sessions.html"),
        ],
    },
    {
        "num": "19.5",
        "title": "Web Application Security (OWASP Top 10 & Browser Defenses)",
        "desc": "Parameterized defenses against SQLi/Command/SSTI injection, XSS neutralization with CSP nonces & Trusted Types, CSRF/SameSite/CORS isolation, SSRF IMDSv2 blocks, and Deserialization/XXE/Prototype Pollution.",
        "concepts": [
            ("19.5.1", "Injection Attacks & Defenses: SQLi (Parameterized Queries), Command Injection & SSTI",
             "Eliminating SQL, OS command, LDAP, and Server-Side Template Injection via strict prepared statements, execFile array args (never shell=True), and auto-escaped templates.",
             "https://www.youtube.com/watch?v=wcaiKgQU6VE", "00:00", "Hacksplaining", "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html"),
            ("19.5.2", "Cross-Site Scripting (XSS): Reflected/Stored/DOM XSS, CSP Nonces & Trusted Types",
             "Neutralizing XSS via context-aware output encoding, DOMPurify sanitization, strict nonce-based Content Security Policy (CSP), and DOM Trusted Types sinks.",
             "https://www.youtube.com/watch?v=txHc4zk6w3s", "00:00", "Jan Goebel", "https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html"),
            ("19.5.3", "Request Forgery & Origin Isolation: CSRF Tokens, SameSite, CORS & Clickjacking",
             "Defending state-changing endpoints with SameSite=Lax/Strict cookies + anti-CSRF synchronizer tokens, blocking wildcard CORS with credentials, and CSP frame-ancestors.",
             "https://www.youtube.com/watch?v=MZoZceSQIxc", "00:00", "Ostorlab Academy", "https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html"),
            ("19.5.4", "Server-Side Request Forgery (SSRF): IMDSv2, DNS Rebinding & Egress Proxies",
             "Blocking attackers from pivoting into 169.254.169.254 metadata or internal VPC services by enforcing AWS IMDSv2 session tokens, validating resolved IPs post-DNS, and disabling redirects.",
             "https://www.youtube.com/watch?v=p73pnQ8UVcc", "00:00", "Tygrus Tsai", "https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html"),
            ("19.5.5", "Insecure Deserialization, Path Traversal, XXE & Prototype Pollution",
             "Avoiding arbitrary RCE via pickle/Java ObjectInputStream/YAML unsafe loads, disabling DTDs against XML External Entities (XXE), canonicalizing file paths, and freezing __proto__.",
             "https://www.youtube.com/watch?v=Rsc5dRDjCN8", "00:00", "Security Labs", "https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html"),
        ],
    },
    {
        "num": "19.6",
        "title": "API, Microservice & Distributed Systems Security",
        "desc": "OWASP API Security Top 10 (BOLA/BFLA/BOPLA), service mesh mTLS & ext_authz, HMAC webhooks & Kafka ACLs, WAF/bot/L7 DDoS absorbers, and PostgreSQL Row-Level Security multi-tenant isolation.",
        "concepts": [
            ("19.6.1", "OWASP API Security Top 10: BOLA / IDOR, BFLA & Mass Assignment (BOPLA)",
             "Enforcing object ownership checks on every DB query (stopping IDOR enumeration), strict role guards on admin verbs (BFLA), and explicit input/output DTO allowlists (BOPLA).",
             "https://www.youtube.com/watch?v=W5MeVrIuoLg", "00:00", "Traceable AI", "https://owasp.org/API-Security/editions/2023/en/0x11-t10/"),
            ("19.6.2", "Service-to-Service Zero Trust: Envoy/Istio mTLS, AuthorizationPolicies & ext_authz",
             "Encrypting and authenticating all east-west microservice calls with SPIFFE mTLS, enforcing L7 path/method AuthorizationPolicies, and centralizing OPA decisions in Envoy ext_authz.",
             "https://www.youtube.com/watch?v=kWvfGaZtBds", "00:00", "CodeLucky", "https://istio.io/latest/docs/concepts/security/"),
            ("19.6.3", "Webhook & Event Security: HMAC-SHA256 Replay Windows & Kafka Security",
             "Verifying inbound/outbound webhook payloads with HMAC-SHA256 + 5-minute replay windows, securing Kafka with TLS 1.3 + SASL/mTLS + topic ACLs, and field-level payload encryption.",
             "https://www.youtube.com/watch?v=mvc-Mn-6aCU", "00:00", "Rook Developers", "https://standardwebhooks.com/"),
            ("19.6.4", "Edge Protection: WAF Rulesets, Bot/Credential-Stuffing Defense & L7 DDoS",
             "Layering Anycast L3/L4 DDoS scrubbing with edge WAF managed rules (OWASP CRS), Turnstile/behavioral bot detection, and distributed Redis rate limits against credential stuffing.",
             "https://www.youtube.com/watch?v=QIf09UT49Gg", "00:00", "Amazon Web Services", "https://docs.aws.amazon.com/waf/latest/developerguide/waf-chapter.html"),
            ("19.6.5", "Multi-Tenant Data Isolation: PostgreSQL Row-Level Security (RLS) & Tenant Keys",
             "Enforcing database-level tenant isolation via PostgreSQL RLS policies bound to session context variables, per-tenant KMS keys, and shuffle-sharded compute pools.",
             "https://www.youtube.com/watch?v=DabJ0hxiXAo", "00:00", "International PHP Conference", "https://www.postgresql.org/docs/current/ddl-rowsecurity.html"),
        ],
    },
    {
        "num": "19.7",
        "title": "Software Supply Chain, CI/CD & Container Security",
        "desc": "Dependency confusion & lockfile pinning, CycloneDX/SPDX SBOMs + Trivy/Grype/VEX triage, SLSA v1.0 & Sigstore Cosign keyless signing, CI runner hardening, and Distroless/seccomp/rootless containers.",
        "concepts": [
            ("19.7.1", "Dependency & Package Risks: Typosquatting, Dependency Confusion & Lockfiles",
             "Blocking private-package namespace hijacking via scoped registries, verifying SHA-512 lockfile integrity (--frozen-lockfile), and disabling untrusted install scripts.",
             "https://www.youtube.com/watch?v=Y85_QLFN5yw", "00:00", "Devsplainers", "https://slsa.dev/spec/v1.0/threats-overview"),
            ("19.7.2", "SBOMs & Vulnerability Management: CycloneDX/SPDX, Syft, Trivy, Grype & VEX",
             "Generating build-time SBOMs (Syft/Trivy), scanning containers and OS layers continuously with Grype/Trivy, and silencing non-exploitable CVEs cleanly using VEX documents.",
             "https://www.youtube.com/watch?v=ZUpUiG3Q6J8", "00:00", "Anchore", "https://trivy.dev/latest/docs/supply-chain/sbom/"),
            ("19.7.3", "Build Integrity & Signing: SLSA v1.0 Provenance, Sigstore Cosign & Rekor",
             "Proving artifacts came unaltered from trusted CI workflows via keyless OIDC Sigstore Cosign signatures, Rekor transparency logs, and SLSA Level 3 provenance verified at K8s admission.",
             "https://www.youtube.com/watch?v=_wq_hgEOxG4", "00:00", "Cybersecurity4all", "https://docs.sigstore.dev/"),
            ("19.7.4", "Hardening CI/CD Pipelines: pull_request_target Traps, OIDC & Ephemeral Runners",
             "Preventing CI secret exfiltration by banning untrusted PR checkouts in privileged triggers, pinning third-party Actions by full commit SHA, and running single-use ephemeral runners.",
             "https://www.youtube.com/watch?v=W7CGA5y5ZqE", "00:00", "Pipeline Security Lab", "https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions"),
            ("19.7.5", "Container Isolation: Non-Root Distroless/Chainguard, Seccomp, AppArmor & Rootless",
             "Shrinking attack surfaces to zero shells/package managers with Distroless/Chainguard images, dropping ALL Linux capabilities, read-only rootfs, seccomp profiles, and rootless runtimes.",
             "https://www.youtube.com/watch?v=_O1V57heEjY", "00:00", "Datadog", "https://kubernetes.io/docs/concepts/security/pod-security-standards/"),
        ],
    },
    {
        "num": "19.8",
        "title": "Cloud & Kubernetes Security Engineering",
        "desc": "Cloud IAM boundaries/SCPs/confused-deputy guards, PrivateLink & zero-ingress VPC topologies, Kubernetes Pod Security Standards/Kyverno/OPA, Falco/Tetragon eBPF runtime security, and CSPM/Checkov IaC gates.",
        "concepts": [
            ("19.8.1", "Cloud IAM Hardening: Permission Boundaries, SCPs & Confused-Deputy Prevention",
             "Enforcing org-wide guardrails via AWS SCPs and IAM Permission Boundaries, requiring aws:SourceArn / ExternalId on cross-account roles, and pruning unused wildcards with IAM Access Analyzer.",
             "https://www.youtube.com/watch?v=t8P8ffqWrsY", "00:00", "Digital Cloud Training", "https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html"),
            ("19.8.2", "Network Security Architecture: PrivateLink, VPC Flow Logs & Egress Filtering",
             "Eliminating public internet traversal via PrivateLink/Private Service Connect, default-deny egress proxies/DNS firewalls stopping C2 callbacks, and analyzing VPC Flow Logs.",
             "https://www.youtube.com/watch?v=kJ3tgbTWE4E", "00:00", "AWS Events", "https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html"),
            ("19.8.3", "Kubernetes Admission & Policy Engines: Pod Security Standards, Kyverno & OPA",
             "Enforcing Restricted Pod Security Admission, blocking privileged containers/hostPath/latest tags via Kyverno, OPA Gatekeeper, or native CEL ValidatingAdmissionPolicy.",
             "https://www.youtube.com/watch?v=YWmR2XalYfQ", "00:00", "Control Plane Lab", "https://kyverno.io/docs/introduction/"),
            ("19.8.4", "Kubernetes Runtime Threat Detection: Falco eBPF, Tetragon & Audit Logs",
             "Detecting container shell spawns, /etc/shadow reads, crypto-miners, and unexpected outbound sockets in real time using eBPF Falco rules and inline Tetragon enforcement.",
             "https://www.youtube.com/watch?v=C8ephsD1_fM", "00:00", "Sysdig", "https://falco.org/docs/concepts/"),
            ("19.8.5", "Cloud Security Posture (CSPM) & IaC Scanning: Checkov, Trivy & Drift Detection",
             "Catching public S3 buckets, unencrypted RDS volumes, and overly permissive security groups in Terraform PRs via Checkov/Trivy before apply, plus continuous cloud CSPM posture checks.",
             "https://www.youtube.com/watch?v=Ivl7HMEeCiQ", "00:00", "DevOps - Free Tutorials", "https://www.checkov.io/1.Welcome/What%20is%20Checkov.html"),
        ],
    },
    {
        "num": "19.9",
        "title": "AI / LLM Security & Privacy Engineering",
        "desc": "OWASP LLM Top 10 prompt injection & leakage, agentic MCP sandboxing (Firecracker/gVisor), RAG document ACLs & poisoning defenses, Presidio PII redaction/differential privacy, and Garak/PyRIT/NeMo Guardrails.",
        "concepts": [
            ("19.9.1", "OWASP Top 10 for LLM Apps: Direct/Indirect Prompt Injection & Prompt Leakage",
             "Defending LLM systems when untrusted retrieved documents/emails contain adversarial instructions, isolating system vs data channels, and treating all model output as untrusted.",
             "https://www.youtube.com/watch?v=T3gqjut83a4", "00:00", "CyberGrounded", "https://genai.owasp.org/llm-top-10/"),
            ("19.9.2", "Agentic Security: Excessive Agency, Confused Deputy MCP Tools & Sandboxes",
             "Running agent-generated code inside isolated Firecracker MicroVMs or gVisor sandboxes, enforcing human-in-the-loop confirmation on destructive tools, and scoping OAuth/MCP permissions.",
             "https://www.youtube.com/watch?v=3D5sBGfEm40", "00:00", "devops_guide pro", "https://gvisor.dev/docs/"),
            ("19.9.3", "RAG & Training Data Security: Document ACL Filtering, Poisoning & Inversion",
             "Enforcing per-user document authorization metadata filters inside vector DB queries BEFORE LLM context assembly so RAG never leaks confidential HR/finance chunks across tenants.",
             "https://www.youtube.com/watch?v=-jGURd2km4U", "00:00", "KryptoMindz Technologies", "https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/"),
            ("19.9.4", "Privacy Engineering: PII Redaction (Presidio), Tokenization & Differential Privacy",
             "Masking names/SSNs/API keys automatically with Microsoft Presidio before third-party LLM egress, enforcing Zero-Data-Retention (ZDR) contracts, and differential privacy guarantees.",
             "https://www.youtube.com/watch?v=RPJ3-kEUybU", "00:00", "omri374ms", "https://microsoft.github.io/presidio/"),
            ("19.9.5", "Automated AI Red-Teaming & Guardrails: Garak, PyRIT, Llama Guard & NeMo",
             "Running continuous adversarial jailbreak/toxicity probes in CI with Garak and Microsoft PyRIT, and layering fast input/output classifiers via Llama Guard and NeMo Guardrails.",
             "https://www.youtube.com/watch?v=BtZ3nAk03m8", "00:00", "Krish Naik", "https://docs.garak.ai/garak/"),
        ],
    },
    {
        "num": "19.10",
        "title": "AppSec Testing, Detection Engineering & Compliance",
        "desc": "SAST/DAST/IAST CI integration (Semgrep, CodeQL, ZAP), Sigma detection rules & SIEM/SOAR logging, penetration testing & bug bounty SLAs, SOC 2/ISO 27001/GDPR automation, and CloudTrail/Config audit trails.",
        "concepts": [
            ("19.10.1", "Static & Dynamic Analysis in CI: Semgrep/CodeQL (SAST), ZAP/Nuclei (DAST)",
             "Writing custom Semgrep AST rules to ban insecure crypto/auth sinks at PR time with low false positives, paired with authenticated DAST API fuzzing via OWASP ZAP / Nuclei.",
             "https://www.youtube.com/watch?v=91E7i65YT1g", "00:00", "Aikido Security", "https://semgrep.dev/docs/"),
            ("19.10.2", "Security Logging & Detection Engineering: Sigma Rules, SIEM & SOAR Playbooks",
             "Writing portable Sigma detection rules mapped to MITRE ATT&CK techniques, centralizing tamper-evident security logs without secret leakage, and automating SOAR triage enrichment.",
             "https://www.youtube.com/watch?v=wXqtibawE1Y", "00:00", "Taistek", "https://sigmahq.io/"),
            ("19.10.3", "Penetration Testing & Bug Bounty Triage: Reconnaissance, Burp Suite & Patch SLAs",
             "Conducting structured gray-box API/auth penetration tests with Burp Suite, reproducing researcher reports safely, and driving P0/P1 vulnerability remediation SLAs.",
             "https://www.youtube.com/watch?v=QiNLNDSLuJY", "00:00", "Netsec Explained", "https://portswigger.net/web-security"),
            ("19.10.4", "Compliance & Data Governance: SOC 2 Type II, ISO 27001, GDPR & HIPAA Controls",
             "Mapping technical controls (encryption, MFA, change-review PRs, log retention, GDPR right-to-erasure pipelines) cleanly to SOC 2 Trust Services Criteria and ISO 27001 Annex A.",
             "https://www.youtube.com/watch?v=6ehGLij3eYQ", "00:00", "Goldphish Cybersecurity Awareness Training", "https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html"),
            ("19.10.5", "Immutable Evidence & Audit Automation: Policy Drift Proofs & CloudTrail Trails",
             "Enabling organization-wide immutable CloudTrail S3 Object Lock logs, AWS Config conformance packs, and automated quarterly IAM access-review evidence exports.",
             "https://www.youtube.com/watch?v=m82XNSpQ5dk", "00:00", "CodeLucky", "https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html"),
        ],
    },
    {
        "num": "19.11",
        "title": "Security Incident Response, Forensics & Breach Runbooks",
        "desc": "NIST SP 800-61 incident lifecycle, cloud/container forensic preservation, ransomware & leaked key containment playbooks, zero-day virtual patching & SBOM hunting, and Staff Security review checklist.",
        "concepts": [
            ("19.11.1", "Incident Response Lifecycle (NIST SP 800-61): Preparation, Containment & Recovery",
             "Executing structured security incident phases: pre-built IR playbooks, rapid network/IAM containment without destroying volatile evidence, eradication of persistence, and lessons learned.",
             "https://www.youtube.com/watch?v=jMLHnYxl19U", "00:00", "ControlVerify", "https://csrc.nist.gov/pubs/sp/800/61/r3/final"),
            ("19.11.2", "Cloud & Container Forensics: EBS Snapshots, Memory Dumps & CloudTrail Timelines",
             "Quarantining compromised EC2/K8s workloads with isolate-SG/NetworkPolicy instead of terminating pods (preserving /proc memory and EBS snapshots), and reconstructing attacker CloudTrail pivots.",
             "https://www.youtube.com/watch?v=Kqwa-9Tanzw", "00:00", "CYBERWOX", "https://docs.aws.amazon.com/whitepapers/latest/aws-security-incident-response-guide/welcome.html"),
            ("19.11.3", "Ransomware, Leaked AWS/GitHub Keys & Compromised Runner Containment",
             "Automating quarantine of exposed IAM keys, auditing newly created IAM users/backdoor roles/Lambda functions, restoring from immutable air-gapped S3/Velero backups, and rotating CI OIDC trusts.",
             "https://www.youtube.com/watch?v=6fuEtKisOSc", "00:00", "KirkpatrickPrice", "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html"),
            ("19.11.4", "Zero-Day Emergency Response: Virtual Patching at WAF/Envoy & Fleet SBOM Hunting",
             "Querying centralized CycloneDX SBOM registries (Dependency-Track) to locate every vulnerable service within minutes while deploying WAF/Envoy virtual-patch filters ahead of upstream fixes.",
             "https://www.youtube.com/watch?v=TL_W26HIU4k", "00:00", "ServiceNow Community", "https://owasp.org/www-project-dependency-track/"),
            ("19.11.5", "Staff Security Architecture Review Checklist: Threat Model, Crypto & Zero-Trust",
             "Production security sign-off: STRIDE threat model, TLS 1.3/KMS envelope crypto, FIDO2/OAuth 2.1/BOLA auth, SLSA/SBOM supply chain, PrivateLink/Falco runtime, and tested IR runbooks.",
             "https://www.youtube.com/watch?v=kTdcvHAMZjM", "00:00", "Codific", "https://cheatsheetseries.owasp.org/IndexTopTen.html"),
        ],
    },
]

SEC_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="https://cheatsheetseries.owasp.org/IndexTopTen.html" target="_blank" rel="noopener"><span class="res-icon">🛡️</span><span class="res-title">OWASP Cheat Sheet Series (AppSec Reference)</span><span class="res-source">OWASP</span></a>
        <a class="res-link" href="https://csrc.nist.gov/pubs/sp/800/207/final" target="_blank" rel="noopener"><span class="res-icon">🔐</span><span class="res-title">NIST SP 800-207 Zero-Trust Architecture</span><span class="res-source">NIST</span></a>
        <a class="res-link" href="https://portswigger.net/web-security" target="_blank" rel="noopener"><span class="res-icon">🧪</span><span class="res-title">PortSwigger Web Security Academy (Interactive Labs)</span><span class="res-source">PortSwigger</span></a>
        <a class="res-link" href="https://slsa.dev/spec/v1.0/threats-overview" target="_blank" rel="noopener"><span class="res-icon">📦</span><span class="res-title">SLSA Supply Chain Security &amp; Sigstore</span><span class="res-source">OpenSSF</span></a>
        <a class="res-link" href="https://genai.owasp.org/llm-top-10/" target="_blank" rel="noopener"><span class="res-icon">🤖</span><span class="res-title">OWASP Top 10 for LLM &amp; GenAI Applications</span><span class="res-source">OWASP AI</span></a>
        <a class="res-link" href="https://docs.aws.amazon.com/whitepapers/latest/aws-security-incident-response-guide/welcome.html" target="_blank" rel="noopener"><span class="res-icon">🚨</span><span class="res-title">Cloud Security Incident Response Guide</span><span class="res-source">AWS Security</span></a>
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
      <a class="sister-link" href="tech_web.html">⚛️ TypeScript &amp; React</a>
      <a class="sister-link" href="tech_security.html">🔐 Security &amp; Zero-Trust</a>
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
    "tech_web.html",
    "tech_security.html",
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


def build_section_19(standalone=False):
    subs_html = render_subsections_html(SEC_SUBSECTIONS)
    focus_right = ""
    if not standalone:
        focus_right = '''<div class="focus-bar-right">
<button class="focus-btn" onclick="navigateDomain(-1)" type="button">← Prev Domain</button>
<button class="focus-btn view-all-btn" onclick="switchDomain('all')" type="button">🌐 View All (19)</button>
<button class="focus-btn" onclick="navigateDomain(1)" type="button">Next Domain →</button>
<a class="focus-btn masterclass-btn" href="tech_security.html">Dedicated Masterclass ↗</a>
</div>
'''
    return f'''<section class="section domain-section" data-domain="security" id="section-19" style="--section-color:hsl(350, 78%, 48%)">
<div id="security"></div>
<div class="domain-focus-bar">
<div class="focus-bar-left">
<span class="focus-bar-pill">Domain 19 of 19</span>
<span class="focus-bar-title">Application Security, Cloud Zero-Trust &amp; Cryptography</span>
<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>
</div>
{focus_right}</div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(350, 80%, 42%), hsl(325, 72%, 34%))">
<div class="num">19</div>
<div class="info">
<div class="label">Section 19 of 19</div>
<h2>19. Application Security, Cloud Zero-Trust &amp; Cryptography</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="19">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="19"></div></div>
</div>
</div>
<div class="section-desc">
    <div class="tagline">End-to-end Application Security, Cloud Zero-Trust &amp; Cryptography: STRIDE threat modeling &amp; NIST 800-207 Zero Trust, AES-GCM/ChaCha20/Argon2id/Ed25519/TLS 1.3 &amp; NIST Post-Quantum (ML-KEM/ML-DSA), WebAuthn Passkeys/OAuth 2.1/DPoP/Zanzibar/SPIFFE-SPIRE, Cloud KMS envelope encryption/HashiCorp Vault/ESO/Gitleaks, OWASP Web &amp; API Top 10 (SQLi/XSS/CSP/CSRF/SSRF/BOLA/RLS), SLSA v1.0/SBOM/Sigstore Cosign/Distroless, AWS IAM/PrivateLink/Kyverno/Falco eBPF, AI/LLM security (Prompt Injection/Sandboxes/Presidio/Garak), Semgrep/Sigma/SOC 2, and NIST 800-61 Cloud Forensics &amp; Zero-Day Runbooks.</div>
    <div class="row"><b>Core Focus:</b> STRIDE threat modeling, AEAD/Argon2id/TLS 1.3/PQC cryptography, phishing-resistant FIDO2/OIDC/SPIFFE identity, KMS/Vault dynamic secrets, OWASP Web/API/LLM defenses, SLSA supply-chain signing, and Cloud/K8s runtime detection.</div>
    <div class="row"><b>Production Trade-offs:</b> Symmetric vs asymmetric crypto performance, strict zero-trust mTLS latency vs perimeter speed, dynamic Vault leases vs static secret simplicity, and automated CI security gates vs developer friction.</div>
  </div>
{SEC_RESOURCES_HTML}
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


def build_tech_security():
    p = os.path.join(ROOT, 'tech_security.html')
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            html = f.read()
    else:
        with open(os.path.join(ROOT, 'tech_web.html'), 'r', encoding='utf-8') as f:
            html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<title>[^<]+</title>',
        '<title>Application Security, Cloud Zero-Trust &amp; Cryptography Masterclass | Taran\'s Learning Hub</title>',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="tech-bc-curr">[^<]+</span>',
        '<span class="tech-bc-curr">Application Security, Cloud Zero-Trust &amp; Cryptography Masterclass</span>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Security &amp; Zero-Trust &middot; Masterclass 16 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<h1>[^<]+</h1>',
        '<h1>Application Security, Cloud Zero-Trust &amp; Cryptography Masterclass</h1>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Comprehensive security &amp; cryptography engineering: STRIDE threat modeling &amp; NIST Zero Trust, AES-GCM/Argon2id/Ed25519/TLS 1.3 &amp; Post-Quantum Crypto, Passkeys/OAuth 2.1/SPIFFE-SPIRE/Zanzibar, KMS envelope crypto/Vault/ESO/Gitleaks, OWASP Web/API/LLM Top 10, SLSA/SBOM/Sigstore Cosign, AWS IAM/PrivateLink/Kyverno/Falco eBPF, Semgrep/Sigma/SOC 2, and NIST 800-61 forensics runbooks.</p>',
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

    sec_match = re.search(r'<section class="section domain-section"[^>]*id="section-(?:18|19)"[\s\S]*?</section>', html)
    if not sec_match:
        raise ValueError("Could not find target section in tech_security.html shell")
    html = html[:sec_match.start()] + build_section_19(standalone=True) + html[sec_match.end():]

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_security.html successfully (11 subsections, 55 concepts)!")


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

    # 1. Update domain card indices (/ 15 -> / 16) and add/update #card-security
    html = re.sub(r'(<span class="domain-card-idx">Domain \d+ / )\d+(</span>)', r'\g<1>16\g<2>', html)

    sec_card = '''<div class="domain-card" data-domain="security" id="card-security" onclick="switchDomain('security')">
<div class="domain-card-head">
<div class="domain-card-icon">🔐</div>
<div class="domain-card-meta">
<span class="domain-card-idx">Domain 16 / 16</span>
<h3 class="domain-card-title">Security, Zero-Trust &amp; Cryptography</h3>
</div>
</div>
<p class="domain-card-desc">STRIDE &amp; NIST Zero-Trust, AES-GCM/Argon2id/TLS 1.3/PQC, Passkeys/OIDC/SPIFFE, KMS/Vault/Gitleaks, OWASP Web/API/LLM Top 10, SLSA/Sigstore Cosign, IAM/PrivateLink/Kyverno/Falco, Semgrep/Sigma/SOC 2 &amp; IR forensics runbooks.</p>
<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Zero-Trust, Crypto, OWASP, SLSA &amp; IR</span>
</div>
<div class="domain-card-actions">
<button class="domain-btn-view" onclick="event.stopPropagation(); switchDomain('security')" type="button">Focus Domain</button>
<a class="domain-btn-masterclass" href="tech_security.html">Dedicated Masterclass ↗</a>
</div>
</div>'''

    if 'id="card-security"' in html:
        html = re.sub(
            r'<div class="domain-card[^"]*"[^>]*id="card-security"[\s\S]*?(?=<div class="domain-crosslink-card")',
            sec_card,
            html,
            count=1
        )
    else:
        html = html.replace('<div class="domain-crosslink-card">', sec_card + '<div class="domain-crosslink-card">', 1)

    # 2. Update sticky pill bar (All Tech (16) + Security pill)
    html = re.sub(r'All Tech \(\d+\)', 'All Tech (16)', html)
    sec_pill = '<button class="d-nav-pill" data-target="security" onclick="switchDomain(\'security\')">🔐 Security</button>'
    if 'data-target="security"' not in html:
        html = html.replace(
            '<a href="cloud_aws_azure.html" class="d-nav-pill link-pill">',
            sec_pill + '<a href="cloud_aws_azure.html" class="d-nav-pill link-pill">',
            1
        )

    # 3. Update global section counters (18 -> 19) across all sections
    html = re.sub(r'(<span class="focus-bar-pill">Domain \d+ of )\d+(</span>)', r'\g<1>19\g<2>', html)
    html = re.sub(r'(🌐 View All \()\d+(\))', r'\g<1>19\g<2>', html)
    html = re.sub(r'(<div class="label">Section \d+ of )\d+(</div>)', r'\g<1>19\g<2>', html)

    # 4. Insert or replace section-19
    sec19_html = build_section_19(standalone=False)
    if 'id="section-19"' in html:
        html = re.sub(
            r'<section class="section domain-section"[^>]*id="section-19"[\s\S]*?</section>',
            sec19_html,
            html,
            count=1
        )
    else:
        sec18_end = html.find('</section>', html.find('id="section-18"'))
        if sec18_end == -1:
            raise ValueError("Could not find end of section-18 in all_tech.html")
        insert_pos = sec18_end + len('</section>')
        html = html[:insert_pos] + sec19_html + html[insert_pos:]

    # 5. Update DOMAIN_SLUGS JS array
    if '"security"' not in html:
        html = html.replace(
            '"web"]',
            '"web", "security"]',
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
    build_tech_security()
    sync_sister_cards()
    update_all_tech()
    print("Finished building Application Security, Cloud Zero-Trust & Cryptography Masterclass!")
