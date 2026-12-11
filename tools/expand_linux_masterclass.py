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
LINUX_SUBSECTIONS = [
    {
        "num": "4.1",
        "title": "Linux Architecture, Boot Process, Kernel & Filesystem Hierarchy",
        "desc": "Kernel-user space privilege rings, UEFI/GRUB2/initramfs boot sequence, Filesystem Hierarchy Standard (FHS), Virtual Filesystem (VFS) inodes & links, and modern filesystem engines (ext4, XFS, Btrfs, ZFS).",
        "concepts": [
            ("4.1.1", "Linux Kernel Architecture, Syscalls, User Space vs Kernel Space & Modules",
             "CPU Ring 0 kernel vs Ring 3 user space isolation, system call ABI transitions (read, write, openat, mmap), glibc wrappers, and dynamic kernel module management (lsmod, modprobe, sysctl).",
             "https://www.youtube.com/watch?v=AsgrEyNnmxs", "00:00", "Linux Tutorials", "https://man7.org/linux/man-pages/man2/syscalls.2.html"),
            ("4.1.2", "Linux Boot Sequence: UEFI/BIOS, GRUB2, Initramfs & PID 1 Initialization",
             "POST and UEFI GPT ESP handoff, GRUB2 kernel & initrd loading, initramfs early userspace root mount drivers, pivot_root transition, and systemd PID 1 default.target boot.",
             "https://www.youtube.com/watch?v=Y5bv0vaHl5Q", "00:00", "LinuxCert Guru", "https://systemd.io/BOOT/"),
            ("4.1.3", "Linux Filesystem Hierarchy Standard (FHS): /etc, /var, /proc, /sys, /dev & /run",
             "Virtual pseudo-filesystems (procfs process/kernel telemetry, sysfs kernel object trees), udev/devtmpfs device nodes, ephemeral /run tmpfs vs persistent /var, and /opt vs /usr/local separation.",
             "https://www.youtube.com/watch?v=42iQKuQodW4", "00:00", "Fireship", "https://man7.org/linux/man-pages/man7/hier.7.html"),
            ("4.1.4", "Virtual Filesystem (VFS), Inodes, Hard Links vs Symbolic Links & Dentries",
             "VFS superblock/inode/dentry/file abstractions, inode metadata and link refcounts, directory block mappings, same-filesystem hard links vs cross-filesystem symlinks, and unlink open-file semantics.",
             "https://www.youtube.com/watch?v=4-vye3QFTFo", "00:00", "Ahmed Alkabary", "https://www.kernel.org/doc/html/latest/filesystems/vfs.html"),
            ("4.1.5", "Filesystem Engines: ext4 Journaling, XFS Allocation Groups, Btrfs, ZFS & tmpfs",
             "Metadata/data journaling modes in ext4, parallel XFS allocation groups for large workloads, Copy-on-Write (CoW) snapshots & checksums in Btrfs/ZFS, and RAM-backed tmpfs.",
             "https://www.youtube.com/watch?v=JChXZiqFlEc", "00:00", "skillnest", "https://www.kernel.org/doc/html/latest/filesystems/ext4/index.html"),
        ],
    },
    {
        "num": "4.2",
        "title": "Storage Subsystems, Block Devices, LVM & RAID",
        "desc": "Block device naming & GPT partitioning, UUID-driven fstab mounts, Logical Volume Management (LVM) thin pools & snapshots, software RAID (mdadm) & LUKS encryption, and block I/O scheduler tuning.",
        "concepts": [
            ("4.2.1", "Block Devices (/dev/sdX, /dev/nvmeXnY), GPT vs MBR Partitioning & Loop Devices",
             "SCSI/NVMe block topology, 2TB MBR limits vs GPT protective headers and 128 partitions, interactive fdisk/parted partitioning, partprobe kernel rescan, and losetup loop block devices.",
             "https://www.youtube.com/watch?v=LPYfoFSXB9A", "00:00", "DistroTube", "https://man7.org/linux/man-pages/man8/fdisk.8.html"),
            ("4.2.2", "Mounting Filesystems, /etc/fstab UUID Automation, Mount Options & findmnt",
             "Persistent mounts by immutable UUID/PARTUUID via blkid, critical mount flags (noatime, nodiratime, discard, nodev, nosuid, noexec), systemd mount units, and inspecting live trees with findmnt.",
             "https://www.youtube.com/watch?v=4gHjXV5vrn4", "00:00", "Learn Linux TV", "https://man7.org/linux/man-pages/man5/fstab.5.html"),
            ("4.2.3", "Logical Volume Management (LVM): PVs, VGs, Thin Pools & Online Resizing",
             "Storage virtualization across Physical Volumes, Volume Groups, and Logical Volumes; online expansion via lvextend -r, thin-provisioned pools, and copy-on-write LVM snapshots.",
             "https://www.youtube.com/watch?v=MeltFN-bXrQ", "00:00", "Learn Linux TV", "https://man7.org/linux/man-pages/man8/lvm.8.html"),
            ("4.2.4", "Software RAID (mdadm: RAID 0/1/5/6/10), NVMe Multipathing & dm-crypt / LUKS",
             "Parity vs mirroring trade-offs and write-hole recovery in mdadm RAID arrays, /proc/mdstat monitoring, dm-multipath high availability, and LUKS2 full-disk encryption with cryptsetup.",
             "https://www.youtube.com/watch?v=dXAK_73qguw", "00:00", "CodeLucky", "https://man7.org/linux/man-pages/man8/mdadm.8.html"),
            ("4.2.5", "Storage I/O Stack: Page Cache, I/O Schedulers (none/mq-deadline/bfq) & iostat",
             "Multi-queue blk-mq layer, choosing none for NVMe vs mq-deadline/bfq for spinning disks, diagnosing queue depth, %util, await, and r/w throughput with iostat -xz and iotop.",
             "https://www.youtube.com/watch?v=BT2M71_9vq8", "00:00", "SilentPuck", "https://man7.org/linux/man-pages/man1/iostat.1.html"),
        ],
    },
    {
        "num": "4.3",
        "title": "Users, Permissions, POSIX ACLs & Kernel Security Modules",
        "desc": "Identity databases (/etc/passwd, /etc/shadow, PAM & sudoers), DAC permissions & umask, SUID/SGID/Sticky special bits, POSIX ACLs & extended attributes, and SELinux/AppArmor/Capabilities/seccomp hardening.",
        "concepts": [
            ("4.3.1", "Users, Groups, /etc/passwd, /etc/shadow, PAM Authentication & sudoers",
             "UID/GID separation (root 0, system vs human UIDs), salted SHA-512/yescrypt hashes in /etc/shadow, Pluggable Authentication Modules (PAM) stacks, and least-privilege visudo rules.",
             "https://www.youtube.com/watch?v=RN5_TIVk5RA", "00:00", "Cyber connect", "https://man7.org/linux/man-pages/man5/passwd.5.html"),
            ("4.3.2", "Discretionary Access Control (DAC): Octal/Symbolic chmod, chown & Default umask",
             "Read/write/execute semantics on files vs directories (traverse x bit), symbolic vs octal chmod [4,2,1], ownership delegation with chown/chgrp, and umask bitmask subtraction [0022 vs 0027].",
             "https://www.youtube.com/watch?v=LnKoncbQBsM", "00:00", "Travis Media", "https://man7.org/linux/man-pages/man1/chmod.1.html"),
            ("4.3.3", "Special Permission Bits: SUID (4000), SGID (2000), Sticky Bit (1000) & Auditing",
             "Effective UID elevation via SUID executables (passwd/sudo), SGID group inheritance on shared directories, Sticky Bit deletion protection on /tmp, and auditing with find / -perm -4000.",
             "https://www.youtube.com/watch?v=uF1V8dNr06w", "00:00", "Deep Developer", "https://man7.org/linux/man-pages/man2/chmod.2.html"),
            ("4.3.4", "POSIX Access Control Lists (getfacl/setfacl), Default Inheritance & chattr",
             "Fine-grained multi-user/group permissions beyond u/g/o, ACL mask bounds, recursive default directory ACLs (-d), and filesystem immutable/append-only attributes with chattr +i/+a and lsattr.",
             "https://www.youtube.com/watch?v=3aTR-rrqMxc", "00:00", "Thecornelis Training", "https://man7.org/linux/man-pages/man1/getfacl.1.html"),
            ("4.3.5", "Mandatory Access Control: SELinux Contexts, AppArmor, Capabilities & seccomp",
             "MAC enforcement vs DAC: SELinux [user:role:type:level] labels and audit2allow, AppArmor path profiles, splitting root into granular POSIX capabilities (CAP_NET_BIND_SERVICE), and seccomp-bpf syscall filters.",
             "https://www.youtube.com/watch?v=xeZI55o2LKs", "00:00", "DJ Ware", "https://man7.org/linux/man-pages/man8/selinux.8.html"),
        ],
    },
    {
        "num": "4.4",
        "title": "Process Lifecycle, Signals, CPU Scheduling & Systemd",
        "desc": "Copy-on-Write fork/clone/execve mechanics & zombie/orphan states, POSIX signals & traps, CFS/EEVDF CPU scheduling & affinity, systemd unit orchestration, and structured journalctl/auditd logging.",
        "concepts": [
            ("4.4.1", "Process Lifecycle: fork(), clone(), execve(), wait(), Zombie (Z) & Orphan States",
             "Copy-on-Write address space duplication in fork()/clone(), binary image replacement with execve(), R/S/D/Z/T process states in ps/pstree, parent wait() reaping, and PID 1 orphan adoption.",
             "https://www.youtube.com/watch?v=Qxwvw1MD1AM", "00:00", "KodeKloud", "https://man7.org/linux/man-pages/man2/fork.2.html"),
            ("4.4.2", "Linux Kernel Signals: SIGTERM (15), SIGKILL (9), SIGHUP (1), SIGINT & Signal Traps",
             "Asynchronous signal delivery and sigaction handlers, graceful shutdown via SIGTERM, uncatchable SIGKILL termination, zero-downtime config reload via SIGHUP, and defensive Bash traps.",
             "https://www.youtube.com/watch?v=7zyq4cE54dE", "00:00", "ShellReady", "https://man7.org/linux/man-pages/man7/signal.7.html"),
            ("4.4.3", "CPU Scheduling Internals: CFS vs EEVDF, nice/renice, Real-Time & taskset Affinity",
             "Completely Fair Scheduler (CFS) vruntime red-black trees and modern Linux 6.6+ EEVDF virtual deadlines, [-20..19] nice priorities, SCHED_FIFO/SCHED_RR real-time policies, and taskset CPU pinning.",
             "https://www.youtube.com/watch?v=mPimHEUu-sQ", "00:00", "CodeLucky", "https://www.kernel.org/doc/html/latest/scheduler/sched-design-CFS.html"),
            ("4.4.4", "Systemd Service Architecture: Unit Files, Targets, Dependencies & Watchdogs",
             "Declarative .service, .socket, and .target units; After/Requires/Wants ordering; socket activation; Type=simple vs notify; Restart=on-failure policies; and cgroup service sandboxing directives.",
             "https://www.youtube.com/watch?v=N1vgvhiyq0E", "00:00", "tutoriaLinux", "https://systemd.io/"),
            ("4.4.5", "Structured Logging & Auditing: journalctl Queries, rsyslog, Logrotate & auditd",
             "Binary journald indexing and filtering (journalctl -u, -p, --since), syslog forwarding with rsyslog, size/time rotation with logrotate, and syscall/file-access security trails via auditd/auditctl.",
             "https://www.youtube.com/watch?v=0dG3vUYt7Uk", "00:00", "Learn Linux TV", "https://man7.org/linux/man-pages/man1/journalctl.1.html"),
        ],
    },
    {
        "num": "4.5",
        "title": "Memory Management, Virtual Memory, Paging & OOM Internals",
        "desc": "Multi-level page tables & MMU/TLB hardware translation, process address space layout (/proc/PID/maps), page cache/swap/HugePages, memory overcommit & OOM killer forensics, and NUMA/slab allocator diagnostics.",
        "concepts": [
            ("4.5.1", "Virtual Memory Architecture: 4KB Pages, Multi-Level Page Tables, MMU & TLB",
             "Process virtual address isolation, 4-level/5-level radix page table walks, hardware MMU translation, Translation Lookaside Buffer (TLB) hit/shootdown cost, and minor vs major page faults.",
             "https://www.youtube.com/watch?v=B6tJxvYBNrU", "00:00", "BitLemon", "https://www.kernel.org/doc/html/latest/admin-guide/mm/index.html"),
            ("4.5.2", "Process Address Space: Text, Data, Heap (brk/mmap), Stack & /proc/PID/maps",
             "ELF text/bss segments, heap growth via brk()/sbrk() vs anonymous mmap(), stack frames and guard pages, shared library memory mapping, and VSS vs RSS vs PSS/USS accounting in smem.",
             "https://www.youtube.com/watch?v=XV5sRaSVtXQ", "00:00", "Jacob Sorber", "https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html"),
            ("4.5.3", "Page Cache, Buffer Cache, Swap, vm.swappiness & Transparent HugePages (THP)",
             "Why free -h 'available' matters more than 'free', unified filesystem page cache reclaim, zram/swap thrashing, vm.swappiness tuning, and 2MB HugePages vs THP latency spikes in databases.",
             "https://www.youtube.com/watch?v=x23WR10McyU", "00:00", "CyberDefenderHub", "https://www.kernel.org/doc/html/latest/admin-guide/mm/transhuge.html"),
            ("4.5.4", "Memory Overcommit, Dirty Page Writeback & OOM Killer (oom_score_adj)",
             "vm.overcommit_memory (0/1/2) allocation policies, pdflush/kswapd dirty_background_ratio thresholds, and how the Linux OOM killer scores and terminates processes via oom_score and oom_score_adj.",
             "https://www.youtube.com/watch?v=xZbDwzVb62I", "00:00", "StackCraft", "https://www.kernel.org/doc/html/latest/admin-guide/sysctl/vm.html"),
            ("4.5.5", "NUMA Architecture, Kernel Slab/Slub Allocator & Memory Forensics (vmstat/smem)",
             "Non-Uniform Memory Access cross-socket latency penalties, numactl interleaving/pinning, kernel object slab/dentry caches (/proc/slabinfo), and detecting memory pressure with vmstat and free.",
             "https://www.youtube.com/watch?v=BCJsh0WYUF8", "00:00", "LIT Tech", "https://man7.org/linux/man-pages/man8/vmstat.8.html"),
        ],
    },
    {
        "num": "4.6",
        "title": "Kernel Namespaces, Cgroups v2 & Container Primitives",
        "desc": "The Linux kernel primitives powering Docker, Kubernetes, and Firecracker: namespaces, cgroups v2 resource controllers, OverlayFS copy-on-write, rootless user namespaces & pivot_root, and KVM/Virtio virtualization.",
        "concepts": [
            ("4.6.1", "Linux Namespaces (pid, net, mnt, ipc, uts, user, cgroup) & unshare / nsenter",
             "Kernel isolation views across PIDs, network stacks, mount tables, IPC, hostnames, and cgroups; inspecting /proc/PID/ns symlinks; creating isolated environments with unshare and attaching via nsenter.",
             "https://www.youtube.com/watch?v=BwI89OnYm-4", "00:00", "Datadog", "https://man7.org/linux/man-pages/man7/namespaces.7.html"),
            ("4.6.2", "Control Groups v2 (cgroups v2): Unified Hierarchy, CPU/Memory Limits & PSI",
             "Single unified /sys/fs/cgroup tree, cpu.max CFS bandwidth throttling, memory.high throttling vs memory.max OOM limits, io.max IOPS caps, and systemd slice/scope enforcement.",
             "https://www.youtube.com/watch?v=E-zKe5-x2a8", "00:00", "Bit Shift", "https://man7.org/linux/man-pages/man7/cgroups.7.html"),
            ("4.6.3", "Union & Overlay Filesystems: OverlayFS (lowerdir, upperdir, workdir, merged)",
             "Stacking immutable read-only image layers (lowerdir) beneath a writable upperdir, atomic copy-up on file modification, whiteout deletion markers, and database write-amplification trade-offs.",
             "https://www.youtube.com/watch?v=hXbXSRLXiS8", "00:00", "WhatsCoding", "https://www.kernel.org/doc/html/latest/filesystems/overlayfs.html"),
            ("4.6.4", "Rootless Isolation & Sandboxing: User Namespace UID Mapping, chroot & pivot_root",
             "Mapping unprivileged host UIDs to container UID 0 via /etc/subuid and user_namespaces, why pivot_root prevents chroot jail escapes, and unprivileged Landlock filesystem sandboxing.",
             "https://www.youtube.com/watch?v=YmbCfeVPHEI", "00:00", "Aqua Security Open Source", "https://man7.org/linux/man-pages/man7/user_namespaces.7.html"),
            ("4.6.5", "Kernel Virtualization Internals: KVM, QEMU, Virtio Drivers & Firecracker MicroVMs",
             "Hardware-assisted VT-x/AMD-V virtualization via /dev/kvm ioctl API, QEMU device emulation vs Virtio paravirtualized rings (virtio-net/blk), and minimalist Rust VMMs like Firecracker.",
             "https://www.youtube.com/watch?v=Fvpxa21prD8", "00:00", "The Geek Narrator", "https://www.kernel.org/doc/html/latest/virt/kvm/api.html"),
        ],
    },
    {
        "num": "4.7",
        "title": "Linux Networking Stack, Sockets, Routing & Firewalls",
        "desc": "Modern iproute2 configuration, virtual links (veth, bridges, VLANs, bonding), socket/TCP state forensics with ss & lsof, full DNS resolution stack, and kernel Netfilter firewalls (iptables, nftables, conntrack).",
        "concepts": [
            ("4.7.1", "Modern iproute2 Networking: ip addr, ip link, ip route, Policy Routing & ARP",
             "Replacing legacy net-tools: configuring links/CIDRs with ip addr/link, inspecting Longest Prefix Match routing tables, multi-table policy routing (ip rule), and neighbor ARP/NDP via ip neigh.",
             "https://www.youtube.com/watch?v=zstdOS_6ajY", "00:00", "LinuxCloudHacks", "https://man7.org/linux/man-pages/man8/ip.8.html"),
            ("4.7.2", "Virtual Interfaces & L2 Topologies: veth Pairs, Linux Bridges, 802.1Q VLANs & Bonding",
             "Connecting network namespaces via virtual Ethernet (veth) cables, software L2 switching with Linux bridges, 802.1Q VLAN subinterfaces, and NIC LACP/active-backup bonding.",
             "https://www.youtube.com/watch?v=2t_ugcQIJ-0", "00:00", "Abstract programmer", "https://man7.org/linux/man-pages/man4/veth.4.html"),
            ("4.7.3", "Socket & TCP State Forensics: ss -tulpn, lsof -i, TIME_WAIT & Ephemeral Ports",
             "Inspecting netlink socket queues rapidly with ss -tanp / ss -s, diagnosing TIME_WAIT exhaustion and CLOSE_WAIT application leaks, and tuning net.ipv4.ip_local_port_range.",
             "https://www.youtube.com/watch?v=Ac8GpHYaV_E", "00:00", "DevXOps Tech", "https://man7.org/linux/man-pages/man8/ss.8.html"),
            ("4.7.4", "DNS Resolution Stack: /etc/hosts, /etc/resolv.conf, systemd-resolved, NSSwitch & dig",
             "Name resolution order in /etc/nsswitch.conf, search domains and ndots latency traps in /etc/resolv.conf, systemd-resolved local stub (127.0.0.53), and authoritative debugging with dig +trace.",
             "https://www.youtube.com/watch?v=P1OPMBDmfEs", "00:00", "Cursor Cookie", "https://man7.org/linux/man-pages/man5/resolv.conf.5.html"),
            ("4.7.5", "Kernel Firewalls & NAT: Netfilter Hooks, iptables, nftables, conntrack & ufw",
             "Packet traversal across PREROUTING/INPUT/FORWARD/OUTPUT/POSTROUTING hooks, stateful connection tracking (/proc/net/nf_conntrack), migrating iptables to atomic nftables rulesets, and UFW/firewalld.",
             "https://www.youtube.com/watch?v=8lL_3hKcMdg", "00:00", "Bare Metal Cyber", "https://netfilter.org/documentation/index.html"),
        ],
    },
    {
        "num": "4.8",
        "title": "Packet Capture, Network Tuning & SSH Remote Engineering",
        "desc": "Wire-level packet capture with tcpdump & BPF filters, Linux TCP/IP sysctl buffer & BBR congestion tuning, Ed25519 SSH authentication & hardening, SSH port forwarding/ProxyJump tunnels, and rsync/curl/socat transfers.",
        "concepts": [
            ("4.8.1", "Deep Packet Inspection: tcpdump BPF Filters, Pcap Capture & Wireshark Forensics",
             "Capturing live frames via tcpdump -nnvv -i any, Berkeley Packet Filter expressions (host, port, tcp[tcpflags]), rotating pcap dumps (-W/-C), and analyzing TLS handshakes and retransmissions.",
             "https://www.youtube.com/watch?v=myVGqAi33Tg", "00:00", "HackHalt", "https://www.tcpdump.org/manpages/tcpdump.1.html"),
            ("4.8.2", "Kernel TCP/IP sysctl Tuning: Socket Buffers, somaxconn, SYN Backlog & BBR",
             "Tuning net.core.somaxconn and tcp_max_syn_backlog for bursty accepts, rmem/wmem auto-tuning windows for high-BDP links, SYN cookies, and switching from CUBIC to Google BBR congestion control.",
             "https://www.youtube.com/watch?v=jyDc1CxYbsI", "00:00", "LearningWithUs", "https://www.kernel.org/doc/html/latest/networking/ip-sysctl.html"),
            ("4.8.3", "OpenSSH Power Engineering: Ed25519 Keys, ssh-agent, ~/.ssh/config & sshd_config",
             "Generating Ed25519/FIDO2 keys, multiplexing connections with ControlMaster, clean ~/.ssh/config host aliases, and hardening sshd_config (PermitRootLogin no, PasswordAuthentication no, AllowUsers).",
             "https://www.youtube.com/watch?v=3lV8d4_LB3Y", "00:00", "SysTelligence", "https://man.openbsd.org/ssh_config"),
            ("4.8.4", "SSH Tunneling & Bastion Pivoting: Local (-L), Remote (-R), SOCKS5 (-D) & ProxyJump",
             "Exposing internal DB ports with local forwarding (-L), reverse tunnels (-R), dynamic encrypted SOCKS5 proxies (-D), and zero-agent-forwarding bastion hops via ProxyJump (-J).",
             "https://www.youtube.com/watch?v=3ziN0qSnr9s", "00:00", "DR-Online", "https://man.openbsd.org/ssh"),
            ("4.8.5", "High-Speed File Sync & Network Utilities: rsync Delta Sync, scp/sftp, curl & socat",
             "Rolling-checksum rsync -avz --delete incremental transfers, atomic partial syncs, curl timing breakdowns (-w/-v/-L), and bidirectional TCP/Unix socket relaying with nc and socat.",
             "https://www.youtube.com/watch?v=6PlERjNrhfY", "00:00", "Command Line", "https://rsync.samba.org/ftp/rsync/rsync.1.html"),
        ],
    },
    {
        "num": "4.9",
        "title": "Shell Mechanics, Streams, Text Processing & IPC",
        "desc": "POSIX file descriptors, redirection & process substitution, regex & parallel file search (grep/ripgrep/find/xargs), sed/awk/jq data pipelines, defensive production Bash scripting, and inter-process communication (IPC).",
        "concepts": [
            ("4.9.1", "Shell Internals & POSIX Streams: FDs (0, 1, 2), Redirections & Process Substitution",
             "Order-sensitive fd dup2 mechanics (2>&1 vs &>), splitting stdout streams with tee, anonymous pipes (|), subshell variable scoping traps, and FIFO-backed process substitution (<(cmd)).",
             "https://www.youtube.com/watch?v=hqOty0wyjRI", "00:00", "learnlinuxessentials", "https://pubs.opengroup.org/onlinepubs/9699919799/utilities/V3_chap02.html"),
            ("4.9.2", "Regex & Parallel File Search: BRE/ERE/PCRE, grep, ripgrep (rg) & find + xargs",
             "Posix BRE/ERE vs PCRE backtracking, blazing-fast gitignore-aware ripgrep (rg) / fd, safe null-delimited file pipelines (find -print0 | xargs -0 -P), and avoiding word-splitting bugs.",
             "https://www.youtube.com/watch?v=ISOtZaw4OSk", "00:00", "Bogdan Stashchuk", "https://man7.org/linux/man-pages/man1/grep.1.html"),
            ("4.9.3", "Stream Transformation & Extraction: sed, awk (BEGIN/END/NR/NF), jq & yq",
             "Non-interactive regex editing with sed, Turing-complete columnar aggregation in awk (FS, OFS, associative arrays), and structured JSON/YAML slicing and transformation with jq and yq.",
             "https://www.youtube.com/watch?v=dv4kmOydWyI", "00:00", "You Suck at Programming", "https://man7.org/linux/man-pages/man1/sed.1.html"),
            ("4.9.4", "Defensive Production Bash Scripting: set -euo pipefail, trap, Arrays & shellcheck",
             "Strict error-abort flags (set -euo pipefail) and IFS, cleanup traps on EXIT/ERR, parameter expansion defaults (VAR:-default), safe indexed arrays vs word-splitting, and static linting with ShellCheck.",
             "https://www.youtube.com/watch?v=AQBPTP4yXvQ", "00:00", "10-Minute IT Roadmap", "https://www.shellcheck.net/wiki/"),
            ("4.9.5", "Inter-Process Communication (IPC): Pipes, FIFOs, Unix Domain Sockets & /dev/shm",
             "Kernel ring-buffer pipes vs named FIFOs (mkfifo), zero-TCP-overhead Unix Domain Sockets (.sock) with fd passing, POSIX shared memory (/dev/shm) zero-copy IPC, and System V semaphores.",
             "https://www.youtube.com/watch?v=9FDhkXEQl7s", "00:00", "TechPark", "https://man7.org/linux/man-pages/man7/pipe.7.html"),
        ],
    },
    {
        "num": "4.10",
        "title": "Terminal Power Workflow, Packaging, Cron & Server Automation",
        "desc": "Persistent tmux multiplexing & job control, vim/neovim modal editing & binary diffing, apt/dnf package supply chains & shared libraries (ldd), cron vs systemd timers with flock, and cloud-init/Ansible server automation.",
        "concepts": [
            ("4.10.1", "Terminal Multiplexing & Job Control: tmux Sessions, Panes, nohup & disown",
             "Detaching resilient remote sessions with tmux (sessions, windows, panes, copy-mode), POSIX job control (Ctrl+Z, bg, fg, jobs), SIGHUP detachment via nohup/disown, and terminal reset recovery.",
             "https://www.youtube.com/watch?v=nTqu6w2wc68", "00:00", "NetworkChuck", "https://man.openbsd.org/tmux.1"),
            ("4.10.2", "Modal Editing & Binary Diffing: vim/neovim, diff/patch, strings & xxd/hexdump",
             "Composable vim/neovim motions, text objects, macros, and visual-block edits; generating unified patches (diff -u); inspecting compiled binaries with strings, file, readelf, and xxd hex dumps.",
             "https://www.youtube.com/watch?v=ggSyF1SVFr4", "00:00", "tutoriaLinux", "https://neovim.io/doc/user/"),
            ("4.10.3", "Package Managers & Dynamic Linking: apt/dpkg, dnf/rpm, GPG Repos & ldd/ldconfig",
             "Debian (.deb) vs Red Hat (.rpm) dependency resolution, GPG repository key pinning, holding packages, inspecting shared object dependencies with ldd, and updating dynamic linker caches via ldconfig.",
             "https://www.youtube.com/watch?v=kgQB_nIqG_E", "00:00", "DevOps simplified", "https://manpages.debian.org/stable/apt/apt.8.en.html"),
            ("4.10.4", "Scheduled Automation: cron/anacron, Systemd Timers (.timer), at & flock Locking",
             "Crontab syntax, minimal PATH/env pitfalls, Persistent=true systemd timers with RandomizedDelaySec, one-off at jobs, and preventing overlapping cron runs with exclusive flock lockfiles.",
             "https://www.youtube.com/watch?v=n6BuUgkZ5T0", "00:00", "Learn Linux TV", "https://man7.org/linux/man-pages/man5/crontab.5.html"),
            ("4.10.5", "Server Provisioning & Config Automation: cloud-init, Ansible & Golden Images",
             "First-boot VM metadata initialization with cloud-init YAML user-data, agentless SSH idempotent playbooks with Ansible, and immutable golden machine images built via Packer.",
             "https://www.youtube.com/watch?v=5hycyr-8EKs", "00:00", "NetworkChuck", "https://cloudinit.readthedocs.io/en/latest/"),
        ],
    },
    {
        "num": "4.11",
        "title": "Performance Engineering, eBPF, Tracing & Kernel Observability",
        "desc": "Brendan Gregg's USE Method triage, strace/ltrace/lsof live debugging, hardware CPU profiling with perf & flame graphs, in-kernel eBPF/bpftrace/XDP tracing, and PSI pressure metrics & production sysctl hardening.",
        "concepts": [
            ("4.11.1", "Brendan Gregg's USE Method & Triage: Load Averages, vmstat, mpstat, pidstat & sar",
             "Utilization-Saturation-Errors methodology, why Linux load averages include uninterruptible D-state disk I/O, 60-second triage checklist (uptime, dmesg, vmstat, mpstat, pidstat, iostat, free, sar).",
             "https://www.youtube.com/watch?v=FJW8nGV4jxY", "00:00", "Brendan Gregg", "https://www.brendangregg.com/linuxperf.html"),
            ("4.11.2", "Syscall & Library Tracing: strace, ltrace, lsof +L1 Deleted Open Files & Core Dumps",
             "Intercepting failing syscalls, ENOENT paths, and futex stalls live with strace -f -T -e, tracing dynamic library calls via ltrace, reclaiming unlinked open files (lsof +L1), and systemd-coredump.",
             "https://www.youtube.com/watch?v=3EKzSyhtiyg", "00:00", "SilentPuck", "https://man7.org/linux/man-pages/man1/strace.1.html"),
            ("4.11.3", "Hardware & Kernel Profiling: Linux perf (perf record/top), Call Graphs & Flame Graphs",
             "Sampling CPU PMU hardware counters and software tracepoints at 99Hz with perf record -F 99 -ag, frame-pointer vs DWARF stack unwinding, and collapsing stacks into interactive CPU/off-CPU Flame Graphs.",
             "https://www.youtube.com/watch?v=VMpTU15rIZY", "00:00", "GOTO Conferences", "https://perf.wiki.kernel.org/index.php/Main_Page"),
            ("4.11.4", "eBPF & bpftrace: Kernel Verifier, kprobes/uprobes/Tracepoints, XDP & Cilium",
             "Running sandboxed JIT-compiled bytecode safely inside the Linux kernel, attaching kprobes/uprobes/USDT probes with zero-overhead ring buffers, bpftrace one-liners, and high-speed XDP packet drops.",
             "https://www.youtube.com/watch?v=JqnWp6X6otw", "00:00", "The Linux Foundation", "https://ebpf.io/what-is-ebpf/"),
            ("4.11.5", "Production sysctl Hardening, Pressure Stall Information (PSI) & Runbooks",
             "Measuring real CPU/memory/I/O contention via /proc/pressure/{cpu,memory,io} (some/full stalls), kernel hardening parameters (ASLR, kptr_restrict, dmesg_restrict, rp_filter), and incident runbooks.",
             "https://www.youtube.com/watch?v=lPjVesJEshs", "00:00", "Str8Digital", "https://www.kernel.org/doc/html/latest/accounting/psi.html"),
        ],
    },
]

