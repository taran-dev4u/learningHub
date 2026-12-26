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


# 55 Concepts across 11 Subsections (5.1.1 to 5.11.5)
GIT_SUBSECTIONS = [
    {
        "num": "5.1",
        "title": "Git Architecture, Object Storage & Internal Mechanics",
        "desc": "Content-addressable object DB (blobs, trees, commits, tags), the three trees (.git/index), Myers/Histogram diff algorithms, git add -p hunk staging, and .gitignore precedence.",
        "concepts": [
            ("5.1.1", "Git Object Model: Blobs, Trees, Commits & Annotated Tags in .git/objects",
             "Content-addressable key-value store, SHA-1/SHA-256 cryptographic hashing, immutable zlib blob compression, tree directory snapshots, and commit DAG parent pointers.",
             "https://www.youtube.com/watch?v=1eHwkyOmb-4", "00:00", "CodeLucky", "Git_Tutorial/index.html#the-git-log-and-head"),
            ("5.1.2", "The Three Trees: Working Directory, Staging Area (Index) & Git Repository",
             "The tripartite architecture: untracked and modified files on disk, binary index staging area (.git/index), and committed object snapshots in HEAD.",
             "https://www.youtube.com/watch?v=HVsySz-h9r4", "00:00", "Corey Schafer", "Git_Tutorial/index.html#git-basics"),
            ("5.1.3", "Git Diff Internals: Myers vs Histogram Algorithms & Tree Comparisons",
             "Computing unified diffs with Myers and Histogram algorithms; comparing working tree to stage (git diff), stage to HEAD (git diff --staged), and branch ranges (git diff A..B).",
             "https://www.youtube.com/watch?v=kv89q222ehk", "00:00", "Sachin Walia", "Git_Tutorial/index.html#diff"),
            ("5.1.4", "Atomic Commits, git add -p Patch Staging & Conventional Commit Hygiene",
             "Single-responsibility commits, interactive hunk-by-hunk staging with git add -p and s (split), amending local commits (--amend), and conventional commit messages.",
             "https://www.youtube.com/watch?v=kVkgIUFLr6Q", "00:00", "Automation eLearn", "Git_Tutorial/index.html#patch-mode-applying-partial-changes"),
            ("5.1.5", "File States, Short Status Flags, .gitignore Precedence & git clean",
             "Untracked, unmodified, modified, and staged lifecycle; rapid diagnostics with git status -s; .gitignore globbing rules, negation (!), and purging untracked files via git clean -fd.",
             "https://www.youtube.com/watch?v=ErJyWO8TGoM", "00:00", "codebasics", "Git_Tutorial/index.html#ignoring-files-with-.gitignore"),
        ],
    },
    {
        "num": "5.2",
        "title": "Branching Internals, Merging & Conflict Engineering",
        "desc": "Lightweight 41-byte branch pointers, Trunk-Based vs GitFlow, fast-forward vs 3-way ort merges, zdiff3 conflict markers, git rerere resolution caching, and git switch/restore ergonomics.",
        "concepts": [
            ("5.2.1", "Branch Pointers & Workflows: .git/refs/heads/, Trunk-Based Development vs GitFlow",
             "Fast-moving short-lived feature branches in trunk-based CI/CD vs release-branching in GitFlow; branch pointers as 41-byte ref files in .git/refs/heads/.",
             "https://www.youtube.com/watch?v=e2IbNHi4uCI", "00:00", "freeCodeCamp.org", "Git_Tutorial/index.html#branches-and-fast-forward-merges"),
            ("5.2.2", "Merge Mechanics: Fast-Forward Merges vs True 3-Way Merge Commits (ort)",
             "Fast-forward pointer updates without new commits, 3-way merges identifying common merge bases, --no-ff merge commits, --squash merges, and recursive vs ort strategies.",
             "https://www.youtube.com/watch?v=W5ek8Y3UUs4", "00:00", "Cloud With Raj", "Git_Tutorial/index.html#merge"),
            ("5.2.3", "Merge Conflict Anatomy, diff3/zdiff3 Markers & Resolution (git mergetool)",
             "Dissecting conflict markers (<<<<<<< HEAD, |||||||, =======, >>>>>>>), enabling merge.conflictStyle=zdiff3 to inspect common ancestors, and visual resolution via git mergetool.",
             "https://www.youtube.com/watch?v=JtIX3HJKwfo", "00:00", "The Coding Train", "Git_Tutorial/index.html#mergetool"),
            ("5.2.4", "git rerere (Reuse Recorded Resolution), Octopus Merges & Merge Base Forensics",
             "Caching repeated conflict resolutions automatically across long-lived branches/rebases with rerere.enabled=true, and computing common ancestors via git merge-base.",
             "https://www.youtube.com/watch?v=7LOq4anMt0Y", "00:00", "The Modern SDE", "https://git-scm.com/docs/git-rerere"),
            ("5.2.5", "Modern Git Ergonomics: git switch & git restore vs Overloaded Checkout",
             "Disentangling overloaded git checkout: using git switch for branch creation/navigation (-c) and git restore for discarding working-tree or --staged changes safely.",
             "https://www.youtube.com/watch?v=TpPjsOqT4TA", "00:00", "CodeLucky", "https://git-scm.com/docs/git-switch"),
        ],
    },
    {
        "num": "5.3",
        "title": "History Rewriting, Interactive Rebasing & Patch Workflows",
        "desc": "Linear rebasing and conflict replay, interactive rebase squash/fixup/autosquash, stacked PRs with --update-refs and --force-with-lease, cherry-pick/format-patch, and git filter-repo history surgery.",
        "concepts": [
            ("5.3.1", "Linear Rebasing (git rebase), Upstream Replay & --onto Branch Transplanting",
             "Replaying local commit diffs atop a moving upstream base, stepping through per-commit conflicts (--continue / --skip / --abort), and transplanting sub-branches via git rebase --onto.",
             "https://www.youtube.com/watch?v=DkWDHzmMvyg", "00:00", "Philomatics", "Git_Tutorial/index.html#rebase"),
            ("5.3.2", "Interactive Rebasing (git rebase -i): Pick, Squash, Fixup, Reword & Autosquash",
             "Curating clean local commit histories by squashing noise, reordering commits, editing snapshots, and pairing git commit --fixup with rebase.autoSquash.",
             "https://www.youtube.com/watch?v=IzrRqLO982Y", "00:00", "GitTree", "https://git-scm.com/book/en/v2/Git-Tools-Rewriting-History"),
            ("5.3.3", "Merge vs Rebase Trade-Offs, Stacked PRs (--update-refs) & --force-with-lease",
             "Linear commit history vs preserved merge topology; updating stacked feature branches automatically with --update-refs; preventing teammate overwrites via --force-with-lease.",
             "https://www.youtube.com/watch?v=0chZFIZLR_0", "00:00", "ByteByteGo", "Git_Tutorial/index.html#collaboration-across-branches"),
            ("5.3.4", "git cherry-pick, Range Splicing (A..B) & git format-patch / git am Workflows",
             "Backporting hotfix commits across release branches with cherry-pick -x, exporting/applying mbox patch series via format-patch and git am for mailing-list workflows.",
             "https://www.youtube.com/watch?v=DK63bv78Lg8", "00:00", "Steven Lee", "https://git-scm.com/docs/git-cherry-pick"),
            ("5.3.5", "Deep History Surgery: git filter-repo (Purging Secrets & Splitting Monorepos)",
             "Replacing slow deprecated filter-branch with git filter-repo to scrub leaked credentials/large blobs across all commits or extract a subdirectory into a standalone repo.",
             "https://www.youtube.com/watch?v=liCAFV8Rmbs", "00:00", "Ryan Orsinger", "https://github.com/newren/git-filter-repo"),
        ],
    },
    {
        "num": "5.4",
        "title": "Disaster Recovery, Undo Mechanics & Forensics",
        "desc": "Local .git/logs reflog resurrection, reset --soft/--mixed/--hard mechanics, public inverse reverts, binary regression hunting with git bisect, and blame/pickaxe archaeology.",
        "concepts": [
            ("5.4.1", "Git Reflog: Recovering Lost Commits, Deleted Branches & Broken Rebases",
             "The local reference log tracking every HEAD and branch movement (.git/logs/), locating orphaned commits after hard resets or bad rebases, and restoring via git branch <name> HEAD@{n}.",
             "https://www.youtube.com/watch?v=fyhYSl-ACPc", "00:00", "CodeLucky", "Git_Tutorial/index.html#the-reference-log-reflog"),
            ("5.4.2", "Git Reset Modes: --soft, --mixed & --hard Demystified",
             "Moving branch pointers and HEAD: --soft (keeps changes staged), --mixed (resets index, keeps working tree), and --hard (discards both index and working tree modifications).",
             "https://www.youtube.com/watch?v=s1idhUiCk38", "00:00", "GitKraken", "Git_Tutorial/index.html#reset"),
            ("5.4.3", "Git Revert: Safe Public Undos & Merge Commit Parent Selection (-m 1)",
             "Generating new inverse commits without rewriting shared history; safely reverting merge commits with -m 1 mainline selection and reverting multi-commit ranges cleanly.",
             "https://www.youtube.com/watch?v=ofEZoRhJn-s", "00:00", "Learn Agentic AI", "Git_Tutorial/index.html#revert"),
            ("5.4.4", "Git Bisect: Binary Searching History & Automated Regression Hunting",
             "Pinpointing the exact commit introducing a bug in O(log N) steps using git bisect start/good/bad, skipping unbuildable commits, and automating with git bisect run <test-cmd>.",
             "https://www.youtube.com/watch?v=rPQVgCgFEqg", "00:00", "Bebo & Lulu - Nursery Rhymes", "https://git-scm.com/docs/git-bisect"),
            ("5.4.5", "Archaeology & Attribution: git blame -L, .git-blame-ignore-revs & Pickaxe (-S/-G)",
             "Line-by-line attribution with git blame -L, hiding bulk formatting commits via blame.ignoreRevsFile, and searching when code/strings appeared or vanished via git log -S / -G.",
             "https://www.youtube.com/watch?v=zbrvZPKEbDU", "00:00", "TechnOrchid", "Git_Tutorial/index.html#whos-to-blame-for-this-code"),
        ],
    },
    {
        "num": "5.5",
        "title": "Stashing, Worktrees, Submodules & Monorepo Scaling",
        "desc": "Git stash internals, parallel multi-branch git worktrees, submodules vs subtrees, sparse-checkout & partial clones for massive monorepos, and packfiles / git maintenance.",
        "concepts": [
            ("5.5.1", "Git Stash Mechanics: Untracked (-u), Patch (-p), Apply vs Pop & Stash Branch",
             "Shelving dirty worktrees with git stash push -m, including untracked files (-u), staging selective hunks (-p), inspecting diffs (stash show -p), and promoting conflicts to a branch.",
             "https://www.youtube.com/watch?v=KLEDKgMmbBI", "00:00", "Corey Schafer", "Git_Tutorial/index.html#stash"),
            ("5.5.2", "Git Worktrees (git worktree): Parallel Multi-Branch Checkouts & Shared DB",
             "Checking out multiple branches simultaneously into separate directories sharing one .git object store so long builds, reviews, and AI coding agents never clash.",
             "https://www.youtube.com/watch?v=efVKPUr9D1A", "00:00", "KodeKloud", "Git_Tutorial/index.html#worktrees"),
            ("5.5.3", "Git Submodules vs Git Subtrees for Multi-Repository Dependencies",
             "Pinning external Git repositories at exact commit SHAs via .gitmodules, recursive init/updates, detached submodule pitfalls, and contrasting with merged git subtree histories.",
             "https://www.youtube.com/watch?v=gSlXo2iLBro", "00:00", "Redhwan Nacef", "Git_Tutorial/index.html#submodules"),
            ("5.5.4", "Scaling Massive Monorepos: Shallow, Partial Clones (--filter) & Sparse Checkout",
             "Slashing clone times and disk footprint via --depth=1 shallow clones, blobless partial clones (--filter=blob:none), and cone-mode git sparse-checkout.",
             "https://www.youtube.com/watch?v=rOcdQcHMYIA", "00:00", "MasterTechTopics", "https://git-scm.com/docs/git-sparse-checkout"),
            ("5.5.5", "Packfiles (.pack/.idx), Delta Compression, commit-graph & git maintenance",
             "How Git repacks loose objects into delta-compressed packfiles, speeds up git log with serialized commit-graph files and bitmap indices, and automates background git maintenance.",
             "https://www.youtube.com/watch?v=yjfMXTDcOlU", "00:00", "Alok Singh", "https://git-scm.com/docs/git-maintenance"),
        ],
    },
    {
        "num": "5.6",
        "title": "Git Configuration, Hooks, Signing & Storage Extensions",
        "desc": "Hierarchical config & includeIf identities, client/server Git hooks & pre-commit, SSH/GPG commit signing, Git LFS binary pointers, and .gitattributes line endings & custom drivers.",
        "concepts": [
            ("5.6.1", "Hierarchical Config (system/global/local), Conditional includeIf & Aliases",
             "Layering /etc/gitconfig, ~/.gitconfig, and .git/config; switching work vs personal author emails automatically with [includeIf \"gitdir:...\"], and crafting ergonomic aliases.",
             "https://www.youtube.com/watch?v=8wFhYlsf8Z4", "00:00", "Corey Schafer", "Git_Tutorial/index.html#configuration"),
            ("5.6.2", "Client & Server Git Hooks (.git/hooks/, pre-commit Framework & core.hooksPath)",
             "Automating linters, commit-msg validation, and secret checks via pre-commit / Husky, sharing team hooks via core.hooksPath, and enforcing policy with server-side pre-receive hooks.",
             "https://www.youtube.com/watch?v=ObksvAZyWdo", "00:00", "GitGuardian", "https://git-scm.com/book/en/v2/Customizing-Git-Git-Hooks"),
            ("5.6.3", "Cryptographic Commit & Tag Signing: SSH Keys (gpg.format=ssh) vs GPG",
             "Signing commits and annotated tags to prevent author spoofing; modern zero-GPG setup using Ed25519 SSH keys (gpg.format=ssh) and GitHub Verified badges.",
             "https://www.youtube.com/watch?v=q6khJ3YMZ-w", "00:00", "The Modern SDE", "https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification"),
            ("5.6.4", "Binary Asset Management: Git LFS (Large File Storage) Pointers & Locking",
             "Keeping multi-megabyte models, videos, and binaries out of .git history via clean/smudge LFS pointer files, file locking for unmergeable assets, and migrating legacy blobs.",
             "https://www.youtube.com/watch?v=jXsvFfksvd0", "00:00", "GitKraken", "https://git-lfs.com/"),
            ("5.6.5", "Line Endings (core.autocrlf), .gitattributes & Custom Merge/Diff Drivers",
             "Eliminating CRLF vs LF churn across Windows/macOS/Linux with * text=auto eol=lf in .gitattributes, marking binary/vendored files, and configuring custom lockfile merge drivers.",
             "https://www.youtube.com/watch?v=33erU578-oA", "00:00", "vlogommentary", "https://git-scm.com/docs/gitattributes"),
        ],
    },
    {
        "num": "5.7",
        "title": "Remotes, Refspecs, Transport Protocols & Fork Syncing",
        "desc": "Remote-tracking refs & custom refspecs, fetch vs pull --rebase/--ff-only, fork upstream syncing, SSH Ed25519 vs HTTPS credentials, and air-gapped git bundle / mirror backups.",
        "concepts": [
            ("5.7.1", "Remotes & Refspecs: origin, upstream & Custom Fetch/Push Refspec Mapping",
             "Anatomy of refs/remotes/origin/* tracking refs, reading/writing refspecs (+refs/heads/*:refs/remotes/origin/*), and fetching GitHub PR refs directly (refs/pull/*/head).",
             "https://www.youtube.com/watch?v=Gg4bLk8cGNo", "00:00", "David Mahler", "Git_Tutorial/index.html#remotes-repos-in-other-places"),
            ("5.7.2", "git fetch vs git pull (--ff-only / --rebase), --prune & Tracking Branches",
             "Why git fetch is always safe while git pull merges implicitly; configuring pull.rebase=true / --ff-only and fetch.prune=true to prevent accidental merge bubbles and stale remote branches.",
             "https://www.youtube.com/watch?v=T13gDBXarj0", "00:00", "The Modern Coder", "https://git-scm.com/docs/git-pull"),
            ("5.7.3", "Fork & Open-Source Collaboration: Upstream Syncing, PR Branches & Tags",
             "Maintaining clean fork workflows: adding upstream remotes, syncing main without dirtying local branches, pushing feature branches (-u), and explicit tag pushing.",
             "https://www.youtube.com/watch?v=nT8KGYVurIU", "00:00", "TheCodex", "https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/syncing-a-fork"),
            ("5.7.4", "Git Transport Protocols: SSH Ed25519 Keys, ssh-agent & HTTPS Credential Helpers",
             "Smart HTTP/2 vs SSH multiplexing, generating Ed25519 keys with ssh-agent, configuring ~/.ssh/config for multi-account GitHub identities, and Git Credential Manager (GCM).",
             "https://www.youtube.com/watch?v=6U53fsMiPm0", "00:00", "The Common Coder", "https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent"),
            ("5.7.5", "git bundle Air-Gapped Transfers, --mirror Backups & Bare Repositories",
             "Packaging full or incremental branch histories into a single portable .bundle file for offline transfers, and maintaining exact server backups via git clone --mirror.",
             "https://www.youtube.com/watch?v=Ws19tnTvONk", "00:00", "CodeLucky", "https://git-scm.com/docs/git-bundle"),
        ],
    },
    {
        "num": "5.8",
        "title": "GitHub Collaboration, Code Review & Repository Governance",
        "desc": "Enterprise pull requests and merge queues, branch protection rulesets, CODEOWNERS and Dependabot automation, SemVer releases/tags/GHCR, and org teams / GitHub Apps / fine-grained PATs.",
        "concepts": [
            ("5.8.1", "Enterprise Pull Requests: Draft PRs, Suggested Changes & Merge Queues",
             "Accelerating busy repositories with GitHub Merge Queues (speculative parallel CI batches preventing semantic merge breakages), draft PRs, and single-click suggested edits.",
             "https://www.youtube.com/watch?v=XEZMgohmtts", "00:00", "GitHub", "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue"),
            ("5.8.2", "Repository Rulesets, Branch Protection, Linear History & Auto-Merge",
             "Enforcing org-wide Rulesets across branch/tag patterns: required status checks, dismissal of stale approvals, linear history (no merge commits), and auto-merge gates.",
             "https://www.youtube.com/watch?v=8lGpZkjnkt4", "00:00", "Fireship", "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets"),
            ("5.8.3", "Code Ownership & Automation: .github/CODEOWNERS, Templates & Dependabot",
             "Routing security-sensitive paths (/infra/, /auth/) to required team reviewers via CODEOWNERS, standardizing PR checklists, and automating grouped Dependabot version PRs.",
             "https://www.youtube.com/watch?v=HWRzJKO7C0o", "00:00", "Swiftful Thinking", "https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners"),
            ("5.8.4", "GitHub Releases, Annotated SemVer Tags, Changelogs & Packages (GHCR)",
             "Creating signed annotated SemVer tags (git tag -s v1.4.0), auto-generating contributor release notes, and publishing container/package artifacts to ghcr.io.",
             "https://www.youtube.com/watch?v=4wPjo5C-v8Y", "00:00", "GitKraken", "https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases"),
            ("5.8.5", "Org Access Control: GitHub Apps vs Fine-Grained PATs, Deploy Keys & Audit Logs",
             "Replacing broad classic PATs with scoped, short-lived GitHub App installation tokens, repo-locked read/write Deploy Keys, team RBAC, and streaming org audit logs.",
             "https://www.youtube.com/watch?v=xtXnIV20XQw", "00:00", "Rob Bos", "https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens"),
        ],
    },
    {
        "num": "5.9",
        "title": "GitHub Actions Architecture, Workflows & Cloud Runners",
        "desc": "Workflow events/jobs/expressions, matrix & concurrency cancellation, reusable workflow_call & SHA pinning, secretless OIDC cloud auth + caching, and ARC self-hosted Kubernetes runners.",
        "concepts": [
            ("5.9.1", "GitHub Actions Core: Events, Jobs, Steps, Needs DAG & Context Expressions",
             "Declarative YAML workflow topologies triggered by push/pull_request/workflow_dispatch, job dependency DAGs (needs:), github/secrets/needs contexts, and GITHUB_OUTPUT.",
             "https://www.youtube.com/watch?v=R8_veQiYBjI", "00:00", "TechWorld with Nana", "https://docs.github.com/en/actions"),
            ("5.9.2", "Matrix Builds, Concurrency Cancellation (cancel-in-progress) & Path Filters",
             "Testing across OS/runtime matrices with fail-fast controls, killing superseded PR CI runs via concurrency groups, and skipping unrelated builds using paths/paths-ignore.",
             "https://www.youtube.com/watch?v=SmhMfe8x0aI", "00:00", "Stack Sprints", "https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/running-variations-of-jobs-in-a-workflow"),
            ("5.9.3", "Reusable Workflows (workflow_call), Composite Actions & Mandatory SHA Pinning",
             "Centralizing golden CI templates via workflow_call and composite actions, and pinning third-party actions to immutable 40-char commit SHAs against tag-hijacking attacks.",
             "https://www.youtube.com/watch?v=zc19mR3O4a4", "00:00", "CoderDave", "https://docs.github.com/en/actions/sharing-automations/reusing-workflows"),
            ("5.9.4", "Secretless Cloud Auth via OIDC (id-token: write), Environments & Caching",
             "Eliminating static cloud IAM keys by exchanging ephemeral GitHub OIDC JWTs for short-lived AWS/GCP/Azure credentials, environment approval gates, and actions/cache.",
             "https://www.youtube.com/watch?v=mFFXuXjVgkU", "00:00", "DevOps Journey", "https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect"),
            ("5.9.5", "Hosted vs Self-Hosted Runners (ARC Kubernetes Scale Sets) & Artifacts",
             "Running ephemeral auto-scaling container runners inside private VPCs via Actions Runner Controller (ARC) on Kubernetes, avoiding persistent runner poisoning, and artifact retention.",
             "https://www.youtube.com/watch?v=_F5ocPrv6io", "00:00", "glich.stream", "https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners-with-actions-runner-controller/about-actions-runner-controller"),
        ],
    },
    {
        "num": "5.10",
        "title": "Git Security, Supply Chain & Compliance Engineering",
        "desc": "Secret scanning & push protection, hardening GitHub Actions against pull_request_target & injection, SLSA artifact attestations & SBOMs, git fsck integrity forensics, and fast-export migrations.",
        "concepts": [
            ("5.10.1", "Secret Scanning & Push Protection: Blocking Credential Leaks Pre-Push",
             "Stopping AWS/Stripe/GitHub tokens at git push time before secrets ever enter remote history, custom regex secret patterns, and automated secret-revocation alerts.",
             "https://www.youtube.com/watch?v=vMhDkt5JNN0", "00:00", "GitHub", "https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection"),
            ("5.10.2", "Hardening GitHub Actions: pull_request_target Traps, Least Privilege & Injection",
             "Why checking out untrusted fork PRs inside pull_request_target leaks secrets, enforcing explicit permissions: read-all, and blocking untrusted github.event expression shell script injection.",
             "https://www.youtube.com/watch?v=qu37BYFrHug", "00:00", "Pipeline Security Lab", "https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions"),
            ("5.10.3", "Supply Chain Attestations: SLSA Provenance, SBOMs & Dependency Review",
             "Generating cryptographically signed Sigstore SLSA build provenance attestations (actions/attest-build-provenance), SPDX/CycloneDX SBOMs, and blocking vulnerable PR dependencies.",
             "https://www.youtube.com/watch?v=kWtUfHtEFdU", "00:00", "Pipeline Security Lab", "https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds"),
            ("5.10.4", "Git Integrity Forensics: git fsck, Dangling Blobs & Garbage Collection",
             "Verifying SHA object connectivity and checksums with git fsck --full, inspecting unreachable dangling blobs/commits (--lost-found), and pruning expired objects via git gc.",
             "https://www.youtube.com/watch?v=ZFGP2iC1DC8", "00:00", "Bruhtus Null", "https://git-scm.com/docs/git-fsck"),
            ("5.10.5", "Enterprise Migration & Compliance: git fast-export / fast-import & Auditability",
             "Migrating SVN/Mercurial/monorepos cleanly with git fast-export/fast-import streams, rewriting author mailmaps, and preserving signed audit trails for SOC2/ISO compliance.",
             "https://www.youtube.com/watch?v=8pSqeBeTzrk", "00:00", "The Modern SDE", "https://git-scm.com/docs/git-fast-export"),
        ],
    },
    {
        "num": "5.11",
        "title": "Emergency Survival: Scary Git Errors & Incident Runbooks",
        "desc": "Fixing non-fast-forward rejections, rescuing detached HEAD experiments, resolving unrelated histories, escaping Vim/runaway rebases, and recovering from reset --hard, corrupted indices, or bloated repos.",
        "concepts": [
            ("5.11.1", "Error Survival: [rejected] non-fast-forward (fetch first) & Divergent Branches",
             "Why Git rejects pushes when remote history advanced, why blind --force destroys teammate commits, and resolving cleanly via git pull --rebase or fetch + merge.",
             "https://www.youtube.com/watch?v=6O13IuACCxE", "00:00", "Tech Pulse Labs", "Git_Tutorial/index.html#appendix-errors-and-scary-messages"),
            ("5.11.2", "Error Survival: You are in 'detached HEAD' state & Saving Orphaned Commits",
             "Understanding why HEAD points directly to a commit hash instead of a branch ref, saving experimental commits via git switch -c rescue-branch, and returning safely to main.",
             "https://www.youtube.com/watch?v=C9BcYYMhTOo", "00:00", "Cloud Explainers", "Git_Tutorial/index.html#the-git-log-and-head"),
            ("5.11.3", "Error Survival: fatal: refusing to merge unrelated histories",
             "Diagnosing disjoint root-commit DAGs when combining separately initialized repos (e.g., GitHub README init + local repo) and stitching safely with --allow-unrelated-histories.",
             "https://www.youtube.com/watch?v=9PGvN6k7xxE", "00:00", "An Ordinary Chinese Dad", "Git_Tutorial/index.html#appendix-errors-and-scary-messages"),
            ("5.11.4", "Emergency Exit: Escaping Vim/Nano & Aborting Hazardous Git Operations",
             "Beej's survival guide to exiting default terminal editors during commit/rebase edits (:wq, :q!, Ctrl+X) and safely aborting broken merges (merge --abort) or rebases (rebase --abort).",
             "https://www.youtube.com/watch?v=ggSyF1SVFr4", "00:00", "tutoriaLinux", "Git_Tutorial/index.html#editor-get-out"),
            ("5.11.5", "Production Git Runbooks: Reset --hard Recovery, Corrupted .git/index & Bloat Shrinking",
             "Rescuing staged files after accidental reset --hard via fsck --unreachable blobs, rebuilding a corrupted .git/index cleanly, and shrinking bloated repos with git-sizer + filter-repo + gc.",
             "https://www.youtube.com/watch?v=wKYhttIktbw", "00:00", "vlogize", "https://git-scm.com/docs/git-gc"),
        ],
    },
]

