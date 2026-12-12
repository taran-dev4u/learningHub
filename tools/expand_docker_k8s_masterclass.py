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


# 55 Concepts across 11 Subsections (6.1.1 to 6.11.5)
DOCKER_SUBSECTIONS = [{'num': '6.1', 'title': 'Container Internals, Kernel Primitives & OCI Standards', 'desc': 'Operating system virtualization primitives: Linux kernel namespaces, cgroups v2 resource accounting, OverlayFS copy-on-write layers, OCI image/runtime specs (runc, crun, containerd), and MicroVM/gVisor sandboxing.', 'concepts': [('6.1.1', 'Linux Kernel Namespaces: PID, NET, MNT, IPC, UTS, USER & Cgroup Isolation', 'Process and resource isolation via Linux namespaces (pid, net, mnt, ipc, uts, user, cgroup), mount propagation (rshared, rprivate), and unshare/nsenter inspection.', 'https://www.youtube.com/watch?v=BwI89OnYm-4', '00:00', 'Datadog', 'https://man7.org/linux/man-pages/man7/namespaces.7.html'), ('6.1.2', 'Control Groups (cgroups v1 vs v2): CPU Quota, Memory Limits, PSI & OOM Killer', 'Kernel resource accounting with cgroups v2 unified hierarchy, cpu.max CFS bandwidth throttling, memory.max hard bounds, Pressure Stall Information (PSI), and cgroup OOM kills.', 'https://www.youtube.com/watch?v=_kkGJkCwvfY', '00:00', 'Techno Bytes Unlocked', 'https://docs.kernel.org/admin-guide/cgroup-v2.html'), ('6.1.3', 'Union Filesystems & Storage Drivers: OverlayFS (lowerdir, upperdir, merged, copy-up)', 'OverlayFS layered image architecture: read-only lowerdir image layers, writable upperdir container layer, unified merged view, whiteout deletions, and first-write copy-up overhead.', 'https://www.youtube.com/watch?v=ZOlQHhNb6OA', '00:00', 'Clystron', 'https://docs.docker.com/engine/storage/drivers/overlayfs-driver/'), ('6.1.4', 'OCI Specifications & Runtimes: OCI Image/Runtime Spec, runc, crun, containerd & CRI-O', 'Open Container Initiative standards: OCI Image Spec and Runtime Spec (config.json), low-level runtimes (runc, crun), high-level daemonless containerd, and Kubernetes CRI-O.', 'https://www.youtube.com/watch?v=iHjBgqunYbk', '00:00', 'MattOps | DevOps & SRE', 'https://opencontainers.org/'), ('6.1.5', 'Containers vs VMs vs MicroVMs: Hypervisors, Kata Containers, Firecracker & gVisor', 'Isolation boundary trade-offs: Type-1 hypervisors with guest kernels vs shared host kernel namespaces vs hardware-isolated Firecracker/Kata MicroVMs and gVisor user-space syscall interception.', 'https://www.youtube.com/watch?v=9xww0silBds', '00:00', 'TechGik', 'https://gvisor.dev/docs/')]}, {'num': '6.2', 'title': 'Docker Engine Architecture, CLI Workflows & Image Lifecycle', 'desc': 'Docker daemon internals (dockerd, containerd, containerd-shim), container run/exec/signals & PID 1 zombies, SHA-256 content-addressable image manifests, registries & OCI artifacts, and prune hygiene.', 'concepts': [('6.2.1', 'Docker Engine Architecture: dockerd, containerd, containerd-shim & REST Socket API', 'Client-server architecture: Docker CLI talking over /var/run/docker.sock REST API to dockerd, delegating lifecycle to containerd, and containerd-shim decoupling running containers from daemon restarts.', 'https://www.youtube.com/watch?v=8dmDohyCVVA', '00:00', 'The Automation Stack', 'https://docs.docker.com/get-started/docker-overview/'), ('6.2.2', 'Container Lifecycle & Execution: run, exec, attach, Logs, Signals & Zombie PID 1', 'Container state transitions (created, running, paused, exited), interactive TTY allocation (-it), exec vs attach, stdout/stderr log streams, SIGTERM handling, and PID 1 zombie reaping.', 'https://www.youtube.com/watch?v=nruvQkUdQpE', '00:00', 'KnowIt', 'https://docs.docker.com/reference/cli/docker/container/run/'), ('6.2.3', 'Image Anatomy & Content-Addressable Layers: Manifests, Config JSON, Digests & Tarballs', 'Immutable SHA-256 content-addressable blobs, OCI image index and manifest lists, layer diff_ids vs chain_ids, config JSON entrypoint/env metadata, and tar layer extraction.', 'https://www.youtube.com/watch?v=Bsey_eibLb4', '00:00', 'ShiftLeft Shorts', 'https://github.com/opencontainers/image-spec/blob/main/manifest.md'), ('6.2.4', 'Container Registries & Distribution: Docker Hub, ECR/GAR/ACR, OCI Artifacts & Mirroring', 'Registry HTTP API v2 push/pull flows, private enterprise registries (AWS ECR, GCP Artifact Registry, Harbor), pull-through registry mirrors, and storing Helm/Wasm/SBOMs as OCI artifacts.', 'https://www.youtube.com/watch?v=NqCKBDBkHJU', '00:00', 'Next Horizon', 'https://distribution.github.io/distribution/'), ('6.2.5', 'Garbage Collection & Prune Hygiene: Dangling Images, Build Cache, Volumes & System df', 'Reclaiming host disk space safely: inspecting footprint with docker system df, dangling vs unused images, BuildKit cache pruning (--filter until=24h), and avoiding accidental volume deletion.', 'https://www.youtube.com/watch?v=qc8qFTATE-k', '00:00', 'CLI is Life', 'https://docs.docker.com/reference/cli/docker/system/prune/')]}, {'num': '6.3', 'title': 'Dockerfile Engineering, Multi-Stage Builds & BuildKit', 'desc': 'Production Dockerfile directives, exec vs shell ENTRYPOINT/CMD signal propagation, multi-stage builder/runtime image shrinkage, BuildKit parallel DAG cache mounts & secrets, and .dockerignore layer caching.', 'concepts': [('6.3.1', 'Dockerfile Directives & Semantics: FROM, RUN, COPY vs ADD, ENV vs ARG & WORKDIR', 'Instruction behavior: COPY deterministic file transfer vs ADD URL/tar auto-extraction, build-time ARG scope vs persisted runtime ENV variables, WORKDIR normalization, and LABEL metadata.', 'https://www.youtube.com/watch?v=1ymi24PeF3M', '00:00', 'Cloud Champ', 'https://docs.docker.com/build/building/best-practices/'), ('6.3.2', 'Process Entrypoints & Signal Handling: ENTRYPOINT vs CMD, Exec vs Shell Form & tini', 'JSON exec form preserving PID 1 signal delivery vs /bin/sh -c shell form wrapping, combining ENTRYPOINT executable with default CMD flags, and --init / tini signal forwarding.', 'https://www.youtube.com/watch?v=PMp2-7K4Nv8', '00:00', 'Dunder Quest', 'https://docs.docker.com/reference/dockerfile/#entrypoint'), ('6.3.3', 'Multi-Stage Builds: Builder/Runtime Split, --target Stages & 90%+ Image Shrinkage', 'Separating heavy SDK/compiler stages (FROM ... AS builder) from minimal runtime stages via COPY --from=builder, targeting dev/test/prod stages with --target, and shrinking images by 90%+.', 'https://www.youtube.com/watch?v=_Q9KSFUZH0c', '00:00', 'Depot', 'https://docs.docker.com/build/building/multi-stage/'), ('6.3.4', 'BuildKit Architecture: Parallel DAG, Cache Mounts (--mount=type=cache) & Build Secrets', 'Modern BuildKit solver: parallel stage execution, persistent package manager caches (--mount=type=cache), ephemeral build secrets (--mount=type=secret) never baked into layers, and SSH agent forwarding.', 'https://www.youtube.com/watch?v=6qhy8Owprpo', '00:00', 'PingToPrompt', 'https://docs.docker.com/build/buildkit/'), ('6.3.5', 'Layer Cache Optimization & .dockerignore: Ordering Instructions, Cache Busting & Context Size', 'Maximizing layer cache hits by copying dependency manifests before application source, preventing slow build context transfers with .dockerignore, and avoiding ADD/RUN cache invalidation traps.', 'https://www.youtube.com/watch?v=YmPdr1EbCEY', '00:00', 'CK The DevOps Guy', 'https://docs.docker.com/build/cache/')]}, {'num': '6.4', 'title': 'Multi-Platform Builds, Image Optimization & Packaging', 'desc': 'Cross-architecture Buildx builds (amd64/arm64), minimal Distroless/Chainguard/Scratch/Alpine base images, declarative docker buildx bake, language packaging idioms, and dive/skopeo image forensics.', 'concepts': [('6.4.1', 'Multi-Architecture Builds with Buildx: linux/amd64, linux/arm64, QEMU & Manifest Lists', 'Building portable images for x86_64 and ARM64 (Apple Silicon / AWS Graviton) using docker buildx, binfmt_misc QEMU emulation, native cross-compilation, and OCI multi-arch manifest lists.', 'https://www.youtube.com/watch?v=HSO1OkEBwzc', '00:00', 'BigBoxCode', 'https://docs.docker.com/build/building/multi-platform/'), ('6.4.2', 'Minimal Base Images: Scratch, Google Distroless, Chainguard, Alpine (musl) vs Debian Slim', 'Attack surface minimization: empty scratch images for static binaries, Google Distroless & Chainguard Wolfi zero-CVE images without shells, and Alpine musl DNS/allocator quirks vs Debian Slim glibc.', 'https://www.youtube.com/watch?v=qRRDA9HotYA', '00:00', 'BigBoxCode', 'https://github.com/GoogleContainerTools/distroless'), ('6.4.3', 'Bake & Reproducible Builds: docker buildx bake, HCL/Compose Targets & OCI Annotations', 'Orchestrating complex multi-target builds declaratively with docker buildx bake (HCL, JSON, Compose), matrix builds, SOURCE_DATE_EPOCH reproducibility, and standard OCI image annotations.', 'https://www.youtube.com/watch?v=QioHwK-kths', '00:00', 'KodeKloud', 'https://docs.docker.com/build/bake/'), ('6.4.4', 'Language-Specific Packaging Patterns: Go Static Binaries, JVM JLink/CDS, Python uv & Node', 'Production packaging idioms: CGO_ENABLED=0 Go binaries on scratch, JVM jlink custom JRE & AppCDS warmup, ultra-fast Python uv virtualenvs without build compilers, and Node.js corepack/pruning.', 'https://www.youtube.com/watch?v=DlPW_wHMVZA', '00:00', 'FANATICUS', 'https://docs.docker.com/guides/language/'), ('6.4.5', 'Image Inspection & Forensics: docker history, dive Layer Analysis & skopeo Registry Copy', 'Auditing image bloat and leaked artifacts: layer-by-layer inspection with docker history and wagoodman/dive, inspecting remote manifests with docker buildx imagetools, and daemonless skopeo copies.', 'https://www.youtube.com/watch?v=9kdE-ye6vlc', '00:00', 'GitLab Unfiltered', 'https://docs.docker.com/reference/cli/docker/image/history/')]}, {'num': '6.5', 'title': 'Container Security, Hardening & Software Supply Chain', 'desc': 'Least-privilege non-root execution & read-only rootfs, Linux capabilities & seccomp/AppArmor confinement, rootless Docker user namespaces, Trivy/Syft vulnerability & SBOM scanning, and Sigstore Cosign SLSA signing.', 'concepts': [('6.5.1', 'Least-Privilege Execution: Non-Root USER, Read-Only RootFS (--read-only) & no-new-privileges', 'Eliminating container breakout impact: creating unprivileged UID/GID users, enforcing --read-only root filesystems with explicit tmpfs scratch paths, and --security-opt=no-new-privileges.', 'https://www.youtube.com/watch?v=kCZRXXGX7Ww', '00:00', 'CodeLucky', 'https://docs.docker.com/engine/security/'), ('6.5.2', 'Linux Capabilities (cap-drop ALL / cap-add), Seccomp Syscall Profiles & AppArmor/SELinux', 'Defense-in-depth kernel sandboxing: dropping all capabilities (--cap-drop=ALL) and adding only NET_BIND_SERVICE, default seccomp-bpf ~44 blocked syscalls, and AppArmor/SELinux MCS confinement.', 'https://www.youtube.com/watch?v=e3myjWorlgM', '00:00', 'BigBoxCode', 'https://docs.docker.com/engine/security/seccomp/'), ('6.5.3', 'Rootless Docker & User Namespace Remapping: Subuid/Subgid Mapping & Socket Security', 'Running dockerd and containers completely unprivileged via userns-remap and RootlessKit (/etc/subuid, /etc/subgid), slirp4netns/pasta networking, and protecting /var/run/docker.sock from root escalation.', 'https://www.youtube.com/watch?v=6NWKhk-aq6o', '00:00', 'Clystron', 'https://docs.docker.com/engine/security/rootless/'), ('6.5.4', 'Vulnerability Scanning & SBOMs: Trivy, Grype, Docker Scout, Syft & CycloneDX/SPDX', 'Continuous container vulnerability analysis: OS and language package CVE scanning with Trivy, Grype, and Docker Scout, and generating CycloneDX/SPDX Software Bills of Materials with Syft.', 'https://www.youtube.com/watch?v=BtICIgcnaF0', '00:00', 'Aqua Security Open Source', 'https://docs.docker.com/scout/'), ('6.5.5', 'Image Signing & Provenance: Sigstore Cosign, SLSA Build Attestations & Digest Pinning', 'Supply chain integrity: keyless OIDC cryptographic signing with Sigstore Cosign, BuildKit SLSA v1.0 provenance attestations, Rekor transparency logs, and pinning FROM images by immutable @sha256 digest.', 'https://www.youtube.com/watch?v=HLb1Q086u6M', '00:00', 'DevOps & AI Toolkit', 'https://docs.sigstore.dev/cosign/signing/overview/')]}, {'num': '6.6', 'title': 'Docker Networking Architecture & Traffic Debugging', 'desc': 'Bridge, Host, None, Macvlan & IPvlan drivers, iptables DNAT/MASQUERADE & embedded DNS (127.0.0.11), multi-host VXLAN overlays, --internal isolation, and nsenter/veth/tcpdump packet forensics.', 'concepts': [('6.6.1', 'Docker Network Drivers: Bridge (docker0 vs User-Defined), Host, None, Macvlan & IPvlan', 'Networking drivers compared: default docker0 vs user-defined bridge isolation, zero-overhead host networking, air-gapped none driver, and direct L2/L3 physical LAN attachment via Macvlan/IPvlan.', 'https://www.youtube.com/watch?v=fBRgw5dyBd4', '00:00', 'Anton Putra', 'https://docs.docker.com/engine/network/'), ('6.6.2', 'Port Publishing, iptables NAT/MASQUERADE & Embedded DNS Resolver (127.0.0.11)', 'Packet path for -p 8080:80: docker-proxy vs iptables DOCKER PREROUTING DNAT and POSTROUTING MASQUERADE chains, and automatic container name/alias service discovery via embedded DNS at 127.0.0.11.', 'https://www.youtube.com/watch?v=UMKsTlX_zU0', '00:00', 'PingToPrompt', 'https://docs.docker.com/engine/network/packet-filtering-firewalls/'), ('6.6.3', 'Multi-Host Overlay Networking: VXLAN Encapsulation (UDP 4789), Ingress Routing & VIPs', 'Spanning networks across multiple Docker hosts: VXLAN L2-over-L3 encapsulation (UDP 4789), control-plane gossip state, IPVS virtual IP load balancing, and encrypted IPsec overlay traffic.', 'https://www.youtube.com/watch?v=nGSNULpHHZc', '00:00', 'Docker', 'https://docs.docker.com/engine/network/drivers/overlay/'), ('6.6.4', 'Network Isolation & Internal Networks: --internal Flag, ICC Controls & Multi-Homed Containers', 'Zero-egress database tiers using docker network create --internal, disabling inter-container communication (icc=false) on default bridge, and attaching containers to separate frontend/backend networks.', 'https://www.youtube.com/watch?v=xPv9oB-eHV4', '00:00', 'MLWorks', 'https://docs.docker.com/engine/network/drivers/bridge/'), ('6.6.5', 'Container Network Forensics: nsenter, ip netns, veth Pair Tracing & tcpdump', 'Live packet debugging without installing tools inside slim containers: entering a container network namespace via nsenter -t <pid> -n, running tcpdump/ss/ip route, and tracing host veth pairs.', 'https://www.youtube.com/watch?v=Uycq6nVxrb0', '00:00', 'Homelab Club TV', 'https://docs.docker.com/engine/network/tutorials/standalone/')]}, {'num': '6.7', 'title': 'Storage Drivers, Volumes, Bind Mounts & Data Persistence', 'desc': 'Named volumes vs bind mounts vs tmpfs, SELinux :z/:Z relabeling, remote NFS/EFS/CSI volume plugins, avoiding OverlayFS write-amplification for databases, and UID alignment & volume backups.', 'concepts': [('6.7.1', 'Docker Storage Matrix: Named Volumes, Bind Mounts, tmpfs & OverlayFS Ephemeral Layers', 'Comparing persistence options: Docker-managed named volumes (/var/lib/docker/volumes), host bind mounts, RAM-backed tmpfs for sensitive ephemeral secrets, and writable container layer lifecycle.', 'https://www.youtube.com/watch?v=LpsQgZzG0no', '00:00', 'CodeLucky', 'https://docs.docker.com/engine/storage/'), ('6.7.2', 'Bind Mount Semantics & SELinux Labels: Consistency Flags, :z/:Z Relabeling & Subpath Mounts', 'Production bind mount details: --mount syntax vs -v, read-only mounts (ro), SELinux shared (:z) vs private (:Z) MCS context relabeling on RHEL/Fedora, and VirtioFS macOS bind performance.', 'https://www.youtube.com/watch?v=_STIUbtRmis', '00:00', 'LowSpecLabs', 'https://docs.docker.com/engine/storage/bind-mounts/'), ('6.7.3', 'Volume Plugins & Remote Backends: NFS, AWS EFS/EBS, Azure Files & CSI Drivers', 'Sharing persistent volumes across nodes: native NFS driver mount options, cloud volume plugins (AWS EBS/EFS, Azure Files), Ceph/Portworx storage engines, and Docker Swarm CSI support.', 'https://www.youtube.com/watch?v=0VuhQQ-3-yE', '00:00', 'Wisdom | Cloud & DevOps', 'https://docs.docker.com/engine/storage/volumes/'), ('6.7.4', 'Database I/O & Copy-on-Write Pitfalls: Why OverlayFS Degrades Postgres/MySQL vs Volumes', 'Write-amplification and page cache double-buffering on UnionFS: why PostgreSQL, MySQL, and Kafka must mount named volumes or direct host volumes at PGDATA rather than writing into OverlayFS layers.', 'https://www.youtube.com/watch?v=U7KKFOeulC4', '00:00', 'Devcoding', 'https://docs.docker.com/engine/storage/drivers/'), ('6.7.5', 'Volume Permissions, Backup & Migration: UID/GID Alignment, Tar Pipelines & Orphan Pruning', 'Fixing host/container UID mismatch permission denied errors, initializing volumes from image data, atomic cold backups via busybox tar --volumes-from, and auditing orphaned volumes.', 'https://www.youtube.com/watch?v=AI7zBZ1Ado4', '00:00', 'CK The DevOps Guy', 'https://docs.docker.com/engine/storage/volumes/#back-up-restore-or-migrate-data-volumes')]}, {'num': '6.8', 'title': 'Docker Compose & Multi-Container Local Environments', 'desc': 'Declarative compose.yaml profiles & networks, depends_on service_healthy startup sequencing, Compose Watch hot reload & devcontainers, file-based secrets, and resource/GPU/replica controls.', 'concepts': [('6.8.1', 'Compose Specification (compose.yaml): Services, Networks, Volumes, Profiles & Interpolation', 'Declarative multi-container architecture: Compose Specification v2+, optional service profiles (--profile debug), YAML anchors/extends reuse, variable interpolation with default fallbacks, and top-level networks.', 'https://www.youtube.com/watch?v=XAw7o_Worn0', '00:00', 'Byte Drop', 'https://docs.docker.com/compose/compose-application-model/'), ('6.8.2', 'Startup Sequencing & Healthchecks: depends_on condition: service_healthy & HEALTHCHECK', 'Eliminating DB race conditions: Dockerfile/Compose HEALTHCHECK interval, timeout, retries, start_period, and gating downstream services with depends_on condition: service_healthy or service_completed_successfully.', 'https://www.youtube.com/watch?v=i_VTmlkFh0g', '00:00', 'DevOps Simplified', 'https://docs.docker.com/compose/how-tos/startup-order/'), ('6.8.3', 'Compose Watch, Hot Reload & Dev Containers: develop.watch, devcontainer.json & Overrides', 'Modern inner-loop DX: automatic file sync and rebuilds with docker compose watch (sync, rebuild, sync+restart), compose.override.yaml merging, and reproducible VS Code Dev Containers.', 'https://www.youtube.com/watch?v=FhorvGysZ6w', '00:00', 'KodeKloud', 'https://docs.docker.com/compose/how-tos/file-watch/'), ('6.8.4', 'Secrets & Configs in Compose: File-Based Secrets, env_file & Multi-Environment Merging', 'Avoiding secret leakage in docker inspect: mounting /run/secrets/<name> via Compose secrets blocks, layering env_file precedence, and merging multi-file configs (-f compose.yaml -f compose.prod.yaml).', 'https://www.youtube.com/watch?v=iEnoLPdXSSk', '00:00', 'Christian Lempa', 'https://docs.docker.com/compose/how-tos/use-secrets/'), ('6.8.5', 'Resource Constraints & Scaling in Compose: deploy.resources Limits, GPU Passthrough & Replicas', 'Bounding local stacks with deploy.resources.limits/reservations, NVIDIA GPU device reservations, horizontal replica scaling (--scale worker=4) behind internal DNS round-robin or reverse proxies.', 'https://www.youtube.com/watch?v=2WibxPR-NDY', '00:00', 'CK The DevOps Guy', 'https://docs.docker.com/compose/how-tos/gpu-support/')]}, {'num': '6.9', 'title': 'Container Daemon Operations, Logging & Resource Tuning', 'desc': 'Global /etc/docker/daemon.json tuning & live-restore, json-file/local/Fluentd log rotation, CPU/memory/pids-limit resource bounds, cAdvisor/Prometheus/docker stats telemetry, and Swarm vs Podman/nerdctl.', 'concepts': [('6.9.1', 'Daemon Configuration (/etc/docker/daemon.json): Live-Restore, Storage Drivers & MTU', 'Hardening dockerd globally via /etc/docker/daemon.json: live-restore keeping containers alive across daemon upgrades, custom BIP subnet CIDR, registry mirrors, ulimits, and cloud VPC MTU alignment.', 'https://www.youtube.com/watch?v=Jiy3OLVSpeA', '00:00', 'BigBoxCode', 'https://docs.docker.com/engine/daemon/'), ('6.9.2', 'Logging Drivers & Log Rotation: json-file max-size/max-file, local, journald & Fluentd', 'Preventing disk exhaustion from unbounded json-file logs: configuring max-size and max-file rotation, compressed local driver, systemd journald integration, and shipping logs to Fluentd/Loki.', 'https://www.youtube.com/watch?v=5ofsNyHZwWE', '00:00', 'TechWorld with Nana', 'https://docs.docker.com/engine/logging/configure/'), ('6.9.3', 'CPU, Memory & Block I/O Resource Limits: --cpus, --memory-swap, --oom-kill-disable & blkio', 'Preventing noisy neighbors: CFS CPU quotas (--cpus, --cpuset-cpus), hard memory bounds (--memory, disabling swap with --memory-swap equal to memory), pids-limit fork-bomb defense, and blkio weights.', 'https://www.youtube.com/watch?v=ys3o_xC2h5E', '00:00', 'CK The DevOps Guy', 'https://docs.docker.com/engine/containers/resource_constraints/'), ('6.9.4', 'Runtime Telemetry & Event Streams: docker stats, cAdvisor, Prometheus Metrics & docker events', 'Monitoring container fleet health: streaming CPU/Mem/Net/Block I/O via docker stats, exposing cAdvisor and daemon metrics-addr to Prometheus, and auditing lifecycle actions with docker events.', 'https://www.youtube.com/watch?v=xKFAYvGpgVE', '00:00', 'The Cloud Threat Defender', 'https://docs.docker.com/engine/daemon/prometheus/'), ('6.9.5', 'Docker Swarm & Alternative Runtimes: Swarm Raft Mode vs Podman Daemonless & containerd/nerdctl', 'Ecosystem alternatives: Docker Swarm built-in Raft clustering and stack deploys vs Podman daemonless/rootless fork-exec architecture, podman-compose, and containerd CLI nerdctl.', 'https://www.youtube.com/watch?v=tuXI-VTqzi8', '00:00', 'DevXOps Tech', 'https://docs.docker.com/engine/swarm/')]}, {'num': '6.10', 'title': 'CI/CD Container Workflows & Ephemeral Testing', 'desc': 'DinD vs socket binding vs rootless BuildKit/Kaniko in CI, distributed GHA/registry/S3 BuildKit caches, Testcontainers integration testing, immutable SHA/SemVer promotion, and Hadolint/Trivy/OPA release gates.', 'concepts': [('6.10.1', 'Docker-in-Docker (DinD) vs Docker Socket Binding vs Rootless BuildKit/Kaniko in CI', 'Building images safely inside CI runners: privileged DinD security trade-offs vs host docker.sock risks vs rootless BuildKit (buildctl-daemonless) and Kaniko userspace builds.', 'https://www.youtube.com/watch?v=JyEwKm-OfxA', '00:00', 'Docker', 'https://docs.docker.com/build/ci/'), ('6.10.2', 'Distributed Build Caching in CI: Registry Cache, GitHub Actions GHA Cache & S3 Backends', 'Accelerating ephemeral CI builds from minutes to seconds: BuildKit remote cache export/import (--cache-from / --cache-to) using type=gha, type=registry mode=max, and S3 storage.', 'https://www.youtube.com/watch?v=NYg1nXfyXJg', '00:00', 'Mickey Gousset', 'https://docs.docker.com/build/cache/backends/'), ('6.10.3', 'Ephemeral Integration Testing with Testcontainers: Dynamic Ports, Ryuk Reaper & Reuse', 'Spinning up real Postgres, Kafka, and Redis containers inside unit/integration tests via Testcontainers: randomized host port binding, Ryuk container cleanup, and Testcontainers Cloud.', 'https://www.youtube.com/watch?v=7YC7jsgtegs', '00:00', 'Oracle Community Tour EMEA - EOUC', 'https://testcontainers.com/guides/'), ('6.10.4', 'Automated Image Promotion & Tagging Strategies: SemVer, Git SHA Tags & Immutable Digests', 'Preventing :latest drift in production: immutable Git SHA tags, SemVer metadata tags via docker/metadata-action, promoting verified digests across dev/staging/prod registries without rebuilding.', 'https://www.youtube.com/watch?v=z-lHmGQIoJk', '00:00', 'KnowIt', 'https://docs.docker.com/build/ci/github-actions/manage-tags-labels/'), ('6.10.5', 'Container Release Gates: Policy Checks (OPA/Conftest), CVE Thresholds & Canary Smoke Tests', 'Automating release governance in pipelines: Dockerfile linting with Hadolint, Conftest/OPA image policy verification, blocking CRITICAL CVEs in Trivy, and container smoke-test harnesses.', 'https://www.youtube.com/watch?v=2F6AoV3BtNA', '00:00', 'CoachDevOps – Coach AK', 'https://docs.docker.com/build/ci/github-actions/')]}, {'num': '6.11', 'title': 'Production Container Troubleshooting & Architecture Patterns', 'desc': 'Exit code 137/139/143 & OOMKilled forensics, debugging distroless containers with docker debug/nsenter, graceful SIGTERM draining, NVIDIA Container Toolkit GPU workloads, and production readiness reviews.', 'concepts': [('6.11.1', 'Exit Code & Crash Forensics: Exit 137 (OOM/SIGKILL), 139 (SIGSEGV), 143 (SIGTERM) & Logs', 'Diagnosing dead containers rapidly via docker inspect State.ExitCode and State.OOMKilled: decoding 137 (OOM killer / SIGKILL), 139 (segfault), 143 (graceful SIGTERM), 126/127 entrypoint errors.', 'https://www.youtube.com/watch?v=7GLiLpdUzPk', '00:00', 'Cloud Explainers', 'https://docs.docker.com/engine/containers/run/#exit-status'), ('6.11.2', 'Debugging Distroless & Scratch Containers: docker debug, Ephemeral Toolboxes & nsenter', 'Inspecting minimal production containers lacking sh/bash: attaching an ephemeral debug shell with docker debug, sharing PID/net namespaces (--pid=container:app), and host-side nsenter.', 'https://www.youtube.com/watch?v=ELxIBB2Uy2E', '00:00', 'Chainguard', 'https://docs.docker.com/reference/cli/docker/debug/'), ('6.11.3', 'Graceful Shutdown & Zero-Downtime Container Restarts: Stop Signals, Drain & --init', 'Preventing dropped in-flight HTTP requests: STOPSIGNAL configuration, stop_grace_period timeout tuning before SIGKILL, connection draining, and tini PID 1 signal propagation.', 'https://www.youtube.com/watch?v=rSmMGJwQbM0', '00:00', 'DevOps Simplified', 'https://docs.docker.com/reference/dockerfile/#stopsignal'), ('6.11.4', 'GPU & AI Workload Containers: NVIDIA Container Toolkit, CDI Specs & Shared Memory (/dev/shm)', 'Running PyTorch, vLLM, and CUDA workloads in containers: NVIDIA Container Toolkit, Container Device Interface (CDI) specs, --gpus all isolation, and sizing --shm-size for PyTorch DataLoaders.', 'https://www.youtube.com/watch?v=ibiKZ4h6Bc8', '00:00', 'CodeWithZak', 'https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html'), ('6.11.5', 'Docker Production Checklist & Container Architecture Design Reviews', 'End-to-end production readiness: CIS Docker Benchmark hardening, non-root distroless digests, resource bounds, log rotation, healthchecks, and deciding when to stay on Compose vs move to Kubernetes.', 'https://www.youtube.com/watch?v=mdePtX1LI_g', '00:00', 'SystemDR - Scalable System Design', 'https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html')]}]