LINUX_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://linuxcommand.org/tlcl.php" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">The Linux Command Line (William Shotts)</span><span class="res-source">Book</span></a>
<a class="res-link" href="https://www.brendangregg.com/linuxperf.html" rel="noopener" target="_blank"><span class="res-icon">⚡</span><span class="res-title">Brendan Gregg: Linux Performance &amp; eBPF</span><span class="res-source">Brendan Gregg</span></a>
<a class="res-link" href="https://man7.org/linux/man-pages/" rel="noopener" target="_blank"><span class="res-icon">📘</span><span class="res-title">Linux Kernel &amp; POSIX Man-Pages (man7.org)</span><span class="res-source">man7.org</span></a>
<a class="res-link" href="https://www.kernel.org/doc/html/latest/" rel="noopener" target="_blank"><span class="res-icon">🐧</span><span class="res-title">Official Linux Kernel Documentation</span><span class="res-source">kernel.org</span></a>
<a class="res-link" href="https://systemd.io/" rel="noopener" target="_blank"><span class="res-icon">⚙️</span><span class="res-title">systemd System &amp; Service Manager Docs</span><span class="res-source">systemd.io</span></a>
<a class="res-link" href="https://ebpf.io/what-is-ebpf/" rel="noopener" target="_blank"><span class="res-icon">🔬</span><span class="res-title">eBPF Architecture &amp; Kernel Tracing Guide</span><span class="res-source">ebpf.io</span></a>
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