GIT_RESOURCES_HTML = '''  <div class="resources-section">
    <div class="head" onclick="this.parentElement.classList.toggle('open')">
      <h4>📚 Learn this domain</h4>
      <div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
    </div>
    <div class="resources-body">
      <div class="res-grid">
        <a class="res-link" href="Git_Tutorial/index.html" target="_blank" rel="noopener"><span class="res-icon">📘</span><span class="res-title">Beej's Quick Guide to Git (38-Ch Offline Tutorial)</span><span class="res-source">Learning Hub</span></a>
        <a class="res-link" href="https://git-scm.com/book/en/v2" target="_blank" rel="noopener"><span class="res-icon">📖</span><span class="res-title">Pro Git Book (2nd Edition, Official)</span><span class="res-source">Git SCM</span></a>
        <a class="res-link" href="https://docs.github.com/en/actions" target="_blank" rel="noopener"><span class="res-icon">⚙️</span><span class="res-title">GitHub Actions &amp; Security Documentation</span><span class="res-source">GitHub Docs</span></a>
        <a class="res-link" href="https://ohshitgit.com/" target="_blank" rel="noopener"><span class="res-icon">🛟</span><span class="res-title">Oh Shit, Git!?! — Emergency Recovery Guide</span><span class="res-source">Oh Shit, Git</span></a>
        <a class="res-link" href="https://learngitbranching.js.org/" target="_blank" rel="noopener"><span class="res-icon">🌿</span><span class="res-title">Learn Git Branching (Interactive Visual Sandbox)</span><span class="res-source">Interactive</span></a>
        <a class="res-link" href="https://github.com/newren/git-filter-repo" target="_blank" rel="noopener"><span class="res-icon">🧹</span><span class="res-title">git-filter-repo History Rewriting Tool</span><span class="res-source">GitHub</span></a>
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

            doc_label = "📖Beej's Guide" if docurl.startswith("Git_Tutorial/") else "🌐Doc"
            doc_title = "Beej's Guide Reference" if docurl.startswith("Git_Tutorial/") else "Official Documentation"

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
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="{doc_title}">{doc_label}</a>'
                f'</div>'
            )
            out.append('      </li>')

        out.append('    </ol>')
        out.append('  </div>')
    return '\n'.join(out)


def build_section_5(standalone=False):
    subs_html = render_subsections_html(GIT_SUBSECTIONS)
    focus_right = ""
    if not standalone:
        focus_right = '''<div class="focus-bar-right">