# 55 Concepts across 11 Subsections (7.1.1 to 7.11.5)
K8S_SUBSECTIONS = [{'num': '7.1', 'title': 'Kubernetes Architecture, Control Plane & Worker Internals', 'desc': 'Control plane internals (kube-apiserver auth/admission pipeline, etcd Raft quorum & snapshots, kube-scheduler filtering/scoring, controller-manager informers), worker kubelet/CRI/PLEG, and iptables/IPVS/eBPF kube-proxy.', 'concepts': [('7.1.1', 'Control Plane Overview: kube-apiserver Admission/Auth Pipeline, Aggregation & Watch API', 'Cluster nervous system: kube-apiserver request pipeline (AuthN, AuthZ, Mutating/Validating Admission, etcd persistence), API aggregation layer, and HTTP/2 List-Watch streaming.', 'https://www.youtube.com/watch?v=0AhQTYB_37Y', '00:00', 'Deploy Skool', 'https://kubernetes.io/docs/concepts/overview/components/'), ('7.1.2', 'etcd Distributed Store: Raft Quorum (2N+1), MVCC Revisions, Compaction, Defrag & Snapshots', 'Cluster state consistency: Raft leader election and fault-tolerance quorum formula (N/2 + 1), resourceVersion MVCC B+tree backend, history compaction, defragmentation, and KMS encryption at rest.', 'https://www.youtube.com/watch?v=s28RESDhVls', '00:00', 'DevOps Mind', 'https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/'), ('7.1.3', 'kube-scheduler & Controller-Manager: Filtering/Scoring Pipeline, Informers & Reconciliation Loops', 'Asynchronous state convergence: kube-scheduler predicate filtering & priority scoring plugins, Scheduling Framework extension points, and controller-manager SharedInformer watches and workqueues.', 'https://www.youtube.com/watch?v=kvRotePHdiA', '00:00', 'TechPathway', 'https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/'), ('7.1.4', 'Worker Node Components: kubelet Pod Sync, CRI (containerd/CRI-O), PLEG & cgroup Drivers', 'Node agent internals: kubelet PodLifecycleEventGenerator (PLEG), Container Runtime Interface (CRI) gRPC calls to containerd/CRI-O, systemd vs cgroupfs cgroup driver alignment, and node leases.', 'https://www.youtube.com/watch?v=mU996VP69JM', '00:00', 'mkdev', 'https://kubernetes.io/docs/concepts/architecture/nodes/'), ('7.1.5', 'kube-proxy Modes & Declarative Model: iptables vs IPVS vs eBPF, Server-Side Apply & kubeconfig', 'Service routing implementations (iptables O(N) chains vs IPVS O(1) hash tables vs Cilium eBPF kube-proxy replacement), Server-Side Apply field ownership, and kubeconfig multi-cluster contexts.', 'https://www.youtube.com/watch?v=m5iq9whaRhc', '00:00', 'Kubesimplify', 'https://kubernetes.io/docs/reference/networking/virtual-ips/')]}, {'num': '7.2', 'title': 'Pod Lifecycle, Containers & Health Diagnostics', 'desc': 'Pod pause container & shared namespaces, Init/Native Sidecar/Ambassador multi-container patterns, Startup/Liveness/Readiness probes, graceful preStop endpoint draining, and kubectl debug ephemeral containers.', 'concepts': [('7.2.1', 'Pod Anatomy & Phases: Pause/Infra Container, Shared Network/IPC Namespace & Pod Conditions', 'Atomic scheduling unit: hidden pause container holding shared network/IPC namespaces, Pod phases (Pending, Running, Succeeded, Failed, Unknown), PodConditions (Ready, ContainersReady), and QoS.', 'https://www.youtube.com/watch?v=NXrrVb_tMaQ', '00:00', 'KodeKloud', 'https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/'), ('7.2.2', 'Multi-Container Pod Patterns: Init Containers, Native Sidecars (1.28+), Ambassadors & Adapters', 'Co-located container patterns: sequential Init Containers blocking main startup, K8s 1.28+ native Sidecars (restartPolicy: Always) surviving Jobs, and Ambassador/Adapter proxy patterns.', 'https://www.youtube.com/watch?v=yRiFq1ykBxc', '00:00', 'Tech Tutorials with Piyush', 'https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/'), ('7.2.3', 'Container Probes: Startup, Liveness & Readiness Probes (HTTP, TCP, Exec, gRPC) & Tuning', 'Self-healing health checks: Startup probes shielding slow JVM/ML boots, Liveness probes triggering kubelet restarts, Readiness probes gating Service Endpoints, and avoiding cascading probe storms.', 'https://www.youtube.com/watch?v=fqfieWP1jY4', '00:00', 'Anton Putra', 'https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/'), ('7.2.4', 'Pod Lifecycle Hooks & Graceful Termination: preStop, terminationGracePeriodSeconds & Endpoint Drain', 'Zero-downtime pod shutdown: parallel SIGTERM + EndpointSlice removal race condition, preStop sleep/drain hooks, postStart initialization, and sizing terminationGracePeriodSeconds.', 'https://www.youtube.com/watch?v=9-X1lc_Q5VU', '00:00', 'TechKnow Engineering', 'https://kubernetes.io/docs/concepts/containers/container-lifecycle-hooks/'), ('7.2.5', 'Ephemeral Debug Containers & Troubleshooting: kubectl debug, CrashLoopBackOff & ImagePullBackOff', 'Live troubleshooting of distroless/crashing pods: injecting toolboxes with kubectl debug -it --target, copying crashed pods with overridden entrypoints, and decoding CrashLoopBackOff.', 'https://www.youtube.com/watch?v=TJozPhWIACY', '00:00', 'CodeLucky', 'https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/')]}, {'num': '7.3', 'title': 'Stateless, Stateful & Batch Workload Controllers', 'desc': 'ReplicaSets & Deployments rollouts/rollbacks, RollingUpdate/Blue-Green/Canary strategies, StatefulSets with headless DNS & VolumeClaimTemplates, partitioned stateful updates, and DaemonSets/Jobs/CronJobs.', 'concepts': [('7.3.1', 'ReplicaSets & Deployments: Pod Template Hash, Revision History, Rollout & Instant Rollbacks', 'Declarative stateless orchestration: Deployment managing versioned ReplicaSets via pod-template-hash labels, revisionHistoryLimit, pausing rollouts, and instant kubectl rollout undo.', 'https://www.youtube.com/watch?v=AOwPqyJR35A', '00:00', 'CodeLucky', 'https://kubernetes.io/docs/concepts/workloads/controllers/deployment/'), ('7.3.2', 'Deployment Update Strategies: RollingUpdate (maxSurge, maxUnavailable), Recreate, Blue-Green & Canary', 'Controlling blast radius: tuning maxSurge and maxUnavailable for zero-downtime capacity, Recreate for exclusive locks, Blue-Green Service selector swaps, and Argo Rollouts Canary analysis.', 'https://www.youtube.com/watch?v=-ynSCM1oSyo', '00:00', 'Learn @ Qodea', 'https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#strategy'), ('7.3.3', 'StatefulSets: Ordered Ordinal Pods, Headless Service DNS & VolumeClaimTemplates Persistence', 'Running distributed databases & brokers: sticky ordinal hostnames (db-0, db-1), Headless Service (clusterIP: None) per-pod DNS records, and stable per-replica VolumeClaimTemplate PVCs.', 'https://www.youtube.com/watch?v=O6VEdsdWW6A', '00:00', 'CodeLucky', 'https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/'), ('7.3.4', 'StatefulSet Operations: PodManagementPolicy (OrderedReady vs Parallel), Partitioned Updates & Scaling', 'Advanced StatefulSet controls: OrderedReady vs Parallel startup, canarying stateful upgrades via updateStrategy.rollingUpdate.partition, and persistentVolumeClaimRetentionPolicy cleanup.', 'https://www.youtube.com/watch?v=Zok_x8WnFMI', '00:00', 'TechieOwl', 'https://kubernetes.io/docs/tasks/run-application/run-replicated-stateful-application/'), ('7.3.5', 'DaemonSets, Jobs & CronJobs: Node Agents, Parallelism/Completions, backoffLimit & concurrencyPolicy', 'Specialized controllers: DaemonSets scheduling logging/CNI/monitoring agents per node, Indexed Jobs with completions/parallelism/backoffLimit, and CronJob timeZone & concurrencyPolicy.', 'https://www.youtube.com/watch?v=KwyrHDEJ8LM', '00:00', 'Alta3 Research', 'https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/')]}, {'num': '7.4', 'title': 'Kubernetes Networking, CNI, DNS & Traffic Ingress', 'desc': 'Flat pod IP networking & CNI plugins (Flannel, Calico, Cilium eBPF), Services & EndpointSlices, CoreDNS ndots:5 & NodeLocal DNSCache, NGINX/Traefik/ALB Ingress + cert-manager, and Kubernetes Gateway API.', 'concepts': [('7.4.1', 'Kubernetes Network Model & CNI Plugins: Flannel, Calico (BGP/VXLAN) & Cilium (eBPF/XDP)', 'Flat non-NAT pod-to-pod IP space: CNI IPAM and plugin invocation, Flannel VXLAN overlay, Calico BGP/WireGuard routing, and Cilium eBPF socket-level load balancing & XDP acceleration.', 'https://www.youtube.com/watch?v=slJP_CS5XcE', '00:00', 'wiggitywhitney', 'https://kubernetes.io/docs/concepts/cluster-administration/networking/'), ('7.4.2', 'Services & EndpointSlices: ClusterIP, NodePort, LoadBalancer, ExternalName & Headless Services', 'Stable service abstraction: scalable EndpointSlice objects replacing monolithic Endpoints, ClusterIP virtual IPs, NodePort (30000-32767), cloud LoadBalancers with externalTrafficPolicy: Local.', 'https://www.youtube.com/watch?v=T4Z7visMM4E', '00:00', 'TechWorld with Nana', 'https://kubernetes.io/docs/concepts/services-networking/service/'), ('7.4.3', 'CoreDNS Architecture: cluster.local FQDN, SRV Records, ndots:5 Amplification & NodeLocal DNSCache', 'In-cluster DNS resolution: Corefile plugin pipeline, service.ns.svc.cluster.local A/SRV records, why ndots:5 multiplies external DNS lookups by 5x, and mitigating latency with NodeLocal DNSCache.', 'https://www.youtube.com/watch?v=xFUn0WWZ0AQ', '00:00', 'TokenMachines', 'https://kubernetes.io/docs/tasks/administer-cluster/dns-custom-nameservers/'), ('7.4.4', 'Ingress Controllers: IngressClass, NGINX/Traefik/ALB Ingress, Path Routing & TLS Termination', "L7 HTTP/HTTPS edge routing: IngressClass controllers (ingress-nginx, Traefik, AWS Load Balancer Controller), host/pathPrefix rules, cert-manager automated Let's Encrypt TLS certificates.", 'https://www.youtube.com/watch?v=xwiRjimKW9c', '00:00', 'Anton Putra', 'https://kubernetes.io/docs/concepts/services-networking/ingress/'), ('7.4.5', 'Kubernetes Gateway API: GatewayClass, Gateway, HTTPRoute, GRPCRoute & Role-Oriented Traffic Splitting', 'Next-generation K8s ingress standard: separating infrastructure GatewayClass/Gateway from app-team HTTPRoute/GRPCRoute, native weighted traffic splitting, header matching, and cross-namespace refs.', 'https://www.youtube.com/watch?v=GhIrz-V9X6k', '00:00', 'That DevOps Guy', 'https://gateway-api.sigs.k8s.io/')]}, {'num': '7.5', 'title': 'Service Mesh, mTLS & East-West Traffic Governance', 'desc': 'Sidecar Envoy/Linkerd vs Istio Ambient Mesh (ztunnel/Waypoint), SPIFFE/SPIRE zero-trust mTLS, canary weighting & traffic mirroring, circuit breaking & outlier detection, and GAMMA Gateway API mesh integration.', 'concepts': [('7.5.1', 'Service Mesh Architecture: Sidecar Proxy (Envoy/Istio/Linkerd) vs Ambient Mesh (ztunnel/Waypoint)', 'Transparent L4/L7 proxy data planes: iptables/eBPF redirection to Envoy or Linkerd2-proxy sidecars vs Istio Ambient Mesh sidecarless per-node ztunnel and shared L7 Waypoint proxies.', 'https://www.youtube.com/watch?v=im_abprYtDM', '00:00', 'SK Platforms', 'https://istio.io/latest/docs/ops/ambient/architecture/'), ('7.5.2', 'Zero-Trust mTLS & Workload Identity: SPIFFE/SPIRE SVIDs, Automatic Cert Rotation & PeerAuthentication', 'Cryptographic pod identity beyond IP addresses: SPIFFE IDs (spiffe://cluster.local/ns/.../sa/...), X.509 SVID short-lived cert rotation, and Istio STRICT PeerAuthentication mTLS.', 'https://www.youtube.com/watch?v=tEyEO33k6pU', '00:00', 'ManishCareerTalks', 'https://istio.io/latest/docs/concepts/security/'), ('7.5.3', 'L7 Traffic Management: Canary Weighting, Header Routing, Shadow Mirroring & Fault Injection', 'Decoupling deployment from release: VirtualService & DestinationRule weighted canary shifts, dark-launch traffic mirroring, user-header routing, and chaos fault/delay injection.', 'https://www.youtube.com/watch?v=gCjJ2U-OsRU', '00:00', 'Systems in a Minute', 'https://istio.io/latest/docs/concepts/traffic-management/'), ('7.5.4', 'Mesh Resilience Controls: Timeouts, Retries, Outlier Detection & Circuit Breaking', 'Protecting cascading failures at the mesh layer: per-route timeouts, retry budgets on 503/reset, Envoy DestinationRule connectionPool limits, and passive outlier detection ejection.', 'https://www.youtube.com/watch?v=4urLF-8AB3c', '00:00', 'Peter Jausovec', 'https://istio.io/latest/docs/tasks/traffic-management/circuit-breaking/'), ('7.5.5', 'Ingress-to-Mesh Integration: Gateway API Mesh Support, Distributed Tracing Headers & Overhead', 'Unifying north-south and east-west routing via Gateway API GAMMA initiative, propagating W3C traceparent/b3 headers across Envoy hops, and benchmarking sidecar CPU/memory tax.', 'https://www.youtube.com/watch?v=LZMshVbCHZ0', '00:00', 'LearnITGuide Tutorials', 'https://gateway-api.sigs.k8s.io/concepts/gamma/')]}, {'num': '7.6', 'title': 'Configuration, Secrets & Storage Orchestration (CSI)', 'desc': 'ConfigMaps, Downward API & subPath vs atomic hot-reload, KMS envelope encryption/SealedSecrets/External Secrets, CSI dynamic StorageClasses & WaitForFirstConsumer, RWO/RWX/snapshots, and emptyDir/Local PVs.', 'concepts': [('7.6.1', 'ConfigMaps & Downward API: Env Injection, SubPath vs Atomic Symlink Mounts & Immutable ConfigMaps', 'Externalizing app config: envFrom injection, projected volume mounts with automatic atomic symlink updates (whereas subPath disables hot-reload), immutable ConfigMaps reducing apiserver watches, and Downward API.', 'https://www.youtube.com/watch?v=stLaSn1AFTQ', '00:00', 'That DevOps Guy', 'https://kubernetes.io/docs/concepts/configuration/configmap/'), ('7.6.2', 'Secrets Security: Opaque/TLS/Dockerconfigjson, KMS Envelope Encryption, SealedSecrets & External Secrets', 'Securing credentials properly: why base64 Secrets in etcd need KMS v2 envelope encryption at rest, GitOps encryption via Bitnami SealedSecrets, and External Secrets Operator syncing Vault/AWS Secrets Manager.', 'https://www.youtube.com/watch?v=SyRZe5YVCVk', '00:00', 'DevOps & AI Toolkit', 'https://kubernetes.io/docs/concepts/security/secrets-good-practices/'), ('7.6.3', 'Container Storage Interface (CSI): PV, PVC, StorageClass Dynamic Provisioning & WaitForFirstConsumer', 'Decoupling storage providers via CSI gRPC drivers: StorageClass dynamic provisioning, Reclaim Policies (Retain vs Delete), and volumeBindingMode: WaitForFirstConsumer for AZ-aware cloud disks.', 'https://www.youtube.com/watch?v=YIQa-LNBcJA', '00:00', 'Containers from the Couch', 'https://kubernetes.io/docs/concepts/storage/persistent-volumes/'), ('7.6.4', 'Access Modes & Topology: RWO, ROX, RWX, ReadWriteOncePod, Volume Expansion & CSI Snapshots', 'Storage capabilities: ReadWriteOnce vs ReadWriteMany (EFS/NFS/CephFS) vs strict single-pod ReadWriteOncePod, online PVC expansion (allowVolumeExpansion: true), and VolumeSnapshot backups.', 'https://www.youtube.com/watch?v=4Nj2Ki_UGJ0', '00:00', 'TechieOwl', 'https://kubernetes.io/docs/concepts/storage/volume-snapshots/'), ('7.6.5', 'Ephemeral & Local Storage: emptyDir (Memory/Disk), Generic Ephemeral Volumes & Local PVs', 'High-speed scratch and local NVMe storage: emptyDir disk vs medium: Memory tmpfs (counted against memory limits), CSI generic ephemeral volumes, and node-pinned Local PersistentVolumes.', 'https://www.youtube.com/watch?v=YZ3_SNwwRrI', '00:00', 'KodeKloud', 'https://kubernetes.io/docs/concepts/storage/ephemeral-volumes/')]}, {'num': '7.7', 'title': 'Scheduling, Placement, Quotas & Cluster Elasticity', 'desc': 'nodeSelector & Node/Pod Affinity, Taints & Tolerations for GPU/Spot pools, PodTopologySpreadConstraints & PodDisruptionBudgets, QoS/LimitRanges/PriorityClasses, and HPA v2/VPA/KEDA/Cluster Autoscaler/Karpenter.', 'concepts': [('7.7.1', 'Node Placement: nodeSelector, nodeAffinity (Required vs Preferred) & Inter-Pod Affinity/Anti-Affinity', 'Controlling scheduler placement: simple nodeSelector labels, expressive nodeAffinity (requiredDuringScheduling vs preferredDuringScheduling), and co-locating or separating pods via inter-pod affinity.', 'https://www.youtube.com/watch?v=rX4v_L0k4Hc', '00:00', 'Anton Putra', 'https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/'), ('7.7.2', 'Taints, Tolerations & Dedicated Pools: NoSchedule, PreferNoSchedule, NoExecute & GPU/Spot Nodes', 'Isolating specialized hardware: taints (Key=Value:Effect) repelling general workloads from control-plane, GPU, or Spot nodes, tolerationSeconds eviction windows, and node cordoning.', 'https://www.youtube.com/watch?v=xp7sAMolYzk', '00:00', 'SKSecOps', 'https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/'), ('7.7.3', 'High Availability Placement: PodTopologySpreadConstraints (maxSkew, zone/node) & PodDisruptionBudgets (PDB)', 'Surviving AZ failures and voluntary drains: TopologySpreadConstraints balancing pods across topology.kubernetes.io/zone with maxSkew, and PodDisruptionBudgets (minAvailable / maxUnavailable) protecting maintenance.', 'https://www.youtube.com/watch?v=hv8lHqRZFJA', '00:00', 'Lukonde Mwila', 'https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/'), ('7.7.4', 'Resource Governance & Eviction: Requests vs Limits, QoS Classes (Guaranteed/Burstable/BestEffort), LimitRanges & PriorityClasses', 'Scheduling vs kernel enforcement: CPU requests (shares) vs CFS throttling limits, memory limits causing OOMKilled, QoS eviction order, namespace ResourceQuotas/LimitRanges, and PriorityClass preemption.', 'https://www.youtube.com/watch?v=Vobsm_6uuIo', '00:00', 'Data platform with behrooz', 'https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/'), ('7.7.5', 'Autoscaling Stack: HPA v2, VPA, KEDA Event-Driven Scaling, Cluster Autoscaler & Karpenter', 'Full-stack elasticity: HPA v2 scaling replicas on CPU/custom metrics, KEDA scaling to/from zero on Kafka/SQS queues, VPA right-sizing requests, and Karpenter just-in-time node provisioning.', 'https://www.youtube.com/watch?v=hsJ2qtwoWZw', '00:00', 'Anton Putra', 'https://karpenter.sh/docs/')]}, {'num': '7.8', 'title': 'Cluster Security, RBAC, Policy & Compliance', 'desc': 'OIDC/ServiceAccount Tokens & RBAC, Pod Security Standards/Admission (Privileged/Baseline/Restricted), NetworkPolicies default-deny & Cilium L7, ValidatingAdmissionPolicy (CEL)/Kyverno/OPA, and Falco/kube-bench.', 'concepts': [('7.8.1', 'Authentication & RBAC: X.509, OIDC, Bound ServiceAccount Tokens, Roles & ClusterRoleBindings', 'Zero-trust API access: OIDC human identity integration, projected bound ServiceAccount JWT tokens (TokenRequest API), least-privilege Roles/ClusterRoles, and auditing permissions via kubectl auth can-i.', 'https://www.youtube.com/watch?v=hWj4y3Ok9Tg', '00:00', 'Rayan Slim', 'https://kubernetes.io/docs/reference/access-authn-authz/rbac/'), ('7.8.2', 'Pod Security Standards (PSS) & Admission (PSA): Privileged, Baseline & Restricted Namespace Modes', 'Built-in workload hardening replacing PSPs: Privileged, Baseline, and Restricted Pod Security Standards enforced via namespace labels (enforce, audit, warn) blocking root, hostPath, and privilege escalation.', 'https://www.youtube.com/watch?v=QfCqkWpw404', '00:00', 'CodeLucky', 'https://kubernetes.io/docs/concepts/security/pod-security-standards/'), ('7.8.3', 'NetworkPolicies & Micro-Segmentation: Ingress/Egress Selectors, Default-Deny & Cilium L7 Policies', 'Zero-trust east-west firewalling: additive NetworkPolicy rules, namespace/pod/ipBlock selectors, mandatory default-deny ingress+egress baselines with DNS allowance, and Cilium L7 HTTP/Kafka policies.', 'https://www.youtube.com/watch?v=3l6xvEDAZf4', '00:00', 'Pod Chef', 'https://kubernetes.io/docs/concepts/services-networking/network-policies/'), ('7.8.4', 'Admission Control & Policy as Code: ValidatingAdmissionPolicy (CEL), Kyverno & OPA Gatekeeper', 'Guardrails before etcd persistence: native in-process ValidatingAdmissionPolicy using CEL expressions (K8s 1.30+), YAML-native Kyverno mutation/validation, and OPA Gatekeeper Rego constraints.', 'https://www.youtube.com/watch?v=OobKmkzls1k', '00:00', 'Is it Observable', 'https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/'), ('7.8.5', 'Runtime Threat Detection & Benchmarking: Falco eBPF Syscall Alerts, kube-bench CIS & Trivy Operator', 'Continuous cluster posture & runtime defense: Falco detecting container shell spawns or /etc/shadow reads via eBPF, CIS Kubernetes Benchmark audits with kube-bench, and in-cluster Trivy Operator.', 'https://www.youtube.com/watch?v=C8ephsD1_fM', '00:00', 'Sysdig', 'https://falco.org/docs/')]}, {'num': '7.9', 'title': 'Packaging, GitOps, Operators & Custom Extensions', 'desc': 'Helm charts/hooks/OCI registries, Kustomize bases/overlays & patches, GitOps continuous reconciliation with ArgoCD & Flux, CustomResourceDefinitions (CRDs), and Kubebuilder/Operator controller reconciliation.', 'concepts': [('7.9.1', 'Helm Package Manager: Charts, Go Templates, values.yaml Overrides, Hooks, OCI Charts & Rollbacks', 'Templated application packaging: Chart.yaml dependencies, Go template helpers (_helpers.tpl), values precedence, pre/post-install Hooks, OCI registry chart storage, and helm rollback.', 'https://www.youtube.com/watch?v=jUYNS90nq8U', '00:00', 'DevOps Journey', 'https://helm.sh/docs/'), ('7.9.2', 'Kustomize Declarative Overlays: Base/Overlay Patching, Strategic Merge, JSON6902 & ConfigMapGenerator', 'Template-free configuration management built into kubectl apply -k: reusable bases with dev/staging/prod overlays, strategic merge & JSON6902 patches, and hash-suffixed ConfigMapGenerator rollouts.', 'https://www.youtube.com/watch?v=HjWhRHHxHT0', '00:00', 'DevOpsFusion', 'https://kubectl.docs.kubernetes.io/references/kustomize/'), ('7.9.3', 'GitOps Continuous Delivery: ArgoCD & Flux Reconciliation, App-of-Apps, ApplicationSets & Drift Heal', 'Pull-based continuous deployment: ArgoCD & Flux controllers continuously reconciling Git state against live clusters, automated drift self-healing, App-of-Apps, and ApplicationSets generators.', 'https://www.youtube.com/watch?v=Yb3_4PZX0B0', '00:00', 'Christian Lempa', 'https://argo-cd.readthedocs.io/en/stable/'), ('7.9.4', 'Extending Kubernetes API: CustomResourceDefinitions (CRDs), OpenAPI Schemas & Conversion Webhooks', 'Turning K8s into an extensible platform: defining CustomResourceDefinitions (CRDs), OpenAPI v3 structural validation, status/scale subresources, CEL validation rules, and multi-version conversion webhooks.', 'https://www.youtube.com/watch?v=TScDYMym7LA', '00:00', 'CookNCode', 'https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/'), ('7.9.5', 'Operators & Controller Pattern: Kubebuilder / Operator SDK, Informer Cache, Workqueues & Finalizers', 'Automating Day-2 domain knowledge (Postgres, Kafka, Certs): controller-runtime Reconcile loops, level-triggered SharedInformers, rate-limited workqueues, ownerReferences garbage collection, and Finalizers.', 'https://www.youtube.com/watch?v=QfT-Vchz2b8', '00:00', 'Cloud Champ', 'https://kubernetes.io/docs/concepts/extend-kubernetes/operator/')]}, {'num': '7.10', 'title': 'Observability, Cluster Operations & Managed Kubernetes', 'desc': 'Prometheus Operator & ServiceMonitors, Fluent Bit/Vector/Loki/OpenTelemetry tracing, kubeadm upgrades/cordon/drain/Velero DR, Managed EKS/AKS/GKE Autopilot/Cluster API, and OpenCost/Kubecost FinOps.', 'concepts': [('7.10.1', 'Metrics & Alerting Stack: Prometheus Operator, ServiceMonitor/PodMonitor, cAdvisor & Alertmanager', 'Production cluster telemetry: kube-prometheus-stack, declarative ServiceMonitor & PodMonitor CRDs, kube-state-metrics vs cAdvisor container metrics, golden-signal alerts, and Alertmanager routing.', 'https://www.youtube.com/watch?v=z2eNm_HDJyo', '00:00', 'The Skill Kernel', 'https://prometheus-operator.dev/docs/getting-started/design/'), ('7.10.2', 'Logging & Distributed Tracing: Fluent Bit/Vector DaemonSets, Loki, OpenTelemetry Collector & Jaeger/Tempo', 'Unified cluster telemetry: node-level Fluent Bit / Vector log agents shipping to Grafana Loki or OpenSearch, and OpenTelemetry Collector DaemonSet/Gateway pipelines feeding Jaeger or Grafana Tempo.', 'https://www.youtube.com/watch?v=s43IBSVyTpQ', '00:00', 'Grafana', 'https://opentelemetry.io/docs/platforms/kubernetes/'), ('7.10.3', 'Cluster Lifecycle & Upgrades: kubeadm Upgrades, Node Drain/Cordon, etcd Backup/Restore & Velero DR', 'Zero-downtime cluster maintenance: K8s version skew policy, control-plane-first upgrades, kubectl cordon/drain honoring PDBs, etcdctl snapshot backups, and Velero namespace/PV disaster recovery.', 'https://www.youtube.com/watch?v=7YfvmZv1cDA', '00:00', 'The Automation Stack', 'https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/'), ('7.10.4', 'Managed Kubernetes Platforms: Amazon EKS, Azure AKS, Google GKE Autopilot & Cluster API (CAPI)', 'Cloud-managed control planes compared: EKS Pod Identity & Auto Mode, AKS Azure CNI Overlay & Entra ID, GKE Autopilot node-less serverless pods, and declarative multi-cloud clusters via Cluster API.', 'https://www.youtube.com/watch?v=7Jofb4o0HCU', '00:00', 'InfraNarrative', 'https://cluster-api.sigs.k8s.io/'), ('7.10.5', 'Kubernetes FinOps & Cost Attribution: OpenCost/Kubecost, Namespace Chargeback, Spot Nodes & Right-Sizing', 'Eliminating cluster waste: attributing shared node/PV/network spend per namespace/label with OpenCost/Kubecost, Goldilocks/VPA right-sizing over-requested pods, and Spot/Preemptible node interruption handling.', 'https://www.youtube.com/watch?v=qkTQfmLBMzM', '00:00', 'SystemDR - Scalable System Design', 'https://www.opencost.io/docs/')]}, {'num': '7.11', 'title': 'Production Troubleshooting, Multi-Tenancy & Architecture Patterns', 'desc': 'Triage for Pending/OOMKilled/Evicted/ImagePullBackOff pods, conntrack/CoreDNS/MTU network forensics, soft namespace vs vCluster hard multi-tenancy, Cilium ClusterMesh/Karmada fleets, and Staff readiness reviews.', 'concepts': [('7.11.1', 'Failure Mode Triage: Pending Pods, OOMKilled, Evicted, ImagePullBackOff & Node NotReady', 'Systematic incident runbook: kubectl describe events, Pending Unschedulable reasons, OOMKilled (Exit 137) vs CPU throttling, Node DiskPressure/MemoryPressure evictions, and kubelet journald forensics.', 'https://www.youtube.com/watch?v=7WAHjndjWrI', '00:00', 'Lens - Kubernetes and LLM observability', 'https://kubernetes.io/docs/tasks/debug/debug-application/determine-reason-pod-failure/'), ('7.11.2', 'Networking & DNS Forensics: Conntrack Exhaustion, CoreDNS Latency, MTU Blackholes & Packet Captures', 'Debugging elusive cluster network issues: nf_conntrack table full drops, conntrack race conditions on UDP/DNS, VXLAN MTU fragmentation blackholes, and live packet capture with ksniff / tcpdump.', 'https://www.youtube.com/watch?v=L1iL-zq-G6s', '00:00', 'TechieOwl', 'https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/'), ('7.11.3', 'Multi-Tenancy Architectures: Namespace-as-a-Service, vCluster Virtual Clusters & Control Plane Isolation', 'Sharing clusters safely across teams: soft namespace isolation (RBAC, Quotas, NetworkPolicies, PSA) vs hard tenant control-plane isolation via vCluster virtual clusters or dedicated clusters.', 'https://www.youtube.com/watch?v=6JNLZDy72J4', '00:00', 'Cloud Champ', 'https://kubernetes.io/docs/concepts/security/multi-tenancy/'), ('7.11.4', 'Multi-Cluster & Fleet Management: Submariner, Cilium ClusterMesh, Karmada & Global Load Balancing', 'Active-active multi-region Kubernetes: cross-cluster pod/service discovery with Cilium ClusterMesh and Submariner, fleet workload scheduling via Karmada, and Multi-Cluster Services (MCS) API.', 'https://www.youtube.com/watch?v=cx45ENgTXF4', '00:00', 'KodeKloud', 'https://docs.cilium.io/en/stable/network/clustermesh/'), ('7.11.5', 'Kubernetes Production Readiness Checklist & Staff Cluster Architecture Reviews', 'Principal/Staff engineering review: multi-AZ PDBs, graceful preStop drains, NetworkPolicies, PSA Restricted, automated GitOps rollbacks, etcd DR drills, and avoiding premature Kubernetes over-engineering.', 'https://www.youtube.com/watch?v=Ym095HaTkIo', '00:00', 'CNCF [Cloud Native Computing Foundation]', 'https://kubernetes.io/docs/setup/best-practices/')]}]