def render_subsections_html():
    out = []
    for sub in LINUX_SUBSECTIONS:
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


def update_section_4(sec4_text, standalone=False):
    sec4_new = re.sub(
        r'<span class="focus-bar-stats">[^<]+</span>',
        '<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>',
        sec4_text
    )
    if standalone:
        sec4_new = re.sub(
            r'\s*<div class="focus-bar-right">[\s\S]*?</div>\s*(?=</div>\s*<div class="section-banner")',
            '\n  ',
            sec4_new,
            count=1
        )
    sec4_new = re.sub(
        r'<div class="meta">[^<]+</div>',
        '<div class="meta">11 subsections · 55 concepts</div>',
        sec4_new,
        count=1
    )
    sec4_new = re.sub(
        r'<div class="pct-text" data-pp-text="4">[^<]+</div>',
        '<div class="pct-text" data-pp-text="4">0 / 55</div>',
        sec4_new,
        count=1
    )
    sec4_new = re.sub(
        r'<div class="section-desc">[\s\S]*?</div>\s*(?=<div class="resources-section">)',
        '''<div class="section-desc">
    <div class="tagline">End-to-end Linux systems &amp; kernel engineering: syscalls &amp; UEFI/initramfs boot, FHS &amp; VFS/ext4/XFS/Btrfs/ZFS, block devices/LVM/RAID/LUKS, DAC/ACLs &amp; SELinux/AppArmor/seccomp, fork/signals/EEVDF/systemd, virtual memory/page cache/OOM/NUMA, namespaces/cgroups v2/OverlayFS/KVM, iproute2/veth/Netfilter, tcpdump/BBR/SSH tunnels, streams/sed/awk/jq/Bash/IPC, tmux/apt/cron/Ansible, and USE Method/strace/perf/eBPF observability.</div>
    <div class="row"><b>Core Focus:</b> Kernel-userspace boundaries, cgroups v2 &amp; namespaces container primitives, virtual memory &amp; page cache reclaim, Netfilter/nftables &amp; TCP sysctl tuning, defensive Bash &amp; IPC, and zero-overhead eBPF/perf forensics.</div>
    <div class="row"><b>Production Trade-offs:</b> ext4 stability vs XFS large-file parallelism vs Btrfs/ZFS CoW snapshots, OverlayFS copy-up overhead vs direct volumes, iptables legacy rules vs atomic nftables, and Bash velocity vs Ansible/compiled tooling.</div>
  </div>
''',
        sec4_new,
        count=1
    )
    sec4_new = re.sub(
        r'<div class="resources-section">[\s\S]*?</div>\s*</div>\s*</div>\s*(?=<div class="subsection">)',
        LINUX_RESOURCES_HTML + '\n',
        sec4_new,
        count=1
    )
    subs_html = render_subsections_html()
    sub_start = sec4_new.find('<div class="subsection">')
    sub_end = sec4_new.rfind('</section>')
    if sub_start == -1 or sub_end == -1:
        raise ValueError("Could not locate subsection boundaries in section-4")
    return sec4_new[:sub_start] + subs_html + '\n' + sec4_new[sub_end:]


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