<button class="focus-btn" onclick="navigateDomain(-1)" type="button">← Prev Domain</button>
<button class="focus-btn view-all-btn" onclick="switchDomain('all')" type="button">🌐 View All (16)</button>
<button class="focus-btn" onclick="navigateDomain(1)" type="button">Next Domain →</button>
<a class="focus-btn" href="Git_Tutorial/index.html" style="background:var(--accent);color:#fff">📘 Git Tutorial (38 Ch) ↗</a>
<a class="focus-btn masterclass-btn" href="tech_git.html">Dedicated Masterclass ↗</a>
</div>
'''
    return f'''<section class="section domain-section" data-domain="git" id="section-5" style="--section-color:hsl(12, 80%, 50%)">
<div id="git"></div>
<div class="domain-focus-bar">
<div class="focus-bar-left">
<span class="focus-bar-pill">Domain 5 of 16</span>
<span class="focus-bar-title">Git &amp; GitHub Architecture</span>
<span class="focus-bar-stats">55 concepts &bull; 11 subsections</span>
</div>
{focus_right}</div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(12, 85%, 45%), hsl(32, 75%, 35%))">
<div class="num">5</div>
<div class="info">
<div class="label">Section 5 of 16</div>
<h2>5. Git &amp; GitHub Architecture</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="5">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="5"></div></div>
</div>
</div>
<div class="section-desc">
    <div class="tagline">End-to-end Git Internals &amp; GitHub Engineering: object DB (blobs/trees/commits/tags), Three Trees &amp; diff algorithms, zdiff3 &amp; rerere conflict engineering, interactive rebase &amp; git filter-repo, reflog/reset/revert/bisect/pickaxe, worktrees/submodules/sparse-checkout/packfiles, hooks/SSH commit signing/Git LFS/.gitattributes, refspecs/bundles, Merge Queues/Rulesets/CODEOWNERS, GitHub Actions OIDC/ARC/security hardening, and emergency recovery runbooks.</div>
    <div class="row"><b>Core Focus:</b> Content-addressable DAG internals, safe history rewriting (--force-with-lease), reflog/bisect disaster recovery, monorepo partial clones &amp; worktrees, GitHub Rulesets &amp; OIDC Actions, and supply-chain SLSA/secret scanning.</div>
    <div class="row"><b>Production Trade-offs:</b> Linear rebase history vs merge-commit provenance, Git submodules vs monorepo sparse-checkout, Git LFS pointers vs external artifact stores, and hosted vs ARC Kubernetes self-hosted runners.</div>
  </div>
{GIT_RESOURCES_HTML}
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