DOCKER_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://docs.docker.com/" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">Docker Official Documentation</span><span class="res-source">Docker</span></a>
<a class="res-link" href="https://docs.docker.com/build/building/best-practices/" rel="noopener" target="_blank"><span class="res-icon">📝</span><span class="res-title">Dockerfile Best Practices &amp; Multi-Stage Builds</span><span class="res-source">Docker</span></a>
<a class="res-link" href="https://docs.docker.com/build/buildkit/" rel="noopener" target="_blank"><span class="res-icon">⚡</span><span class="res-title">BuildKit Architecture, Cache Mounts &amp; Secrets</span><span class="res-source">Docker</span></a>
<a class="res-link" href="https://github.com/opencontainers/image-spec" rel="noopener" target="_blank"><span class="res-icon">📜</span><span class="res-title">OCI (Open Container Initiative) Image Specification</span><span class="res-source">OCI</span></a>
<a class="res-link" href="https://compose-spec.io/" rel="noopener" target="_blank"><span class="res-icon">🛠️</span><span class="res-title">Docker Compose Specification</span><span class="res-source">Compose Spec</span></a>
<a class="res-link" href="https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html" rel="noopener" target="_blank"><span class="res-icon">🔐</span><span class="res-title">OWASP Docker Security Cheat Sheet</span><span class="res-source">OWASP</span></a>
</div>
</div>
</div>'''

K8S_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://kubernetes.io/docs/home/" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">Kubernetes Official Documentation</span><span class="res-source">CNCF</span></a>
<a class="res-link" href="https://github.com/kelseyhightower/kubernetes-the-hard-way" rel="noopener" target="_blank"><span class="res-icon">🛠️</span><span class="res-title">Kubernetes The Hard Way (Kelsey Hightower)</span><span class="res-source">GitHub</span></a>
<a class="res-link" href="https://gateway-api.sigs.k8s.io/" rel="noopener" target="_blank"><span class="res-icon">🌐</span><span class="res-title">Kubernetes Gateway API Specification</span><span class="res-source">SIG Network</span></a>
<a class="res-link" href="https://helm.sh/docs/" rel="noopener" target="_blank"><span class="res-icon">⛵</span><span class="res-title">Helm: The Kubernetes Package Manager</span><span class="res-source">CNCF</span></a>
<a class="res-link" href="https://argo-cd.readthedocs.io/en/stable/" rel="noopener" target="_blank"><span class="res-icon">🔄</span><span class="res-title">Argo CD Declarative GitOps Continuous Delivery</span><span class="res-source">CNCF</span></a>
<a class="res-link" href="https://kubernetes.io/docs/concepts/security/overview/" rel="noopener" target="_blank"><span class="res-icon">🔐</span><span class="res-title">Kubernetes Security &amp; Production Best Practices</span><span class="res-source">CNCF</span></a>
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


def render_subsections_html(subs_list):
    out = []
    for sub in subs_list:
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
            out.append(f'<li data-cid="{cid}" data-name="{html_lib.escape(clean_name)}">')
            out.append('<div class="done-check" title="Mark as done"></div>')
            out.append('<div class="bookmark-star" title="Bookmark">☆</div>')
            out.append('<div>')
            out.append(f'<div class="cname">{html_lib.escape(cname)}</div>')
            out.append(f'<div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">{html_lib.escape(cdesc)}</div>')
            out.append('</div>')
            out.append(
                f'<div class="res-links">'
                f'<a class="video" data-start="0" data-vchannel="{html_lib.escape(vchannel)}" '
                f'data-vdur="" data-vtitle="{html_lib.escape(cname)}" href="{html_lib.escape(vid)}" '
                f'rel="noopener" target="_blank" title="Watch walkthrough: {html_lib.escape(cname)}">🎬YT</a>'
                f'<a href="{html_lib.escape(doc)}" rel="noopener" target="_blank" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')
        out.append('</ol>\n</div>')
    return '\n'.join(out)


def update_section_6(sec6_text, standalone=False):
    sec6_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec6_text,
        count=1
    )
    if standalone:
        sec6_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec6_new,
            count=1
        )
    sec6_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec6_new,
        count=1
    )
    sec6_new = re.sub(
        r'<div class="pct-text" data-pp-text="6">[^<]+</div>',
        '<div class="pct-text" data-pp-text="6">0 / 55</div>',
        sec6_new,
        count=1
    )
    sec6_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end container internals &amp; Docker engineering: Linux namespaces, cgroups v2, OverlayFS, OCI runtimes (runc/crun/containerd), MicroVMs/gVisor, BuildKit cache mounts &amp; secrets, multi-stage &amp; Buildx multi-arch builds, Distroless/Chainguard hardening, Cosign SLSA supply chain, iptables/VXLAN/nsenter networking, volumes/Compose Watch, and Testcontainers/GPU/OOM forensics.</div>
    <div class="row"><b>Core Focus:</b> Kernel namespaces &amp; cgroups v2 isolation, deterministic BuildKit multi-stage builds, non-root Distroless &amp; Cosign supply-chain security, embedded DNS/veth networking, and Compose healthcheck orchestration.</div>
    <div class="row"><b>Production Trade-offs:</b> OverlayFS copy-on-write vs direct volumes for databases, Alpine musl vs Debian Slim vs Distroless zero-CVE images, DinD vs rootless BuildKit in CI, and Compose vs Kubernetes orchestration.</div>
  </div>
''',
        sec6_new,
        count=1
    )
    sec6_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        DOCKER_RESOURCES_HTML + '\n',
        sec6_new,
        count=1
    )
    subs_html = render_subsections_html(DOCKER_SUBSECTIONS)
    sub_start = sec6_new.find('<div class="subsection">')
    sub_end = sec6_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-6")
    return sec6_new[:sub_start] + subs_html + '\n' + sec6_new[sub_end:]