def expand_tech_linux():
    p = os.path.join(ROOT, 'tech_linux.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Linux Engineering &middot; Masterclass 02 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Master Linux kernel architecture, UEFI/initramfs boot, FHS &amp; VFS/ext4/XFS/Btrfs/ZFS, LVM/RAID/LUKS storage, DAC/ACLs &amp; SELinux/AppArmor/seccomp, fork/signals/EEVDF/systemd, virtual memory/OOM/NUMA, namespaces/cgroups v2/OverlayFS/KVM, iproute2/veth/Netfilter, tcpdump/BBR/SSH tunnels, streams/sed/awk/jq/Bash/IPC, tmux/apt/cron/Ansible, and USE Method/strace/perf/eBPF observability.</p>',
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
        raise ValueError("Could not find section-4 in tech_linux.html")
    sec4_new = update_section_4(sec4_match.group(1), standalone=True)
    html = html.replace(sec4_match.group(1), sec4_new, 1)

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML.strip() + '\n',
        html,
        count=1
    )

    html = wire_standalone_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_linux.html successfully (11 subsections, 55 concepts)!")


def expand_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-linux in Domain Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-linux"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-linux in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Kernel &amp; boot, FHS/VFS/ext4/XFS/ZFS, LVM/RAID/LUKS, DAC/SELinux/capabilities, fork/EEVDF/systemd, virtual memory/OOM/NUMA, namespaces/cgroups v2/KVM, iproute2/Netfilter/tcpdump/SSH, sed/awk/jq/Bash/IPC &amp; perf/eBPF.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Kernel, Storage, Cgroups v2, Netfilter, SSH &amp; eBPF</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-linux in all_tech.html")

    # 2. Update section-4 in all_tech.html
    sec4_match = re.search(r'(<section class="section domain-section"[^>]*id="section-4"[\s\S]*?</section>)', html)
    if not sec4_match:
        raise ValueError("Could not find section-4 in all_tech.html")
    sec4_new = update_section_4(sec4_match.group(1), standalone=False)
    html = html.replace(sec4_match.group(1), sec4_new, 1)
    print("Updated section-4 in all_tech.html")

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

    # 4. Ensure all_tech.html syncs section banners (.pp-text / .pp-fill), .bookmark-star, and #theme-toggle
    if "querySelector('.bookmark-star')" not in html:
        html = html.replace(
            "const bmb = li.querySelector('.bm-btn');",
            "const bmb = li.querySelector('.bm-btn, .bookmark-star');"
        )
        html = html.replace(
            "bmb.classList.toggle('bookmarked', isBm);",
            "bmb.classList.toggle('bookmarked', isBm); bmb.classList.toggle('active', isBm);"
        )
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

    atomic_write(p, html)
    print("Saved all_tech.html successfully!")


if __name__ == '__main__':
    expand_tech_linux()
    expand_all_tech()
    print("Finished expanding Linux & Terminal Power Engineering Masterclass!")