def update_tech_git():
    p = os.path.join(ROOT, 'tech_git.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    if '<body data-site="cloud">' not in html:
        html = html.replace('<body>', '<body data-site="cloud">', 1)

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">DevOps &amp; Version Control &middot; Masterclass 02 &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Deep-dive into Git &amp; GitHub architecture: object DB (blobs/trees/commits), Three Trees &amp; diffs, zdiff3/rerere merges, interactive rebase &amp; filter-repo, reflog/bisect forensics, worktrees/sparse-checkout/packfiles, hooks/SSH signing/LFS, refspecs/bundles, Merge Queues/Rulesets/CODEOWNERS, GitHub Actions OIDC/ARC/security, and emergency recovery runbooks.</p>',
        html,
        count=1
    )

    # Clean up any stray button block between </p></div> of .hero and .beej-banner / .stats
    html = re.sub(
        r'(<h1>Git &amp; GitHub Architecture Masterclass</h1>\s*<p class="subtitle">[^<]+</p>\s*</div>)[\s\S]*?(?=\s*(?:<!-- Beej|<div class="beej-banner"|<div class="stats">))',
        r'\1',
        html,
        count=1
    )
    html = re.sub(
        r'(<h1>Git & GitHub Architecture Masterclass</h1>\s*<p class="subtitle">[^<]+</p>\s*</div>)[\s\S]*?(?=\s*(?:<!-- Beej|<div class="beej-banner"|<div class="stats">))',
        r'\1',
        html,
        count=1
    )

    beej_banner = """  <!-- Beej's Guide Recommended Reading Banner -->
  <div class="beej-banner" style="background:var(--surface);border:1px solid var(--border);border-left:4px solid #f97316;border-radius:10px;padding:14px 18px;margin:20px 0 24px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;box-shadow:var(--shadow)">
    <div style="display:flex;align-items:center;gap:12px">
      <span style="font-size:24px">📖</span>
      <div>
        <div style="font-weight:700;font-size:14px;color:var(--text)">Primary Recommended Reading: Beej's Guide to Git (Unabridged 38-Chapter Tutorial)</div>
        <div style="font-size:12px;color:var(--muted)">Read Brian "Beej" Hall's complete split-pane offline book covering staging, fast-forward merges, reflog resurrection, and worktrees.</div>
      </div>
    </div>
    <div style="display:flex;gap:8px">
      <a href="Git_Tutorial/index.html" target="_blank" style="padding:6px 14px;font-size:12.5px;font-weight:700;background:var(--accent);color:#fff;border-radius:6px;text-decoration:none">Open Git Tutorial (38 Ch) ↗</a>
      <a href="https://beej.us/guide/bggit/html/split/index.html" target="_blank" rel="noopener noreferrer" style="padding:6px 14px;font-size:12.5px;font-weight:600;background:var(--surface-2);color:var(--text);border:1px solid var(--border);border-radius:6px;text-decoration:none">Original Web ↗</a>
    </div>
  </div>"""

    html = re.sub(
        r'\s*<!-- Beej\'s Guide Recommended Reading Banner -->\s*<div class="beej-banner"[\s\S]*?(?=<div class="stats">)',
        '\n\n',
        html
    )
    html = html.replace('\n  <div class="stats">', f'\n{beej_banner}\n\n  <div class="stats">', 1)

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

    sec5_match = re.search(r'<section class="section domain-section"[^>]*id="section-5"[\s\S]*?</section>', html)
    if not sec5_match:
        raise ValueError("Could not find section-5 in tech_git.html")
    html = html[:sec5_match.start()] + build_section_5(standalone=True) + html[sec5_match.end():]

    html = re.sub(
        r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>\s*(?=</div>\s*<script>)',
        SISTER_GUIDES_HTML + '\n',
        html,
        count=1
    )
    html = wire_standalone_progress_and_theme(html)

    atomic_write(p, html)
    print("Saved tech_git.html successfully (11 subsections, 55 concepts)!")


def update_all_tech():
    p = os.path.join(ROOT, 'all_tech.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-git in domain deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-git"[\s\S]*?)(?=<div class="domain-card"|<div class="domain-crosslink-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-git in all_tech.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Git object DB &amp; Three Trees, zdiff3/rerere merges, interactive rebase &amp; filter-repo, reflog/bisect, worktrees/sparse-checkout/packfiles, SSH commit signing &amp; LFS, Merge Queues, GitHub Actions OIDC/ARC, SLSA/secret scanning &amp; recovery runbooks.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">Beej's Guide + GitHub Actions &amp; Security</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-git in all_tech.html")

    # 2. Update section-5 in all_tech.html
    sec5_match = re.search(r'<section class="section domain-section"[^>]*id="section-5"[\s\S]*?</section>', html)
    if not sec5_match:
        raise ValueError("Could not find section-5 in all_tech.html")
    html = html[:sec5_match.start()] + build_section_5(standalone=False) + html[sec5_match.end():]
    print("Updated section-5 in all_tech.html")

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
    update_tech_git()
    update_all_tech()
    print("Finished expanding Git & GitHub Version Control Architecture Masterclass!")