def update_section_7(sec7_text, standalone=False):
    sec7_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec7_text,
        count=1
    )
    if standalone:
        sec7_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec7_new,
            count=1
        )
    sec7_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec7_new,
        count=1
    )
    sec7_new = re.sub(
        r'<div class="pct-text" data-pp-text="7">[^<]+</div>',
        '<div class="pct-text" data-pp-text="7">0 / 55</div>',
        sec7_new,
        count=1
    )
    sec7_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">Production Kubernetes architecture &amp; operations: kube-apiserver/etcd Raft/scheduler/kubelet internals, Pod probes &amp; preStop drains, Deployments/StatefulSets/DaemonSets/Jobs, Cilium eBPF CNI/CoreDNS/Gateway API, Istio Ambient Service Mesh &amp; mTLS, CSI storage &amp; External Secrets, Affinity/PDBs/KEDA/Karpenter autoscaling, RBAC/PSS/NetworkPolicies/CEL/Falco, Helm/Kustomize/ArgoCD/CRDs/Operators, Prometheus/OTel/Velero/EKS-AKS-GKE/OpenCost, and vCluster/ClusterMesh fleets.</div>
    <div class="row"><b>Core Focus:</b> Declarative reconciliation loops &amp; etcd quorum, zero-downtime probes &amp; preStop drains, Gateway API &amp; Cilium eBPF networking, Workload Identity mTLS, HPA/KEDA/Karpenter elasticity, and GitOps/Operator automation.</div>
    <div class="row"><b>Production Trade-offs:</b> Sidecar Envoy vs sidecarless Ambient Mesh, Helm templating vs Kustomize overlays, soft namespace multi-tenancy vs vCluster isolation, and managed EKS/AKS/GKE control planes vs self-hosted kubeadm.</div>
  </div>
''',
        sec7_new,
        count=1
    )
    sec7_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        K8S_RESOURCES_HTML + '\n',
        sec7_new,
        count=1
    )
    subs_html = render_subsections_html(K8S_SUBSECTIONS)
    sub_start = sec7_new.find('<div class="subsection">')
    sub_end = sec7_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-7")
    return sec7_new[:sub_start] + subs_html + '\n' + sec7_new[sub_end:]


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


def expand_tech_docker_k8s():
    p = os.path.join(ROOT, 'tech_docker_k8s.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Container Orchestration · Masterclass 04 · 22 Subsections · 110 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Complete container &amp; orchestration engineering: Linux namespaces, cgroups v2, OverlayFS, OCI runtimes, BuildKit multi-stage &amp; Buildx builds, Distroless/Cosign supply chain, Bridge/VXLAN/nsenter networking, Volumes &amp; Compose Watch, Kubernetes control plane, etcd Raft, Pods/Probes, Deployments/StatefulSets, Cilium CNI &amp; Gateway API, Istio Ambient Mesh &amp; mTLS, CSI/Karpenter/KEDA, RBAC/PSS/CEL/Falco, Helm/Kustomize/ArgoCD/Operators, Prometheus/OTel/Velero, and vCluster/ClusterMesh fleets.</p>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="stats">[\s\S]*?</div>\s*(?=<div class="overall-progress">)',
        '''<div class="stats">
    <div class="stat"><div class="n">22</div><div class="l">Subsections</div></div>
    <div class="stat"><div class="n">110</div><div class="l">Concepts</div></div>
    <div class="stat"><div class="n">100%</div><div class="l">Curated</div></div>
    <div class="stat"><div class="n">110+</div><div class="l">Verified Docs &amp; Labs</div></div>
  </div>\n\n  ''',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        '<span class="pct" id="overall-pct">0 / 110</span>',
        html,
        count=1
    )
    html = re.sub(
        r'placeholder="Search \d+ concepts…"',
        'placeholder="Search 110 concepts…"',
        html,
        count=1
    )

    sec6_match = re.search(r'(<section class="section domain-section"[^>]*id="section-6"[\s\S]*?</section>)', html)
    if not sec6_match:
        raise ValueError("Could not find section-6 in tech_docker_k8s.html")
    html = html.replace(sec6_match.group(1), update_section_6(sec6_match.group(1), standalone=True), 1)
    print("Updated section-6 in tech_docker_k8s.html (11 subsections, 55 concepts)")

    sec7_match = re.search(r'(<section class="section domain-section"[^>]*id="section-7"[\s\S]*?</section>)', html)
    if not sec7_match:
        raise ValueError("Could not find section-7 in tech_docker_k8s.html")
    html = html.replace(sec7_match.group(1), update_section_7(sec7_match.group(1), standalone=True), 1)
    print("Updated section-7 in tech_docker_k8s.html (11 subsections, 55 concepts)")

    html = re.sub(
        r'  <div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )

    html = wire_standalone_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_docker_k8s.html successfully (22 subsections, 110 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-docker in Domain Deck
    card_docker_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-docker"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_docker_match:
        raise ValueError("Could not find card-docker in all_tech.html")
    old_docker = card_docker_match.group(1)
    new_docker = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Namespaces &amp; cgroups v2, OverlayFS &amp; OCI runtimes, BuildKit multi-stage &amp; Buildx multi-arch, Distroless/Cosign supply chain, iptables/VXLAN/nsenter networking, volumes, Compose Watch, Testcontainers &amp; GPU/OOM forensics.</p>',
        old_docker,
        count=1
    )
    new_docker = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Namespaces, BuildKit, Distroless, Networking &amp; Compose</span>
</div>''',
        new_docker,
        count=1
    )
    html = html.replace(old_docker, new_docker, 1)
    print("Updated card-docker in all_tech.html")

    # 2. Update card-k8s in Domain Deck
    card_k8s_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-k8s"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_k8s_match:
        raise ValueError("Could not find card-k8s in all_tech.html")
    old_k8s = card_k8s_match.group(1)
    new_k8s = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Control plane, etcd Raft &amp; CRI, Pods/probes/preStop, Deployments/StatefulSets, Cilium eBPF &amp; Gateway API, Istio Ambient Mesh &amp; mTLS, CSI, HPA/KEDA/Karpenter, RBAC/PSS/CEL/Falco, Helm/Kustomize/ArgoCD/Operators &amp; vCluster.</p>',
        old_k8s,
        count=1
    )
    new_k8s = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Control Plane, Gateway API, Service Mesh, Karpenter &amp; GitOps</span>
</div>''',
        new_k8s,
        count=1
    )
    html = html.replace(old_k8s, new_k8s, 1)
    print("Updated card-k8s in all_tech.html")

    # 3. Update section-6 and section-7 in all_tech.html
    sec6_match = re.search(r'(<section class="section domain-section"[^>]*id="section-6"[\s\S]*?</section>)', html)
    if not sec6_match:
        raise ValueError("Could not find section-6 in all_tech.html")
    html = html.replace(sec6_match.group(1), update_section_6(sec6_match.group(1), standalone=False), 1)
    print("Updated section-6 in all_tech.html")

    sec7_match = re.search(r'(<section class="section domain-section"[^>]*id="section-7"[\s\S]*?</section>)', html)
    if not sec7_match:
        raise ValueError("Could not find section-7 in all_tech.html")
    html = html.replace(sec7_match.group(1), update_section_7(sec7_match.group(1), standalone=False), 1)
    print("Updated section-7 in all_tech.html")

    # 4. Re-derive exact subsection and concept totals across all_tech.html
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
    expand_tech_docker_k8s()
    expand_all_tech()
    print("Finished expanding Docker & Kubernetes Masterclass!")
