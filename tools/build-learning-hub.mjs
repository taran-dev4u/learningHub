import fs from "node:fs";
import path from "node:path";
import { gapSections, resourceLibraries } from "./gap-content.mjs";
import { simpleHubHtml, redirectHtml } from "./hub-page.mjs";
import { aiInterviewPrepSections } from "./ai_interview_sections.mjs";
import {
  TARAN_PROFILE_ANCHOR,
  TARAN_TRANSCRIPT_SCRIPTS,
  TARAN_SECTION_OVERRIDES,
  taranProfileDeepDiveSection,
} from "./taran_interview_answers.mjs";
// build: generates hub pages, gap sections, resource libraries, and search index.

const root = process.cwd();
const VERIFIED_CONCEPT_LINKS = (() => {
  const p = path.join(root, "tools", "verified_concept_links.json");
  return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : {};
})();

const sourceDefs = [
  {
    key: "dsa",
    title: "DSA Ultimate Index",
    file: "DSA_Ultimate_Index.html",
    kind: "problem",
    label: "DSA",
    color: "#2f6fdd",
    storage: { done: "dsa_index_solved_v1", bookmark: "dsa_index_bookmark_v1" },
    summary: "Pattern-first LeetCode prep with company tags, lists, notes, and a 14-week plan.",
    relatedLinks: [["Open Deep DSA Tutorial", "DSA_Tutorial/index.html"]],
  },
  {
    key: "sd",
    title: "System Design",
    file: "system_design.html",
    kind: "concept",
    label: "Systems",
    color: "#d84f86",
    storage: { done: "hub_done_sd", bookmark: "hub_bm_sd" },
    summary: "Distributed systems, architecture patterns, reliability, security, and classic designs.",
    relatedLinks: [["Open System Design Tutorial", "System_Design_Tutorial/index.html"]],
  },
  {
    key: "cs",
    title: "CS Fundamentals",
    file: "cs_fundamentals.html",
    kind: "concept",
    label: "CS",
    color: "#15875f",
    storage: { done: "hub_done_cs", bookmark: "hub_bm_cs" },
    summary: "Operating systems, networking, databases, concurrency, security, and architecture.",
  },
  {
    key: "bh",
    title: "Behavioral and Leadership",
    file: "behavioral.html",
    kind: "concept",
    label: "Behavioral",
    color: "#c9692d",
    storage: { done: "hub_done_bh", bookmark: "hub_bm_bh" },
    summary: "STAR stories, leadership principles, question categories, and mock strategy.",
  },
  {
    key: "ai",
    title: "AI Engineering",
    file: "ai_engineering.html",
    kind: "concept",
    label: "AI",
    color: "#7b61d8",
    storage: { done: "hub_done_ai_source_v1", bookmark: "hub_bm_ai_source_v1" },
    summary: "Complete source curriculum: phases, manuals, code, labs, projects, certifications, paths, cheat sheets, and glossary.",
    relatedLinks: [["Open AI Engineering Tutorial", "AI_Engineering_Tutorial/index.html"]],
  },
  {
    key: "cloud",
    title: "Cloud & DevOps Engineering",
    file: "cloud_aws_azure.html",
    kind: "concept",
    label: "Cloud",
    color: "#0786a3",
    storage: { done: "hub_done_cloud", bookmark: "hub_bm_cloud" },
    summary: "Complete Cloud & DevOps roadmap: AWS, Azure, GCP, Linux, Git, Docker, Kubernetes, Terraform, CI/CD, Kafka, Spark, PostgreSQL, Redis, Java/Spring Boot, Python/FastAPI, API Design, Observability & SRE, TypeScript/React Web, and Security & Zero-Trust.",
    relatedLinks: [["Open Cloud & DevOps Tutorial", "Cloud_DevOps_Tutorial/index.html"]],
  },
  {
    key: "interview",
    title: "Interview Prep",
    file: "interview_prep.html",
    kind: "concept",
    label: "Interview",
    color: "#e04768",
    storage: { done: "hub_done_interview", bookmark: "hub_bm_interview" },
    summary: "Behavioral, HR, GenAI systems, AI agents, Forward Deployed Engineering (FDE), AI system design, and mock-answer practice.",
  },
];

const roadmap = [
  {
    phase: "Weeks 1-2",
    title: "Baseline and tooling",
    focus: "Git, CLI fluency, language syntax, Big-O, debugging, and test hygiene.",
    domains: ["DSA", "CS"],
  },
  {
    phase: "Weeks 3-8",
    title: "Core coding interviews",
    focus: "Arrays, strings, two pointers, sliding window, stacks, queues, trees, graphs, and recursion.",
    domains: ["DSA"],
  },
  {
    phase: "Weeks 9-11",
    title: "Advanced problem solving",
    focus: "Dynamic programming, heaps, binary search, tries, intervals, greedy, and graph variants.",
    domains: ["DSA", "CS"],
  },
  {
    phase: "Weeks 10-13",
    title: "Systems foundation",
    focus: "HTTP, DNS, load balancers, databases, caching, queues, sharding, consistency, and reliability.",
    domains: ["System Design", "CS"],
  },
  {
    phase: "Weeks 12-14",
    title: "Cloud and production",
    focus: "IAM, networking, storage, compute, serverless, observability, IaC, and deployment trade-offs.",
    domains: ["Cloud", "System Design"],
  },
  {
    phase: "Weeks 13-15",
    title: "Role specialization",
    focus: "AI engineering, RAG, agents, evals, MLOps, or deeper backend/frontend tracks based on target roles.",
    domains: ["AI", "Cloud"],
  },
  {
    phase: "Every week",
    title: "Behavioral and mocks",
    focus: "Prepare STAR stories, leadership examples, failure stories, conflict stories, and live mock interviews.",
    domains: ["Behavioral", "Interview"],
  },
];

const additions = [
  {
    area: "Web and frontend fundamentals",
    why: "Useful for full-stack roles and missing from the original folder as a dedicated track.",
    topics: ["HTML semantics", "CSS layout", "JavaScript runtime", "accessibility", "React fundamentals", "browser performance"],
    resources: [
      ["MDN Web Docs", "https://developer.mozilla.org/en-US/docs/Learn"],
      ["web.dev Learn", "https://web.dev/learn"],
      ["React Learn", "https://react.dev/learn"],
    ],
  },
  {
    area: "Backend API engineering",
    why: "Bridges DSA/system design with real implementation work.",
    topics: ["REST", "GraphQL", "auth sessions", "pagination", "idempotency", "validation", "testing APIs"],
    resources: [
      ["Microsoft REST API Guidelines", "https://github.com/microsoft/api-guidelines"],
      ["Google API Design Guide", "https://cloud.google.com/apis/design"],
      ["FastAPI Tutorial", "https://fastapi.tiangolo.com/tutorial/"],
    ],
  },
  {
    area: "Testing and quality",
    why: "Interviewers increasingly ask how you ship safely, not just how you code.",
    topics: ["unit tests", "integration tests", "contract tests", "test doubles", "CI", "observability-driven debugging"],
    resources: [
      ["Google Testing Blog", "https://testing.googleblog.com/"],
      ["Martin Fowler - Testing", "https://martinfowler.com/testing/"],
      ["Playwright Docs", "https://playwright.dev/docs/intro"],
    ],
  },
  {
    area: "Security and identity depth",
    why: "Security appears in system design, cloud, and backend interviews.",
    topics: ["OAuth2", "OIDC", "JWT", "CSRF", "XSS", "SSRF", "secrets", "threat modeling"],
    resources: [
      ["OWASP Top 10", "https://owasp.org/www-project-top-ten/"],
      ["OAuth 2.0 Simplified", "https://www.oauth.com/"],
      ["PortSwigger Web Security Academy", "https://portswigger.net/web-security"],
    ],
  },
  {
    area: "Portfolio projects",
    why: "A project converts the roadmap into something you can explain with ownership.",
    topics: ["one CRUD app", "one distributed feature", "one cloud deployment", "one AI/RAG feature", "one postmortem"],
    resources: [
      ["GitHub Skills", "https://skills.github.com/"],
      ["12 Factor App", "https://12factor.net/"],
      ["OpenTelemetry Docs", "https://opentelemetry.io/docs/"],
    ],
  },
];

const coverageBySource = {
  dsa: {
    title: "DSA Coverage Check",
    source: "NeetCode / Striver-style pattern coverage",
    notes: [
      "Keep the 609-problem pattern index as the primary practice map.",
      "Revisit duplicate placements intentionally; duplicated problems should teach multiple patterns.",
      "Prioritize core patterns before advanced/niche patterns unless a target company requires them.",
    ],
    topics: [
      "Pattern recognition drills",
      "Complexity trade-offs",
      "Edge-case checklist",
      "Mock interview communication",
      "Re-solving weak bookmarked problems",
    ],
    resources: [
      ["NeetCode Roadmap", "https://neetcode.io/roadmap"],
      ["Striver A2Z DSA Sheet", "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2/"],
      ["CP-Algorithms", "https://cp-algorithms.com/"],
    ],
  },
  sd: {
    title: "System Design Coverage Check",
    source: "roadmap.sh System Design + System Design Primer + GeeksforGeeks System Design Tutorial",
    auditLabel: "Reorganized coverage areas",
    notes: [
      "Make trade-offs explicit: consistency, latency, cost, availability, and operability.",
      "Use classic designs as integration practice, not memorized templates.",
      "Add security, observability, and failure-mode reasoning to every design.",
    ],
    topics: [
      "Capacity estimation",
      "HLD vs LLD boundaries",
      "Functional and non-functional requirements",
      "UML and HLD diagrams",
      "CDNs and edge caching",
      "Proxies and API gateways",
      "Testing and CI/CD",
      "Cost estimation",
      "Search systems",
      "Observability and SLOs",
      "Threat modeling",
    ],
    resources: [
      ["Local System Design Tutorial Hub", "System_Design_Tutorial/index.html"],
      ["roadmap.sh System Design", "https://roadmap.sh/system-design"],
      ["System Design Primer", "https://github.com/donnemartin/system-design-primer"],
      ["GeeksforGeeks System Design Tutorial", "https://www.geeksforgeeks.org/system-design/system-design-tutorial/"],
      ["Google SRE Book", "https://sre.google/sre-book/table-of-contents/"],
    ],
  },
  cs: {
    title: "CS Fundamentals Coverage Check",
    source: "roadmap.sh Computer Science + standard interview foundations",
    notes: [
      "Keep OS, networking, DB, concurrency, security, and architecture as the required core.",
      "Add compiler/runtime and distributed-systems prerequisites as review topics.",
      "Treat CS fundamentals as support for system design and debugging interviews.",
    ],
    topics: [
      "Compilers and interpreters",
      "Runtime and garbage collection",
      "Serialization formats",
      "Distributed systems basics",
      "Testing fundamentals",
      "Performance profiling",
    ],
    resources: [
      ["roadmap.sh Computer Science", "https://roadmap.sh/computer-science"],
      ["MIT 6.828 Operating Systems", "https://pdos.csail.mit.edu/6.828/"],
      ["Beej's Guide to Network Programming", "https://beej.us/guide/bgnet/"],
    ],
  },
  bh: {
    title: "Behavioral Coverage Check",
    source: "STAR interview prep + leadership story coverage",
    notes: [
      "Prepare reusable stories that can flex across companies and question wording.",
      "Every story should include stakes, action, measurable result, and reflection.",
      "Keep a short answer and a deeper version for each major story.",
    ],
    topics: [
      "Ambiguity",
      "Ownership",
      "Conflict",
      "Failure",
      "Mentoring",
      "Prioritization",
      "Customer impact",
      "Technical judgment",
    ],
    resources: [
      ["Amazon Leadership Principles", "https://www.amazon.jobs/content/en/our-workplace/leadership-principles"],
      ["Google Interview Prep", "https://www.google.com/about/careers/applications/interview-tips/"],
      ["STAR Method Guide", "https://www.themuse.com/advice/star-interview-method"],
    ],
  },
  ai: {
    title: "AI Engineering Coverage Check",
    source: "roadmap.sh AI Engineer + OpenAI Cookbook + production LLM practice",
    notes: [
      "Focus on building reliable AI systems with existing models before training from scratch.",
      "Pair every RAG/agent technique with evals, observability, and failure analysis.",
      "Track safety, cost, latency, and quality as production constraints.",
    ],
    topics: [
      "Structured outputs",
      "Function/tool calling",
      "RAG evaluation",
      "Agent reliability",
      "Prompt/version management",
      "LLM observability",
      "Safety and guardrails",
      "Cost and latency optimization",
    ],
    resources: [
      ["Local AI Engineering Tutorial Hub (542 Lessons)", "AI_Engineering_Tutorial/index.html"],
      ["AI Engineering from Scratch", "https://aiengineeringfromscratch.com/"],
      ["roadmap.sh AI Engineer", "https://roadmap.sh/ai-engineer"],
      ["OpenAI Cookbook", "https://cookbook.openai.com/"],
      ["Hugging Face NLP Course", "https://huggingface.co/learn/nlp-course"],
    ],
  },
  cloud: {
    title: "Cloud & DevOps Coverage Check",
    source: "roadmap.sh DevOps & Cloud Architect + CNCF + AWS & Azure Well-Architected Frameworks",
    notes: [
      "Keep cloud architecture, container orchestration, and distributed systems patterns top-of-mind.",
      "Add reliability, security, cost, and operational excellence to each infrastructure tier.",
      "Practice explaining architectural trade-offs: latency vs durability, consistency vs availability.",
    ],
    topics: [
      "AWS & Azure Multi-Cloud Architecture",
      "GCP Hierarchy & Distributed Services",
      "Linux Kernel Primitives & Diagnostics",
      "Git Architecture & Rebase Mechanics",
      "Docker Optimization & Security",
      "Kubernetes Scheduling, Ingress & Helm",
      "Terraform State Locking & Modular IaC",
      "CI/CD GitOps & Progressive Delivery",
      "Apache Kafka Partitions & KRaft Quorum",
      "Apache Spark Catalyst & Shuffle Tuning",
      "PostgreSQL MVCC, WAL & Index Tuning",
      "Redis Caching Topologies & Clustering",
      "Spring Boot Microservice Resiliency",
      "FastAPI Asyncio & SQLAlchemy 2.0",
      "Enterprise REST, gRPC & Rate Limiting",
    ],
    resources: [
      ["Local Cloud & DevOps Tutorial Hub (58 Lessons)", "Cloud_DevOps_Tutorial/index.html"],
      ["roadmap.sh DevOps", "https://roadmap.sh/devops"],
      ["CNCF Cloud Native Interactive Landscape", "https://landscape.cncf.io/"],
      ["AWS Well-Architected Framework", "https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html"],
      ["Azure Well-Architected Framework", "https://learn.microsoft.com/en-us/azure/well-architected/"],
      ["The Linux Foundation", "https://www.linuxfoundation.org/"],
    ],
  },
  interview: {
    title: "Interview Prep Coverage Check",
    source: "behavioral, HR, recruiter, GenAI systems, AI agents, FDE, and system design practice",
    notes: [
      "Practice the structure first, then personalize every answer with your own project evidence.",
      "Keep each answer readable as a 60-90 second transcript and expandable into a deeper story.",
      "Use the transcript runner for pacing, clarity, and word-by-word rehearsal.",
      "Master the elite Q&A structure: TL;DR, Core Mechanism, Trade-offs & Failure Modes, and Production Metrics.",
    ],
    topics: [
      "STAR, CARL, SOAR, PREP, and PEEL answer methods",
      "Tell me about yourself",
      "Strengths and weaknesses",
      "Conflict and failure",
      "Ambiguity and ownership",
      "Salary and offer conversations",
      "Questions to ask the interviewer",
      "Mock interview scorecard",
      "Generative AI & LLM Systems (KV cache, PagedAttention, speculative decoding, DPO, RoPE)",
      "AI Agents & Autonomous Tool Calling (ReAct, constrained decoding, memory, sandboxing)",
      "Forward Deployed Engineering (air-gapped enclaves, PrivateLink, document RBAC, dirty ETL)",
      "AI System Design (real-time copilot, multimodal search, 3-tier caching, continuous evals)",
    ],
    resources: [
      ["Google Interview Tips", "https://www.google.com/about/careers/applications/interview-tips/"],
      ["Indeed Common Interview Questions", "https://www.indeed.com/career-advice/interviewing/top-interview-questions-and-answers"],
      ["MIT CAPD Behavioral Interviews", "https://www.techinterviewhandbook.org/behavioral-interview/"],
      ["vLLM Architecture & PagedAttention", "https://docs.vllm.ai/en/latest/"],
      ["OpenAI Function Calling Guide", "https://platform.openai.com/docs/guides/function-calling"],
      ["Palantir Forward Deployed Engineering", "https://www.palantir.com/careers/forward-deployed/"],
    ],
  },
};

const gfgSystemDesignOutline = [
  {
    group: "Basics and Requirements",
    status: "Strengthen",
    topics: [
      "System design introduction",
      "High-level design vs low-level design",
      "Functional requirements",
      "Non-functional requirements",
      "Requirements gathering",
      "System life cycle / SDLC",
      "System analysis vs system design",
      "Core terminology and objectives",
    ],
  },
  {
    group: "High-Level Design",
    status: "Covered plus diagrams",
    topics: [
      "HLD components and interactions",
      "HLD diagrams",
      "Activity diagrams",
      "Monolithic architecture",
      "Microservices architecture",
      "Event-driven architecture",
      "Serverless architecture",
      "Stateful vs stateless systems",
      "Pub/Sub architecture",
    ],
  },
  {
    group: "Scalability and Capacity",
    status: "Covered",
    topics: [
      "Horizontal scaling",
      "Vertical scaling",
      "Choosing a scaling approach",
      "Scalability bottlenecks",
      "Highly scalable system design",
      "Capacity estimation",
    ],
  },
  {
    group: "Databases and Storage",
    status: "Covered",
    topics: [
      "Database design",
      "SQL vs NoSQL selection",
      "File vs database storage",
      "Block storage",
      "Object storage",
      "File storage",
      "Database replication",
      "Replication types",
      "Database sharding",
      "Data partitioning",
      "Normalization",
      "Denormalization",
      "SQL query optimization",
      "Redis",
    ],
  },
  {
    group: "Reliability Qualities",
    status: "Covered",
    topics: [
      "Availability",
      "High availability",
      "Consistency",
      "Consistency patterns",
      "CAP theorem",
      "Reliability",
      "Fault tolerance",
      "Maintainability",
    ],
  },
  {
    group: "Traffic and Performance",
    status: "Covered",
    topics: [
      "Load balancers",
      "Load balancer types",
      "Load balancing algorithms",
      "Concurrency and parallelism",
      "Stateful vs stateless load balancing",
      "Load balancing vs failover",
      "Consistent hashing",
      "Latency and throughput",
      "Caching",
      "Distributed cache",
      "Cache eviction policies",
      "Cold and warm cache",
      "Edge caching",
      "CDN vs edge server",
    ],
  },
  {
    group: "Communication and Integration",
    status: "Covered",
    topics: [
      "API gateway",
      "Message queues",
      "Rate limiting",
      "Rate limiting algorithms",
      "Communication protocols",
      "DNS",
      "DNS caching",
      "TTL",
      "CDN",
      "Proxies",
      "Forward proxy vs reverse proxy",
      "Web server vs application server",
      "Short polling",
      "Long polling",
      "WebSockets",
    ],
  },
  {
    group: "Event-Driven Systems",
    status: "Covered",
    topics: [
      "Event sourcing",
      "Event sourcing vs event streaming",
      "Event-driven APIs",
      "Event-driven error handling",
      "State restore after message-driven failure",
      "Cloud-native event-driven patterns",
      "Request-driven vs event-driven microservices",
      "Message-driven vs event-driven architecture",
    ],
  },
  {
    group: "Testing and Delivery",
    status: "Add",
    topics: [
      "Unit testing",
      "Integration testing",
      "Load testing",
      "Stress testing",
      "CI/CD pipelines",
      "Release safety checks",
    ],
  },
  {
    group: "Security and Recovery",
    status: "Strengthen",
    topics: [
      "Security measures",
      "Authentication",
      "Authorization",
      "SSL/TLS",
      "Secure SDLC",
      "Data backup",
      "Disaster recovery",
      "Secure distributed communication",
    ],
  },
  {
    group: "Distributed Systems",
    status: "Covered",
    topics: [
      "Distributed system introduction",
      "Consensus algorithms",
      "Distributed tracing",
      "Distributed design issues",
      "Secure communication in distributed systems",
    ],
  },
  {
    group: "Cost and Optimization",
    status: "Add",
    topics: [
      "Software cost estimation",
      "Performance optimization techniques",
      "Cost vs performance trade-offs",
    ],
  },
  {
    group: "Low-Level Design",
    status: "Add",
    topics: [
      "OOP concepts",
      "OOAD",
      "Modularity and interfaces",
      "HLD vs LLD differences",
      "SOLID",
      "DRY",
      "KISS",
      "YAGNI",
      "UML diagrams",
      "Creational design patterns",
      "Structural design patterns",
      "Behavioral design patterns",
    ],
  },
  {
    group: "Interview Practice",
    status: "Strengthen",
    topics: [
      "Cracking the system design round",
      "LLD interview approach",
      "Common system design concepts",
      "Object-oriented design interview steps",
      "Common design interview questions",
      "Design Dropbox / Google Drive",
      "Design Twitter / X",
      "Design Netflix / YouTube",
      "Design Uber / rideshare",
      "Design BookMyShow / ticketing",
      "Design Facebook Messenger / chat",
    ],
  },
];

const gfgSystemDesignPriorityGaps = [
  "HLD vs LLD distinction and when to switch levels",
  "Functional vs non-functional requirement checklist",
  "System life cycle / SDLC and requirements gathering",
  "HLD diagrams, activity diagrams, and UML diagram practice",
  "LLD foundations: OOP, OOAD, interfaces, SOLID, DRY, KISS, YAGNI",
  "Testing and delivery: unit, integration, load, stress, CI/CD",
  "Cost estimation and cost-vs-performance trade-offs",
  "Backup and disaster recovery planning",
  "Ticket booking / BookMyShow and Messenger-style design prompts",
];

const gfgSystemDesignResources = [
  ["GFG System Design Tutorial", "https://www.geeksforgeeks.org/system-design/system-design-tutorial/"],
  ["GFG HLD", "https://www.geeksforgeeks.org/system-design/what-is-high-level-design-learn-system-design/"],
  ["GFG LLD", "https://www.geeksforgeeks.org/system-design/what-is-low-level-design-or-lld-learn-system-design/"],
  ["GFG Functional vs Non-Functional Requirements", "https://www.geeksforgeeks.org/software-engineering/functional-vs-non-functional-requirements/"],
  ["GFG UML Diagrams", "https://www.geeksforgeeks.org/system-design/unified-modeling-language-uml-introduction/"],
  ["GFG System Design Interview Guide", "https://www.geeksforgeeks.org/interview-experiences/how-to-crack-system-design-round-in-interviews/"],
];

const gfgSystemDesignLinks = [
  ["System Design Tutorial", "https://www.geeksforgeeks.org/system-design/system-design-tutorial/"],
  ["HLD", "https://www.geeksforgeeks.org/system-design/what-is-high-level-design-learn-system-design/"],
  ["LLD", "https://www.geeksforgeeks.org/system-design/what-is-low-level-design-or-lld-learn-system-design/"],
  ["Functional and Non Functional", "https://www.geeksforgeeks.org/software-engineering/functional-vs-non-functional-requirements/"],
  ["Life Cycle", "https://www.geeksforgeeks.org/system-design/system-design-life-cycle-phases-models-and-use-cases/"],
  ["Design Patterns", "https://www.geeksforgeeks.org/system-design/software-design-patterns/"],
  ["UML Diagrams", "https://www.geeksforgeeks.org/system-design/unified-modeling-language-uml-introduction/"],
  ["System Design Interview Guide", "https://www.geeksforgeeks.org/interview-experiences/how-to-crack-system-design-round-in-interviews/"],
  ["Scalability", "https://www.geeksforgeeks.org/system-design/what-is-scalability/"],
  ["Databases", "https://www.geeksforgeeks.org/system-design/complete-reference-to-databases-in-designing-systems/"],
  ["Software Engineering", "https://www.geeksforgeeks.org/software-engineering/software-engineering/"],
  ["System Design Introduction - HLD & LLD", "https://www.geeksforgeeks.org/system-design/getting-started-with-system-design/"],
  ["High Level Design Diagram", "https://www.geeksforgeeks.org/system-design/how-to-draw-high-level-design-diagram/"],
  ["Monolithic Architecture", "https://www.geeksforgeeks.org/system-design/monolithic-architecture-system-design/"],
  ["Microservices", "https://www.geeksforgeeks.org/system-design/microservices/"],
  ["Monolithic Vs Microservices Architecture", "https://www.geeksforgeeks.org/software-engineering/monolithic-vs-microservices-architecture/"],
  ["Event-Driven Architecture", "https://www.geeksforgeeks.org/system-design/event-driven-architecture-system-design/"],
  ["Event-Driven Architecture in an E-commerce System", "https://www.geeksforgeeks.org/system-design/event-driven-architecture-in-an-e-commerce-system/"],
  ["Serverless Architecture", "https://www.geeksforgeeks.org/system-design/serverless-architectures/"],
  ["Stateless and Stateful Systems", "https://www.geeksforgeeks.org/system-design/stateless-and-stateful-systems-in-system-design/"],
  ["Stateful Vs Stateless Architecture", "https://www.geeksforgeeks.org/system-design/stateful-vs-stateless-architecture/"],
  ["Pub/Sub Architecture", "https://www.geeksforgeeks.org/system-design/what-is-pub-sub/"],
  ["Horizontal and Vertical Scaling", "https://www.geeksforgeeks.org/system-design/system-design-horizontal-and-vertical-scaling/"],
  ["Choosing the Right Scalability Approach", "https://www.geeksforgeeks.org/system-design/which-scalability-approach-is-right-for-our-application-system-design/"],
  ["Designing Highly Scalable Systems", "https://www.geeksforgeeks.org/system-design/guide-for-designing-highly-scalable-systems/"],
  ["Primary Scalability Bottlenecks", "https://www.geeksforgeeks.org/system-design/primary-bottlenecks-that-hurt-the-scalability-of-an-application-system-design/"],
  ["Types of Database", "https://www.geeksforgeeks.org/system-design/types-of-databases-in-system-design/"],
  ["Choosing a Database - SQL or NoSQL", "https://www.geeksforgeeks.org/system-design/which-database-to-choose-while-designing-a-system-sql-or-nosql/"],
  ["File and Database Storage Systems", "https://www.geeksforgeeks.org/system-design/file-and-database-storage-systems-in-system-design/"],
  ["Database Replication", "https://www.geeksforgeeks.org/system-design/database-replication-and-their-types-in-system-design/"],
  ["Types of Database Replication", "https://www.geeksforgeeks.org/system-design/types-of-database-replication-system-design/"],
  ["Database Sharding", "https://www.geeksforgeeks.org/system-design/database-sharding-a-system-design-concept/"],
  ["Data Partitioning", "https://www.geeksforgeeks.org/system-design/data-partitioning-techniques/"],
  ["Block, Object, and File Storage", "https://www.geeksforgeeks.org/system-design/block-object-and-file-storage-in-cloud-with-difference/"],
  ["Intro to Redis", "https://www.geeksforgeeks.org/system-design/introduction-to-redis-server/"],
  ["Availability", "https://www.geeksforgeeks.org/system-design/availability-in-system-design/"],
  ["High Availability", "https://www.geeksforgeeks.org/system-design/what-is-high-availability-in-system-design/"],
  ["Consistency", "https://www.geeksforgeeks.org/system-design/consistency-in-system-design/"],
  ["Consistency Patterns", "https://www.geeksforgeeks.org/system-design/consistency-patterns/"],
  ["CAP Theorem", "https://www.geeksforgeeks.org/system-design/cap-theorem-in-system-design/"],
  ["Reliability", "https://www.geeksforgeeks.org/system-design/reliability-in-system-design/"],
  ["Fault Tolerance", "https://www.geeksforgeeks.org/system-design/fault-tolerance-in-system-design/"],
  ["Maintainability", "https://www.geeksforgeeks.org/system-design/maintainability-in-system-design/"],
  ["Load Balancer", "https://www.geeksforgeeks.org/system-design/what-is-load-balancer-system-design/"],
  ["Types of Load Balancer", "https://www.geeksforgeeks.org/system-design/types-of-load-balancer/"],
  ["Load Balancing Algorithms", "https://www.geeksforgeeks.org/system-design/load-balancing-algorithms/"],
  ["Stateless Vs Stateful Load Balancing", "https://www.geeksforgeeks.org/system-design/stateless-vs-stateful-load-balancing/"],
  ["Load Balancing Vs Failover", "https://www.geeksforgeeks.org/system-design/load-balancing-vs-failover/"],
  ["Consistent Hashing", "https://www.geeksforgeeks.org/system-design/consistent-hashing/"],
  ["Latency and Throughput", "https://www.geeksforgeeks.org/system-design/latency-in-system-design/"],
  ["Caching", "https://www.geeksforgeeks.org/system-design/caching-system-design-concept-for-beginners/"],
  ["Distributed Cache", "https://www.geeksforgeeks.org/system-design/what-is-a-distributed-cache/"],
  ["Design Distributed Cache", "https://www.geeksforgeeks.org/system-design/design-distributed-cache-system-design/"],
  ["Edge Caching", "https://www.geeksforgeeks.org/system-design/edge-caching-system-design/"],
  ["CDN Vs Edge Server", "https://www.geeksforgeeks.org/system-design/cdn-vs-edge-server-system-design/"],
  ["Cache Eviction Policies", "https://www.geeksforgeeks.org/system-design/cache-eviction-policies-system-design/"],
  ["Cold and Warm Cache", "https://www.geeksforgeeks.org/system-design/cold-and-warm-cache-in-system-design/"],
  ["API Gateway", "https://www.geeksforgeeks.org/system-design/what-is-api-gateway-system-design/"],
  ["Message Queues", "https://www.geeksforgeeks.org/system-design/message-queues-system-design/"],
  ["Rate Limiting", "https://www.geeksforgeeks.org/system-design/rate-limiting-in-system-design/"],
  ["Rate Limiting Algorithm", "https://www.geeksforgeeks.org/system-design/rate-limiting-algorithms-system-design/"],
  ["Communication Protocols", "https://www.geeksforgeeks.org/system-design/communication-protocols-in-system-design/"],
  ["Content Delivery Network", "https://www.geeksforgeeks.org/system-design/what-is-content-delivery-networkcdn-in-system-design/"],
  ["Proxies", "https://www.geeksforgeeks.org/system-design/network-protocols-and-proxies-in-system-design/"],
  ["Forward Proxy vs Reverse Proxy", "https://www.geeksforgeeks.org/system-design/difference-between-forward-proxy-and-reverse-proxy/"],
  ["Web and Application Server", "https://www.geeksforgeeks.org/system-design/web-server-proxies-and-their-role-in-designing-systems/"],
  ["Event Sourcing Pattern", "https://www.geeksforgeeks.org/system-design/event-sourcing-pattern/"],
  ["Event Sourcing Vs Event Streaming", "https://www.geeksforgeeks.org/system-design/event-sourcing-vs-event-streaming-in-system-design/"],
  ["Event-Driven APIs", "https://www.geeksforgeeks.org/system-design/event-driven-apis-in-microservice-architectures/"],
  ["Event-Driven Error Handling", "https://www.geeksforgeeks.org/system-design/error-handling-in-event-driven-architecture/"],
  ["Restore State After Event Failure", "https://www.geeksforgeeks.org/system-design/how-to-restore-state-in-an-event-based-message-driven-microservice-architecture-on-failure-scenario/"],
  ["Cloud-Native Event Patterns", "https://www.geeksforgeeks.org/system-design/event-driven-architecture-patterns-in-cloud-native-applications/"],
  ["Request-driven Vs Event-driven Microservices", "https://www.geeksforgeeks.org/system-design/request-driven-vs-event-driven-microservices/"],
  ["Event-Driven Vs Microservices", "https://www.geeksforgeeks.org/system-design/event-driven-architecture-vs-microservices-architecture/"],
  ["Message-Driven Vs Event-Driven", "https://www.geeksforgeeks.org/system-design/message-driven-architecture-vs-event-driven-architecture/"],
  ["CI/CD Pipeline", "https://www.geeksforgeeks.org/system-design/cicd-pipeline-system-design/"],
  ["Security Measures", "https://www.geeksforgeeks.org/system-design/essential-security-measures-in-system-design/"],
  ["Distributed Tracing", "https://www.geeksforgeeks.org/system-design/distributed-tracing-system-design/"],
  ["Distributed System Design Issues", "https://www.geeksforgeeks.org/system-design/design-issues-of-distributed-system/"],
  ["Software Cost Estimation", "https://www.geeksforgeeks.org/software-engineering/software-cost-estimation/"],
  ["Performance Optimization Techniques", "https://www.geeksforgeeks.org/system-design/optimization-techniques-for-system-design/"],
  ["Cost Vs Performance", "https://www.geeksforgeeks.org/system-design/cost-vs-performance/"],
  ["OOP Concepts", "https://www.geeksforgeeks.org/system-design/object-oriented-programingoop-concepts-for-designing-sytems/"],
  ["Modularity and Interfaces", "https://www.geeksforgeeks.org/system-design/inroduction-to-modularity-and-interfaces-in-system-design/"],
  ["HLD vs LLD Difference", "https://www.geeksforgeeks.org/system-design/difference-between-high-level-design-and-low-level-design/"],
  ["SOLID Principles", "https://www.geeksforgeeks.org/system-design/solid-principle-in-programming-understand-with-real-life-examples/"],
  ["DRY Principle", "https://www.geeksforgeeks.org/software-engineering/dont-repeat-yourselfdry-in-software-development/"],
  ["KISS Principle", "https://www.geeksforgeeks.org/software-engineering/kiss-principle-in-software-development/"],
  ["YAGNI Principle", "https://www.geeksforgeeks.org/software-engineering/what-is-yagni-principle-you-arent-gonna-need-it/"],
  ["Common Design Interview Questions", "https://www.geeksforgeeks.org/system-design/most-commonly-asked-system-design-interview-problems-questions/"],
  ["Cracking System Design Round", "https://www.geeksforgeeks.org/system-design/how-to-crack-system-design-round-in-interviews/"],
  ["Low-Level Design Interview Tips", "https://www.geeksforgeeks.org/system-design/5-tips-to-crack-low-level-system-design-interviews/"],
  ["Common System Design Concepts", "https://www.geeksforgeeks.org/system-design/5-common-system-design-concepts-for-interview-preparation/"],
  ["Object-Oriented Design Interview Steps", "https://www.geeksforgeeks.org/interview-experiences/steps-to-approach-object-oriented-design-questions-in-interview/"],
  ["Components", "https://www.geeksforgeeks.org/system-design/what-are-the-components-of-system-design/"],
  ["Goals and Objectives", "https://www.geeksforgeeks.org/system-design/goals-and-objectives-of-system-design/"],
  ["Importance of System Design", "https://www.geeksforgeeks.org/system-design/why-is-it-important-to-learn-system-design/"],
  ["Key Concepts and Terminologies", "https://www.geeksforgeeks.org/system-design/important-key-concepts-and-terminologies-learn-system-design/"],
  ["Advantages", "https://www.geeksforgeeks.org/system-design/advantages-of-system-design/"],
  ["Monolithic vs Distributed Systems", "https://www.geeksforgeeks.org/system-design/analysis-of-monolithic-and-distributed-systems-learn-system-design/"],
  ["Requirements Gathering", "https://www.geeksforgeeks.org/system-design/what-is-requirements-gathering-process/"],
  ["System Analysis vs System Design", "https://www.geeksforgeeks.org/system-design/system-analysis-vs-system-design/"],
  ["Capacity Estimation", "https://www.geeksforgeeks.org/system-design/capacity-estimation-in-systems-design/"],
  ["Answering System Design Problems", "https://www.geeksforgeeks.org/system-design/how-to-answer-a-system-design-interview-problem/"],
  ["Activity Diagrams", "https://www.geeksforgeeks.org/system-design/unified-modeling-language-uml-activity-diagrams/"],
  ["Authentication vs Authorization", "https://www.geeksforgeeks.org/system-design/difference-between-authentication-and-authorization-in-lld-system-design/"],
  ["OOAD", "https://www.geeksforgeeks.org/software-engineering/object-oriented-analysis-and-design/"],
  ["DSA for System Design", "https://www.geeksforgeeks.org/system-design/data-structures-and-algorithms-for-system-design/"],
  ["Containerization Architecture", "https://www.geeksforgeeks.org/system-design/containerization-architecture-in-system-design/"],
  ["Prepare for LLD Interviews", "https://www.geeksforgeeks.org/system-design/how-to-prepare-for-low-level-design-interviews/"],
  ["Creational Design Patterns", "https://www.geeksforgeeks.org/system-design/creational-design-pattern/"],
  ["Structural Design Patterns", "https://www.geeksforgeeks.org/system-design/structural-design-patterns/"],
  ["Behavioral Design Patterns", "https://www.geeksforgeeks.org/system-design/behavioral-design-patterns/"],
  ["Design Patterns Cheat Sheet", "https://www.geeksforgeeks.org/system-design/design-patterns-cheat-sheet-when-to-use-which-design-pattern/"],
  ["Interview Q&A", "https://www.geeksforgeeks.org/system-design/top-10-system-design-interview-questions-and-answers/"],
];

const designGurusSystemDesignLinks = [
  ["Course home", "https://www.designgurus.io/course/grokking-the-system-design-interview"],
  ["What is a system design interview?", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/what-is-a-system-design-interview"],
  ["Functional vs non-functional requirements", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/functional-vs-nonfunctional-requirements"],
  ["Back-of-the-envelope estimations", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/what-are-backoftheenvelope-estimations"],
  ["System design basics", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/system-design-basics"],
  ["Distributed system characteristics", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/key-characteristics-of-distributed-systems"],
  ["Load balancing", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/load-balancing"],
  ["Load balancing algorithms", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/load-balancing-algorithms"],
  ["Caching", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/caching"],
  ["Data partitioning", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/data-partitioning"],
  ["Indexes", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/indexes"],
  ["Proxies", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/proxies"],
  ["Redundancy and replication", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/redundancy-and-replication"],
  ["SQL vs NoSQL", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/sql-vs-nosql"],
  ["CAP theorem", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/cap-theorem"],
  ["PACELC theorem", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/pacelc-theorem-new"],
  ["Consistent hashing", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/consistent-hashing-new"],
  ["Long polling vs WebSockets vs SSE", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/longpolling-vs-websockets-vs-serversent-events"],
  ["Bloom filters", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/bloom-filters"],
  ["Quorum", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/quorum-new"],
  ["Leader and follower", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/leader-and-follower-new"],
  ["Heartbeat", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/heartbeat-new"],
  ["Checksum", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/checksum-new"],
  ["Trade-offs", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/importance-of-discussing-tradeoffs"],
  ["Strong vs eventual consistency", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/strong-vs-eventual-consistency"],
  ["Latency vs throughput", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/latency-vs-throughput"],
  ["ACID vs BASE", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/acid-vs-base-properties-in-databases"],
  ["Read-through vs write-through cache", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/readthrough-vs-writethrough-cache"],
  ["Batch vs stream processing", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/batch-processing-vs-stream-processing"],
  ["Load balancer vs API gateway", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/load-balancer-vs-api-gateway"],
  ["Proxy vs reverse proxy", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/proxy-vs-reverse-proxy"],
  ["REST vs RPC", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/rest-vs-rpc"],
  ["Polling vs long polling vs webhooks", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/polling-vs-longpolling-vs-webhooks"],
  ["CDN vs direct serving", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/cdn-usage-vs-direct-server-serving"],
  ["Serverless vs server-based", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/serverless-architecture-vs-traditional-serverbased"],
  ["Stateful vs stateless architecture", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/stateful-vs-stateless-architecture"],
  ["Token bucket vs leaky bucket", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/token-bucket-vs-leaky-bucket"],
  ["Read-heavy vs write-heavy systems", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/read-heavy-vs-write-heavy-system"],
  ["Step-by-step interview guide", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/system-design-interviews-a-step-by-step-guide"],
  ["System design master template", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/system-design-master-template"],
  ["Design URL shortener", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-a-url-shortening-service-like-tinyurl"],
  ["Design Pastebin", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-pastebin"],
  ["Design Instagram", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-instagram"],
  ["Design Dropbox", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-dropbox"],
  ["Design Facebook Messenger", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-facebook-messenger"],
  ["Design Twitter", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-twitter"],
  ["Design YouTube or Netflix", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-youtube-or-netflix"],
  ["Design Typeahead", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-typeahead-suggestion"],
  ["Design API rate limiter", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-an-api-rate-limiter"],
  ["Design Twitter search", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-twitter-search"],
  ["Design web crawler", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-a-web-crawler"],
  ["Design Facebook newsfeed", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-facebooks-newsfeed"],
  ["Design Yelp / Nearby Friends", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-yelp-or-nearby-friends"],
  ["Design Uber backend", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-uber-backend"],
  ["Design Ticketmaster", "https://www.designgurus.io/course-play/grokking-the-system-design-interview/doc/designing-ticketmaster"],
];

const coreHldOutline = [
  "Foundations: 45-minute framework, estimation, CAP and consistency, availability and SLAs",
  "Networking and APIs: protocols, API design, gRPC, advanced API patterns, chat design",
  "Databases: SQL vs NoSQL, replication, sharding, indexing, storage, LSM trees, WAL",
  "Caching: cache strategy, cache failure modes, multi-layer caching, rate limiter and distributed cache designs",
  "Queues and async: queue fundamentals, delivery guarantees, idempotency, event-driven patterns, job scheduler design",
  "Scalability: consistent hashing, scaling reads vs writes, service architecture, feed design",
  "Coordination and transactions: consensus, locks, distributed transactions, Raft, gossip, quorum, stock exchange design",
  "Search, geo and aggregation: search, geospatial systems, real-time aggregation, Elasticsearch, maps and leaderboard designs",
];

const coreLldOutline = [
  "OOP foundations and class design",
  "Strategy and factory patterns",
  "State pattern and state machines",
  "Observer, decorator and behavioral patterns",
  "Concurrency patterns",
  "Machine coding and interview execution",
  "Foundational case studies",
  "Applied case studies",
];

const coreBehavioralPatterns = [
  [
    "STAR Method",
    [
      ["Situation Examples", "https://www.themuse.com/advice/star-interview-method"],
      ["Task Breakdown", "https://www.theforage.com/blog/interview-prep/star-method"],
      ["Action Planning", "https://www.techinterviewhandbook.org/behavioral-interview/#answering-behavioral-questions"],
      ["Result Measurement", "https://www.techinterviewhandbook.org/behavioral-interview/#the-star-format"],
    ],
  ],
  [
    "Conflict Resolution",
    [
      ["Identifying Issues", "https://www.atlassian.com/team-playbook/plays/working-agreements"],
      ["Stakeholder Management", "https://staffeng.com/guides/work-on-what-matters/"],
      ["Negotiation Tactics", "https://www.techinterviewhandbook.org/behavioral-interview/"],
      ["Resolution Follow-up", "https://www.atlassian.com/team-playbook/plays/retrospective"],
    ],
  ],
  [
    "Team Leadership",
    [
      ["Team Building", "https://rework.withgoogle.com/guides/understanding-team-effectiveness/"],
      ["Motivation Techniques", "https://www.amazon.jobs/content/en/our-workplace/leadership-principles"],
      ["Delegation Skills", "https://staffeng.com/guides/staff-archetypes/"],
      ["Performance Management", "https://larahogan.me/blog/feedback-equation/"],
    ],
  ],
  [
    "Project Management",
    [
      ["Planning & Scoping", "https://staffeng.com/guides/staff-archetypes/"],
      ["Risk Management", "https://aws.amazon.com/builders-library/automating-safe-hands-off-deployments/"],
      ["Timeline Management", "https://www.atlassian.com/work-management/project-management/critical-path-method"],
      ["Cross-functional Coordination", "https://svpg.com/the-product-team/"],
    ],
  ],
  [
    "Communication",
    [
      ["Stakeholder Communication", "https://staffeng.com/guides/staff-archetypes/"],
      ["Technical Explanation", "https://fs.blog/feynman-technique/"],
      ["Active Listening", "https://www.atlassian.com/team-playbook/plays/my-user-manual"],
      ["Feedback Delivery", "https://google.github.io/eng-practices/review/reviewer/"],
    ],
  ],
  [
    "Problem Solving",
    [
      ["Root Cause Analysis", "https://sre.google/sre-book/postmortem-culture/"],
      ["Creative Solutions", "https://www.allthingsdistributed.com/2023/11/the-frugal-architect.html"],
      ["Data-Driven Decisions", "https://netflixtechblog.com/what-is-an-a-b-test-b08064f2f45c"],
      ["Implementation Strategy", "https://martinfowler.com/articles/feature-toggles.html"],
    ],
  ],
  [
    "Adaptability",
    [
      ["Change Management", "https://martinfowler.com/articles/microservices.html#EvolutionaryDesign"],
      ["Learning Agility", "https://staffeng.com/guides/engineering-strategy/"],
      ["Resilience Building", "https://sre.google/sre-book/managing-incidents/"],
      ["Flexibility in Approach", "https://kentbeck.github.io/TestDesiderata/"],
    ],
  ],
  [
    "Cultural Fit",
    [
      ["Company Values Alignment", "https://www.amazon.jobs/content/en/our-workplace/leadership-principles"],
      ["Team Dynamics", "https://rework.withgoogle.com/guides/understanding-team-effectiveness/"],
      ["Work Style Preferences", "https://about.gitlab.com/handbook/values/"],
      ["Growth Mindset", "https://hbr.org/2016/01/what-having-a-growth-mindset-actually-means"],
    ],
  ],
];

const dataScienceFoundationsOutline = [
  "Business Analytics and Metrics",
  "Data Manipulation and Preprocessing",
  "Deep Learning Fundamentals",
  "Exploratory Data Analysis",
  "Feature Selection and Dimensionality Reduction",
  "Full Pattern Problem Practice",
  "Model Selection and Validation",
  "Natural Language Processing",
  "Statistics and Probability Fundamentals",
  "Supervised Learning - Classification",
  "Supervised Learning - Regression",
  "Time Series Analysis",
  "Unsupervised Learning",
];

const dataScienceDirectResources = [
  ["Kaggle Learn Python", "https://www.kaggle.com/learn/python"],
  ["Kaggle Learn Pandas", "https://www.kaggle.com/learn/pandas"],
  ["Kaggle Learn Data Visualization", "https://www.kaggle.com/learn/data-visualization"],
  ["Kaggle Intro to Machine Learning", "https://www.kaggle.com/learn/intro-to-machine-learning"],
  ["Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course"],
  ["scikit-learn User Guide", "https://scikit-learn.org/stable/user_guide.html"],
  ["TensorFlow Tutorials", "https://www.tensorflow.org/tutorials"],
  ["Hugging Face NLP Course", "https://huggingface.co/learn/nlp-course"],
];

const interviewPrepSections = [
  {
    title: "Answer Frameworks",
    tagline: "Reusable structures for clear, paced interview answers.",
    when: "Use this first so every answer has a beginning, middle, result, and reflection.",
    keyIdea: "Structure reduces anxiety. Pick the framework that fits the question, then fill it with evidence.",
    resources: [
      ["STAR Method Guide", "https://www.themuse.com/advice/star-interview-method"],
      ["MIT Behavioral Interviews", "https://www.techinterviewhandbook.org/behavioral-interview/"],
      ["Google Interview Tips", "https://www.google.com/about/careers/applications/interview-tips/"],
    ],
    subsections: [
      ["Behavioral Story Methods", "How to turn experience into concise stories.", [
        ["STAR method", "Situation (context & stakes), Task (your explicit role), Action (60% of time: decisions, trade-offs, technical steps), Result (quantified business impact). Default for FAANG behavioral."],
        ["CARL method", "Context (the setup), Action (what you owned), Result (measured outcome), Learning (reflection on what you would do differently and how it matured your engineering judgment)."],
        ["SOAR method", "Situation, Obstacle (the unexpected blocker or failure), Action (mitigation & recovery steps), Result. Best for adversity, conflict, and post-mortem questions."],
        ["PAR method", "Problem, Action, Result. High-density 60-second format ideal for initial recruiter screens and lightning-round behavioral checks."],
        ["Result plus reflection", "Always conclude with dual results: 1. Quantitative metric (e.g. -45% p99 latency, +$1.2M GMV); 2. Systemic learning instituted to prevent recurrence."],
      ]],
      ["Direct Answer Methods", "How to answer open-ended and opinion questions without rambling.", [
        ["PREP method", "Point (direct conclusion), Reason (the underlying architectural principle), Example (concrete production scenario), Point (reiterating the takeaway)."],
        ["PEEL method", "Point (claim), Evidence (data/metrics), Explanation (why the evidence supports the point), Link (connecting back to the broader problem)."],
        ["Headline first", "State your bottom-line conclusion in the first 10 seconds before providing background; prevents losing the interviewer's attention."],
        ["Signposting", "Outline the 2-3 parts of your answer up front ('I approached this through 3 phases: root cause profiling, canary mitigation, and systemic linting')."],
        ["Time-boxing", "Calibrate story duration strictly: 30s elevator summary, 90s standard response, 3min project deep-dive; stop and check in with the interviewer."],
      ]],
      ["Answer Quality Checklist", "The standard every saved answer should meet.", [
        ["Specificity", "Anchor answers with concrete technologies, system scale, exact constraints, and real architectural trade-offs."],
        ["Ownership", "Distinguish personal contributions ('I designed', 'I implemented', 'I proposed') from collective team accomplishments ('We decided')."],
        ["Measurable impact", "Quantify outcomes with hard numbers: latency (ms), throughput (QPS), infrastructure cost ($/month), availability nines, or developer velocity."],
        ["Trade-off clarity", "Explicitly articulate what was sacrificed (e.g. accepted eventual consistency to guarantee high availability under network partitions)."],
        ["Learning loop", "Demonstrate that failures produced permanent structural improvements (automated CI checks, runbooks, architectural guardrails)."],
      ]],
    ],
  },
  {
    title: "Personal Pitch and Resume Walkthrough",
    tagline: "Answers for opening questions, resume discussion, and motivation.",
    when: "Use these in recruiter screens, hiring manager screens, and the first few minutes of technical interviews.",
    keyIdea: "Your pitch should connect your past work, target role, and proof that you can do the job.",
    resources: [
      ["Indeed Interview Questions", "https://www.indeed.com/career-advice/interviewing/top-interview-questions-and-answers"],
      ["Harvard Resume and Interview Resources", "https://careerservices.fas.harvard.edu/resources/"],
      ["LinkedIn Interview Prep", "https://www.linkedin.com/interview-prep/"],
    ],
    subsections: [
      ["Opening Questions", "The first answers that set the tone.", [
        ["Tell me about yourself", "Present, Past, Future framework: Current focus and standout accomplishments (30s) -> career trajectory & technical foundation (30s) -> why this role matches your growth path (30s)."],
        ["Walk me through your resume", "Highlight inflection points, expanding architectural scope, technical milestones, and leadership growth rather than reading line-by-line job descriptions."],
        ["What are you looking for next", "Connect your career trajectory to larger system scale, deeper domain specialization, technical mentorship, and high-impact business ownership."],
        ["Why this company", "Three pillars: 1. Specific product challenges and engineering scale; 2. Alignment with company engineering culture; 3. How your specific expertise directly addresses their current bottlenecks."],
        ["Why this role", "Map your unique technical strengths (distributed systems, performance optimization, cloud infrastructure) directly to the specific requirements of the team."],
        ["What makes you a strong fit", "Provide 3 crisp evidence points: proven domain mastery, track record of delivering under high ambiguity, and demonstrated ability to mentor and multiply peers."],
      ]],
      ["Experience and Projects", "How to explain work without sounding vague.", [
        ["Most impactful project", "Detail the problem, constraints, your personal architectural choices, and the measurable business outcome (e.g. scaled to 50k RPS, saved $480k/yr)."],
        ["Most complex project", "Articulate complexity across 4 vectors: technical scale (millions of records), distributed concurrency, organizational cross-team dependencies, and tight timeline constraints."],
        ["Project you are proud of", "Choose a project demonstrating technical craftsmanship, deep curiosity, and going beyond minimum requirements to solve a systemic problem."],
        ["Project that failed", "Choose a real technical or estimation failure; own it completely without blaming others; highlight the blameless post-mortem and automated prevention mechanism."],
        ["Favorite technical decision", "Explain the evaluated alternatives (Option A vs Option B), the critical deciding constraint, and how the choice proved correct over a multi-year horizon."],
      ]],
      ["Self-Awareness Questions", "Questions that test honesty and maturity.", [
        ["Biggest strength", "Name a genuine strength (e.g. diving deep into system performance bottlenecks) backed by a concrete production victory and peer recognition."],
        ["Biggest weakness", "Pick a real technical or organizational weakness with an active, demonstrable system for continuous improvement (e.g. tendency to over-engineer MVP prototypes; counteracted by strict time-boxed RFC reviews)."],
        ["How do you learn new things", "Describe an empirical learning loop: reading official specs/papers, building disposable working prototypes, benchmarking edge cases, and authoring team documentation."],
        ["Where do you see yourself in five years", "Focus on technical mastery, architectural leadership across multiple teams, multiplying engineering talent, and driving major technology roadmaps."],
        ["What motivates you", "Tie motivation to customer impact, solving non-trivial distributed systems problems, building reliable software craft, and collaborating with high-performing peers."],
      ]],
    ],
  },
  {
    title: "Behavioral Story Bank",
    tagline: "The personal story themes most interview loops repeatedly test.",
    when: "Use these to prepare one strong story per theme, then reuse them across different question wording.",
    keyIdea: "A small set of strong, flexible stories beats memorizing hundreds of one-off answers.",
    resources: [
      ["Amazon Leadership Principles", "https://www.amazon.jobs/content/en/our-workplace/leadership-principles"],
      ["MIT Behavioral Interviews", "https://www.techinterviewhandbook.org/behavioral-interview/"],
      ["Yale Behavioral Interviewing", "https://www.techinterviewhandbook.org/behavioral-interview-questions/"],
    ],
    subsections: [
      ["Ownership and Impact", "Stories that show you take responsibility and move outcomes.", [
        ["Tell me about a time you owned a project end to end", "Lead through the full lifecycle: requirement scoping, RFC review, architecture design, parallel workstream tracking, canary rollout, and post-launch telemetry."],
        ["Tell me about a time you improved a process", "Identify an engineering drag (e.g. 45-minute manual releases), build an automated GitOps canary pipeline with automated rollback, and quantify velocity improvements."],
        ["Tell me about a time you went beyond your role", "Notice a critical blind spot outside your team's charter (e.g. data ingestion partition skew stalling ML models), step up to fix it, and establish monitoring alarms."],
        ["Tell me about a time you made a customer or user impact", "Translate customer friction (e.g. 22% auth abandonment on CLI) into technical overhaul (RFC 8628 Device Code flow), dropping drop-offs to under 1.5%."],
        ["Tell me about a time you delivered under pressure", "Maintain calm under tight deadlines by ruthlessly descoping non-essential P2 features, parallelizing frontend/backend mocks, and maintaining automated test rigor."],
      ]],
      ["Conflict and Communication", "Stories that show collaboration without defensiveness.", [
        ["Tell me about a conflict with a teammate", "Focus on depersonalizing the debate: conduct empirical benchmarks, analyze trade-offs against shared business goals, and align around data rather than seniority."],
        ["Tell me about a disagreement with your manager", "Disagree and commit: voice technical risks with data in private 1:1; propose low-risk fallback; once the decision is locked, execute with 100% commitment."],
        ["Tell me about a difficult stakeholder", "Align conflicting stakeholder incentives (e.g. Sales wanting instant features vs Security requiring audits) using an objective RICE scoring matrix and transparent phased delivery."],
        ["Tell me about feedback you received", "Receive critical feedback with humility (e.g. design docs too terse for junior engineers), demonstrate visible behavioral adaptation, and solicit follow-up feedback."],
        ["Tell me about giving difficult feedback", "Deliver timely, private, actionable feedback focusing on observable behaviors and business impacts rather than personal attributes, paired with a coaching path."],
      ]],
      ["Ambiguity, Failure, and Learning", "Stories that prove resilience and judgment.", [
        ["Tell me about a time requirements were unclear", "Structure chaos: decompose vague asks into concrete user personas, document core assumptions in an RFC, define explicit MVP boundaries, and establish feedback checkpoints."],
        ["Tell me about a failure", "Own a real technical mistake (e.g. overlooked database lock during migration); detail the immediate incident response, transparent stakeholder communication, and automated CI lock linting."],
        ["Tell me about a mistake in production", "Explain detection via metrics, immediate mitigation (traffic shedding/rollback), authoring a blameless post-mortem, and adding automated contract tests."],
        ["Tell me about learning a new technology quickly", "Demonstrate rapid technical immersion: self-taught eBPF over a weekend to isolate Linux CFS scheduler throttling, eliminating a persistent 40ms latency regression."],
        ["Tell me about a time you had to change direction", "Pivot gracefully when production telemetry or customer data disconfirms initial hypotheses; explain why staying attached to sunk costs hurts the business."],
      ]],
      ["Leadership and Mentoring", "Stories that show influence without relying on title.", [
        ["Tell me about leading without authority", "Influence cross-functional peers through clear technical design docs, proof-of-concept prototypes, empathetic listening, and shared ownership."],
        ["Tell me about mentoring someone", "Coach a struggling junior engineer through structured 1:1 whiteboarding, teach trade-off evaluation, delegate a meaty service project, and support their promotion to SDE-2."],
        ["Tell me about raising team standards", "Institute practical engineering hygiene: automated test coverage gates (minimum 80%), flaky test quarantine bots, and standardized RFC design templates."],
        ["Tell me about prioritizing competing work", "Evaluate competing sprint demands using an impact-effort matrix; make technical trade-offs visible to product leadership to prevent developer burnout."],
        ["Tell me about creating alignment", "Bridge conflicting architectural views across multiple teams by organizing a focused design review, compiling a side-by-side trade-off matrix, and driving decisive consensus."],
      ]],
    ],
  },
  {
    title: "HR and Recruiter Questions",
    tagline: "Common screening questions, logistics, negotiation, and professionalism.",
    when: "Use this before recruiter calls and final HR rounds.",
    keyIdea: "Be honest, calm, and concise. Do not over-explain sensitive topics.",
    resources: [
      ["Indeed HR Interview Questions", "https://www.indeed.com/career-advice/interviewing/hr-interview-questions"],
      ["HBR Negotiating Job Offers", "https://hbr.org/2014/04/15-rules-for-negotiating-a-job-offer"],
      ["Levels.fyi Salary Negotiation Guide", "https://www.levels.fyi/blog/salary-negotiation.html"],
    ],
    subsections: [
      ["Recruiter Screen Basics", "Questions that determine fit, timing, and communication quality.", [
        ["Why are you leaving your current role", "Frame positively around running TOWARDS greater challenges: seeking larger scale, deeper technical problems, and broader architectural ownership."],
        ["Why do you want to join us", "Demonstrate specific knowledge of their engineering challenges, recent product launches, and how your technical background directly helps solve their current bottlenecks."],
        ["What is your notice period", "State your contractual notice period directly, mention any accrued leave flexibility, and emphasize committing to a clean, professional handover."],
        ["Are you interviewing elsewhere", "Be transparent: state that you are actively exploring a select few high-caliber opportunities and are currently in intermediate/onsite interview stages."],
        ["What is your availability", "Provide clear, specific time windows and timezones for technical interviews; confirm your target start date window."],
        ["Do you need sponsorship", "Answer clearly and accurately regarding work authorization status and any future visa sponsorship requirements."],
      ]],
      ["Compensation and Offer Questions", "How to stay professional when money comes up.", [
        ["What are your salary expectations", "Research market rates on Levels.fyi; request the approved salary range for the role first; if pressed, provide a well-researched, realistic band."],
        ["What is your current compensation", "Redirect focus professionally to target compensation based on market value, role scope, and expectations: 'I am looking for a package competitive with market rates for this level.'"],
        ["Do you have competing offers", "State status truthfully; leverage competing timelines respectfully to accelerate scheduling without using ultimatums or burning bridges."],
        ["What matters besides salary", "Highlight total compensation components: equity (RSUs/options), role scope, engineering culture, direct manager, learning trajectory, and work-life flexibility."],
        ["How would you evaluate an offer", "Evaluate using a multi-factor rubric: role scope and impact, team caliber, compensation trajectory, equity upside, and long-term career growth."],
      ]],
      ["Risk and Fit Questions", "Questions that test maturity and alignment.", [
        ["Why is there a gap in your resume", "Be honest, brief, and factual (caregiving, travel, dedicated full-time technical upskilling); pivot immediately to your current readiness and enthusiasm."],
        ["Have you ever been fired or laid off", "Address calmly and factually without defensiveness or bitterness; explain company restructuring/macro conditions, take ownership of any learnings, and emphasize subsequent achievements."],
        ["How do you handle stress", "Explain a proactive operating system: ruthlessly prioritizing P0 deliverables, transparent communication with stakeholders, taking short cognitive breaks, and maintaining regular exercise."],
        ["What work environment helps you perform best", "Describe high-trust, collaborative environments with clear ownership, psychological safety to debate technical ideas, and high standards of craft."],
        ["What would make you decline an offer", "Stay values-focused: lack of team alignment on engineering quality, absence of growth opportunities, or misaligned ethical standards."],
      ]],
    ],
  },
  {
    title: "Technical Communication",
    tagline: "How to explain technical work, trade-offs, and debugging under interview pressure.",
    when: "Use this in system design, coding debriefs, project deep dives, and hiring manager rounds.",
    keyIdea: "Interviewers evaluate how you think, not only what you know. Make your reasoning visible.",
    resources: [
      ["Google Technical Interview Prep", "https://www.google.com/about/careers/applications/interview-tips/"],
      ["System Design Primer", "https://github.com/donnemartin/system-design-primer"],
      ["Martin Fowler Technical Leadership", "https://martinfowler.com/articles/developer-effectiveness.html"],
    ],
    subsections: [
      ["Project Deep Dive Questions", "Explain technical depth with structure.", [
        ["Explain your architecture", "Structure top-down: start with user flow and ingress (CDN/API Gateway), then service breakdown and messaging, datastore selection, and caching/bottleneck mitigation."],
        ["What was the hardest technical problem", "State the unexpected technical anomaly, constraints, hypotheses tested, the root-cause diagnosis, and the permanent architectural resolution."],
        ["How did you measure success", "Provide quantitative pre-and-post metrics: throughput (QPS), latency percentiles (p50/p99), resource utilization, error budgets, and operational cost."],
        ["What would you redesign now", "Demonstrate mature hindsight: discuss earlier adoption of asynchronous event streams, investing in distributed tracing earlier, or decomposing large schemas earlier."],
        ["How did you test it", "Describe the complete testing pyramid: unit tests with mocking, integration tests with Docker/Testcontainers, load testing with k6/Locust, and canary verification."],
      ]],
      ["Trade-Off and Judgment Questions", "Show senior reasoning in simple language.", [
        ["Why did you choose this technology", "Name the evaluated alternatives (e.g. gRPC vs REST vs GraphQL), state the deciding constraint (serialization latency vs client flexibility), and justify the trade-off."],
        ["What did you optimize for", "State explicit priority ranking: Reliability > Security > Latency > Cost > Feature Velocity; explain why this ordering fit the business phase."],
        ["What broke at scale", "Describe the specific saturation bottleneck (e.g. database thread contention under 4x traffic), immediate mitigation (caching hot keys, shedding RPCs), and permanent sharding fix."],
        ["How do you handle incidents", "Five-step incident lifecycle: 1. Detect (alarms); 2. Mitigate (shed load/rollback); 3. Communicate (status page); 4. Root cause (thread dumps/logs); 5. Prevent (automated CI guards)."],
        ["How do you decide build vs buy", "Framework: Buy commodity capabilities (auth, billing, email, observability) to preserve focus; Build core differentiators (proprietary algorithms, business logic, core storage)."],
      ]],
      ["Coding Interview Communication", "What to say while solving.", [
        ["Restate the problem", "Repeat the problem in your own words, clarify input/output types, and walk through an example to confirm mutual understanding before typing any code."],
        ["Clarify edge cases", "Inquire proactively about nulls, empty inputs, single-element collections, duplicate values, negative numbers, integer overflow, and extreme scale constraints."],
        ["Explain brute force first", "State the naive brute force approach and its Big-O time/space complexity in 60 seconds; establish the baseline before optimizing."],
        ["Narrate the invariant", "Explain what condition remains true at each iteration of your loop or recursion, making your algorithmic logic transparent and easy for the interviewer to follow."],
        ["Close with complexity and tests", "Conclude by stating precise Big-O time and space complexity; manually trace your code through normal inputs and tricky boundary edge cases."],
      ]],
    ],
  },
  {
    title: "Transcript Practice Lab",
    tagline: "Read answers word by word, build pacing, and rehearse out loud.",
    when: "Use this after drafting an answer and before a mock interview.",
    keyIdea: "A strong answer sounds calm because it has rhythm. Practice with moving highlights until the structure feels natural.",
    resources: [
      ["Pramp Mock Interviews", "https://www.pramp.com/"],
      ["Interviewing.io", "https://interviewing.io/"],
      ["Exponent Interview Prep", "https://www.tryexponent.com/"],
    ],
    subsections: [
      ["Transcript Scripts", "Prepared scripts to read, personalize, and rehearse.", [
        ["Opening pitch transcript", "A 75-second structured answer for 'Tell me about yourself' connecting past experience, technical focus, and role fit."],
        ["Conflict story transcript", "A STAR script demonstrating calm technical disagreement, empirical benchmarking, and disagree-and-commit resolution."],
        ["Failure story transcript", "A CARL script owning a production testing oversight, immediate remediation, and instituting automated prevention."],
        ["Project deep dive transcript", "A 90-second technical walkthrough covering problem context, service architecture, key trade-offs, and quantified business impact."],
        ["Closing question transcript", "High-impact closing questions asking interviewers about team success metrics, current technical bottlenecks, and cultural expectations."],
      ]],
      ["Mock Interview Operating System", "How to run a complete prep session.", [
        ["Warm-up pass", "Read the prepared transcript out loud slowly, focusing on breath control, clear pronunciation, and eliminating verbal fillers ('um', 'like')."],
        ["Timed pass", "Rehearse the transcript against a 60-90 second timer to build intuitive pacing and time-budget awareness."],
        ["No-screen pass", "Deliver the answer from memory without looking at notes, verifying that core structural points and metrics remain intact."],
        ["Scorecard pass", "Self-evaluate against 4 objective criteria: Clarity of structure, Technical specificity, Ownership language ('I' vs 'we'), and Quantified impact."],
        ["Revision pass", "Cut unnecessary preamble, tighten technical explanations, and sharpen the opening sentence and closing takeaway."],
      ]],
    ],
  },
  {
    title: "Company Preparation Tracks",
    tagline: "Tailored interview blueprints for Amazon, Google, Meta, and Staff/Principal loops.",
    when: "Use these in the final 2-3 weeks before your onsite loop to align with company-specific evaluation rubrics.",
    keyIdea: "Each tech giant evaluates a distinct cultural and technical signature. Calibration to the company rubric is the differentiator.",
    resources: [
      ["Amazon Jobs: Leadership Principles", "https://www.amazon.jobs/content/en/our-workplace/leadership-principles"],
      ["Google Careers: How We Hire", "https://www.google.com/about/careers/applications/how-we-hire/"],
      ["Meta Careers: Interview Prep", "https://www.techinterviewhandbook.org/software-engineering-interview-guide/"],
      ["StaffEng: Staff Engineering Archetypes", "https://staffeng.com/guides/staff-archetypes/"],
    ],
    subsections: [
      ["Amazon Loop & Bar Raiser Track", "Excel in Amazon SDE loops and navigate Bar Raiser evaluation.", [
        ["Bar Raiser role & veto authority", "Independent calibrated interviewer ensuring the candidate raises the 50th percentile bar across all LPs; probes highest-risk signals and tests depth."],
        ["Two LPs per round mapping", "Amazon loops allocate 2 specific LPs per 60-minute round; pace responses: crisp Situation/Task (20%), heavy technical Action (60%), quantitative Result (20%)."],
        ["Working backwards & PR/FAQ method", "Customer Obsession framework: start with customer press release, customer FAQ, internal architectural FAQ before writing code."],
        ["Flywheel and two-way doors", "Distinguish Type 1 irreversible architectural decisions from Type 2 reversible decisions favoring Bias for Action and calculated risk."],
        ["Amazon quantitative impact framing", "Frame results with hard metrics: p99 latency reduction, AWS cost savings ($), availability nines (99.99%), or team velocity."],
      ]],
      ["Google GCA & Craft Track", "Master General Cognitive Ability, Googleliness, and coding rigor.", [
        ["Googleliness & collaborative leadership", "Intellectual humility, doing the right thing, navigating ambiguity, psychological safety, and building team consensus."],
        ["General Cognitive Ability (GCA) framework", "Structure hypothetical open-ended problems: clarify constraints, state assumptions, propose framework, evaluate multiple approaches, analyze edge cases."],
        ["Google system design & SRE culture", "Design with SRE principles: error budgets, SLOs/SLIs, graceful degradation, blameless post-mortems, and distributed consensus."],
        ["Google coding signal & invariants", "Restate problem, analyze constraints, narrate loop invariants, write modular production code, and dry-run with targeted edge cases."],
      ]],
      ["Meta Engineering & Speed Track", "Optimize for execution velocity, pragmatic architecture, and ownership.", [
        ["Move fast & live in the future", "High execution velocity, pragmatism, shipping incrementally, short feedback loops, and balancing velocity against technical debt."],
        ["Meta behavioral & cross-functional signals", "Demonstrate high autonomy, driving cross-team consensus, rapid conflict resolution, and delivering measured business impact."],
        ["Meta coding round pacing", "Solve two medium/hard LeetCode problems in 40 minutes; requires instant pattern recognition, zero syntax stumbling, and optimal complexity."],
        ["Meta systems & product architecture", "Focus on client-server protocols, mobile offline caching, feed ranking fan-out, and high-concurrency event pub/sub."],
      ]],
      ["Staff & Principal Engineering Track", "Demonstrate organizational leverage, architectural vision, and mentorship.", [
        ["Architectural vision & ADRs", "Set multi-year technical strategy, author Architecture Decision Records (ADRs), and balance innovation tokens against proven technology."],
        ["Organizational influence without authority", "Align executive stakeholders and disparate teams around strategic technical roadmaps through RFCs and prototype spikes."],
        ["Systemic failure prevention & mechanisms", "Transform firefighting into permanent architectural mechanisms: chaos engineering, automated canary gates, and SLA observability."],
        ["Multiplying others & sponsorship", "Grow senior engineers into staff engineers; technical sponsorship, delegating high-visibility projects, and raising hiring standards."],
      ]],
    ],
  },
  ...aiInterviewPrepSections,
  taranProfileDeepDiveSection,
].map((section) => (
  TARAN_SECTION_OVERRIDES[section.title]
    ? { ...section, ...TARAN_SECTION_OVERRIDES[section.title] }
    : section
));

function read(file) {
  return fs.readFileSync(path.join(root, file), "utf8");
}

function write(file, content) {
  fs.mkdirSync(path.dirname(path.join(root, file)), { recursive: true });
  const target = path.join(root, file);
  // Writing straight over an existing file can fail with EINVAL on mounted
  // filesystems; write a temp file and rename, retrying a couple of times.
  for (let attempt = 1; ; attempt += 1) {
    try {
      const tmp = `${target}.tmp`;
      fs.writeFileSync(tmp, content, "utf8");
      fs.renameSync(tmp, target);
      return;
    } catch (error) {
      if (attempt >= 3) throw error;
    }
  }
}

function decodeEntities(value = "") {
  const named = {
    amp: "&",
    lt: "<",
    gt: ">",
    quot: "\"",
    apos: "'",
    nbsp: " ",
    mdash: "-",
    ndash: "-",
  };
  return value.replace(/&(#x?[0-9a-fA-F]+|[a-zA-Z]+);/g, (_m, ent) => {
    if (ent[0] === "#") {
      const isHex = ent[1]?.toLowerCase() === "x";
      const num = Number.parseInt(ent.slice(isHex ? 2 : 1), isHex ? 16 : 10);
      return Number.isFinite(num) ? String.fromCodePoint(num) : _m;
    }
    return named[ent] ?? _m;
  });
}

function stripTags(html = "") {
  return decodeEntities(
    html
      .replace(/<script[\s\S]*?<\/script>/gi, " ")
      .replace(/<style[\s\S]*?<\/style>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/\s+/g, " ")
      .trim(),
  );
}

function clean(value = "") {
  return stripTags(value)
    .replace(/\s+([,.;:!?])/g, "$1")
    .replace(/\s+/g, " ")
    .trim();
}

function attr(html = "", name) {
  const re = new RegExp(`${name}\\s*=\\s*["']([^"']*)["']`, "i");
  const match = html.match(re);
  return match ? decodeEntities(match[1]).trim() : "";
}

function first(block, re) {
  const match = block.match(re);
  return match ? clean(match[1]) : "";
}

function rawFirst(block, re) {
  const match = block.match(re);
  return match ? match[1] : "";
}

function slugify(value) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}

function blockStarts(html, re) {
  return [...html.matchAll(re)].map((match) => ({
    index: match.index ?? 0,
    id: match[1],
  }));
}

function sliceByStarts(html, starts, endIndex = html.length) {
  return starts.map((start, idx) => {
    const end = starts[idx + 1]?.index ?? endIndex;
    return {
      id: start.id,
      block: html.slice(start.index, end),
    };
  });
}

function extractRows(block) {
  return [...block.matchAll(/<div class="row">([\s\S]*?)<\/div>/gi)]
    .slice(0, 4)
    .map((m) => clean(m[1]))
    .filter(Boolean);
}

function extractResources(block, context = {}) {
  const resources = [];
  const re = /<a\b([^>]*class=["'][^"']*(?:res-link|sub-res-link)[^"']*["'][^>]*)>([\s\S]*?)<\/a>/gi;
  for (const match of block.matchAll(re)) {
    const open = match[1];
    const body = match[2];
    const url = attr(open, "href");
    if (!url || url.startsWith("#")) continue;
    const title = first(body, /<span class="res-title">([\s\S]*?)<\/span>/i) || clean(body);
    const source =
      first(body, /<span class="res-source">([\s\S]*?)<\/span>/i) ||
      first(body, /<span class="src">([\s\S]*?)<\/span>/i) ||
      "";
    resources.push({
      id: `${context.domain || "site"}:${slugify(title)}:${slugify(url)}`,
      title,
      url,
      source,
      domain: context.domain,
      domainTitle: context.domainTitle,
      section: context.section,
      subsection: context.subsection,
    });
  }
  return resources;
}

function extractProblemLinks(block) {
  const links = [];
  const re = /<a\b([^>]*class=["'][^"']*sol-link[^"']*["'][^>]*)>([\s\S]*?)<\/a>/gi;
  for (const match of block.matchAll(re)) {
    const url = attr(match[1], "href");
    if (!url) continue;
    links.push({ title: clean(match[2]) || "Resource", url });
  }
  return links.slice(0, 4);
}

function extractConceptLinks(block) {
  const links = [];
  const resLinks = rawFirst(block, /<div class="res-links">([\s\S]*?)<\/div>/i);
  const re = /<a\b([^>]*)>([\s\S]*?)<\/a>/gi;
  for (const match of resLinks.matchAll(re)) {
    const url = attr(match[1], "href");
    if (!url) continue;
    links.push({ title: clean(match[2]) || "Resource", url });
  }
  return links.slice(0, 4);
}

function parseConceptPage(source, html) {
  const starts = blockStarts(html, /<section class="section" id="([^"]+)"/gi);
  const sections = [];
  const items = [];
  const resources = extractResources(html, { domain: source.key, domainTitle: source.title });

  for (const section of sliceByStarts(html, starts)) {
    const title = first(section.block, /<h2>([\s\S]*?)<\/h2>/i) || section.id;
    const meta = first(section.block, /<div class="meta">([\s\S]*?)<\/div>/i);
    const tagline = first(section.block, /<div class="tagline">([\s\S]*?)<\/div>/i);
    const secResources = extractResources(section.block, {
      domain: source.key,
      domainTitle: source.title,
      section: title,
    });
    const subStarts = blockStarts(section.block, /<div class="subsection">/gi).map((s, idx) => ({
      ...s,
      id: `sub-${idx + 1}`,
    }));
    const subsections = [];

    for (const sub of sliceByStarts(section.block, subStarts)) {
      const subTitle = first(sub.block, /<h3[^>]*>([\s\S]*?)<\/h3>/i) || title;
      const subDesc = first(sub.block, /<div class="subsection-desc">([\s\S]*?)<\/div>/i);
      const subResources = extractResources(sub.block, {
        domain: source.key,
        domainTitle: source.title,
        section: title,
        subsection: subTitle,
      });
      const conceptMatches = [...sub.block.matchAll(/<li\b([^>]*data-cid=["'][^"']+["'][^>]*)>([\s\S]*?)<\/li>/gi)];
      const subItemIds = [];

      for (const match of conceptMatches) {
        const open = match[1];
        const body = match[2];
        const cid = attr(open, "data-cid");
        const itemTitle =
          first(body, /<div class="cname">([\s\S]*?)<\/div>/i) ||
          decodeEntities(attr(open, "data-name")) ||
          cid;
        const descCandidates = [...body.matchAll(/<div\b[^>]*style=["'][^"']*margin-top:2px[^"']*["'][^>]*>([\s\S]*?)<\/div>/gi)]
          .map((m) => clean(m[1]))
          .filter(Boolean);
        const description = descCandidates[0] || subDesc || tagline;
        const id = `${source.key}:${cid}`;
        subItemIds.push(id);
        items.push({
          id,
          key: cid,
          type: "concept",
          domain: source.key,
          domainTitle: source.title,
          title: itemTitle,
          description,
          section: title,
          subsection: subTitle,
          url: "",
          link: `${source.file}#${section.id}`,
          resources: extractConceptLinks(body),
          search: [itemTitle, description, source.title, title, subTitle, cid].join(" ").toLowerCase(),
        });
      }

      subsections.push({
        title: subTitle,
        description: subDesc,
        itemCount: subItemIds.length,
        resourceCount: subResources.length,
      });
    }

    const sectionItemCount = subsections.reduce((sum, s) => sum + s.itemCount, 0);
    sections.push({
      id: section.id,
      title,
      meta,
      tagline,
      rows: extractRows(section.block),
      link: `${source.file}#${section.id}`,
      itemCount: sectionItemCount,
      resourceCount: secResources.length,
      subsections,
    });
  }

  return { sections, items, resources };
}

function parseDsaPage(source, html) {
  const sourcesIdx = html.search(/<section class="sources">/i);
  const cut = sourcesIdx > -1 ? sourcesIdx : html.length;
  // Curated patterns sit before the sources section; the Striver sheet blocks
  // are appended after it, so slice the two ranges separately.
  const curatedStarts = blockStarts(html, /<section class="pattern" id="([^"]+)"/gi).filter((s) => s.index < cut);
  const striverStarts = blockStarts(html, /<div class="pattern" id="([^"]+)"/gi).filter((s) => s.index >= cut);
  const patternBlocks = [
    ...sliceByStarts(html, curatedStarts, cut),
    ...sliceByStarts(html, striverStarts, html.length),
  ];
  const sections = [];
  const resources = extractResources(html, { domain: source.key, domainTitle: source.title });
  const byLc = new Map();

  for (const pattern of patternBlocks) {
    const title = first(pattern.block, /<h2>([\s\S]*?)<\/h2>/i) || pattern.id;
    const meta = first(pattern.block, /<div class="meta">([\s\S]*?)<\/div>/i);
    const tagline = first(pattern.block, /<div class="tagline">([\s\S]*?)<\/div>/i);
    const patternResources = extractResources(pattern.block, {
      domain: source.key,
      domainTitle: source.title,
      section: title,
    });
    const subPattern = /<div class="subpattern">/gi.test(pattern.block)
      ? /<div class="subpattern">/gi
      : /<h3\b[^>]*>/gi;
    const subStarts = blockStarts(pattern.block, subPattern).map((s, idx) => ({
      ...s,
      id: `sub-${idx + 1}`,
    }));
    const subsections = [];
    let patternProblemCount = 0;

    for (const sub of sliceByStarts(pattern.block, subStarts)) {
      const subTitle = first(sub.block, /<h3>([\s\S]*?)<\/h3>/i) || title;
      const subDesc = first(sub.block, /<div class="subpattern-desc">([\s\S]*?)<\/div>/i);
      const subResources = extractResources(sub.block, {
        domain: source.key,
        domainTitle: source.title,
        section: title,
        subsection: subTitle,
      });
      const problemMatches = [...sub.block.matchAll(/<li\b([^>]*data-lc=["'][^"']+["'][^>]*)>([\s\S]*?)<\/li>/gi)];
      patternProblemCount += problemMatches.length;

      for (const match of problemMatches) {
        const open = match[1];
        const body = match[2];
        const lc = attr(open, "data-lc");
        if (!lc) continue;
        const problemTitle =
          first(body, /<a class="pname"[^>]*>([\s\S]*?)<\/a>/i) ||
          first(body, /<a[^>]*class="problem-name"[^>]*>([\s\S]*?)<\/a>/i) ||
          decodeEntities(attr(open, "data-name")) ||
          `LeetCode ${lc}`;
        const href =
          attr(rawFirst(body, /(<a class="pname"[^>]*>[\s\S]*?<\/a>)/i), "href") ||
          attr(rawFirst(body, /(<a[^>]*class="problem-name"[^>]*>[\s\S]*?<\/a>)/i), "href");
        const diff = attr(open, "data-diff");
        const companies = attr(open, "data-companies")
          .split(",")
          .map((c) => c.trim())
          .filter(Boolean);
        const lists = [
          attr(open, "data-blind75") ? "Blind 75" : "",
          attr(open, "data-neetcode") ? "NeetCode 150" : "",
          attr(open, "data-grind") ? "Grind 75" : "",
        ].filter(Boolean);
        const existing = byLc.get(lc);
        const placement = {
          section: title,
          subsection: subTitle,
          description: subDesc,
          link: `${source.file}#${pattern.id}`,
        };
        if (existing) {
          existing.placements.push(placement);
          existing.search += ` ${title} ${subTitle} ${subDesc}`.toLowerCase();
        } else {
          byLc.set(lc, {
            id: `${source.key}:${lc}`,
            key: lc,
            type: "problem",
            domain: source.key,
            domainTitle: source.title,
            title: problemTitle,
            description: subDesc || tagline,
            section: title,
            subsection: subTitle,
            url: href,
            link: `${source.file}#${pattern.id}`,
            diff,
            companies,
            lists,
            placements: [placement],
            resources: extractProblemLinks(body),
            search: [problemTitle, lc, diff, companies.join(" "), lists.join(" "), source.title, title, subTitle, subDesc]
              .join(" ")
              .toLowerCase(),
          });
        }
      }

      subsections.push({
        title: subTitle,
        description: subDesc,
        itemCount: problemMatches.length,
        resourceCount: subResources.length,
      });
    }

    sections.push({
      id: pattern.id,
      title,
      meta,
      tagline,
      rows: extractRows(pattern.block),
      link: `${source.file}#${pattern.id}`,
      itemCount: patternProblemCount,
      resourceCount: patternResources.length,
      subsections,
    });
  }

  return { sections, items: [...byLc.values()], resources };
}

function uniqueBy(items, fn) {
  const seen = new Set();
  const out = [];
  for (const item of items) {
    const key = fn(item);
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(item);
  }
  return out;
}

function parseAiCurriculum(source) {
  const catalog = JSON.parse(read('AI_Engineering_Tutorial/catalog.json'));
  const byId = new Map(catalog.entries.map((entry) => [entry.id, entry]));
  const sourceLink = (entry) => `${catalog.source.repository}/blob/${catalog.source.revision}/${entry.path}`;
  const resources = catalog.entries.map((entry) => ({
    title: entry.title, url: sourceLink(entry), domain: source.key, domainTitle: source.title,
    section: catalog.groups.find((group) => group.id === entry.group)?.title || entry.kind, type: 'source',
  }));
  const sections = catalog.groups.map((group) => ({
    id: group.id, title: group.title, meta: group.kind, tagline: group.description || '',
    link: `${source.file}#group=${encodeURIComponent(group.id)}`, itemCount: group.entries.length,
    resourceCount: new Set(group.entries.map((id) => sourceLink(byId.get(id)))).size,
    subsections: group.entries.map((id) => ({title: byId.get(id).title, description: byId.get(id).summary,
      itemCount: 1, resourceCount: 1})),
  }));
  const items = catalog.entries.map((entry) => ({
    id: `ai:${entry.id}`, key: entry.id, type: 'concept', domain: source.key, domainTitle: source.title,
    title: entry.title, description: entry.summary,
    section: catalog.groups.find((group) => group.id === entry.group)?.title || entry.kind,
    subsection: entry.kind, url: sourceLink(entry),
    link: `${source.file}#read=${encodeURIComponent(entry.contentPath)}`,
    resources: [{title: 'Pinned source', url: sourceLink(entry)}],
    search: [entry.title, entry.summary, entry.kind, ...entry.headings.map((heading) => heading.title)].join(' ').toLowerCase(),
  }));
  return {sections, items, resources};
}

function buildData() {
  const parsedSources = [];
  let allItems = [];
  let allResources = [];

  for (const source of sourceDefs) {
    const html = read(source.file);
    const parsed = source.key === "ai" && html.includes('data-ai-curriculum') ? parseAiCurriculum(source)
      : source.key === "dsa" ? parseDsaPage(source, html) : parseConceptPage(source, html);
    const itemCount = parsed.items.length;
    // Count distinct destinations: the same link listed under several
    // sections with different labels is one resource, not several.
    const resourceCount = new Set(parsed.resources.map((r) => r.url)).size;
    const sourceRecord = {
      ...source,
      sections: parsed.sections,
      itemCount,
      resourceCount,
      progressLabel: source.key === "ai" && html.includes('data-ai-curriculum') ? "study items" : source.kind === "problem" ? "problems" : "concepts",
      coverage: coverageBySource[source.key],
    };
    parsedSources.push(sourceRecord);
    allItems = allItems.concat(parsed.items);
    allResources = allResources.concat(parsed.resources);
  }

  allResources = uniqueBy(allResources, (r) => `${r.title}|${r.url}|${r.domain}|${r.section || ""}`);

  const stats = {
    domains: parsedSources.length,
    sections: parsedSources.reduce((sum, s) => sum + s.sections.length, 0),
    subsections: parsedSources.reduce(
      (sum, s) => sum + s.sections.reduce((inner, sec) => inner + sec.subsections.length, 0),
      0,
    ),
    items: allItems.length,
    problems: allItems.filter((i) => i.type === "problem").length,
    concepts: allItems.filter((i) => i.type === "concept").length,
    resources: new Set(allResources.map((r) => r.url)).size,
    resourceEntries: allResources.length,
    additions: additions.length,
  };

  return {
    generatedAt: new Date().toISOString(),
    stats,
    sources: parsedSources,
    items: allItems,
    resources: allResources,
    roadmap,
    additions,
    coverage: coverageBySource,
  };
}

function escHtml(value = "") {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function conceptPageRuntimeScript(slug) {
  return `<script>
(function() {
  const SLUG = ${JSON.stringify(slug)};
  const KEY_DONE = 'hub_done_' + SLUG;
  const KEY_BM = 'hub_bm_' + SLUG;
  const KEY_THEME = 'hub_theme';

  function applyTheme(t) {
    if (t === 'light') document.documentElement.classList.add('light');
    else document.documentElement.classList.remove('light');
  }
  applyTheme(localStorage.getItem(KEY_THEME) || (window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'));
  const themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    const isLight = document.documentElement.classList.toggle('light');
    localStorage.setItem(KEY_THEME, isLight ? 'light' : 'dark');
  });

  function getSet(k) { try { return new Set(JSON.parse(localStorage.getItem(k) || '[]')); } catch(e) { return new Set(); } }
  function saveSet(k, s) { localStorage.setItem(k, JSON.stringify([...s])); }
  let done = getSet(KEY_DONE);
  let bookmarks = getSet(KEY_BM);

  function renderState() {
    document.querySelectorAll('.concepts li[data-cid]').forEach(li => {
      const cid = li.dataset.cid;
      const isDone = done.has(cid);
      const isBM = bookmarks.has(cid);
      li.classList.toggle('done', isDone);
      const cb = li.querySelector('.done-check');
      if (cb) cb.classList.toggle('checked', isDone);
      const star = li.querySelector('.bookmark-star');
      if (star) { star.classList.toggle('active', isBM); star.textContent = isBM ? '★' : '☆'; }
    });
    updateProgress();
  }

  function updateProgress() {
    const allCids = new Set();
    document.querySelectorAll('.concepts li[data-cid]').forEach(li => allCids.add(li.dataset.cid));
    const doneTotal = [...done].filter(c => allCids.has(c)).length;
    const pct = allCids.size ? Math.round(100 * doneTotal / allCids.size) : 0;
    const ob = document.getElementById('overall-bar'); if (ob) ob.style.width = pct + '%';
    const op = document.getElementById('overall-pct'); if (op) op.textContent = doneTotal + ' / ' + allCids.size;
    document.querySelectorAll('.section').forEach(s => {
      const cids = Array.from(s.querySelectorAll('.concepts li[data-cid]')).map(li => li.dataset.cid);
      const uniq = new Set(cids);
      const dn = [...uniq].filter(c => done.has(c)).length;
      const sid = s.id.replace('section-', '');
      const fill = s.querySelector('[data-pp-fill="' + sid + '"]');
      const txt = s.querySelector('[data-pp-text="' + sid + '"]');
      if (fill) fill.style.width = (uniq.size ? (100 * dn / uniq.size) : 0) + '%';
      if (txt) txt.textContent = dn + ' / ' + uniq.size;
    });
  }

  document.querySelectorAll('.done-check').forEach(cb => {
    cb.addEventListener('click', (e) => {
      e.stopPropagation();
      const cid = cb.closest('li').dataset.cid;
      if (done.has(cid)) done.delete(cid); else done.add(cid);
      saveSet(KEY_DONE, done);
      renderState();
    });
  });
  document.querySelectorAll('.bookmark-star').forEach(star => {
    star.addEventListener('click', (e) => {
      e.stopPropagation();
      const cid = star.closest('li').dataset.cid;
      if (bookmarks.has(cid)) bookmarks.delete(cid); else bookmarks.add(cid);
      saveSet(KEY_BM, bookmarks);
      renderState();
      applyFilters();
    });
  });

  const filters = { status: null, search: '' };
  function applyFilters() {
    document.querySelectorAll('.concepts li[data-cid]').forEach(li => {
      let show = true;
      if (filters.status === 'done' && !done.has(li.dataset.cid)) show = false;
      if (filters.status === 'undone' && done.has(li.dataset.cid)) show = false;
      if (filters.status === 'bookmarked' && !bookmarks.has(li.dataset.cid)) show = false;
      if (filters.status === 'profile' && li.dataset.profileAnswer !== '1') show = false;
      if (filters.search) {
        const hay = ((li.dataset.name || '') + ' ' + (li.textContent || '')).toLowerCase();
        if (!hay.includes(filters.search)) show = false;
      }
      li.classList.toggle('hidden', !show);
    });
  }
  document.querySelectorAll('.filter-btn[data-filter]').forEach(btn => {
    btn.addEventListener('click', () => {
      const f = btn.dataset.filter, v = btn.dataset.val;
      const same = filters[f] === v;
      document.querySelectorAll('.filter-btn[data-filter="' + f + '"]').forEach(b => b.classList.remove('active'));
      filters[f] = same ? null : v;
      if (!same) btn.classList.add('active');
      applyFilters();
    });
  });
  const clearBtn = document.getElementById('clear-filters');
  if (clearBtn) clearBtn.addEventListener('click', () => {
    filters.status = null; filters.search = '';
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    const si = document.getElementById('search-input'); if (si) si.value = '';
    applyFilters();
  });
  const searchInput = document.getElementById('search-input');
  if (searchInput) searchInput.addEventListener('input', e => { filters.search = e.target.value.toLowerCase().trim(); applyFilters(); });
  const randomBtn = document.getElementById('random-btn');
  if (randomBtn) randomBtn.addEventListener('click', () => {
    const visible = Array.from(document.querySelectorAll('.concepts li[data-cid]:not(.hidden)'));
    if (!visible.length) { alert('No items match current filters.'); return; }
    const pick = visible[Math.floor(Math.random() * visible.length)];
    pick.scrollIntoView({ behavior: 'smooth', block: 'center' });
    pick.style.transition = 'box-shadow 0.4s, transform 0.4s';
    pick.style.boxShadow = '0 0 0 3px var(--accent), 0 6px 20px rgba(124,158,255,0.4)';
    pick.style.transform = 'scale(1.02)';
    setTimeout(() => { pick.style.boxShadow = ''; pick.style.transform = ''; }, 2500);
  });

  renderState();
})();
</script>`;
}

function transcriptRunnerScript() {
  const scriptsMap = Object.fromEntries(
    Object.entries(TARAN_TRANSCRIPT_SCRIPTS).map(([k, v]) => [k, v.text])
  );
  const serializedScripts = JSON.stringify(scriptsMap).replace(/</g, "\\u003c");
  return `<script>
(function () {
  const lab = document.querySelector('[data-transcript-lab]');
  if (!lab) return;
  const scripts = ${serializedScripts};
  const select = lab.querySelector('[data-script-select]');
  const viewport = lab.querySelector('[data-transcript-viewport]');
  const play = lab.querySelector('[data-transcript-play]');
  const reset = lab.querySelector('[data-transcript-reset]');
  const speed = lab.querySelector('[data-transcript-speed]');
  const time = lab.querySelector('[data-transcript-time]');
  let words = [];
  let index = 0;
  let timer = null;
  let startedAt = 0;

  function format(seconds) {
    const m = String(Math.floor(seconds / 60)).padStart(2, '0');
    const s = String(Math.floor(seconds % 60)).padStart(2, '0');
    return m + ':' + s;
  }
  function render() {
    viewport.innerHTML = words.map((word, i) => '<button type="button" class="transcript-word ' + (i === index ? 'active' : '') + (i < index ? ' past' : '') + '" data-word-index="' + i + '">' + word.replace(/[&<>"']/g, function (ch) { return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[ch]; }) + '</button>').join(' ');
    const active = viewport.querySelector('.active');
    if (active) active.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const elapsed = timer ? (Date.now() - startedAt) / 1000 : index * Number(speed.value || 400) / 1000;
    const total = words.length * Number(speed.value || 400) / 1000;
    time.textContent = format(elapsed) + ' / ' + format(total);
  }
  function loadText(text) {
    stop();
    words = String(text || '').split(/\\s+/).filter(Boolean);
    index = 0;
    render();
  }
  function loadScript(name) {
    loadText(scripts[name] || scripts.pitch);
  }
  function step() {
    if (index < words.length - 1) {
      index += 1;
      render();
    } else {
      stop();
    }
  }
  function start() {
    if (timer) return;
    play.textContent = 'Pause';
    startedAt = Date.now() - (index * Number(speed.value || 400));
    timer = setInterval(step, Number(speed.value || 400));
  }
  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    play.textContent = 'Play';
    render();
  }
  select.addEventListener('change', () => loadScript(select.value));
  play.addEventListener('click', () => timer ? stop() : start());
  reset.addEventListener('click', () => { index = 0; stop(); });
  speed.addEventListener('input', () => { if (timer) { stop(); start(); } else render(); });
  viewport.addEventListener('click', (event) => {
    const btn = event.target.closest('[data-word-index]');
    if (!btn) return;
    index = Number(btn.dataset.wordIndex || 0);
    render();
  });

  document.addEventListener('click', (event) => {
    const rehearseBtn = event.target.closest('[data-rehearse-answer]');
    if (rehearseBtn) {
      const li = rehearseBtn.closest('li[data-cid]');
      const exactEl = li && li.querySelector('.qa-exact .qa-v');
      const titleEl = li && li.querySelector('.qa-qtitle');
      if (exactEl) {
        const customKey = '__custom__';
        scripts[customKey] = exactEl.textContent.trim();
        let opt = select.querySelector('option[value="' + customKey + '"]');
        if (!opt) {
          opt = document.createElement('option');
          opt.value = customKey;
          select.appendChild(opt);
        }
        opt.textContent = 'Loaded: ' + (titleEl ? titleEl.textContent.trim().slice(0, 48) : 'Selected Answer');
        select.value = customKey;
        loadText(scripts[customKey]);
        lab.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
      return;
    }
    const copyBtn = event.target.closest('[data-copy-answer]');
    if (copyBtn) {
      const li = copyBtn.closest('li[data-cid]');
      const exactEl = li && li.querySelector('.qa-exact .qa-v');
      if (exactEl && navigator.clipboard) {
        navigator.clipboard.writeText(exactEl.textContent.trim()).then(() => {
          const orig = copyBtn.textContent;
          copyBtn.textContent = '✓ Copied';
          setTimeout(() => { copyBtn.textContent = orig; }, 1400);
        }).catch(() => {});
      }
    }
  });

  loadScript(select.value || 'pitch');
})();
</script>`;
}

function interviewPrepHtml() {
  const total = interviewPrepSections.reduce((sum, section) => (
    sum + section.subsections.reduce((inner, [, , concepts]) => inner + concepts.length, 0)
  ), 0);
  const toc = interviewPrepSections.map((section, index) => {
    const num = index + 1;
    const count = section.subsections.reduce((sum, [, , concepts]) => sum + concepts.length, 0);
    return `<a href="#section-${num}"><span class="roman">${num}</span><span class="name">${escHtml(section.title)}</span><span class="cnt">${section.subsections.length} sec · ${count}</span></a>`;
  }).join("");
  const sections = interviewPrepSections.map((section, index) => {
    const num = index + 1;
    const hue = [350, 28, 165, 210, 265, 315, 190, 220, 155, 35, 275][index % 11];
    const count = section.subsections.reduce((sum, [, , concepts]) => sum + concepts.length, 0);
    const resources = section.resources.map(([title, url]) => (
      `<a class="res-link" href="${escHtml(url)}" target="_blank" rel="noopener"><span class="res-icon">Link</span><span class="res-title">${escHtml(title)}</span><span class="res-source">${escHtml(new URL(url).hostname.replace(/^www\./, ""))}</span></a>`
    )).join("");
    const subsections = section.subsections.map(([subTitle, subDesc, concepts], subIndex) => {
      const tag = `${num}.${subIndex + 1}`;
      const lis = concepts.map(([name, desc], conceptIndex) => {
        const cid = `${tag}.${conceptIndex + 1}`;
        const topic = normalizeSearchTopic(name);
        const curLink = VERIFIED_CONCEPT_LINKS[`interview:${cid}`];
        const yt = curLink
          ? `https://www.youtube.com/watch?v=${curLink.vid}`
          : `https://www.youtube.com/results?search_query=${queryEncode(`${topic} interview answer explained`)}`;
        const google = curLink
          ? curLink.doc_url
          : `https://www.google.com/search?q=${queryEncode(`${topic} interview answer examples`)}`;
        const resLinksHtml = curLink
          ? `<div class="res-links"><a class="video" href="${escHtml(yt)}" data-vtitle="${escHtml(curLink.vtitle)}" data-vchannel="${escHtml(curLink.vchannel)}" data-start="0" data-vdur="" target="_blank" rel="noopener" title="Watch walkthrough: ${escHtml(curLink.vtitle)}">🎬YT</a><a href="${escHtml(google)}" target="_blank" rel="noopener" title="${escHtml(curLink.doc_title)}">🌐Doc</a></div>`
          : `<div class="res-links"><a class="video" href="${yt}" target="_blank" rel="noopener">YT</a><a href="${google}" target="_blank" rel="noopener">Google</a></div>`;

        let bodyHtml = "";
        let isQa = false;
        let isProfileAnswer = false;
        let dataName = name;
        if (typeof desc === "object" && desc !== null) {
          isQa = true;
          const tagClass = (desc.tag || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
          const tagBadge = desc.tag ? `<span class="qa-badge ${tagClass}">${escHtml(desc.tag)}</span>` : "";
          if (desc.exact) {
            isProfileAnswer = true;
            const exact = `<p class="qa-block qa-exact"><span class="qa-k">Exact Answer (Say This):</span> <span class="qa-v">${escHtml(desc.exact)}</span></p>`;
            const proof = desc.proof ? `<p class="qa-block qa-proof"><span class="qa-k">Profile Proof:</span> <span class="qa-v">${escHtml(desc.proof)}</span></p>` : "";
            const followup = desc.followup ? `<p class="qa-block qa-followup"><span class="qa-k">Bar-Raiser Follow-Up:</span> <span class="qa-v">${escHtml(desc.followup)}</span></p>` : "";
            const avoid = desc.avoid ? `<p class="qa-block qa-avoid"><span class="qa-k">Avoid Trap:</span> <span class="qa-v">${escHtml(desc.avoid)}</span></p>` : "";
            const tools = `<div class="qa-answer-tools"><button type="button" class="qa-tool-btn" data-rehearse-answer>▶ Rehearse in Runner</button><button type="button" class="qa-tool-btn" data-copy-answer>📋 Copy Answer</button></div>`;
            bodyHtml = `<div><div class="cname">${tagBadge} <span class="qa-qtitle">${escHtml(name)}</span></div><div class="qa-details" style="font-size:11.5px;color:var(--text-faint);margin-top:2px">${exact}${proof}${followup}${avoid}${tools}</div></div>`;
          } else {
            const tldr = desc.tldr ? `<p class="qa-block qa-tldr"><span class="qa-k">TL;DR:</span> <span class="qa-v">${escHtml(desc.tldr)}</span></p>` : "";
            const arch = desc.architecture ? `<p class="qa-block qa-arch"><span class="qa-k">Core Mechanism:</span> <span class="qa-v">${escHtml(desc.architecture)}</span></p>` : "";
            const trade = desc.tradeoffs ? `<p class="qa-block qa-trade"><span class="qa-k">Trade-offs &amp; Failure Modes:</span> <span class="qa-v">${escHtml(desc.tradeoffs)}</span></p>` : "";
            const metric = desc.metrics ? `<p class="qa-block qa-metric"><span class="qa-k">Production Impact:</span> <span class="qa-v">${escHtml(desc.metrics)}</span></p>` : "";
            bodyHtml = `<div><div class="cname">${tagBadge} <span class="qa-qtitle">${escHtml(name)}</span></div><div class="qa-details" style="font-size:11.5px;color:var(--text-faint);margin-top:2px">${tldr}${arch}${trade}${metric}</div></div>`;
          }
          dataName = name;
        } else {
          bodyHtml = `<div><div class="cname">${escHtml(name)}</div><div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">${escHtml(desc)}</div></div>`;
        }

        return `<li data-cid="${cid}" data-name="${escHtml(dataName.toLowerCase())}"${isQa ? ' class="qa-item"' : ''}${isProfileAnswer ? ' data-profile-answer="1"' : ''}><div class="done-check" title="Mark as done"></div><div class="bookmark-star" title="Bookmark">☆</div>${bodyHtml}${resLinksHtml}</li>`;
      }).join("");
      return `<div class="subsection"><div class="subsection-head"><span class="subsection-tag">${tag}</span><h3>${escHtml(subTitle)}</h3><span style="font-size:11px;color:var(--text-faint);">${concepts.length} items</span></div><div class="subsection-desc">${escHtml(subDesc)}</div><ol class="concepts">${lis}</ol></div>`;
    }).join("\n");
    return `<section class="section" id="section-${num}" style="--section-color:hsl(${hue}, 70%, 55%)">
<div class="section-banner" style="background:linear-gradient(135deg, hsl(${hue}, 70%, 48%), hsl(${hue + 34}, 75%, 56%))">
<div class="num">${num}</div>
<div class="info"><div class="label">Section ${num} · Interview prep</div><h2>${escHtml(section.title)}</h2><div class="meta">${section.subsections.length} subsections · ${count} items</div></div>
<div class="ppg"><div class="pct-text" data-pp-text="${num}">0 / ${count}</div><div class="pp-track"><div class="pp-fill" data-pp-fill="${num}"></div></div></div>
</div>
<div class="section-desc"><div class="tagline">${escHtml(section.tagline)}</div><div class="row"><b>When.</b> ${escHtml(section.when)}</div><div class="row"><b>Key idea.</b> ${escHtml(section.keyIdea)}</div></div>
<div class="resources-section"><div class="head" onclick="this.parentElement.classList.toggle('open')"><h4>Learn this section</h4><div><span class="count">${section.resources.length} resources</span><span class="chevron">▶</span></div></div><div class="resources-body"><div class="res-grid">${resources}</div></div></div>
${subsections}
</section>`;
  }).join("\n");

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Taran's personal interview preparation site with answer methods, behavioral stories, Generative AI, AI Agents, Forward Deployed Engineering, and AI system design.">
<title>Interview Prep - Taran's Learning Hub</title>
<link rel="stylesheet" href="assets/learning-hub-shared.css">
<script src="assets/learning-hub-shared.js"></script>
<style>
:root { --bg:#0f1115; --bg-elev:#171b24; --bg-card:#1d2230; --bg-row-alt:#191e2a; --text:#f1f4fb; --text-dim:#a8b0c1; --text-faint:#7b8498; --border:#30384b; --accent:#e04768; --done:#16c784; --shadow-card:0 14px 34px rgba(0,0,0,.26); }
html.light { --bg:#f8fafc; --bg-elev:#ffffff; --bg-card:#ffffff; --bg-row-alt:#f0f4f8; --text:#172033; --text-dim:#526077; --text-faint:#8591a5; --border:#dbe3ef; --accent:#cc2f55; --done:#0c9f6e; --shadow-card:0 12px 30px rgba(30,42,70,.1); }
* { box-sizing:border-box; } html { scroll-behavior:smooth; } body { margin:0; background:var(--bg); color:var(--text); font-family:Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; line-height:1.55; }
a { color:inherit; } .wrap { max-width:1280px; margin:0 auto; padding:24px 20px 80px; }
.hero { display:grid; gap:18px; grid-template-columns:minmax(0,1.1fr) minmax(300px,.9fr); align-items:center; padding:18px 0 24px; border-bottom:1px solid var(--border); margin-bottom:20px; }
.hero h1 { margin:0; font-size:clamp(34px,5vw,64px); line-height:1; letter-spacing:0; }
.hero p { margin:10px 0 0; max-width:780px; color:var(--text-dim); font-size:15px; }
.edition { display:inline-flex; width:max-content; color:white; font-weight:900; font-size:11px; text-transform:uppercase; letter-spacing:.12em; background:linear-gradient(90deg,#e04768,#ef8a3a,#2aa876); padding:5px 10px; border-radius:999px; margin-bottom:12px; }
.interview-diagram { min-height:260px; border:1px solid var(--border); border-radius:16px; background:linear-gradient(145deg,rgba(224,71,104,.22),rgba(42,168,118,.16)), var(--bg-elev); padding:18px; box-shadow:var(--shadow-card); display:grid; gap:12px; }
.diagram-row { display:grid; grid-template-columns:110px minmax(0,1fr); gap:10px; align-items:center; }
.diagram-chip { font-size:12px; font-weight:900; color:white; border-radius:999px; padding:6px 10px; text-align:center; background:var(--chip-color); }
.diagram-line { height:12px; border-radius:999px; background:linear-gradient(90deg,var(--chip-color),transparent); border:1px solid color-mix(in srgb,var(--chip-color) 55%,var(--border)); }
.overall-progress { background:var(--bg-elev); border:1px solid var(--border); border-radius:10px; padding:14px 20px; margin:18px 0; display:flex; align-items:center; gap:16px; }
.overall-progress .lbl { font-size:12px; color:var(--text-faint); text-transform:uppercase; letter-spacing:.1em; font-weight:800; }
.bar-track { flex:1; height:10px; background:var(--bg-card); border-radius:999px; overflow:hidden; border:1px solid var(--border); }
.bar-fill { height:100%; width:0; background:linear-gradient(90deg,#16c784,#e04768,#ef8a3a); transition:width .3s ease; }
.pct { font-weight:900; font-variant-numeric:tabular-nums; min-width:82px; text-align:right; }
.controls { position:sticky; top:0; z-index:50; background:color-mix(in srgb,var(--bg) 92%,transparent); backdrop-filter:blur(12px); border-bottom:1px solid var(--border); padding:10px 0; margin-bottom:20px; }
.controls-row { display:flex; flex-wrap:wrap; gap:8px; align-items:center; background:var(--bg-elev); border:1px solid var(--border); border-radius:10px; padding:10px 14px; }
.filter-btn,.icon-btn { min-height:34px; padding:6px 10px; border:1px solid var(--border); border-radius:7px; background:var(--bg-card); color:var(--text-dim); cursor:pointer; font-weight:800; font-size:12px; }
.filter-btn:hover,.icon-btn:hover,.filter-btn.active { background:var(--accent); border-color:var(--accent); color:white; }
.search { flex:1; min-width:220px; } .search input { width:100%; min-height:36px; padding:6px 11px; background:var(--bg-card); border:1px solid var(--border); border-radius:7px; color:var(--text); }
.toc { background:var(--bg-elev); border:1px solid var(--border); border-radius:12px; padding:16px 22px; margin-bottom:24px; box-shadow:var(--shadow-card); }
.toc h2 { margin:0 0 12px; font-size:16px; } .toc-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:8px; }
.toc a { display:flex; gap:8px; align-items:center; padding:9px 10px; border-radius:8px; text-decoration:none; background:var(--bg-card); border:1px solid var(--border); }
.toc a:hover { border-color:var(--accent); } .roman { color:var(--accent); font-weight:900; } .name { flex:1; font-weight:800; font-size:13px; } .cnt { color:var(--text-faint); font-size:11px; }
.transcript-lab { border:1px solid var(--border); background:var(--bg-elev); border-radius:14px; padding:16px; box-shadow:var(--shadow-card); margin:0 0 24px; }
.transcript-head { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; margin-bottom:12px; }
.transcript-head h2 { margin:0; font-size:18px; } .transcript-controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
.transcript-controls select,.transcript-controls button { min-height:34px; border:1px solid var(--border); border-radius:8px; background:var(--bg-card); color:var(--text); padding:5px 10px; font-weight:800; }
.transcript-controls input { accent-color:var(--accent); }
.transcript-time { color:var(--text-faint); font-weight:900; font-variant-numeric:tabular-nums; }
.transcript-viewport { max-height:230px; overflow:auto; padding:16px; border-radius:10px; border:1px solid var(--border); background:var(--bg-card); font-size:20px; line-height:1.9; }
.transcript-word { border:0; background:transparent; color:var(--text-dim); padding:2px 3px; border-radius:5px; cursor:pointer; font:inherit; }
.transcript-word.past { color:var(--text-faint); } .transcript-word.active { background:var(--accent); color:white; box-shadow:0 0 0 4px color-mix(in srgb,var(--accent) 20%,transparent); }
.section { margin:26px 0 34px; border-radius:14px; overflow:hidden; border:1px solid var(--border); background:var(--bg-elev); box-shadow:var(--shadow-card); }
.section-banner { color:white; padding:18px 20px; display:grid; grid-template-columns:54px minmax(0,1fr) 150px; gap:14px; align-items:center; }
.num { font-size:28px; font-weight:950; } .label { font-size:11px; text-transform:uppercase; letter-spacing:.12em; font-weight:900; opacity:.85; }
.section-banner h2 { margin:2px 0; font-size:clamp(22px,3vw,34px); line-height:1.08; } .meta { opacity:.9; font-size:13px; }
.ppg { display:grid; gap:6px; } .pct-text { font-weight:900; text-align:right; } .pp-track { height:8px; border-radius:999px; background:rgba(255,255,255,.25); overflow:hidden; } .pp-fill { height:100%; width:0; background:white; }
.section-desc { padding:16px 20px; display:grid; gap:8px; border-bottom:1px solid var(--border); } .tagline { font-weight:850; } .row { color:var(--text-dim); font-size:14px; }
.resources-section { margin:14px 20px; border:1px solid var(--border); border-radius:10px; overflow:hidden; background:var(--bg-card); }
.resources-section .head { min-height:48px; padding:10px 14px; display:flex; justify-content:space-between; align-items:center; gap:10px; cursor:pointer; }
.resources-section h4 { margin:0; } .count { color:var(--text-faint); font-size:12px; font-weight:800; } .chevron { display:inline-block; margin-left:6px; transition:transform .18s ease; }
.resources-body { display:none; padding:0 14px 14px; } .resources-section.open .resources-body { display:block; } .resources-section.open .chevron { transform:rotate(90deg); }
.res-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:8px; } .res-link { display:grid; gap:2px; padding:10px; border:1px solid var(--border); border-radius:8px; background:var(--bg-elev); text-decoration:none; }
.res-icon { color:var(--accent); font-size:11px; font-weight:900; text-transform:uppercase; } .res-title { font-weight:850; } .res-source { color:var(--text-faint); font-size:12px; }
.subsection { margin:20px; padding:16px; border:1px solid var(--border); border-radius:12px; background:var(--bg-card); }
.subsection-head { display:flex; gap:10px; align-items:center; flex-wrap:wrap; } .subsection-tag { color:white; background:var(--section-color); border-radius:999px; padding:3px 8px; font-weight:900; font-size:11px; }
.subsection h3 { margin:0; font-size:18px; } .subsection-desc { margin:8px 0 12px; color:var(--text-dim); font-size:13px; }
.concepts { list-style:none; padding:0; margin:0; display:grid; gap:8px; } .concepts li { display:grid; grid-template-columns:26px 26px minmax(0,1fr) auto; gap:10px; align-items:center; border:1px solid var(--border); border-radius:10px; padding:10px; background:var(--bg-row-alt); }
.concepts li.done { border-color:color-mix(in srgb,var(--done) 55%,var(--border)); background:color-mix(in srgb,var(--done) 10%,var(--bg-row-alt)); }
.done-check { width:22px; height:22px; border:2px solid var(--border); border-radius:6px; cursor:pointer; display:grid; place-items:center; }
.done-check.checked { background:var(--done); border-color:var(--done); color:white; } .done-check.checked::after { content:'✓'; font-weight:900; }
.bookmark-star { width:22px; text-align:center; color:var(--text-faint); font-size:20px; cursor:pointer; } .bookmark-star.active { color:#f6b342; }
.cname { font-weight:850; } .res-links { display:flex; gap:6px; flex-wrap:wrap; justify-content:flex-end; } .res-links a { min-height:28px; padding:4px 8px; border:1px solid var(--border); border-radius:7px; background:var(--bg-elev); text-decoration:none; color:var(--text-dim); font-size:11px; font-weight:900; }
.hidden { display:none !important; } .top { position:fixed; right:18px; bottom:18px; background:var(--accent); color:white; text-decoration:none; border-radius:999px; padding:10px 12px; font-weight:900; box-shadow:var(--shadow-card); }
@media (max-width:860px){ .hero{grid-template-columns:1fr;} .section-banner{grid-template-columns:44px minmax(0,1fr);} .ppg{grid-column:1/-1;} .concepts li{grid-template-columns:26px 26px minmax(0,1fr);} .res-links{grid-column:1/-1; justify-content:flex-start;} }
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
<div><span class="edition">Taran's Interview Prep</span><h1>Interview Prep</h1><p>Taran Mamidala's Bar-Raiser-vetted, resume-verified exact interview answers (104 word-for-word scripts across iVinGo, NRSC/ISRO IJRS 2025, UB, Rebecca Everlene Trust, 12 merged OSS PRs, 2026 GenAI behavioral probes &amp; RAG), interactive 15-script Teleprompter Runner, plus Generative AI, Agents &amp; AI System Design tracks.</p></div>
<div class="interview-diagram" aria-label="Interview prep flow diagram">
<div class="diagram-row" style="--chip-color:#e04768"><span class="diagram-chip">Structure</span><span class="diagram-line"></span></div>
<div class="diagram-row" style="--chip-color:#ef8a3a"><span class="diagram-chip">Story</span><span class="diagram-line"></span></div>
<div class="diagram-row" style="--chip-color:#2aa876"><span class="diagram-chip">Evidence</span><span class="diagram-line"></span></div>
<div class="diagram-row" style="--chip-color:#2f6fdd"><span class="diagram-chip">Pacing</span><span class="diagram-line"></span></div>
<div class="diagram-row" style="--chip-color:#7b61d8"><span class="diagram-chip">Mock</span><span class="diagram-line"></span></div>
</div>
</header>
<section class="profile-anchor-card" aria-label="Taran Mamidala profile anchors">
<div class="profile-anchor-head"><div><h2 class="profile-anchor-title">${escHtml(TARAN_PROFILE_ANCHOR.headline)}</h2><p class="profile-anchor-sub">${escHtml(TARAN_PROFILE_ANCHOR.subtitle)}</p></div></div>
<div class="profile-anchor-chips">${TARAN_PROFILE_ANCHOR.chips.map((c) => `<span class="profile-anchor-chip">${escHtml(c)}</span>`).join("")}</div>
</section>
<div class="resources-section" id="amazon-sde-hub"><div class="head" onclick="this.parentElement.classList.toggle('open')"><h4>Amazon SDE Preparation Hub &mdash; live companion site</h4><div><span class="count">9 direct links</span><span class="chevron">&#9654;</span></div></div><div class="resources-body"><p style="margin:0 0 10px;color:var(--text-dim);font-size:13px;">The Amazon-specific loop lives on its own deployed site. Use this page for general interview craft, and jump straight into the Amazon rounds or explore the <a href="companies.html" style="color:var(--accent);font-weight:700">Real Companies Hub</a>.</p><div class="res-grid"><a class="res-link" href="companies.html"><span class="res-icon">🏢</span><span class="res-title">Real Companies Hub</span><span class="res-source">Amazon, Google, Meta tracks</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">Open the live hub</span><span class="res-source">Full Amazon SDE prep site</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/interview" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">Interview process &amp; rounds</span><span class="res-source">Loop structure, timelines, what each round tests</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/lp16" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">16 Leadership Principles</span><span class="res-source">Every LP with signals interviewers look for</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/stories" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">STAR story bank</span><span class="res-source">Your stories mapped to the LPs</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/reported" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">Reported questions</span><span class="res-source">Questions candidates reported, by round</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/mocks" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">Mock interviews</span><span class="res-source">Timed mock loops with feedback prompts</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/drill" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">Daily drill</span><span class="res-source">Short daily reps across DSA, LLD and LP</span></a><a class="res-link" href="https://amazon.interview-prep-hub.workers.dev/#/dashboard" target="_blank" rel="noopener"><span class="res-icon">Live site</span><span class="res-title">Readiness dashboard</span><span class="res-source">Progress across every track</span></a></div></div></div>
<div class="overall-progress"><span class="lbl">Overall progress</span><div class="bar-track"><div class="bar-fill" id="overall-bar"></div></div><span class="pct" id="overall-pct">0 / ${total}</span></div>
<div class="controls"><div class="controls-row"><span class="label">Filter:</span><button class="filter-btn" data-filter="status" data-val="profile">My Exact Answers</button><button class="filter-btn status-done" data-filter="status" data-val="done">Done</button><button class="filter-btn" data-filter="status" data-val="undone">Not Done</button><button class="filter-btn status-bookmarked" data-filter="status" data-val="bookmarked">Bookmarked</button><span class="search"><input type="search" id="search-input" placeholder="Search Taran's exact answers, NeMo, ISRO, iVinGo, Pintos, RAG..."></span><button class="icon-btn" id="random-btn" title="Random item">Random</button><button class="icon-btn" id="theme-toggle" title="Toggle theme">Theme</button><button class="filter-btn" id="clear-filters">Clear</button></div></div>
<section class="transcript-lab" data-transcript-lab>
<div class="transcript-head"><h2>Word-by-word Transcript Runner</h2><div class="transcript-controls"><select data-script-select>${Object.entries(TARAN_TRANSCRIPT_SCRIPTS).map(([key, item]) => `<option value="${escHtml(key)}">${escHtml(item.label)}</option>`).join("")}</select><button type="button" data-transcript-play>Play</button><button type="button" data-transcript-reset>Reset</button><label>Speed <input type="range" min="180" max="850" value="400" step="20" data-transcript-speed></label><span class="transcript-time" data-transcript-time>00:00 / 00:00</span></div></div>
<div class="transcript-viewport" data-transcript-viewport aria-live="polite"></div>
</section>
<nav class="toc"><h2>Interview Prep Map</h2><div class="toc-grid">${toc}</div></nav>
${sections}
<script>window.SITE_SLUG = "interview";</script>
<a href="#" class="top">Top</a>
</div>
${conceptPageRuntimeScript("interview")}
${transcriptRunnerScript()}
</body></html>`;
}

function hubHtml(data) {
  const json = JSON.stringify(data).replace(/</g, "\\u003c");
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="A unified learning hub for DSA, system design, CS fundamentals, behavioral interviews, AI engineering, and cloud.">
<title>Learning Hub</title>
<style>
:root {
  --bg: #f7f8fb;
  --surface: #ffffff;
  --surface-2: #eef2f7;
  --text: #171b24;
  --muted: #5d6575;
  --faint: #8a93a3;
  --border: #dce2eb;
  --strong: #253044;
  --accent: #2459d6;
  --accent-2: #0d8b78;
  --shadow: 0 10px 28px rgba(21, 30, 50, .08);
  --radius: 8px;
}
html.dark {
  --bg: #111318;
  --surface: #191d26;
  --surface-2: #222836;
  --text: #edf0f6;
  --muted: #a6adbb;
  --faint: #727b8c;
  --border: #303747;
  --strong: #f5f7fb;
  --accent: #7ca2ff;
  --accent-2: #50d1bd;
  --shadow: 0 12px 30px rgba(0, 0, 0, .25);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
  line-height: 1.5;
}
a { color: inherit; }
button, input, select { font: inherit; }
.appbar {
  position: sticky;
  top: 0;
  z-index: 20;
  border-bottom: 1px solid var(--border);
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  backdrop-filter: blur(16px);
}
.appbar-inner {
  max-width: 1480px;
  margin: 0 auto;
  padding: 12px 18px;
  display: grid;
  grid-template-columns: minmax(160px, 220px) minmax(260px, 1fr) auto;
  gap: 12px;
  align-items: center;
}
.brand { min-width: 0; }
.brand-title {
  font-size: 18px;
  font-weight: 800;
  letter-spacing: 0;
  color: var(--strong);
}
.brand-sub {
  font-size: 11px;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.searchbox {
  display: grid;
  grid-template-columns: 28px 1fr;
  align-items: center;
  border: 1px solid var(--border);
  background: var(--surface-2);
  border-radius: var(--radius);
  padding: 0 10px;
  min-height: 42px;
}
.searchbox span { color: var(--faint); font-weight: 800; }
.searchbox input {
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--text);
  width: 100%;
  min-width: 0;
}
.bar-actions { display: flex; gap: 8px; align-items: center; justify-content: end; }
.btn, .select {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  min-height: 38px;
  border-radius: var(--radius);
  padding: 0 12px;
  cursor: pointer;
}
.btn:hover, .select:hover { border-color: var(--accent); }
.btn.primary {
  background: var(--strong);
  color: var(--bg);
  border-color: var(--strong);
}
.wrap {
  max-width: 1480px;
  margin: 0 auto;
  padding: 20px 18px 70px;
}
.metrics {
  display: grid;
  grid-template-columns: repeat(6, minmax(120px, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}
.metric, .domain-card, .panel, .result, .section-row, .resource-row {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
}
.metric { padding: 12px; min-height: 78px; }
.metric .num { font-size: 24px; font-weight: 850; color: var(--strong); font-variant-numeric: tabular-nums; }
.metric .label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
.domain-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(150px, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}
.domain-card {
  padding: 12px;
  min-height: 156px;
  cursor: pointer;
  border-top: 4px solid var(--domain-color);
}
.domain-card.active { outline: 2px solid color-mix(in srgb, var(--domain-color) 65%, transparent); }
.domain-card h2 { margin: 0 0 6px; font-size: 16px; letter-spacing: 0; }
.domain-card p { margin: 0; color: var(--muted); font-size: 12px; }
.domain-card .counts { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 7px;
  min-height: 24px;
  border-radius: 999px;
  background: var(--surface-2);
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
}
.progress {
  margin-top: 10px;
  height: 8px;
  border: 1px solid var(--border);
  border-radius: 999px;
  overflow: hidden;
  background: var(--surface-2);
}
.progress span { display: block; height: 100%; width: 0; background: var(--domain-color, var(--accent)); }
.workspace {
  display: grid;
  grid-template-columns: 340px minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}
.sidebar {
  position: sticky;
  top: 82px;
  display: grid;
  gap: 12px;
}
.panel { padding: 14px; }
.panel h2, .main-title h2 {
  margin: 0;
  font-size: 15px;
  letter-spacing: 0;
}
.panel-head, .main-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}
.roadmap-list { display: grid; gap: 8px; }
.roadmap-step {
  border-left: 3px solid var(--accent-2);
  padding: 4px 0 4px 10px;
}
.roadmap-step .phase { color: var(--faint); font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: .06em; }
.roadmap-step .title { font-size: 13px; font-weight: 800; }
.roadmap-step .focus { font-size: 12px; color: var(--muted); margin-top: 2px; }
.additions { display: grid; gap: 8px; }
.addition {
  padding: 9px;
  background: var(--surface-2);
  border-radius: var(--radius);
}
.addition strong { font-size: 13px; }
.addition p { margin: 4px 0 0; color: var(--muted); font-size: 12px; }
.mainpane { min-width: 0; display: grid; gap: 12px; }
.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px;
}
.filter-group { display: flex; flex-wrap: wrap; gap: 6px; }
.chip {
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--muted);
  border-radius: 999px;
  padding: 7px 10px;
  min-height: 34px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 800;
}
.chip.active {
  background: var(--strong);
  color: var(--bg);
  border-color: var(--strong);
}
.results, .sections, .resources { display: grid; gap: 10px; }
.result {
  padding: 12px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 10px;
  border-left: 4px solid var(--domain-color, var(--accent));
}
.result h3 { margin: 0 0 5px; font-size: 15px; letter-spacing: 0; }
.result p { margin: 0; color: var(--muted); font-size: 13px; }
.result-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}
.result-actions {
  display: grid;
  grid-template-columns: 1fr;
  align-content: start;
  gap: 6px;
  min-width: 104px;
}
.mini-btn {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface-2);
  color: var(--text);
  padding: 6px 8px;
  min-height: 32px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 800;
  text-decoration: none;
  text-align: center;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.mini-btn.done, .mini-btn.bookmarked { background: var(--strong); color: var(--bg); border-color: var(--strong); }
.section-row {
  padding: 11px 12px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 8px;
  border-left: 4px solid var(--domain-color, var(--accent));
}
.section-row h3 { margin: 0; font-size: 14px; }
.section-row p { margin: 4px 0 0; color: var(--muted); font-size: 12px; }
.resource-row {
  padding: 11px 12px;
  display: grid;
  gap: 6px;
}
.resource-row a { font-weight: 800; text-decoration: none; }
.empty {
  padding: 28px;
  text-align: center;
  color: var(--muted);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
}
.load-row { display: flex; justify-content: center; padding: 8px 0 4px; }
.hidden { display: none !important; }
@media (max-width: 1180px) {
  .metrics { grid-template-columns: repeat(3, minmax(120px, 1fr)); }
  .domain-grid { grid-template-columns: repeat(3, minmax(150px, 1fr)); }
  .workspace { grid-template-columns: 1fr; }
  .sidebar { position: static; grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
  .appbar-inner { grid-template-columns: 1fr; }
  .bar-actions {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(72px, 80px) minmax(82px, 92px);
    justify-content: stretch;
  }
  .bar-actions .btn, .bar-actions .select { width: 100%; min-width: 0; padding-left: 8px; padding-right: 8px; }
  .metrics, .domain-grid, .sidebar { grid-template-columns: 1fr; }
  .result, .section-row { grid-template-columns: 1fr; }
  .result-actions { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
</head>
<body>
<script id="hub-data" type="application/json">${json}</script>
<header class="appbar">
  <div class="appbar-inner">
    <div class="brand">
      <div class="brand-title">Learning Hub</div>
      <div class="brand-sub">One index across DSA, systems, CS, behavioral, AI, and cloud</div>
    </div>
    <label class="searchbox">
      <span>/</span>
      <input id="search" autocomplete="off" placeholder="Search concepts, problems, companies, resources, sections">
    </label>
    <div class="bar-actions">
      <select id="quick-jump" class="select" title="Open source site">
        <option value="">Open site</option>
      </select>
      <button class="btn" id="theme">Theme</button>
      <button class="btn primary" id="random">Random</button>
    </div>
  </div>
</header>
<main class="wrap">
  <section class="metrics" id="metrics"></section>
  <section class="domain-grid" id="domains"></section>
  <div class="workspace">
    <aside class="sidebar">
      <section class="panel">
        <div class="panel-head"><h2>Roadmap</h2><span class="pill" id="roadmap-count"></span></div>
        <div class="roadmap-list" id="roadmap"></div>
      </section>
      <section class="panel">
        <div class="panel-head"><h2>Added Lanes</h2><span class="pill">gap fill</span></div>
        <div class="additions" id="additions"></div>
      </section>
    </aside>
    <section class="mainpane">
      <div class="filters">
        <div class="filter-group" id="type-filter"></div>
        <div class="filter-group" id="status-filter"></div>
        <div class="filter-group" id="difficulty-filter"></div>
        <button class="chip" id="clear">Clear</button>
      </div>
      <section>
        <div class="main-title"><h2 id="results-title">Catalog</h2><span class="pill" id="result-count"></span></div>
        <div class="results" id="results"></div>
        <div class="load-row"><button class="btn hidden" id="load-more">Load more</button></div>
      </section>
      <section>
        <div class="main-title"><h2>Section Map</h2><span class="pill" id="section-count"></span></div>
        <div class="sections" id="sections"></div>
      </section>
      <section>
        <div class="main-title"><h2>Resource Library</h2><span class="pill" id="resource-count"></span></div>
        <div class="resources" id="resources"></div>
      </section>
    </section>
  </div>
</main>
<script>
(function () {
  const data = JSON.parse(document.getElementById("hub-data").textContent);
  const byDomain = Object.fromEntries(data.sources.map(function (s) { return [s.key, s]; }));
  const state = { domain: "all", type: "all", status: "all", diff: "all", q: "", shown: 80 };
  const themeKey = "learning_hub_theme_v1";

  function qs(id) { return document.getElementById(id); }
  function esc(value) {
    return String(value || "").replace(/[&<>"']/g, function (ch) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch];
    });
  }
  function readSet(key) {
    try { return new Set(JSON.parse(localStorage.getItem(key) || "[]")); }
    catch (_e) { return new Set(); }
  }
  function writeSet(key, set) { localStorage.setItem(key, JSON.stringify(Array.from(set))); }
  function storage(item) { return byDomain[item.domain].storage; }
  function isDone(item) { return readSet(storage(item).done).has(item.key); }
  function isBookmarked(item) { return readSet(storage(item).bookmark).has(item.key); }
  function toggleSet(key, value) {
    const set = readSet(key);
    if (set.has(value)) set.delete(value); else set.add(value);
    writeSet(key, set);
  }
  function pct(done, total) { return total ? Math.round((done / total) * 100) : 0; }
  function domainDone(source) {
    const set = readSet(source.storage.done);
    const valid = new Set(data.items.filter(function (i) { return i.domain === source.key; }).map(function (i) { return i.key; }));
    return Array.from(set).filter(function (key) { return valid.has(key); }).length;
  }
  function currentItems() {
    const q = state.q.toLowerCase();
    return data.items.filter(function (item) {
      if (state.domain !== "all" && item.domain !== state.domain) return false;
      if (state.type !== "all" && item.type !== state.type) return false;
      if (state.status === "done" && !isDone(item)) return false;
      if (state.status === "open" && isDone(item)) return false;
      if (state.status === "bookmarked" && !isBookmarked(item)) return false;
      if (state.diff !== "all" && item.diff !== state.diff) return false;
      if (q && !item.search.includes(q)) return false;
      return true;
    });
  }
  function currentResources() {
    const q = state.q.toLowerCase();
    return data.resources.filter(function (res) {
      if (state.domain !== "all" && res.domain !== state.domain) return false;
      if (!q) return true;
      return [res.title, res.source, res.domainTitle, res.section, res.subsection].join(" ").toLowerCase().includes(q);
    });
  }
  function renderMetrics() {
    const done = data.sources.reduce(function (sum, s) { return sum + domainDone(s); }, 0);
    const metrics = [
      [data.stats.domains, "source sites"],
      [data.stats.sections, "sections"],
      [data.stats.subsections, "subsections"],
      [data.stats.problems, "unique problems"],
      [data.stats.concepts, "concepts"],
      [done + " / " + data.stats.items, "completed"],
    ];
    qs("metrics").innerHTML = metrics.map(function (m) {
      return '<article class="metric"><div class="num">' + esc(m[0]) + '</div><div class="label">' + esc(m[1]) + '</div></article>';
    }).join("");
  }
  function renderDomains() {
    qs("domains").innerHTML = data.sources.map(function (source) {
      const done = domainDone(source);
      const percent = pct(done, source.itemCount);
      return '<article class="domain-card ' + (state.domain === source.key ? "active" : "") + '" data-domain="' + esc(source.key) + '" style="--domain-color:' + esc(source.color) + '">' +
        '<h2>' + esc(source.title) + '</h2>' +
        '<p>' + esc(source.summary) + '</p>' +
        '<div class="counts"><span class="pill">' + source.sections.length + ' sections</span><span class="pill">' + source.itemCount + ' ' + esc(source.progressLabel) + '</span><span class="pill">' + source.resourceCount + ' resources</span></div>' +
        '<div class="progress" title="' + percent + '% complete"><span style="width:' + percent + '%"></span></div>' +
      '</article>';
    }).join("");
    document.querySelectorAll(".domain-card").forEach(function (card) {
      card.addEventListener("click", function () {
        state.domain = state.domain === card.dataset.domain ? "all" : card.dataset.domain;
        state.shown = 80;
        render();
      });
    });
  }
  function makeChip(group, value, label, active) {
    return '<button class="chip ' + (active ? "active" : "") + '" data-group="' + group + '" data-value="' + value + '">' + esc(label) + '</button>';
  }
  function renderFilters() {
    qs("type-filter").innerHTML =
      makeChip("type", "all", "All", state.type === "all") +
      makeChip("type", "problem", "Problems", state.type === "problem") +
      makeChip("type", "concept", "Concepts", state.type === "concept");
    qs("status-filter").innerHTML =
      makeChip("status", "all", "Any status", state.status === "all") +
      makeChip("status", "open", "Open", state.status === "open") +
      makeChip("status", "done", "Done", state.status === "done") +
      makeChip("status", "bookmarked", "Bookmarked", state.status === "bookmarked");
    qs("difficulty-filter").innerHTML =
      makeChip("diff", "all", "Any difficulty", state.diff === "all") +
      makeChip("diff", "E", "Easy", state.diff === "E") +
      makeChip("diff", "M", "Medium", state.diff === "M") +
      makeChip("diff", "H", "Hard", state.diff === "H");
    document.querySelectorAll(".chip[data-group]").forEach(function (chip) {
      chip.addEventListener("click", function () {
        state[chip.dataset.group] = chip.dataset.value;
        state.shown = 80;
        render();
      });
    });
  }
  function itemHtml(item) {
    const source = byDomain[item.domain];
    const done = isDone(item);
    const bookmarked = isBookmarked(item);
    const tags = [
      source.label,
      item.type === "problem" ? "LC " + item.key : item.key,
      item.diff ? ({ E: "Easy", M: "Medium", H: "Hard" }[item.diff] || item.diff) : "",
      item.section,
      item.subsection,
    ].filter(Boolean);
    const resources = (item.resources || []).slice(0, 2).map(function (r) {
      return '<a class="mini-btn" href="' + esc(r.url) + '" target="_blank" rel="noopener">' + esc(r.title) + '</a>';
    }).join("");
    const external = item.url ? '<a class="mini-btn" href="' + esc(item.url) + '" target="_blank" rel="noopener">External</a>' : "";
    return '<article class="result" style="--domain-color:' + esc(source.color) + '">' +
      '<div><h3>' + esc(item.title) + '</h3><p>' + esc(item.description || "") + '</p>' +
      '<div class="result-meta">' + tags.map(function (t) { return '<span class="pill">' + esc(t) + '</span>'; }).join("") + '</div></div>' +
      '<div class="result-actions">' +
        '<button class="mini-btn ' + (done ? "done" : "") + '" data-done="' + esc(item.id) + '">' + (done ? "Done" : "Mark done") + '</button>' +
        '<button class="mini-btn ' + (bookmarked ? "bookmarked" : "") + '" data-bookmark="' + esc(item.id) + '">' + (bookmarked ? "Saved" : "Save") + '</button>' +
        '<a class="mini-btn" href="' + esc(item.link) + '">Open page</a>' + external + resources +
      '</div></article>';
  }
  function renderResults() {
    const items = currentItems();
    qs("result-count").textContent = items.length + " matches";
    qs("results-title").textContent = state.domain === "all" ? "Catalog" : byDomain[state.domain].title + " Catalog";
    const visible = items.slice(0, state.shown);
    qs("results").innerHTML = visible.length ? visible.map(itemHtml).join("") : '<div class="empty">No catalog items match the current filters.</div>';
    qs("load-more").classList.toggle("hidden", items.length <= state.shown);
    document.querySelectorAll("[data-done]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const item = data.items.find(function (i) { return i.id === btn.dataset.done; });
        toggleSet(storage(item).done, item.key);
        render();
      });
    });
    document.querySelectorAll("[data-bookmark]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const item = data.items.find(function (i) { return i.id === btn.dataset.bookmark; });
        toggleSet(storage(item).bookmark, item.key);
        render();
      });
    });
  }
  function renderSections() {
    const sources = state.domain === "all" ? data.sources : [byDomain[state.domain]];
    const rows = [];
    sources.forEach(function (source) {
      source.sections.forEach(function (section) {
        if (state.q) {
          const hay = [source.title, section.title, section.tagline, section.rows.join(" ")].join(" ").toLowerCase();
          if (!hay.includes(state.q.toLowerCase())) return;
        }
        rows.push({ source: source, section: section });
      });
    });
    qs("section-count").textContent = rows.length + " shown";
    qs("sections").innerHTML = rows.slice(0, 60).map(function (row) {
      return '<article class="section-row" style="--domain-color:' + esc(row.source.color) + '">' +
        '<div><h3>' + esc(row.source.label) + ' / ' + esc(row.section.title) + '</h3><p>' + esc(row.section.tagline || row.section.meta || "") + '</p>' +
        '<div class="result-meta"><span class="pill">' + row.section.itemCount + ' items</span><span class="pill">' + row.section.subsections.length + ' subsections</span><span class="pill">' + row.section.resourceCount + ' resources</span></div></div>' +
        '<a class="mini-btn" href="' + esc(row.section.link) + '">Open</a></article>';
    }).join("") || '<div class="empty">No sections match the current filters.</div>';
  }
  function renderResources() {
    const resources = currentResources();
    qs("resource-count").textContent = resources.length + " resources";
    qs("resources").innerHTML = resources.slice(0, 80).map(function (res) {
      const source = byDomain[res.domain];
      return '<article class="resource-row" style="--domain-color:' + esc(source.color) + '">' +
        '<a href="' + esc(res.url) + '" target="_blank" rel="noopener">' + esc(res.title) + '</a>' +
        '<div class="result-meta"><span class="pill">' + esc(source.label) + '</span>' +
        (res.section ? '<span class="pill">' + esc(res.section) + '</span>' : '') +
        (res.source ? '<span class="pill">' + esc(res.source) + '</span>' : '') +
        '</div></article>';
    }).join("") || '<div class="empty">No resources match the current filters.</div>';
  }
  function renderRoadmap() {
    qs("roadmap-count").textContent = data.roadmap.length + " phases";
    qs("roadmap").innerHTML = data.roadmap.map(function (step) {
      return '<div class="roadmap-step"><div class="phase">' + esc(step.phase) + '</div><div class="title">' + esc(step.title) + '</div><div class="focus">' + esc(step.focus) + '</div><div class="result-meta">' + step.domains.map(function (d) { return '<span class="pill">' + esc(d) + '</span>'; }).join("") + '</div></div>';
    }).join("");
    qs("additions").innerHTML = data.additions.map(function (add) {
      return '<div class="addition"><strong>' + esc(add.area) + '</strong><p>' + esc(add.why) + '</p><div class="result-meta">' + add.topics.slice(0, 4).map(function (t) { return '<span class="pill">' + esc(t) + '</span>'; }).join("") + '</div></div>';
    }).join("");
  }
  function renderJump() {
    qs("quick-jump").innerHTML = '<option value="">Open site</option>' + data.sources.map(function (source) {
      return '<option value="' + esc(source.file) + '">' + esc(source.title) + '</option>';
    }).join("");
  }
  function render() {
    renderMetrics();
    renderDomains();
    renderFilters();
    renderResults();
    renderSections();
    renderResources();
  }

  const savedTheme = localStorage.getItem(themeKey);
  if (savedTheme === "dark" || (!savedTheme && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
    document.documentElement.classList.add("dark");
  }
  qs("theme").addEventListener("click", function () {
    const isDark = document.documentElement.classList.toggle("dark");
    localStorage.setItem(themeKey, isDark ? "dark" : "light");
  });
  qs("search").addEventListener("input", function (event) {
    state.q = event.target.value.trim().toLowerCase();
    state.shown = 80;
    render();
  });
  qs("clear").addEventListener("click", function () {
    state.domain = "all"; state.type = "all"; state.status = "all"; state.diff = "all"; state.q = ""; state.shown = 80;
    qs("search").value = "";
    render();
  });
  qs("load-more").addEventListener("click", function () {
    state.shown += 80;
    renderResults();
  });
  qs("random").addEventListener("click", function () {
    const items = currentItems();
    if (!items.length) return;
    const pick = items[Math.floor(Math.random() * items.length)];
    window.location.href = pick.link;
  });
  qs("quick-jump").addEventListener("change", function (event) {
    if (event.target.value) window.location.href = event.target.value;
  });

  renderJump();
  renderRoadmap();
  render();
})();
</script>
</body>
</html>
`;
}

function siteNavStyle() {
  return `<style id="site-nav-style">
.site-nav {
  position: sticky; top: 0; z-index: 80;
  display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
  margin: 0 0 14px; padding: 10px 12px;
  border: 1px solid var(--border); border-radius: 10px;
  background:
    linear-gradient(90deg, rgba(47,111,221,.16), rgba(224,71,104,.12), rgba(42,168,118,.10)),
    color-mix(in srgb, var(--bg-elev, var(--bg-card, #fff)) 92%, transparent);
  backdrop-filter: blur(14px); box-shadow: var(--shadow-card, 0 1px 3px rgba(0,0,0,.12));
}
.site-brand { display: grid; gap: 1px; color: var(--text); text-decoration: none; min-width: 180px; }
.site-brand strong { font-size: 14px; letter-spacing: 0; }
.site-brand span { font-size: 11px; color: var(--text-faint, var(--text-dim)); }
.site-nav-toggle { position: absolute; opacity: 0; pointer-events: none; }
.site-nav-menu {
  display: none; min-height: 34px; padding: 0 10px; border-radius: 7px;
  border: 1px solid var(--border); background: var(--bg-card); color: var(--text);
  align-items: center; cursor: pointer; font-size: 12px; font-weight: 800;
}
.site-links { display: flex; flex: 1; min-width: 260px; gap: 6px; flex-wrap: wrap; align-items: center; }
.site-links a, .site-theme-button {
  display: inline-flex; align-items: center; justify-content: center; min-height: 32px;
  padding: 5px 9px; border-radius: 7px; border: 1px solid var(--border);
  background: var(--bg-card); color: var(--text-dim); text-decoration: none;
  font-size: 12px; font-weight: 800; white-space: nowrap; cursor: pointer;
}
.site-links a, .site-theme-button { transition: border-color .15s ease, color .15s ease, transform .15s ease; }
.site-links a:hover, .site-theme-button:hover { border-color: var(--accent); color: var(--text); transform: translateY(-1px); }
.site-links a.current { background: var(--accent); border-color: var(--accent); color: white; }
.site-links a[href*="interview_prep"] { border-color: rgba(224,71,104,.45); }
.site-theme-button { margin-left: auto; font-family: inherit; }
.site-progress { color: var(--text-faint, var(--text-dim)); font-size: 11px; font-weight: 800; margin-left: 2px; }
.learning-coverage {
  background: var(--bg-elev); border: 1px solid var(--border); border-radius: 12px;
  padding: 14px 18px; margin: 16px 0 22px; box-shadow: var(--shadow-card);
}
.learning-coverage h2 { margin: 0 0 6px; font-size: 16px; letter-spacing: 0; }
.learning-coverage p { margin: 0; color: var(--text-dim); font-size: 13px; }
.coverage-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.coverage-pills span, .coverage-links a {
  display: inline-flex; align-items: center; min-height: 25px; padding: 3px 8px;
  border-radius: 999px; background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-dim); font-size: 11px; font-weight: 800; text-decoration: none;
}
.coverage-links { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.source-extract {
  background: var(--bg-elev); border: 1px solid var(--border); border-radius: 10px;
  padding: 16px 18px; margin: 16px 0 22px; box-shadow: var(--shadow-card);
  transition: box-shadow .2s ease;
}
.source-extract h2 { margin: 0 0 6px; font-size: 17px; letter-spacing: 0; }
.source-extract p { margin: 0; color: var(--text-dim); font-size: 13px; }
.source-extract-grid {
  display: grid; gap: 10px; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  margin-top: 12px;
}
.source-extract-card {
  border: 1px solid var(--border); border-radius: 8px; background: var(--bg-card); padding: 12px;
}
.source-extract-card h3 { margin: 0 0 6px; font-size: 14px; letter-spacing: 0; }
.source-extract-card ul { margin: 0; padding-left: 18px; color: var(--text-dim); font-size: 12px; }
.source-extract-card li { margin: 3px 0; }
.source-status {
  display: inline-flex; margin-bottom: 7px; min-height: 22px; align-items: center;
  padding: 2px 7px; border-radius: 999px; border: 1px solid var(--border);
  color: var(--accent); font-size: 10px; font-weight: 900; text-transform: uppercase;
}
.source-direct-links { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.source-direct-links a {
  display: inline-flex; align-items: center; min-height: 25px; padding: 3px 8px;
  border-radius: 999px; background: var(--bg-card); border: 1px solid var(--border);
  color: var(--text-dim); font-size: 11px; font-weight: 800; text-decoration: none;
}
.source-direct-links a:hover { border-color: var(--accent); color: var(--text); }
.qa-name { display: grid; gap: 3px; }
.qa-question { font-weight: 800; color: var(--text); }
.qa-answer { color: var(--text-dim); font-size: 12px; font-weight: 500; }
@media (max-width: 760px) {
  .site-nav { align-items: stretch; }
  .site-brand { flex: 1; min-width: 0; }
  .site-nav-menu { display: inline-flex; }
  .site-links { display: none; flex-basis: 100%; min-width: 0; grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .site-nav-toggle:checked ~ .site-links { display: grid; }
  .site-links a, .site-theme-button { width: 100%; }
  .site-theme-button { margin-left: 0; }
}
</style>`;
}

function siteNavHtml(source) {
  // Retired: assets/learning-hub-shared.js renders one navbar for every page.
  void source;
  return "";
}
function legacySiteNavHtml(source) {
  const links = sourceDefs.map((target) => {
    const currentAttrs = target.key === source.key ? ' class="current" aria-current="page"' : "";
    return `<a${currentAttrs} href="${escHtml(target.file)}">${escHtml(target.label)}</a>`;
  }).join("");
  return `<nav class="site-nav" aria-label="Learning site navigation">
  <a class="site-brand" href="index.html"><strong>Taran's Learning Hub</strong><span>${escHtml(source.title)}</span></a>
  <input class="site-nav-toggle" id="site-nav-toggle" type="checkbox" aria-label="Toggle site menu">
  <label class="site-nav-menu" for="site-nav-toggle">Menu</label>
  <div class="site-links">
    <a${source.key === "hub" ? ' class="current" aria-current="page"' : ""} href="index.html">Hub</a>
    ${links}
    <button class="site-theme-button" type="button" data-site-theme-toggle>Theme</button>
    <span class="site-progress">Progress: <span data-site-nav-progress>saved locally</span></span>
  </div>
</nav>`;
}

function siteNavScript() {
  return "";
}
function legacySiteNavScript() {
  return `<script id="site-nav-script">
(function () {
  const progress = document.querySelector("[data-site-nav-progress]");
  function refreshProgress() {
    const pageProgress = document.getElementById("overall-pct");
    if (progress && pageProgress) progress.textContent = pageProgress.textContent.trim();
  }
  refreshProgress();
  const pageProgress = document.getElementById("overall-pct");
  if (progress && pageProgress && "MutationObserver" in window) {
    new MutationObserver(refreshProgress).observe(pageProgress, {
      childList: true,
      characterData: true,
      subtree: true
    });
  }
  setTimeout(refreshProgress, 120);
  document.addEventListener("click", function (event) {
    if (event.target.closest(".done-check, .solve-check, .bookmark-star")) setTimeout(refreshProgress, 80);
  });
  const themeButton = document.querySelector("[data-site-theme-toggle]");
  if (themeButton) {
    themeButton.addEventListener("click", function () {
      const pageThemeButton = document.getElementById("theme-toggle");
      if (pageThemeButton) pageThemeButton.click();
      else document.documentElement.classList.toggle("light");
    });
  }
})();
</script>`;
}

function coveragePanelHtml(source) {
  const coverage = coverageBySource[source.key];
  if (!coverage) return "";
  const topics = coverage.topics.map((topic) => `<span>${escHtml(topic)}</span>`).join("");
  const links = coverage.resources.map(([title, url]) => `<a href="${escHtml(url)}" target="_blank" rel="noopener">${escHtml(title)}</a>`).join("");
  return `<section class="learning-coverage" id="coverage-check">
  <h2>${escHtml(coverage.title)}</h2>
  <p>${escHtml(coverage.notes[0])}</p>
  <div class="coverage-pills">${topics}</div>
  <div class="coverage-links">${links}</div>
</section>`;
}

function linkChips(links, limit = links.length) {
  return links
    .slice(0, limit)
    .map(([title, url]) => `<a href="${escHtml(url)}" target="_blank" rel="noopener">${escHtml(title)}</a>`)
    .join("");
}

function listItems(items) {
  return items.map((item) => `<li>${escHtml(item)}</li>`).join("");
}

function systemDesignSourceExtractHtml() {
  const gfgCards = gfgSystemDesignOutline.map((group) => `<article class="source-extract-card">
    <span class="source-status">${escHtml(group.status)}</span>
    <h3>${escHtml(group.group)}</h3>
    <ul>${listItems(group.topics)}</ul>
  </article>`).join("");
  const priority = `<article class="source-extract-card">
    <span class="source-status">Priority gaps</span>
    <h3>Add / strengthen next</h3>
    <ul>${listItems(gfgSystemDesignPriorityGaps)}</ul>
  </article>`;
  const systemDesignCards = [
    `<article class="source-extract-card"><span class="source-status">Comprehensive HLD</span><h3>20-hour HLD path</h3><ul>${listItems(coreHldOutline)}</ul></article>`,
    `<article class="source-extract-card"><span class="source-status">Comprehensive LLD</span><h3>LLD learning path</h3><ul>${listItems(coreLldOutline)}</ul></article>`,
  ].join("");
  return `<aside class="source-extract" id="system-design-source-extracts">
  <h2>Extracted Source Map: GFG and DesignGurus</h2>
  <p>Structured curriculum roadmap organizing foundational concepts, distributed patterns, and case studies across HLD and LLD.</p>
  <div class="source-direct-links">${linkChips(gfgSystemDesignResources)}${linkChips([
    ["Local System Design Tutorial Hub", "System_Design_Tutorial/index.html"],
    ["DesignGurus Grokking Course", "https://www.designgurus.io/course/grokking-the-system-design-interview"],
  ])}</div>
  <div class="source-extract-grid">${priority}${gfgCards}${systemDesignCards}</div>
  <h2 style="margin-top:16px">Direct GFG Topic Links</h2>
  <p>Direct topic links extracted from the GeeksforGeeks System Design tutorial page.</p>
  <div class="source-direct-links">${linkChips(gfgSystemDesignLinks)}</div>
  <h2 style="margin-top:16px">Direct DesignGurus Lesson Links</h2>
  <p>Direct topic links from the Grokking System Design course syllabus.</p>
  <div class="source-direct-links">${linkChips(designGurusSystemDesignLinks)}</div>
</aside>`;
}

function behavioralSourceExtractHtml() {
  const cards = coreBehavioralPatterns.map(([pattern, subs]) => `<article class="source-extract-card">
    <span class="source-status">STAR</span>
    <h3>${escHtml(pattern)}</h3>
    <ul>${subs.map(([sub, url]) => `<li><a href="${escHtml(url)}" target="_blank" rel="noopener">${escHtml(sub)}</a></li>`).join("")}</ul>
  </article>`).join("");
  return `<aside class="source-extract" id="behavioral-source-extracts">
  <h2>Extracted Source Map: Behavioral Interview Sheet</h2>
  <p>8 behavioral patterns and 32 subpatterns structured to help prepare and deliver high-impact STAR responses across interview rounds, with direct practice guides for each subtopic.</p>
  <div class="source-direct-links">${linkChips([
    ["Behavioral Interview Guide", "https://www.techinterviewhandbook.org/behavioral-interview/"],
    ["Amazon Leadership Principles", "https://www.amazon.jobs/content/en/our-workplace/leadership-principles"],
    ["STAR Method Blueprint", "https://www.themuse.com/advice/star-interview-method"],
  ])}</div>
  <div class="source-extract-grid">${cards}</div>
</aside>`;
}

function aiSourceExtractHtml() {
  const cards = dataScienceFoundationsOutline.map((topic) => `<article class="source-extract-card">
    <span class="source-status">Data science</span>
    <h3>${escHtml(topic)}</h3>
    <ul><li>Use this as the ML/statistics foundation bridge for AI engineering interviews.</li></ul>
  </article>`).join("");
  return `<aside class="source-extract" id="ai-source-extracts">
  <h2>Foundations Map: Data Science &amp; Machine Learning</h2>
  <p>13 data science and analytics patterns supporting AI engineering and ML system design interviews.</p>
  <div class="source-direct-links">${linkChips(dataScienceDirectResources)}</div>
  <div class="source-extract-grid">${cards}</div>
</aside>`;
}

function gapSearchContext(key) {
  return {
    sd: "system design",
    cs: "computer science",
    bh: "behavioral interview",
    ai: "AI engineering",
    cloud: "cloud devops architecture",
    interview: "interview preparation",
  }[key] || "";
}

const GAP_VERIFIED_VIDEOS = {
  // Cloud Section 11 gap
  "11.1": { id: "SOTamWNgDKc", title: "AWS Well-Architected Framework: 6 Pillars", channel: "freeCodeCamp.org", start: 39172 },
  "11.2": { id: "SOTamWNgDKc", title: "AWS Organizations & Account Governance", channel: "freeCodeCamp.org", start: 33371 },
  "11.3": { id: "SOTamWNgDKc", title: "AWS Cost Allocation, Budgets & FinOps", channel: "freeCodeCamp.org", start: 41441 },
  "11.4": { id: "3Lis4w4_bBc", title: "Disaster Recovery, High Availability & Fault Tolerance", channel: "ByteByteGo", start: 0 },
  "11.5": { id: "SOTamWNgDKc", title: "AWS Secrets Management & KMS", channel: "freeCodeCamp.org", start: 30420 },
  "11.6": { id: "SOTamWNgDKc", title: "Container Platforms: AWS ECS vs EKS", channel: "freeCodeCamp.org", start: 32722 },
  "11.7": { id: "SOTamWNgDKc", title: "Zero-Trust Architecture & Cloud Security", channel: "freeCodeCamp.org", start: 44750 },
  "11.8": { id: "SOTamWNgDKc", title: "Cloud Migration Patterns & TCO", channel: "freeCodeCamp.org", start: 40475 },
};

function gapConceptLi(cid, name, desc, context, sourceKey = "") {
  const topic = normalizeSearchTopic(name);
  const curLink = sourceKey ? VERIFIED_CONCEPT_LINKS[`${sourceKey}:${cid}`] : null;
  const subPrefix = cid.split(".").slice(0, 2).join(".");
  const verified = GAP_VERIFIED_VIDEOS[subPrefix] || GAP_VERIFIED_VIDEOS[cid];
  let yt;
  if (curLink) {
    yt = `<a class="video" href="https://www.youtube.com/watch?v=${curLink.vid}" data-vtitle="${escHtml(curLink.vtitle)}" data-vchannel="${escHtml(curLink.vchannel)}" data-start="0" data-vdur="" target="_blank" rel="noopener" title="Watch walkthrough: ${escHtml(curLink.vtitle)}">🎬YT</a>`;
  } else if (verified) {
    const timeParam = verified.start ? `&amp;t=${verified.start}s` : "";
    const fullTitle = `${name} — ${verified.title}`;
    yt = `<a class="video" href="https://www.youtube.com/watch?v=${verified.id}${timeParam}" data-vtitle="${escHtml(fullTitle)}" data-vchannel="${escHtml(verified.channel)}" data-start="${verified.start}" target="_blank" rel="noopener" title="YouTube video: ${escHtml(fullTitle)}">🎬YT</a>`;
  } else {
    yt = `<a class="video" href="https://www.youtube.com/results?search_query=${queryEncode(`${topic} ${context} explained`)}" target="_blank" rel="noopener">🔍YT</a>`;
  }
  const docHtml = curLink
    ? `<a href="${escHtml(curLink.doc_url)}" target="_blank" rel="noopener" title="${escHtml(curLink.doc_title)}">🌐Doc</a>`
    : `<a class="" href="https://www.google.com/search?q=${queryEncode(`${topic} ${context} tutorial`)}" target="_blank" rel="noopener">🔍G</a>`;
  return `<li data-cid="${cid}" data-name="${escHtml(name.toLowerCase())}"><div class="done-check" title="Mark as done"></div><div class="bookmark-star" title="Bookmark">☆</div><div><div class="cname">${escHtml(name)}</div><div style="font-size:11.5px;color:var(--text-faint);margin-top:2px">${escHtml(desc)}</div></div><div class="res-links">${yt}${docHtml}</div></li>`;
}

function gapSectionHtml(source) {
  const gap = gapSections[source.key];
  if (!gap) return "";
  const context = gapSearchContext(source.key);
  const total = gap.subsections.reduce((sum, [, , concepts]) => sum + concepts.length, 0);
  const resLinks = gap.resources
    .map(([icon, title, src, url]) => `<a class="res-link" href="${escHtml(url)}" target="_blank" rel="noopener"><span class="res-icon">${icon}</span><span class="res-title">${escHtml(title)}</span><span class="res-source">${escHtml(src)}</span></a>`)
    .join("");
  const subs = gap.subsections
    .map(([subTitle, subDesc, concepts], subIndex) => {
      const tag = `${gap.num}.${subIndex + 1}`;
      const lis = concepts
        .map(([name, desc], conceptIndex) => gapConceptLi(`${tag}.${conceptIndex + 1}`, name, desc, context, source.key))
        .join("");
      return `<div class="subsection"><div class="subsection-head"><span class="subsection-tag">${tag}</span><h3>${escHtml(subTitle)}</h3><span style="font-size:11px;color:var(--text-faint);">${concepts.length} concepts</span></div><div class="subsection-desc">${escHtml(subDesc)}</div><ol class="concepts">${lis}</ol></div>`;
    })
    .join("\n");
  return `<!--gen-gap-start-->
<section class="section" id="section-${gap.num}" style="--section-color:hsl(${gap.hue}, 60%, 55%)">
<div class="section-banner" style="background:linear-gradient(135deg, hsl(${gap.hue}, 65%, 48%), hsl(${gap.hue + 30}, 70%, 55%))">
<div class="num">${gap.num}</div>
<div class="info">
<div class="label">Section ${gap.num} · Gap coverage</div>
<h2>${escHtml(gap.title)}</h2>
<div class="meta">${gap.subsections.length} subsections · ${total} concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="${gap.num}">0 / ${total}</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="${gap.num}"></div></div>
</div>
</div>
<div class="section-desc">
<div class="tagline">${escHtml(gap.tagline)}</div>
<div class="row"><b>When.</b> ${escHtml(gap.when)}</div>
<div class="row"><b>Key idea.</b> ${escHtml(gap.keyIdea)}</div>
</div>
<div class="resources-section"><div class="head" onclick="this.parentElement.classList.toggle('open')"><h4>📚 Learn this domain</h4><div><span class="count">${gap.resources.length} resources</span><span class="chevron">▶</span></div></div><div class="resources-body"><div class="res-grid">${resLinks}</div></div></div>
${subs}
</section>
<!--gen-gap-end-->`;
}

function gapTocEntryHtml(source) {
  const gap = gapSections[source.key];
  if (!gap) return "";
  const total = gap.subsections.reduce((sum, [, , concepts]) => sum + concepts.length, 0);
  return `<!--gen-toc-start--><a href="#section-${gap.num}"><span class="roman">${gap.num}</span><span class="name">${escHtml(gap.title)}</span><span class="cnt">${gap.subsections.length}sec · ${total}</span></a><!--gen-toc-end-->`;
}

function resourceLibraryHtml(source) {
  const lib = resourceLibraries[source.key];
  if (!lib) return "";
  const links = lib.links
    .map(([title, url]) => {
      let sourceLabel = "learning hub";
      try {
        sourceLabel = new URL(url).hostname.replace(/^www\./, "");
      } catch {
        sourceLabel = "learning hub";
      }
      return `<a class="res-link" href="${escHtml(url)}" target="_blank" rel="noopener"><span class="res-icon">🔗</span><span class="res-title">${escHtml(title)}</span><span class="res-source">${escHtml(sourceLabel)}</span></a>`;
    })
    .join("");
  const drills = lib.drills
    ? `<div class="source-extract-grid"><article class="source-extract-card"><span class="source-status">Weekly drills</span><h3>Practice operating system</h3><ul>${listItems(lib.drills)}</ul></article></div>`
    : "";
  return `<aside class="source-extract" id="resource-library-${escHtml(source.key)}">
  <h2>${escHtml(lib.title)}</h2>
  <p>${escHtml(lib.blurb)}</p>
  ${drills}
  <div class="res-grid" style="margin-top:10px">${links}</div>
</aside>`;
}

function sourceExtractHtml(source) {
  const parts = [];
  if (source.key === "sd") parts.push(systemDesignSourceExtractHtml());
  if (source.key === "bh") parts.push(behavioralSourceExtractHtml());
  if (source.key === "ai") parts.push(aiSourceExtractHtml());
  const library = resourceLibraryHtml(source);
  if (library) parts.push(library);
  return parts.join("\n");
}

function stripLeadingDecor(value = "") {
  return clean(value)
    .replace(/^[\p{Extended_Pictographic}\uFE0F\s]+/gu, "")
    .replace(/\s+/g, " ")
    .trim();
}

function queryEncode(value) {
  return encodeURIComponent(value).replace(/%20/g, "+");
}

function normalizeSearchTopic(value = "") {
  let text = stripLeadingDecor(value)
    .replace(/^\[[^\]]+\]\s*/, "")
    .replace(/&#x27;/g, "'")
    .replace(/&amp;/g, "and")
    .replace(/[“”]/g, '"')
    .replace(/[’]/g, "'")
    .replace(/\s+/g, " ")
    .trim();
  const qMatch = text.match(/^q:\s*(.*?)(?:\s+[—-]\s*a:|\s+a:|$)/i);
  if (qMatch) text = qMatch[1];
  text = text
    .replace(/^a:\s*/i, "")
    .replace(/\bq:\s*/gi, "")
    .replace(/\ba:\s*/gi, "")
    .replace(/[^\w\s+#./-]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  text = text
    .replace(/^(how (do you|does|to|can)|what are the|what is the)\s+/i, "")
    .trim();
  const words = text.split(" ");
  const deduped = [];
  for (const word of words) {
    if (word.toLowerCase() !== deduped[deduped.length - 1]?.toLowerCase()) deduped.push(word);
  }
  if (deduped.length > 10) {
    return deduped.slice(0, 10).join(" ").trim();
  }
  return deduped.join(" ").trim();
}

function rewriteProblemSearchLinks(html) {
  return html.replace(/<li\b([^>]*\bdata-lc=["'][^"']+["'][^>]*)>([\s\S]*?)<\/li>/gi, (full, open, body) => {
    const lc = attr(open, "data-lc");
    if (!lc) return full;
    const title = normalizeSearchTopic(first(body, /<a class="pname"[^>]*>([\s\S]*?)<\/a>/i) || attr(open, "data-name"));
    const yt = `https://www.youtube.com/results?search_query=${queryEncode(`leetcode ${lc} ${title} solution`)}`;
    const google = `https://www.google.com/search?q=${queryEncode(`site:geeksforgeeks.org ${title} leetcode`)}`;
    const nextBody = body
      .replace(/https:\/\/www\.youtube\.com\/results\?search_query=[^"']*/gi, yt)
      .replace(/https:\/\/www\.google\.com\/search\?q=[^"']*/gi, google);
    return `<li${open}>${nextBody}</li>`;
  });
}

function rewriteConceptSearchLinks(html, source) {
  const context = {
    sd: "system design",
    cs: "computer science",
    bh: "behavioral interview",
    ai: "AI engineering",
    cloud: "cloud devops architecture",
    interview: "interview preparation",
  }[source.key] || source.title;
  return html.replace(/<li\b([^>]*\bdata-cid=["'][^"']+["'][^>]*)>([\s\S]*?)<\/li>/gi, (full, open, body) => {
    const topic = normalizeSearchTopic(attr(open, "data-name") || first(body, /<div class="cname[^"]*">([\s\S]*?)<\/div>/i));
    if (!topic) return full;
    const yt = `https://www.youtube.com/results?search_query=${queryEncode(`${topic} ${context} explained`)}`;
    const google = `https://www.google.com/search?q=${queryEncode(`${topic} ${context} tutorial`)}`;
    const nextBody = body
      .replace(/https:\/\/www\.youtube\.com\/results\?search_query=[^"']*/gi, yt)
      .replace(/https:\/\/www\.google\.com\/search\?q=[^"']*/gi, google);
    return `<li${open}>${nextBody}</li>`;
  });
}

function formatCloudQa(html) {
  return html.replace(/<div class="cname">Q:\s*([\s\S]*?)\s+[—-]\s*A:\s*([\s\S]*?)<\/div>/gi, (_full, question, answer) => {
    return `<div class="cname qa-name"><span class="qa-question">Q: ${clean(question)}</span><span class="qa-answer">A: ${clean(answer)}</span></div>`;
  });
}

function removeGeneratedPageChrome(html) {
  return html
    .replace(/<link rel="stylesheet" href="assets\/learning-hub-shared\.css">\s*/g, "")
    .replace(/<script src="assets\/learning-hub-shared\.js"><\/script>\s*/g, "")
    .replace(/<style id="site-nav-style">[\s\S]*?<\/style>\s*/g, "")
    .replace(/<script id="site-nav-script">[\s\S]*?<\/script>\s*/g, "")
    .replace(/<nav class="site-nav"[\s\S]*?<\/nav>\s*/g, "")
    .replace(/<section class="learning-coverage" id="coverage-check">[\s\S]*?<\/section>\s*/g, "")
    .replace(/<aside class="source-extract"[\s\S]*?<\/aside>\s*/g, "")
    .replace(/<nav class="nav-bar">[\s\S]*?<\/nav>\s*/g, "")
    .replace(/<div class="home-strip">[\s\S]*?<\/div>\s*/g, "")
    .replace(/<!--gen-gap-start-->[\s\S]*?<!--gen-gap-end-->\s*/g, "")
    .replace(/<!--gen-toc-start-->[\s\S]*?<!--gen-toc-end-->\s*/g, "");
}

function transformSourcePage(source) {
  const filePath = path.join(root, source.file);
  let html = fs.readFileSync(filePath, "utf8");
  if (source.key === 'ai' && html.includes('data-ai-curriculum')) return;
  html = removeGeneratedPageChrome(html);
  const gapHtml = gapSectionHtml(source);
  if (gapHtml) {
    html = html.replace(/<script>window\.SITE_SLUG/, `${gapHtml}\n<script>window.SITE_SLUG`);
    const tocEntry = gapTocEntryHtml(source);
    html = html.replace(/(<nav class="toc">[\s\S]*?)(<\/div>\s*<\/nav>)/, (_m, head, tail) => `${head}${tocEntry}${tail}`);
  }
  html = html.replace(/href=["']hub\.html["']/g, 'href="index.html"');
  html = html.replace(/\bclass=(["'])resources-section\s+open\1/g, 'class=$1resources-section$1');
  html = html.replace(/\bclass=(["'])resources-section\s+open\s+([^"']*)\1/g, 'class=$1resources-section $2$1');
  html = html.replace(/<h1>([\s\S]*?)<\/h1>/i, (_m, title) => `<h1>${escHtml(stripLeadingDecor(title))}</h1>`);
  html = rewriteProblemSearchLinks(html);
  html = rewriteConceptSearchLinks(html, source);
  if (source.key === "cloud") html = formatCloudQa(html);
  html = html.replace("</head>", `<link rel="stylesheet" href="assets/learning-hub-shared.css">\n<script src="assets/learning-hub-shared.js"></script>\n${siteNavStyle()}\n</head>`);
  // siteNavHtml/siteNavScript are retired (the shared script renders the navbar).
  // Only inject when they actually return markup, otherwise every build appends a
  // blank line that nothing strips and the file grows on each run.
  const navMarkup = siteNavHtml(source);
  if (navMarkup) html = html.replace('<div class="wrap">', `<div class="wrap">\n${navMarkup}\n`);
  html = html.replace(/(<nav class="toc">)/, `${coveragePanelHtml(source)}\n${sourceExtractHtml(source)}\n$1`);
  const navScript = siteNavScript();
  if (navScript) html = html.replace("</body>", `${navScript}\n</body>`);
  // one-time cleanup of blank lines earlier builds appended
  html = html.replace(/\n{3,}(?=<\/head>)/g, "\n").replace(/\n{3,}(?=<\/body>)/g, "\n");
  write(source.file, html);
}

function duplicateTitles(values) {
  const counts = new Map();
  for (const value of values.filter(Boolean)) counts.set(value, (counts.get(value) || 0) + 1);
  return [...counts.entries()].filter(([, count]) => count > 1).map(([value, count]) => `${value} (${count})`);
}

function buildContentAudit(data) {
  const lines = [
    "# Taran's Learning Hub Content Audit",
    "",
    `Generated: ${data.generatedAt}`,
    "",
    "## Research References",
    "",
    "- roadmap.sh System Design: https://roadmap.sh/system-design",
    "- roadmap.sh Computer Science: https://roadmap.sh/computer-science",
    "- roadmap.sh AI Engineer: https://roadmap.sh/ai-engineer",
    "- roadmap.sh AWS: https://roadmap.sh/aws",
    "- OpenAI Cookbook: https://cookbook.openai.com/",
    "- AWS Well-Architected Framework: https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html",
    "- Azure Well-Architected Framework: https://learn.microsoft.com/en-us/azure/well-architected/",
    "- OWASP Top 10: https://owasp.org/www-project-top-ten/",
    "- System Design Primer: https://github.com/donnemartin/system-design-primer",
    "- GeeksforGeeks System Design Tutorial: https://www.geeksforgeeks.org/system-design/system-design-tutorial/",
    "- DesignGurus Grokking System Design Interview: https://www.designgurus.io/course/grokking-the-system-design-interview",
    "",
    "## Global Actions Applied",
    "",
    "- Rebuilt the hub as seven page cards only; no global catalog, roadmap, or resource library on the landing page.",
    "- Added a shared cross-site navigation bar to every source page.",
    "- Closed resource dropdown panels by default while preserving click-to-expand behavior.",
    "- Rewrote generated YouTube and Google fallback URLs with cleaner topic-specific query rules.",
    "- Added per-page coverage check panels based on trusted roadmap and official documentation sources.",
    "",
  ];

  for (const source of data.sources) {
    const subsectionTitles = source.sections.flatMap((section) => section.subsections.map((sub) => sub.title));
    const weak = subsectionTitles.filter((title) => /^(misc|general|other|basics?)$/i.test(title) || title.length < 4);
    const dupes = duplicateTitles(subsectionTitles);
    const coverage = coverageBySource[source.key];
    lines.push(`## ${source.title}`);
    lines.push("");
    lines.push(`- Inventory: ${source.sections.length} sections, ${source.sections.reduce((sum, s) => sum + s.subsections.length, 0)} subsections, ${source.itemCount} ${source.progressLabel}, ${source.resourceCount} resources.`);
    lines.push(`- Formatting focus: consistent navigation, closed resources, clean headings, and better fallback search links.`);
    lines.push(`- Duplicate subsection names to review: ${dupes.length ? dupes.slice(0, 8).join(", ") : "none found by title."}`);
    lines.push(`- Weak/generic subsection names to review: ${weak.length ? weak.slice(0, 8).join(", ") : "none found by heuristic."}`);
    if (coverage) {
      lines.push(`- Coverage source: ${coverage.source}.`);
      lines.push(`- ${coverage.auditLabel || "Missing/priority candidates"}: ${coverage.topics.join(", ")}.`);
      lines.push(`- Recommended next resources: ${coverage.resources.map(([title]) => title).join(", ")}.`);
    }
    if (source.key === "sd") {
      lines.push("- Uploaded/source extracts added to page: GeeksforGeeks topic map, DesignGurus direct lesson links, and comprehensive HLD/LLD outlines.");
      lines.push(`- GFG priority gaps: ${gfgSystemDesignPriorityGaps.join(", ")}.`);
      lines.push(`- GFG direct topic links included: ${gfgSystemDesignLinks.length}.`);
      lines.push(`- DesignGurus direct links included: ${designGurusSystemDesignLinks.length}.`);
      lines.push("- GFG extracted outline:");
      for (const group of gfgSystemDesignOutline) lines.push(`  - ${group.group} [${group.status}]: ${group.topics.join(", ")}.`);
      lines.push("- GFG direct topic links:");
      for (const [title, url] of gfgSystemDesignLinks) lines.push(`  - ${title}: ${url}`);
      lines.push("- Comprehensive HLD extracted outline:");
      for (const item of coreHldOutline) lines.push(`  - ${item}.`);
      lines.push("- Comprehensive LLD extracted outline:");
      for (const item of coreLldOutline) lines.push(`  - ${item}.`);
      lines.push("- DesignGurus direct lesson links:");
      for (const [title, url] of designGurusSystemDesignLinks) lines.push(`  - ${title}: ${url}`);
    }
    if (source.key === "bh") {
      lines.push("- Extracted framework added to page: 8 core behavioral patterns and 32 subpatterns for STAR preparation.");
      lines.push("- Behavioral extracted outline:");
      for (const [pattern, subs] of coreBehavioralPatterns) lines.push(`  - ${pattern}: ${subs.map((s) => s[0]).join(", ")}.`);
    }
    if (source.key === "ai") {
      lines.push("- Foundations extract added to page: Data Science & ML curriculum as an AI/ML foundations bridge.");
      lines.push(`- Data Science extracted topics: ${dataScienceFoundationsOutline.join(", ")}.`);
      lines.push("- Data Science direct resources:");
      for (const [title, url] of dataScienceDirectResources) lines.push(`  - ${title}: ${url}`);
    }
    lines.push("");
    lines.push("Sections:");
    for (const section of source.sections) {
      lines.push(`- ${section.title}: ${section.itemCount} items, ${section.subsections.length} subsections, ${section.resourceCount} resources.`);
    }
    lines.push("");
  }
  return `${lines.join("\n")}\n`;
}

function pagesWorkflow() {
  return `name: Deploy static learning hub

on:
  push:
    branches: ["main"]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  deploy:
    environment:
      name: github-pages
      url: \${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      - name: Configure Pages
        uses: actions/configure-pages@v5
      - name: Upload static site
        uses: actions/upload-pages-artifact@v3
        with:
          path: .
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
`;
}

function readme(data) {
  const aiSnapshot = fs.existsSync(path.join(root, 'AI_Engineering_Tutorial/catalog.json'))
    ? JSON.parse(read('AI_Engineering_Tutorial/catalog.json')) : null;
  return `# Taran's Learning Hub

A personal static learning hub generated from the HTML sites in this folder.

## Included sites

${data.sources.map((s) => `- ${s.title}: ${s.itemCount} ${s.progressLabel}, ${s.sections.length} sections, ${s.resourceCount} resources`).join("\n")}

## Added tutorial sub-sites

- DSA Tutorial: \`DSA_Tutorial/index.html\` with 747 generated pages and 699 problem tutorials (one page per problem per pattern; duplicates inside a pattern removed).
- System Design Tutorial Hub: \`System_Design_Tutorial/index.html\` with 15 sections, 62 mapped topics, and 62 bundled markdown lessons.
${aiSnapshot ? `- AI Engineering: \`ai_engineering.html\` and \`AI_Engineering_Tutorial/index.html\` share the complete MIT curriculum snapshot: ${aiSnapshot.counts.phase} core lessons, ${aiSnapshot.counts.manuals} manuals, ${aiSnapshot.counts.practice} labs, ${aiSnapshot.counts.project} projects, ${aiSnapshot.counts.certificationLessons} certification lessons, ${aiSnapshot.counts.cheatsheet} cheat sheets, ${aiSnapshot.counts.path} paths, ${aiSnapshot.counts.glossary} glossary terms, and all ${aiSnapshot.counts.sourceFiles} tracked source files. Revision: \`${aiSnapshot.source.revision}\`.\n` : ''}\
- Interview Prep: \`interview_prep.html\` with answer methods, behavioral stories, Generative AI & LLM systems, Autonomous AI Agents, Forward Deployed Engineering (FDE), AI system design case studies, and a word-by-word transcript runner.

## Current UI

- \`index.html\` and \`hub.html\` show the page entry cards.
- Every page shares one navigation bar and one theme, rendered by \`assets/learning-hub-shared.js\`.
- Resource panels start closed by default.
- Progress and bookmarks are stored locally in the browser and refresh across open tabs.
- DSA and System Design cards/pages link to their deeper local tutorial sub-sites.
- The site has a browser-side password gate for casual access control.

## Local preview

Open \`index.html\` directly, or serve the folder with any static file server.

## GitHub Pages

This repo includes a GitHub Actions workflow at \`.github/workflows/pages.yml\`.
After pushing to the \`main\` branch, GitHub Pages deploys the static site.
The default public URL format is:

\`https://<github-user-or-org>.github.io/<repo-name>/\`
`;
}

function updateSourceNavs() {
  for (const source of sourceDefs) {
    const filePath = path.join(root, source.file);
    const html = fs.readFileSync(filePath, "utf8");
    write(source.file, html.replace(/href=["']hub\.html["']/g, 'href="index.html"'));
  }
}

write("interview_prep.html", interviewPrepHtml());
const data = buildData();
// Preserve the build timestamp when the actual catalogue is unchanged.
const previousDataPath = path.join(root, 'learning-hub-data.json');
if (fs.existsSync(previousDataPath)) {
  const previousData = JSON.parse(fs.readFileSync(previousDataPath, 'utf8'));
  if (JSON.stringify({...data, generatedAt: null}) === JSON.stringify({...previousData, generatedAt: null})) {
    data.generatedAt = previousData.generatedAt;
  }
}
write("learning-hub-data.json", `${JSON.stringify(data, null, 2)}\n`);
const beejChapters = [
  { num: 1, id: "foreword", title: "Foreword" },
  { num: 2, id: "git-basics", title: "Git Basics: Workflow, Staging, Commits & Push" },
  { num: 3, id: "github-how-to-use-it", title: "GitHub: How To Use It (Auth, SSH, CLI & PATs)" },
  { num: 4, id: "the-git-log-and-head", title: "The Git Log and HEAD Reference" },
  { num: 5, id: "branches-and-fast-forward-merges", title: "Branches and Fast-Forward Merges" },
  { num: 6, id: "merge", title: "Merging and Merge Conflicts" },
  { num: 7, id: "using-subdirectories-with-git", title: "Using Subdirectories with Git" },
  { num: 8, id: "ignoring-files-with-.gitignore", title: "Ignoring Files with .gitignore" },
  { num: 9, id: "remotes-repos-in-other-places", title: "Remotes: Repos in Other Places" },
  { num: 10, id: "remote-tracking-branch", title: "Remote Tracking Branches & Upstream" },
  { num: 11, id: "file-states", title: "File States & Lifecycle" },
  { num: 12, id: "diff", title: "Comparing Files with Diff" },
  { num: 13, id: "renaming-and-removing-files", title: "Renaming and Removing Files" },
  { num: 14, id: "collaboration-across-branches", title: "Collaboration across Branches" },
  { num: 15, id: "rebase", title: "Rebasing: Moving Commits & Linear History" },
  { num: 16, id: "stash", title: "Stashing: Temporarily Set Changes Aside" },
  { num: 17, id: "github-forking-and-pull-requests", title: "GitHub: Forking and Pull Requests" },
  { num: 18, id: "revert", title: "Reverting: Undoing Commits Safely" },
  { num: 19, id: "reset", title: "Reset: Moving Branches & HEAD Around (--soft, --mixed, --hard)" },
  { num: 20, id: "the-reference-log-reflog", title: "The Reference Log (reflog) Disaster Recovery" },
  { num: 21, id: "patch-mode-applying-partial-changes", title: "Patch Mode: Applying Partial Changes (git add -p)" },
  { num: 22, id: "cherry-pick-bringing-in-specific-commits", title: "Cherry-Pick: Bringing in Specific Commits" },
  { num: 23, id: "whos-to-blame-for-this-code", title: "Who's to Blame for this Code? (git blame)" },
  { num: 24, id: "configuration", title: "Configuration (~/.gitconfig)" },
  { num: 25, id: "git-aliases", title: "Git Aliases & Productivity Shortcuts" },
  { num: 26, id: "changing-identity", title: "Changing Identity (Author & Committer)" },
  { num: 27, id: "amend", title: "Amending Commits (git commit --amend)" },
  { num: 28, id: "difftool-1", title: "Difftool Setup & Usage" },
  { num: 29, id: "mergetool", title: "Mergetool Setup & Usage" },
  { num: 30, id: "submodules", title: "Submodules: Repos Within Repos" },
  { num: 31, id: "tags", title: "Tags: Labeling Commits (Lightweight & Annotated)" },
  { num: 32, id: "worktrees", title: "Worktrees: Working On Multiple Branches At Once" },
  { num: 33, id: "making-playground", title: "Appendix: Making a Local Playground" },
  { num: 34, id: "editor-get-out", title: "Appendix: Getting Out of Terminal Editors (Vim/Nano)" },
  { num: 35, id: "appendix-errors-and-scary-messages", title: "Appendix: Errors and Scary Messages (Detached HEAD, Non-Fast-Forward)" },
  { num: 36, id: "vim-tutorial", title: "Appendix: Just Enough Vim" },
  { num: 37, id: "appendix-other-references", title: "Appendix: Other References" },
  { num: 38, id: "quick-reference", title: "Quick Reference & Glossary" },
];

const beejSearchItems = beejChapters.map((ch) => ({
  k: "cloud",
  c: `beej-ch-${ch.num}`,
  t: `Beej's Quick Guide to Git · Chapter ${ch.num}: ${ch.title}`,
  s: "Beej's Git Tutorial",
  a: `Git_Tutorial/index.html#chapter-${ch.num}`,
}));

const gitConcepts = [
  { cid: "5.1.1", t: "Git Object Model: Blobs, Trees, Commits & Annotated Tags in .git/objects" },
  { cid: "5.1.2", t: "The Three Trees: Working Directory, Staging Area (Index) & Git Repository" },
  { cid: "5.1.3", t: "Git Diff Internals: Myers vs Histogram Algorithms & Tree Comparisons" },
  { cid: "5.1.4", t: "Atomic Commits, git add -p Patch Staging & Conventional Commit Hygiene" },
  { cid: "5.1.5", t: "File States, Short Status Flags, .gitignore Precedence & git clean" },
  { cid: "5.2.1", t: "Branch Pointers & Workflows: .git/refs/heads/, Trunk-Based Development vs GitFlow" },
  { cid: "5.2.2", t: "Merge Mechanics: Fast-Forward Merges vs True 3-Way Merge Commits (ort)" },
  { cid: "5.2.3", t: "Merge Conflict Anatomy, diff3/zdiff3 Markers & Resolution (git mergetool)" },
  { cid: "5.2.4", t: "git rerere (Reuse Recorded Resolution), Octopus Merges & Merge Base Forensics" },
  { cid: "5.2.5", t: "Modern Git Ergonomics: git switch & git restore vs Overloaded Checkout" },
  { cid: "5.3.1", t: "Linear Rebasing (git rebase), Upstream Replay & --onto Branch Transplanting" },
  { cid: "5.3.2", t: "Interactive Rebasing (git rebase -i): Pick, Squash, Fixup, Reword & Autosquash" },
  { cid: "5.3.3", t: "Merge vs Rebase Trade-Offs, Stacked PRs (--update-refs) & --force-with-lease" },
  { cid: "5.3.4", t: "git cherry-pick, Range Splicing (A..B) & git format-patch / git am Workflows" },
  { cid: "5.3.5", t: "Deep History Surgery: git filter-repo (Purging Secrets & Splitting Monorepos)" },
  { cid: "5.4.1", t: "Git Reflog: Recovering Lost Commits, Deleted Branches & Broken Rebases" },
  { cid: "5.4.2", t: "Git Reset Modes: --soft, --mixed & --hard Demystified" },
  { cid: "5.4.3", t: "Git Revert: Safe Public Undos & Merge Commit Parent Selection (-m 1)" },
  { cid: "5.4.4", t: "Git Bisect: Binary Searching History & Automated Regression Hunting" },
  { cid: "5.4.5", t: "Archaeology & Attribution: git blame -L, .git-blame-ignore-revs & Pickaxe (-S/-G)" },
  { cid: "5.5.1", t: "Git Stash Mechanics: Untracked (-u), Patch (-p), Apply vs Pop & Stash Branch" },
  { cid: "5.5.2", t: "Git Worktrees (git worktree): Parallel Multi-Branch Checkouts & Shared DB" },
  { cid: "5.5.3", t: "Git Submodules vs Git Subtrees for Multi-Repository Dependencies" },
  { cid: "5.5.4", t: "Scaling Massive Monorepos: Shallow, Partial Clones (--filter) & Sparse Checkout" },
  { cid: "5.5.5", t: "Packfiles (.pack/.idx), Delta Compression, commit-graph & git maintenance" },
  { cid: "5.6.1", t: "Hierarchical Config (system/global/local), Conditional includeIf & Aliases" },
  { cid: "5.6.2", t: "Client & Server Git Hooks (.git/hooks/, pre-commit Framework & core.hooksPath)" },
  { cid: "5.6.3", t: "Cryptographic Commit & Tag Signing: SSH Keys (gpg.format=ssh) vs GPG" },
  { cid: "5.6.4", t: "Binary Asset Management: Git LFS (Large File Storage) Pointers & Locking" },
  { cid: "5.6.5", t: "Line Endings (core.autocrlf), .gitattributes & Custom Merge/Diff Drivers" },
  { cid: "5.7.1", t: "Remotes & Refspecs: origin, upstream & Custom Fetch/Push Refspec Mapping" },
  { cid: "5.7.2", t: "git fetch vs git pull (--ff-only / --rebase), --prune & Tracking Branches" },
  { cid: "5.7.3", t: "Fork & Open-Source Collaboration: Upstream Syncing, PR Branches & Tags" },
  { cid: "5.7.4", t: "Git Transport Protocols: SSH Ed25519 Keys, ssh-agent & HTTPS Credential Helpers" },
  { cid: "5.7.5", t: "git bundle Air-Gapped Transfers, --mirror Backups & Bare Repositories" },
  { cid: "5.8.1", t: "Enterprise Pull Requests: Draft PRs, Suggested Changes & Merge Queues" },
  { cid: "5.8.2", t: "Repository Rulesets, Branch Protection, Linear History & Auto-Merge" },
  { cid: "5.8.3", t: "Code Ownership & Automation: .github/CODEOWNERS, Templates & Dependabot" },
  { cid: "5.8.4", t: "GitHub Releases, Annotated SemVer Tags, Changelogs & Packages (GHCR)" },
  { cid: "5.8.5", t: "Org Access Control: GitHub Apps vs Fine-Grained PATs, Deploy Keys & Audit Logs" },
  { cid: "5.9.1", t: "GitHub Actions Core: Events, Jobs, Steps, Needs DAG & Context Expressions" },
  { cid: "5.9.2", t: "Matrix Builds, Concurrency Cancellation (cancel-in-progress) & Path Filters" },
  { cid: "5.9.3", t: "Reusable Workflows (workflow_call), Composite Actions & Mandatory SHA Pinning" },
  { cid: "5.9.4", t: "Secretless Cloud Auth via OIDC (id-token: write), Environments & Caching" },
  { cid: "5.9.5", t: "Hosted vs Self-Hosted Runners (ARC Kubernetes Scale Sets) & Artifacts" },
  { cid: "5.10.1", t: "Secret Scanning & Push Protection: Blocking Credential Leaks Pre-Push" },
  { cid: "5.10.2", t: "Hardening GitHub Actions: pull_request_target Traps, Least Privilege & Injection" },
  { cid: "5.10.3", t: "Supply Chain Attestations: SLSA Provenance, SBOMs & Dependency Review" },
  { cid: "5.10.4", t: "Git Integrity Forensics: git fsck, Dangling Blobs & Garbage Collection" },
  { cid: "5.10.5", t: "Enterprise Migration & Compliance: git fast-export / fast-import & Auditability" },
  { cid: "5.11.1", t: "Error Survival: [rejected] non-fast-forward (fetch first) & Divergent Branches" },
  { cid: "5.11.2", t: "Error Survival: You are in 'detached HEAD' state & Saving Orphaned Commits" },
  { cid: "5.11.3", t: "Error Survival: fatal: refusing to merge unrelated histories" },
  { cid: "5.11.4", t: "Emergency Exit: Escaping Vim/Nano & Aborting Hazardous Git Operations" },
  { cid: "5.11.5", t: "Production Git Runbooks: Reset --hard Recovery, Corrupted .git/index & Bloat Shrinking" },
];

const gitSearchItems = gitConcepts.map((item) => ({
  k: "cloud",
  c: `git-${item.cid}`,
  t: `Git & GitHub · ${item.cid}: ${item.t}`,
  s: "Git & GitHub Version Control Architecture",
  a: `tech_git.html`,
}));

const apiConcepts = [
  { cid: "16.1.1", t: "REST & Resource-Oriented Architecture (ROA): Richardson L0-L3, Verbs & Status Codes" },
  { cid: "16.1.2", t: "HTTP/1.1 vs HTTP/2 Multiplexing vs HTTP/3 (QUIC): HOL Blocking & Connection Reuse" },
  { cid: "16.1.3", t: "GraphQL Architecture: SDL, Resolvers, DataLoader N+1 Batching & Query Cost" },
  { cid: "16.1.4", t: "gRPC & Protocol Buffers (Protobuf v3): Varints, 4 Streaming Modes & Deadlines" },
  { cid: "16.1.5", t: "GraphQL Federation (Apollo Router / Subgraphs) vs BFF & tRPC Patterns" },
  { cid: "16.2.1", t: "WebSockets (ws:// / wss://): Full-Duplex Frames, Heartbeats & Horizontal Fanout" },
  { cid: "16.2.2", t: "Server-Sent Events (SSE): Unidirectional HTTP Streaming, Last-Event-ID & LLM Tokens" },
  { cid: "16.2.3", t: "Outbound Webhooks Engineering: HMAC-SHA256 Signing, Replay Windows & DLQs" },
  { cid: "16.2.4", t: "Long-Running Asynchronous APIs: HTTP 202 Accepted, Polling & Job State Machines" },
  { cid: "16.2.5", t: "AsyncAPI 3.0 & Event-Driven Contracts: Kafka, AMQP, MQTT & CloudEvents" },
  { cid: "16.3.1", t: "Contract-First OpenAPI 3.1 (OAS) & JSON Schema Draft 2020-12" },
  { cid: "16.3.2", t: "API Style Guides & Automated Linting: Spectral, Redocly & Buf CLI (Protobuf)" },
  { cid: "16.3.3", t: "API Versioning Strategies: URI Path vs Media-Type vs Date-Based (Stripe-Version)" },
  { cid: "16.3.4", t: "Backward-Compatible Schema Evolution: Additive Rules, Expand-Contract & Sunset Headers" },
  { cid: "16.3.5", t: "Consumer-Driven Contract Testing (Pact), OpenAPI Diffing & Property Fuzzing" },
  { cid: "16.4.1", t: "Pagination Topologies: Offset-Limit Pitfalls vs Keyset Cursor-Based (RFC 8288 Link)" },
  { cid: "16.4.2", t: "Compound Filtering, Multi-Field Sorting, Sparse Fieldsets & Batch Endpoints" },
  { cid: "16.4.3", t: "HTTP Caching & Conditional Requests: Cache-Control, ETag & If-Match Concurrency" },
  { cid: "16.4.4", t: "Edge CDN Caching & Invalidation: Surrogate Keys, stale-while-revalidate & Cache Poisoning" },
  { cid: "16.4.5", t: "Payload Compression (gzip / br / zstd), Chunked NDJSON & Binary Encodings" },
  { cid: "16.5.1", t: "Rate Limiting Algorithms: Token Bucket, Leaky Bucket, Sliding Window & Redis Lua" },
  { cid: "16.5.2", t: "Adaptive Concurrency Limits, Load Shedding (LIFO/CoDel) & HTTP 429 Headers" },
  { cid: "16.5.3", t: "Idempotency Engineering: Idempotency-Key Atomic Locks & Request Fingerprinting" },
  { cid: "16.5.4", t: "Circuit Breakers, Bulkheads, Jittered Exponential Backoff & Retry Storms" },
  { cid: "16.5.5", t: "End-to-End Timeout Budgets, Deadline Propagation & RFC 9457 ProblemDetails" },
  { cid: "16.6.1", t: "Credential Mechanics: Prefixed/Hashed API Keys, mTLS & DPoP Sender-Constrained Tokens" },
  { cid: "16.6.2", t: "OAuth 2.1 & OpenID Connect (OIDC): Auth Code + PKCE, Client Credentials & BFF" },
  { cid: "16.6.3", t: "JWT Engineering: RS256/ES256/EdDSA Signatures, JWKS Key Rotation & Revocation" },
  { cid: "16.6.4", t: "Authorization Models: Scopes, RBAC, ABAC & ReBAC (Zanzibar / OpenFGA / SpiceDB)" },
  { cid: "16.6.5", t: "Policy-as-Code at the Edge: Open Policy Agent (OPA / Rego), Cedar & Envoy ext_authz" },
  { cid: "16.7.1", t: "Broken Object Level Authorization (BOLA / IDOR) & Broken Function Level Auth (BFLA)" },
  { cid: "16.7.2", t: "Broken Object Property Level Authorization (BOPLA): Mass Assignment & DTO Projection" },
  { cid: "16.7.3", t: "Unrestricted Resource Consumption: GraphQL Depth/Cost Limits, Payload Caps & ReDoS" },
  { cid: "16.7.4", t: "SSRF in Webhooks & URL Fetchers, Strict CORS & CSRF Protections" },
  { cid: "16.7.5", t: "Shadow-API Discovery, WAF/Bot Mitigation, PII Redaction & Secret Leakage" },
  { cid: "16.8.1", t: "API Gateway Topologies: Edge vs Internal Microgateway (Kong, APISIX, Envoy, AWS APIGW)" },
  { cid: "16.8.2", t: "Kubernetes Ingress vs Gateway API (HTTPRoute / GRPCRoute) & Envoy Filter Chains" },
  { cid: "16.8.3", t: "Protocol Translation & Request Shaping: REST-to-gRPC Transcoding & Claim-Check" },
  { cid: "16.8.4", t: "Service Mesh East-West Governance: Istio Ambient vs Sidecars, SPIFFE mTLS & Canaries" },
  { cid: "16.8.5", t: "Multi-Region Active-Active API Routing: Anycast, GeoDNS & Failover Draining" },
  { cid: "16.9.1", t: "Distributed Tracing Across APIs: OpenTelemetry, W3C traceparent & Baggage" },
  { cid: "16.9.2", t: "API Golden Signals & SLOs: p95/p99 Percentiles, Error Budgets & Burn Alerts" },
  { cid: "16.9.3", t: "Structured API Audit Logging, Correlation IDs & High-Cardinality Metric Traps" },
  { cid: "16.9.4", t: "Mock Servers & Sandbox Environments: Prism, WireMock & Deterministic Fault Injection" },
  { cid: "16.9.5", t: "Load & Chaos Testing for APIs: k6, Tail-Latency Benchmarking & Canary Gates" },
  { cid: "16.10.1", t: "Self-Service Developer Portals, Interactive Docs & Time-to-First-Call (TTFC)" },
  { cid: "16.10.2", t: "Multi-Language SDK Engineering: Stainless, Speakeasy, Retries & Pagination Iterators" },
  { cid: "16.10.3", t: "API Monetization, Metering & Quota Tiers: Usage-Based Billing & Entitlements" },
  { cid: "16.10.4", t: "Multi-Tenant API Isolation: Noisy-Neighbor Fair Queuing & Per-Tenant Shards" },
  { cid: "16.10.5", t: "AI-Native & Agentic APIs: Model Context Protocol (MCP), Tool Schemas & Agent Auth" },
  { cid: "16.11.1", t: "Strangler Fig Pattern: Decomposing Monolith Endpoints Behind an Edge Proxy" },
  { cid: "16.11.2", t: "Zero-Downtime API Migrations: Shadow Traffic Mirroring & Dual-Read Verification" },
  { cid: "16.11.3", t: "Retry Storms, Cascading 503s & Connection Pool Exhaustion Incident Runbooks" },
  { cid: "16.11.4", t: "Clock Skew, JWKS Rotation Outages, CORS Preflight Failures & TLS Handshake Triage" },
  { cid: "16.11.5", t: "Staff API Architecture Review Checklist: Latency, Security, Governance & Cost" },
];

const apiSearchItems = apiConcepts.map((item) => ({
  k: "cloud",
  c: `api-${item.cid}`,
  t: `API Architecture · ${item.cid}: ${item.t}`,
  s: "Production API Design & Architecture",
  a: `tech_apis.html`,
}));

const obsConcepts = [
  { cid: "17.1.1", t: "Monitoring vs Observability: Unknown-Unknowns, High-Cardinality Debugging & Wide Events" },
  { cid: "17.1.2", t: "The Four Telemetry Pillars: Metrics, Logs, Distributed Traces & Continuous Profiling" },
  { cid: "17.1.3", t: "Signal Methodologies: Four Golden Signals, RED Method (Services) & USE Method (Resources)" },
  { cid: "17.1.4", t: "OpenTelemetry Semantic Conventions & Resource Attributes (service.*, k8s.*, http.*)" },
  { cid: "17.1.5", t: "Exemplars & Cross-Signal Correlation: Bridging Metrics, Logs (trace_id) & Traces" },
  { cid: "17.2.1", t: "OpenTelemetry Architecture: OTLP (gRPC/HTTP), API vs SDK & W3C Propagation" },
  { cid: "17.2.2", t: "OTel Collector Topologies: Agent DaemonSet vs Gateway Deployment, Receivers & Exporters" },
  { cid: "17.2.3", t: "Collector Resilience & Governance: memory_limiter, batch, OTTL & PII Redaction" },
  { cid: "17.2.4", t: "Zero-Code Auto-Instrumentation vs Manual Spans: K8s OTel Operator & eBPF (Beyla)" },
  { cid: "17.2.5", t: "Head Sampling vs Tail-Based Sampling: Keeping 100% of Errors & Slow Outliers" },
  { cid: "17.3.1", t: "Prometheus Architecture: Pull Scraping, Service Discovery, TSDB Blocks, WAL & Compaction" },
  { cid: "17.3.2", t: "Metric Types: Counter, Gauge, Classic Histogram, Summary & Native Exponential Histograms" },
  { cid: "17.3.3", t: "PromQL Deep Dive: rate() vs irate(), increase(), Aggregations & histogram_quantile()" },
  { cid: "17.3.4", t: "Scaling Prometheus: Recording Rules, Federation, Thanos, Cortex & Grafana Mimir" },
  { cid: "17.3.5", t: "High-Cardinality Explosions: Label Hygiene, metric_relabel_configs & TSDB Budgeting" },
  { cid: "17.4.1", t: "Structured JSON Logging: Canonical Log Lines (Wide Events), Severity & Correlation IDs" },
  { cid: "17.4.2", t: "Log Shippers & Routing: Fluent Bit, Vector & OTel Collector Filelog Pipelines" },
  { cid: "17.4.3", t: "Grafana Loki Architecture: Label-Only Indexing, Object Storage Chunks & LogQL" },
  { cid: "17.4.4", t: "Elasticsearch / OpenSearch vs ClickHouse for Logs: Inverted Indices & Compression" },
  { cid: "17.4.5", t: "Log Governance: Dynamic Sampling, PII/Secret Scrubbing & Tiered Retention" },
  { cid: "17.5.1", t: "Trace & Span Anatomy: Parent-Child Trees, Span Links (Kafka/Async) & Critical Path" },
  { cid: "17.5.2", t: "Context Propagation Across Boundaries: HTTP, gRPC, Kafka Headers & ThreadPools" },
  { cid: "17.5.3", t: "Tracing Backends: Grafana Tempo (Object-Store TraceQL), Jaeger v2 & Cloud Trace" },
  { cid: "17.5.4", t: "Span Metrics Connectors & Service Dependency Graphs: RED Metrics from Traces" },
  { cid: "17.5.5", t: "Real User Monitoring (RUM) to Backend Traces: Browser OTel & Core Web Vitals" },
  { cid: "17.6.1", t: "Continuous Profiling Architecture: <1% Sampling Overhead & Differential Flamegraphs" },
  { cid: "17.6.2", t: "Profiling Engines: Grafana Pyroscope, Parca (eBPF) & OpenTelemetry Profiling" },
  { cid: "17.6.3", t: "Runtime Profilers: Linux perf, JVM JFR/async-profiler, Go pprof & Python py-spy" },
  { cid: "17.6.4", t: "eBPF Observability: Kernel Tracepoints, kprobes, Cilium Hubble & Zero-Overhead Flows" },
  { cid: "17.6.5", t: "Memory Leak, Lock Contention & Tail Latency with Allocation & Off-CPU Flamegraphs" },
  { cid: "17.7.1", t: "Actionable Dashboard Design: Fleet -> Service -> Pod Hierarchy & Latency Heatmaps" },
  { cid: "17.7.2", t: "Dashboards-as-Code: Grafonnet, Terraform, GitOps Provisioning & Data Links" },
  { cid: "17.7.3", t: "Alertmanager Internals: Routing Trees, Grouping, Inhibition, Silences & HA Mesh" },
  { cid: "17.7.4", t: "Symptom-Based vs Cause-Based Alerting: Eliminating Alert Fatigue & Flapping" },
  { cid: "17.7.5", t: "Synthetic Monitoring & Blackbox Probes: Multi-Region Canaries, TLS & DNS Checks" },
  { cid: "17.8.1", t: "Defining Meaningful SLIs: Request-Driven vs Window-Based Availability & Freshness" },
  { cid: "17.8.2", t: "SLO Targets & Composite Availability Math: Why 99.99% Costs 10x More Than 99.9%" },
  { cid: "17.8.3", t: "Error Budgets & Release Velocity: Freeze Policies & Product-SRE Alignment" },
  { cid: "17.8.4", t: "Multi-Window Multi-Burn-Rate (MWMBR) Alerting: Fast Spikes & Slow Leaks" },
  { cid: "17.8.5", t: "SLO-as-Code: Sloth, Pyrra & OpenSLO Generating Prometheus Rules Automatically" },
  { cid: "17.9.1", t: "Chaos Engineering Principles: Steady-State Hypothesis & Blast Radius Containment" },
  { cid: "17.9.2", t: "Kubernetes & Infrastructure Chaos: Chaos Mesh, LitmusChaos & AWS FIS" },
  { cid: "17.9.3", t: "Network & Application Fault Injection: tc netem, Istio Faults & Toxiproxy" },
  { cid: "17.9.4", t: "Load, Soak & Failure-Mode Testing: k6 Steady-State & Failover Validation" },
  { cid: "17.9.5", t: "GameDays & DR Verification: AZ Evacuation, Shuffle Sharding & Failover Drills" },
  { cid: "17.10.1", t: "Incident Command System (ICS): IC, Comms Lead, Ops Lead & Severity Tiers (SEV1-4)" },
  { cid: "17.10.2", t: "Rapid Mitigation First: Feature-Flag Kill Switches, Canary Rollbacks & Traffic Shifting" },
  { cid: "17.10.3", t: "Blameless Postmortems: Moving Beyond Five Whys, Timelines & Action Item SLOs" },
  { cid: "17.10.4", t: "Sustainable On-Call Operations: Runbook Automation, Toil Reduction & Handoffs" },
  { cid: "17.10.5", t: "Observability FinOps: Cardinality Caps, Ingestion Quotas & Cost Attribution" },
  { cid: "17.11.1", t: "Capacity Planning & Saturation Modeling: Little's Law & Load-Test Extrapolation" },
  { cid: "17.11.2", t: "Gray Failures & Partial Outages: Detecting Asymmetric Drops & Zombie Instances" },
  { cid: "17.11.3", t: "Telemetry Pipeline Outage Runbook: OTel Drop Queues, Prometheus OOM & Loki 429s" },
  { cid: "17.11.4", t: "Tail-Latency Spike Triage (p99 Regression): GC, Lock Contention & Noisy Neighbors" },
  { cid: "17.11.5", t: "Staff Observability & SRE Readiness Checklist: Golden Signals, SLOs & DR Proof" },
];

const obsSearchItems = obsConcepts.map((item) => ({
  k: "cloud",
  c: `obs-${item.cid}`,
  t: `Observability & SRE · ${item.cid}: ${item.t}`,
  s: "Observability, OpenTelemetry & SRE Engineering",
  a: `tech_observability.html`,
}));

const webConcepts = [
  { cid: "18.1.1", t: "Critical Rendering Path (CRP): DOM, CSSOM, Render Tree, Layout, Paint & Composite" },
  { cid: "18.1.2", t: "V8 & JS Engine Internals: Call Stack, Heap, Hidden Classes, Inline Caches & GC" },
  { cid: "18.1.3", t: "Event Loop Mechanics: Macrotasks, Microtask Queue (Promise), rAF & Long Tasks" },
  { cid: "18.1.4", t: "Modern ECMAScript Foundations: Closures, Prototypes, ESM Modules & WeakMap" },
  { cid: "18.1.5", t: "Web Workers, SharedArrayBuffer, Service Workers & Off-Main-Thread Compute" },
  { cid: "18.2.1", t: "Semantic HTML5, Document Landmarks, Forms & Native Popover / Dialog APIs" },
  { cid: "18.2.2", t: "Accessibility Engineering (WCAG 2.2): ARIA Roles, Focus Management & Screen Readers" },
  { cid: "18.2.3", t: "Modern CSS Layout Systems: Flexbox, CSS Grid, Subgrid & Intrinsic Sizing" },
  { cid: "18.2.4", t: "CSS Cascade Layers (@layer), Specificity, Custom Properties & @container Queries" },
  { cid: "18.2.5", t: "Design Systems & Styling Architectures: Tailwind CSS v4, CSS Modules & Tokens" },
  { cid: "18.3.1", t: "Structural Typing, Discriminated Unions, unknown vs any & satisfies" },
  { cid: "18.3.2", t: "Generics, Variance (in/out), Constraints & Type-Safe Builder Patterns" },
  { cid: "18.3.3", t: "Type-Level Programming: Conditional Types, infer, Mapped Types & Template Literals" },
  { cid: "18.3.4", t: "tsconfig.json Strictness (noUncheckedIndexedAccess) & Declaration Files (.d.ts)" },
  { cid: "18.3.5", t: "Runtime Boundary Validation: Bridging Static TypeScript with Zod / Valibot" },
  { cid: "18.4.1", t: "React Virtual DOM, Reconciliation Keys & Fiber Cooperative Scheduling" },
  { cid: "18.4.2", t: "Hooks Internals & Rules: useState vs useReducer, Stale Closures & Custom Hooks" },
  { cid: "18.4.3", t: "useEffect Discipline: External Synchronization vs Event Handlers & Derived State" },
  { cid: "18.4.4", t: "Concurrent React 19: useTransition, useDeferredValue, Suspense & useOptimistic" },
  { cid: "18.4.5", t: "Memoization & React Compiler: React.memo, useMemo, useCallback & Auto-Memo" },
  { cid: "18.5.1", t: "Client UI State vs Server Cache: Why Context/Redux Struggles with Remote Data" },
  { cid: "18.5.2", t: "TanStack Query (React Query): Stale-While-Revalidate, Invalidation & Optimistic UI" },
  { cid: "18.5.3", t: "Scalable Client State: Zustand, Jotai Atomic State & XState Finite State Machines" },
  { cid: "18.5.4", t: "Complex Forms & Validation: React Hook Form, Uncontrolled Refs & Server Errors" },
  { cid: "18.5.5", t: "Real-Time Client Sync: WebSockets, SSE Streams & IndexedDB Offline-First" },
  { cid: "18.6.1", t: "Rendering Spectrum: CSR, SSR, SSG, Incremental Static Regeneration (ISR) & PPR" },
  { cid: "18.6.2", t: "React Server Components (RSC) & Server Actions: Zero-Bundle Server Execution" },
  { cid: "18.6.3", t: "Streaming SSR & Nested Suspense Boundaries: Eliminating Request Waterfalls" },
  { cid: "18.6.4", t: "Next.js App Router Internals: Layouts, Route Handlers, Middleware & Caching" },
  { cid: "18.6.5", t: "Full-Stack Type Safety: End-to-End Typed Contracts with tRPC & OpenAPI Codegen" },
  { cid: "18.7.1", t: "Module Formats & Bundlers: ESM vs CJS, Tree Shaking, esbuild, Rollup & Vite HMR" },
  { cid: "18.7.2", t: "Code Splitting & Chunking: Dynamic import(), Route Lazy Loading & Vendor Caching" },
  { cid: "18.7.3", t: "Frontend Monorepos: pnpm Workspaces, Turborepo / Nx Remote Caching & Shared UI" },
  { cid: "18.7.4", t: "Micro-Frontends & Composition: Module Federation vs Monolith Trade-Offs" },
  { cid: "18.7.5", t: "Code Quality & Automation: ESLint Flat Config, Biome/Oxlint, Prettier & Knip" },
  { cid: "18.8.1", t: "Core Web Vitals: LCP (Largest Contentful Paint), INP & CLS Optimization" },
  { cid: "18.8.2", t: "Network & Asset Optimization: Preload, Preconnect, fetchpriority, AVIF & Fonts" },
  { cid: "18.8.3", t: "Main-Thread & List Optimization: TanStack Virtual, Debouncing & scheduler.yield()" },
  { cid: "18.8.4", t: "HTTP/Browser Caching, Compression & Service Worker Workbox Strategies" },
  { cid: "18.8.5", t: "Performance Profiling: Chrome DevTools Flamegraphs, Lighthouse CI & Heap Snapshots" },
  { cid: "18.9.1", t: "XSS Prevention & Content Security Policy (CSP): Nonces, strict-dynamic & Trusted Types" },
  { cid: "18.9.2", t: "Browser Authentication: HttpOnly/SameSite Cookies vs localStorage, CSRF & BFF" },
  { cid: "18.9.3", t: "CORS Preflight Caching, Subresource Integrity (SRI) & Clickjacking Defense" },
  { cid: "18.9.4", t: "Supply-Chain Defense: npm Provenance, Lockfiles, Dependabot & Prototype Pollution" },
  { cid: "18.9.5", t: "Privacy & Third-Party Isolation: Partytown Web Workers, PII Masking & Consent" },
  { cid: "18.10.1", t: "Unit & Component Testing: Vitest, React Testing Library & Accessible Queries" },
  { cid: "18.10.2", t: "Deterministic Network Mocking: Mock Service Worker (MSW) Across Tests & Storybook" },
  { cid: "18.10.3", t: "End-to-End Testing: Playwright Auto-Waiting, Trace Viewer & Parallel CI Sharding" },
  { cid: "18.10.4", t: "Visual Regression & Component Docs: Storybook, Chromatic & Axe A11y Gates" },
  { cid: "18.10.5", t: "Frontend Observability: Sentry Source Maps, Error Boundaries & RUM Telemetry" },
  { cid: "18.11.1", t: "Internationalization (i18n/l10n), Logical CSS RTL Layouts & Native Intl APIs" },
  { cid: "18.11.2", t: "Edge & CDN Deployment: Cloudflare Workers/Vercel, Asset Hashing & Skew Protection" },
  { cid: "18.11.3", t: "Progressive Enhancement, Feature Flags & Graceful Error Recovery (ErrorBoundary)" },
  { cid: "18.11.4", t: "Hydration Mismatch, Infinite Re-Render Loop & Stale-Chunk Incident Runbooks" },
  { cid: "18.11.5", t: "Staff Frontend Architecture Review Checklist: Bundle, A11y, CWV & Security Sign-Off" },
];

const webSearchItems = webConcepts.map((item) => ({
  k: "cloud",
  c: `web-${item.cid}`,
  t: `TypeScript & React · ${item.cid}: ${item.t}`,
  s: "TypeScript, React & Modern Web Architecture",
  a: `tech_web.html`,
}));

const secConcepts = [
  { cid: "19.1.1", t: "Security Principles: CIA Triad, Least Privilege, Defense in Depth & Fail-Safe Defaults" },
  { cid: "19.1.2", t: "Threat Modeling Methodologies: STRIDE, Attack Trees & Data Flow Diagrams" },
  { cid: "19.1.3", t: "Zero-Trust Architecture (NIST SP 800-207): BeyondCorp, IAP & Microsegmentation" },
  { cid: "19.1.4", t: "Vulnerability Taxonomy & Risk Scoring: CVSS v4.0, EPSS, CWE & KEV" },
  { cid: "19.1.5", t: "Secure SDLC (SSDLC): Security Champions, Design Reviews & OpenSSF Scorecards" },
  { cid: "19.2.1", t: "Symmetric & Authenticated Encryption: AES-GCM, ChaCha20-Poly1305 & Nonce Reuse" },
  { cid: "19.2.2", t: "Hashing, Password KDFs & MACs: SHA-256, Argon2id, HMAC & Timing-Safe Compare" },
  { cid: "19.2.3", t: "Asymmetric Crypto & Key Exchange: RSA-OAEP, Ed25519 Signatures & ECDHE" },
  { cid: "19.2.4", t: "TLS 1.3 Internals & PKI: 1-RTT Handshake, X.509 Chains, ACME & mTLS" },
  { cid: "19.2.5", t: "Post-Quantum Cryptography (NIST PQC): ML-KEM (Kyber), ML-DSA & Hybrid TLS" },
  { cid: "19.3.1", t: "Passwordless Auth & MFA: WebAuthn / FIDO2 Passkeys, TOTP & Hardware Keys" },
  { cid: "19.3.2", t: "OAuth 2.1, OIDC & Enterprise SAML 2.0: PKCE, Device Flows & SSO Traps" },
  { cid: "19.3.3", t: "Session & Token Security: HttpOnly Cookies, JWT JWKS Rotation & DPoP Binding" },
  { cid: "19.3.4", t: "Fine-Grained Authorization: RBAC, ABAC, Google Zanzibar (OpenFGA) & Cedar" },
  { cid: "19.3.5", t: "Workload Identity & Secretless Auth: SPIFFE/SPIRE, IAM Roles & OIDC Federation" },
  { cid: "19.4.1", t: "Envelope Encryption & Cloud KMS: DEKs vs KEKs, HSMs, CMEK/BYOK & Rotation" },
  { cid: "19.4.2", t: "Dynamic Secrets & HashiCorp Vault: Ephemeral DB Leases & Transit Encryption" },
  { cid: "19.4.3", t: "Kubernetes Secrets Security: External Secrets Operator, KMS v2 & Sealed Secrets" },
  { cid: "19.4.4", t: "Secret Scanning & Pre-Commit Prevention: GitHub Push Protection, Gitleaks & TruffleHog" },
  { cid: "19.4.5", t: "Break-Glass Secret Revocation & Compromised Credential Rotation Runbooks" },
  { cid: "19.5.1", t: "Injection Attacks & Defenses: SQLi (Parameterized Queries), Command Injection & SSTI" },
  { cid: "19.5.2", t: "Cross-Site Scripting (XSS): Reflected/Stored/DOM XSS, CSP Nonces & Trusted Types" },
  { cid: "19.5.3", t: "Request Forgery & Origin Isolation: CSRF Tokens, SameSite, CORS & Clickjacking" },
  { cid: "19.5.4", t: "Server-Side Request Forgery (SSRF): IMDSv2, DNS Rebinding & Egress Proxies" },
  { cid: "19.5.5", t: "Insecure Deserialization, Path Traversal, XXE & Prototype Pollution" },
  { cid: "19.6.1", t: "OWASP API Security Top 10: BOLA / IDOR, BFLA & Mass Assignment (BOPLA)" },
  { cid: "19.6.2", t: "Service-to-Service Zero Trust: Envoy/Istio mTLS, AuthorizationPolicies & ext_authz" },
  { cid: "19.6.3", t: "Webhook & Event Security: HMAC-SHA256 Replay Windows & Kafka Security" },
  { cid: "19.6.4", t: "Edge Protection: WAF Rulesets, Bot/Credential-Stuffing Defense & L7 DDoS" },
  { cid: "19.6.5", t: "Multi-Tenant Data Isolation: PostgreSQL Row-Level Security (RLS) & Tenant Keys" },
  { cid: "19.7.1", t: "Dependency & Package Risks: Typosquatting, Dependency Confusion & Lockfiles" },
  { cid: "19.7.2", t: "SBOMs & Vulnerability Management: CycloneDX/SPDX, Syft, Trivy, Grype & VEX" },
  { cid: "19.7.3", t: "Build Integrity & Signing: SLSA v1.0 Provenance, Sigstore Cosign & Rekor" },
  { cid: "19.7.4", t: "Hardening CI/CD Pipelines: pull_request_target Traps, OIDC & Ephemeral Runners" },
  { cid: "19.7.5", t: "Container Isolation: Non-Root Distroless/Chainguard, Seccomp, AppArmor & Rootless" },
  { cid: "19.8.1", t: "Cloud IAM Hardening: Permission Boundaries, SCPs & Confused-Deputy Prevention" },
  { cid: "19.8.2", t: "Network Security Architecture: PrivateLink, VPC Flow Logs & Egress Filtering" },
  { cid: "19.8.3", t: "Kubernetes Admission & Policy Engines: Pod Security Standards, Kyverno & OPA" },
  { cid: "19.8.4", t: "Kubernetes Runtime Threat Detection: Falco eBPF, Tetragon & Audit Logs" },
  { cid: "19.8.5", t: "Cloud Security Posture (CSPM) & IaC Scanning: Checkov, Trivy & Drift Detection" },
  { cid: "19.9.1", t: "OWASP Top 10 for LLM Apps: Direct/Indirect Prompt Injection & Prompt Leakage" },
  { cid: "19.9.2", t: "Agentic Security: Excessive Agency, Confused Deputy MCP Tools & Sandboxes" },
  { cid: "19.9.3", t: "RAG & Training Data Security: Document ACL Filtering, Poisoning & Inversion" },
  { cid: "19.9.4", t: "Privacy Engineering: PII Redaction (Presidio), Tokenization & Differential Privacy" },
  { cid: "19.9.5", t: "Automated AI Red-Teaming & Guardrails: Garak, PyRIT, Llama Guard & NeMo" },
  { cid: "19.10.1", t: "Static & Dynamic Analysis in CI: Semgrep/CodeQL (SAST), ZAP/Nuclei (DAST)" },
  { cid: "19.10.2", t: "Security Logging & Detection Engineering: Sigma Rules, SIEM & SOAR Playbooks" },
  { cid: "19.10.3", t: "Penetration Testing & Bug Bounty Triage: Reconnaissance, Burp Suite & Patch SLAs" },
  { cid: "19.10.4", t: "Compliance & Data Governance: SOC 2 Type II, ISO 27001, GDPR & HIPAA Controls" },
  { cid: "19.10.5", t: "Immutable Evidence & Audit Automation: Policy Drift Proofs & CloudTrail Trails" },
  { cid: "19.11.1", t: "Incident Response Lifecycle (NIST SP 800-61): Preparation, Containment & Recovery" },
  { cid: "19.11.2", t: "Cloud & Container Forensics: EBS Snapshots, Memory Dumps & CloudTrail Timelines" },
  { cid: "19.11.3", t: "Ransomware, Leaked AWS/GitHub Keys & Compromised Runner Containment" },
  { cid: "19.11.4", t: "Zero-Day Emergency Response: Virtual Patching at WAF/Envoy & Fleet SBOM Hunting" },
  { cid: "19.11.5", t: "Staff Security Architecture Review Checklist: Threat Model, Crypto & Zero-Trust" },
];

const secSearchItems = secConcepts.map((item) => ({
  k: "cloud",
  c: `sec-${item.cid}`,
  t: `Security & Zero-Trust · ${item.cid}: ${item.t}`,
  s: "Application Security, Cloud Zero-Trust & Cryptography",
  a: `tech_security.html`,
}));

const awsConcepts = [
  { cid: "1.1.1", t: "Cloud Computing Models (IaaS, PaaS, SaaS) & Shared Responsibility" },
  { cid: "1.1.2", t: "AWS Global Infrastructure: Regions, Availability Zones & Edge Locations" },
  { cid: "1.1.3", t: "IAM Fundamentals: Root User Security, IAM Users, Groups & Policies" },
  { cid: "1.1.4", t: "IAM Roles, Instance Profiles & STS AssumeRole Delegation" },
  { cid: "1.1.5", t: "Policy Evaluation Logic: Explicit Deny, SCPs & Permission Boundaries" },
  { cid: "1.2.1", t: "VPC Fundamentals: CIDR Blocks, Public vs Private Subnets & Route Tables" },
  { cid: "1.2.2", t: "Internet Gateways (IGW), NAT Gateways & Egress-Only Gateways" },
  { cid: "1.2.3", t: "Security Groups (Stateful) vs Network ACLs (Stateless)" },
  { cid: "1.2.4", t: "VPC Peering, Transit Gateway & Direct Connect Hybrid Networking" },
  { cid: "1.2.5", t: "VPC Endpoints (Gateway vs Interface PrivateLink Endpoints)" },
  { cid: "1.3.1", t: "EC2 Architecture: Instance Types, AMIs & User Data Bootstrap Scripts" },
  { cid: "1.3.2", t: "EC2 Pricing Models: On-Demand, Savings Plans, Reserved & Spot Instances" },
  { cid: "1.3.3", t: "Elastic Load Balancers: ALB (Layer 7) vs NLB (Layer 4) Architecture" },
  { cid: "1.3.4", t: "Target Groups, Health Checks & Cross-Zone Load Balancing" },
  { cid: "1.3.5", t: "Auto Scaling Groups (ASG): Launch Templates & Dynamic Scaling Policies" },
  { cid: "1.4.1", t: "Amazon S3 Architecture: Buckets, Keys & Strong Consistency Guarantees" },
  { cid: "1.4.2", t: "S3 Storage Classes: Standard, Intelligent-Tiering, Glacier & Lifecycle Rules" },
  { cid: "1.4.3", t: "S3 Security: Bucket Policies, Pre-Signed URLs, CORS & KMS Encryption" },
  { cid: "1.4.4", t: "EBS Volume Types: gp3 vs io2 Block Express & Snapshot Automation" },
  { cid: "1.4.5", t: "Amazon EFS Distributed Network File System & Amazon FSx (Lustre/Windows)" },
  { cid: "1.5.1", t: "Amazon RDS: Multi-AZ Synchronous Deployments vs Asynchronous Read Replicas" },
  { cid: "1.5.2", t: "Amazon Aurora: Storage Engine Architecture & Serverless v2 Auto-Scaling" },
  { cid: "1.5.3", t: "DynamoDB Data Modeling: Partition Keys, Sort Keys & Access Patterns" },
  { cid: "1.5.4", t: "DynamoDB Global Secondary Indexes (GSI) vs Local Secondary Indexes (LSI)" },
  { cid: "1.5.5", t: "Amazon ElastiCache (Redis/Memcached) & DynamoDB DAX Acceleration" },
  { cid: "1.6.1", t: "Amazon ECS: Task Definitions, Services, EC2 Launch Type vs AWS Fargate" },
  { cid: "1.6.2", t: "Amazon EKS: Managed Control Plane, Managed Node Groups & IRSA Pod Identities" },
  { cid: "1.6.3", t: "AWS Lambda: Execution Lifecycle, Cold Starts, Layers & Provisioned Concurrency" },
  { cid: "1.6.4", t: "Amazon API Gateway: REST vs HTTP APIs, Custom Authorizers & WebSocket APIs" },
  { cid: "1.6.5", t: "AWS Step Functions & EventBridge Event-Driven Serverless Workflows" },
  { cid: "1.7.1", t: "Amazon SQS: Standard vs FIFO Queues, Visibility Timeout & Dead-Letter Queues (DLQ)" },
  { cid: "1.7.2", t: "Amazon SNS: Pub/Sub Topics, Fan-Out Patterns, Message Filtering & SMS/Email Delivery" },
  { cid: "1.7.3", t: "Amazon Kinesis Data Streams & Kinesis Data Firehose Real-Time Ingestion" },
  { cid: "1.7.4", t: "Amazon EventBridge: Event Buses, Content Filtering Rules & Schema Registry" },
  { cid: "1.7.5", t: "Amazon Managed Streaming for Apache Kafka (Amazon MSK) & Amazon MQ" },
  { cid: "1.8.1", t: "Amazon Route 53: Hosted Zones, DNS Record Types (A, CNAME, Alias)" },
  { cid: "1.8.2", t: "Route 53 Routing Policies: Latency, Geolocation, Failover & Weighted" },
  { cid: "1.8.3", t: "Amazon CloudFront: CDN Edge Caching, Origins, Origin Access Control (OAC)" },
  { cid: "1.8.4", t: "Edge Compute: CloudFront Functions vs Lambda@Edge Request/Response Interception" },
  { cid: "1.8.5", t: "AWS Global Accelerator: Anycast IP Routing & Edge-to-VPC Acceleration" },
  { cid: "1.9.1", t: "AWS KMS: Customer Managed Keys (CMK), Envelope Encryption & Key Policies" },
  { cid: "1.9.2", t: "AWS Secrets Manager & Systems Manager Parameter Store Secret Rotation" },
  { cid: "1.9.3", t: "AWS WAF (Web Application Firewall) & AWS Shield DDoS Protection" },
  { cid: "1.9.4", t: "AWS GuardDuty Intelligent Threat Detection & Amazon Macie Sensitive Data Discovery" },
  { cid: "1.9.5", t: "AWS Security Hub, Amazon Inspector & AWS Network Firewall" },
  { cid: "1.10.1", t: "Amazon Redshift: Columnar MPP Data Warehousing & Redshift Serverless" },
  { cid: "1.10.2", t: "Amazon Athena: Interactive Serverless SQL Analytics over S3 Data Lakes" },
  { cid: "1.10.3", t: "AWS Glue: Serverless ETL Pipelines, Data Catalog & DynamicFrame Transformations" },
  { cid: "1.10.4", t: "Amazon OpenSearch Service: Distributed Full-Text Search, Analytics & Logstash" },
  { cid: "1.10.5", t: "Amazon Bedrock & SageMaker: Managed Foundation Models & Machine Learning APIs" },
  { cid: "1.11.1", t: "AWS CloudFormation: Declarative Templates, Drift Detection & StackSets" },
  { cid: "1.11.2", t: "AWS Cloud Development Kit (CDK): Imperative IaC Constructs (L1/L2/L3)" },
  { cid: "1.11.3", t: "AWS Organizations, Control Tower & Multi-Account Landing Zones" },
  { cid: "1.11.4", t: "AWS Systems Manager (SSM): Session Manager Secure Shell & Run Command" },
  { cid: "1.11.5", t: "AWS CloudWatch & CloudTrail: Logs Insights, Metric Alarms & Audit Governance" },
];

const awsSearchItems = awsConcepts.map((item) => ({
  k: "cloud",
  c: `aws-${item.cid}`,
  t: `AWS Cloud · ${item.cid}: ${item.t}`,
  s: "AWS Cloud Architecture",
  a: `tech_aws.html`,
}));

const azureConcepts = [
  { cid: "2.1.1", t: "Azure Global Infrastructure: Regions, Availability Zones, Region Pairs & Geographies" },
  { cid: "2.1.2", t: "Resource Hierarchy & ARM: Tenants, Management Groups, Subscriptions & Resource Groups" },
  { cid: "2.1.3", t: "Microsoft Entra ID (Azure AD): Users, Groups, App Registrations, Service Principals & RBAC" },
  { cid: "2.1.4", t: "Passwordless Auth & Zero Trust: Managed Identities (System/User), Workload Identity & PIM" },
  { cid: "2.1.5", t: "Governance at Scale: Azure Policy, Initiatives, Resource Locks, Resource Graph & Landing Zones" },
  { cid: "2.2.1", t: "VNet Architecture: CIDR Planning, Subnets, Route Tables (UDRs) & Virtual Network Peering" },
  { cid: "2.2.2", t: "Network Security: NSGs, Application Security Groups (ASGs) & Azure Firewall (IDPS/FQDN)" },
  { cid: "2.2.3", t: "Private Connectivity: Service Endpoints vs Azure Private Link & Private Endpoints (DNS Zones)" },
  { cid: "2.2.4", t: "Hybrid & Hub-Spoke Topologies: ExpressRoute, VPN Gateway, Virtual WAN & Azure Bastion" },
  { cid: "2.2.5", t: "Global & Regional Load Balancing: Azure Load Balancer (L4), Application Gateway (L7 WAF) & Front Door" },
  { cid: "2.3.1", t: "Azure Virtual Machines: VM Families, Managed Disks, Proximity Placement & Spot VMs" },
  { cid: "2.3.2", t: "Resilient VM Scaling: Availability Sets (Fault/Update Domains) & VM Scale Sets (VMSS Flex)" },
  { cid: "2.3.3", t: "Azure App Service: App Service Plans, Deployment Slots, VNet Integration & ASE v3" },
  { cid: "2.3.4", t: "Azure Functions: Hosting Plans (Consumption, Flex Consumption, Premium), Triggers & Bindings" },
  { cid: "2.3.5", t: "Durable Functions & Stateful Workflows: Orchestrator Patterns, Fan-Out/Fan-In & Logic Apps" },
  { cid: "2.4.1", t: "Azure Storage Accounts & Redundancy: LRS, ZRS, GRS, GZRS & RA-GZRS Replication" },
  { cid: "2.4.2", t: "Azure Blob Storage: Hot, Cool, Cold, Archive Tiers, Lifecycle Policies & Immutable Storage" },
  { cid: "2.4.3", t: "Azure Data Lake Storage Gen2 (ADLS): Hierarchical Namespaces, POSIX ACLs & ABFS Driver" },
  { cid: "2.4.4", t: "Azure Files & NetApp Files: SMB/NFSv4.1 Cloud Shares, AD Integration & Azure File Sync" },
  { cid: "2.4.5", t: "Storage Security & Data Movement: SAS Tokens, Entra RBAC, Customer-Managed Keys & AzCopy" },
  { cid: "2.5.1", t: "Azure SQL Database: vCore vs DTU, Serverless Auto-Pause, Elastic Pools & Hyperscale" },
  { cid: "2.5.2", t: "Azure SQL Managed Instance & SQL HA: Zone-Redundant Failover Groups & Active Geo-Replication" },
  { cid: "2.5.3", t: "Azure Cosmos DB Core Architecture: Multi-Model APIs, Partition Keys, RUs & Change Feed" },
  { cid: "2.5.4", t: "Cosmos DB Five Consistency Levels: Strong, Bounded Staleness, Session, Consistent Prefix & Eventual" },
  { cid: "2.5.5", t: "Managed Open-Source Databases & Caching: Azure Database for PostgreSQL Flexible Server & Azure Managed Redis" },
  { cid: "2.6.1", t: "Azure Kubernetes Service (AKS) Architecture: Managed Control Plane, System vs User Node Pools & HA" },
  { cid: "2.6.2", t: "AKS Networking Models: Kubenet, Azure CNI Overlay, CNI Powered by Cilium & Gateway API" },
  { cid: "2.6.3", t: "AKS Identity, Secrets & Policy: Entra Workload Identity, Key Vault CSI Driver & Azure Policy" },
  { cid: "2.6.4", t: "Azure Container Apps (ACA): Serverless Microservices, Dapr Sidecars & KEDA Event Autoscaling" },
  { cid: "2.6.5", t: "Azure Container Registry (ACR) & Container Instances (ACI): Geo-Replication, ACR Tasks & Bursting" },
  { cid: "2.7.1", t: "Azure Service Bus: Enterprise Queues, Topics/Subscriptions, Sessions (FIFO) & Dead-Lettering" },
  { cid: "2.7.2", t: "Azure Event Hubs: Partitioned Kafka-Compatible Ingestion, Consumer Groups & Capture to ADLS" },
  { cid: "2.7.3", t: "Azure Event Grid: Reactive Event Routing, System Topics, CloudEvents & Pull/Push Delivery" },
  { cid: "2.7.4", t: "Azure Storage Queues vs Service Bus vs Event Hubs vs Event Grid: Architectural Decision Matrix" },
  { cid: "2.7.5", t: "Azure API Management (APIM): Gateways, Policies (Rate Limit/JWT), Developer Portal & GenAI Gateway" },
  { cid: "2.8.1", t: "Microsoft Fabric & OneLake: Lakehouse Architecture, Delta Parquet, Direct Lake & Capacities" },
  { cid: "2.8.2", t: "Azure Databricks: Unity Catalog, Photon Vectorized Engine, Medallion Lakehouse & VNet Injection" },
  { cid: "2.8.3", t: "Azure Data Factory (ADF) & Synapse Analytics: Integration Runtimes, Mapping Data Flows & Serverless SQL" },
  { cid: "2.8.4", t: "Azure AI Foundry & Azure OpenAI Service: Managed Endpoints, PTU vs PayGo, Content Safety & Private RAG" },
  { cid: "2.8.5", t: "Azure AI Search & Document Intelligence: Hybrid Vector + BM25 Semantic Ranking & Indexer Pipelines" },
  { cid: "2.9.1", t: "Azure Key Vault & Managed HSM: Secrets, Keys, Certificates, Rotation & Private Endpoint Access" },
  { cid: "2.9.2", t: "Microsoft Defender for Cloud: CSPM Secure Score, CWPP Container/VM Agents & Multi-Cloud Security" },
  { cid: "2.9.3", t: "Microsoft Sentinel (Cloud SIEM/SOAR): Data Connectors, KQL Analytics Rules & Automated Playbooks" },
  { cid: "2.9.4", t: "Azure DDoS Protection, Web Application Firewall (WAF) & Confidential Computing (SEV-SNP/TDX)" },
  { cid: "2.9.5", t: "Microsoft Entra Conditional Access, MFA Enforcement & Identity Protection Risk Policies" },
  { cid: "2.10.1", t: "Azure Monitor Architecture: Platform Metrics, Activity Logs, Azure Monitor Agent (AMA) & DCRs" },
  { cid: "2.10.2", t: "Log Analytics Workspaces & KQL: Kusto Query Language Aggregations, Joins & Alert Processing Rules" },
  { cid: "2.10.3", t: "Application Insights & OpenTelemetry: Distributed Tracing, Application Map, Live Metrics & Smart Detection" },
  { cid: "2.10.4", t: "Business Continuity & DR: Azure Backup, Azure Site Recovery (ASR) & RPO/RTO Architecture Patterns" },
  { cid: "2.10.5", t: "Chaos Engineering & Resiliency: Azure Chaos Studio Fault Injection & Well-Architected Reliability Review" },
  { cid: "2.11.1", t: "Azure Resource Manager (ARM) Templates vs Bicep: Declarative DSL, Modules, What-If & Template Specs" },
  { cid: "2.11.2", t: "Terraform on Azure: azurerm/azapi Providers, Remote State in Blob Storage & Entra OIDC Federation" },
  { cid: "2.11.3", t: "Azure DevOps & GitHub Actions: YAML Pipelines, Environments, Federated Service Connections & OIDC" },
  { cid: "2.11.4", t: "Azure Arc & Hybrid Multi-Cloud: Arc-Enabled Servers, Kubernetes GitOps & Custom Locations" },
  { cid: "2.11.5", t: "Azure FinOps & Cost Optimization: Cost Management Budgets, Advisor, Reservations vs Azure Savings Plans" },
];

const azureSearchItems = azureConcepts.map((item) => ({
  k: "cloud",
  c: `azure-${item.cid}`,
  t: `Microsoft Azure · ${item.cid}: ${item.t}`,
  s: "Microsoft Azure Cloud Architecture",
  a: `tech_azure.html`,
}));

const gcpConcepts = [
  { cid: "3.1.1", t: "GCP Global Infrastructure: Regions, Zones, Edge Points of Presence & Google Backbone" },
  { cid: "3.1.2", t: "Resource Hierarchy & Projects: Organization, Folders, Projects, Labels & Billing Accounts" },
  { cid: "3.1.3", t: "Cloud IAM Internals: Principals, Basic/Predefined/Custom Roles, IAM Conditions & Deny Policies" },
  { cid: "3.1.4", t: "Service Accounts & Zero-Trust Auth: Short-Lived Credentials, Impersonation & Workload Identity Federation" },
  { cid: "3.1.5", t: "Enterprise Governance at Scale: Organization Policies, VPC Service Controls & Cloud Asset Inventory" },
  { cid: "3.2.1", t: "Global Andromeda VPC Architecture: Regional Subnets, Dynamic BGP Routing & Custom IP Ranges" },
  { cid: "3.2.2", t: "Multi-Project Networking: Shared VPC (Host/Service Projects), VPC Peering & Network Connectivity Center" },
  { cid: "3.2.3", t: "Private Access & Perimeter Security: Cloud NAT, Private Google Access, Private Service Connect (PSC) & Cloud Armor" },
  { cid: "3.2.4", t: "Hybrid Connectivity: Dedicated & Partner Interconnect, HA Cloud VPN (BGP) & Cloud Router" },
  { cid: "3.2.5", t: "Global & Regional Load Balancing: Anycast Global HTTP(S) LB, Internal L7/L4 Passthrough LB & Cloud CDN" },
  { cid: "3.3.1", t: "Compute Engine (GCE): Machine Families (E2/N2/C3/A3), Persistent Disks, Hyperdisk & Spot VMs" },
  { cid: "3.3.2", t: "Resilient VM Scaling: Managed Instance Groups (MIGs), Instance Templates, Stateful MIGs & Sole-Tenant Nodes" },
  { cid: "3.3.3", t: "Cloud Run Architecture: Serverless Containers, Concurrency, Scale-to-Zero, CPU Allocation & Sidecars" },
  { cid: "3.3.4", t: "Cloud Run Jobs, Direct VPC Egress & Multi-Region Traffic Splitting" },
  { cid: "3.3.5", t: "Cloud Run Functions (Gen 2) & Eventarc: CloudEvents, Pub/Sub Triggers & Workflow Orchestration" },
  { cid: "3.4.1", t: "Cloud Storage (GCS) Architecture: Location Types (Region/Dual-Region/Multi-Region) & Strong Consistency" },
  { cid: "3.4.2", t: "GCS Storage Classes & Lifecycle Automation: Standard, Nearline, Coldline, Archive & Autoclass" },
  { cid: "3.4.3", t: "GCS Security, Retention & Data Integrity: Uniform Bucket-Level Access, Signed URLs, CMEK & Bucket Lock (WORM)" },
  { cid: "3.4.4", t: "Managed File & High-Performance Storage: Filestore (NFS), Cloud Storage FUSE & Parallelstore (Lustre)" },
  { cid: "3.4.5", t: "Large-Scale Data Migration: Storage Transfer Service, Transfer Appliance & Parallel Composite Uploads" },
  { cid: "3.5.1", t: "Cloud SQL (PostgreSQL/MySQL/SQL Server): High Availability, Read Replicas, Auth Proxy & Private IP" },
  { cid: "3.5.2", t: "AlloyDB for PostgreSQL: Disaggregated Storage/Compute, Columnar Engine & Vector Search Performance" },
  { cid: "3.5.3", t: "Cloud Spanner Internals: TrueTime Atomic Clocks, Paxos Consensus, Interleaved Tables & External Consistency" },
  { cid: "3.5.4", t: "Cloud Bigtable Architecture: LSM-Tree Wide-Column Engine, Row Key Design, Tablet Splits & Hotspotting" },
  { cid: "3.5.5", t: "Firestore (Native/Datastore Mode) & Memorystore for Redis/Valkey: Real-Time Sync, Cluster Slots & Caching" },
  { cid: "3.6.1", t: "GKE Control Plane & Modes: GKE Standard vs Autopilot, Release Channels & Regional Multi-Zone Clusters" },
  { cid: "3.6.2", t: "GKE Networking: VPC-Native Alias IPs, Dataplane V2 (eBPF/Cilium), Gateway API & Multi-Cluster Ingress" },
  { cid: "3.6.3", t: "GKE Identity, Security & Supply Chain: Workload Identity, Binary Authorization & Shielded GKE Nodes" },
  { cid: "3.6.4", t: "GKE Autoscaling & Cost Efficiency: HPA, VPA, Cluster Autoscaler, Node Auto-Provisioning & Spot Pods" },
  { cid: "3.6.5", t: "Artifact Registry, Cloud Build & GKE Fleet Management: Multi-Cluster Config Sync & Policy Controller" },
  { cid: "3.7.1", t: "Cloud Pub/Sub Internals: Topics, Subscriptions, Pull vs Push, At-Least-Once vs Exactly-Once & Dead Letters" },
  { cid: "3.7.2", t: "Cloud Pub/Sub Lite, Managed Service for Apache Kafka & Schema Validation (Avro/Protobuf)" },
  { cid: "3.7.3", t: "Eventarc & Cloud Tasks vs Cloud Scheduler: CloudEvents Routing, Rate-Limited Queues & Cron Triggers" },
  { cid: "3.7.4", t: "Cloud Workflows & Application Integration: Serverless State Machines, Retries & Saga Orchestration" },
  { cid: "3.7.5", t: "Apigee API Management & API Gateway: OAuth2/JWT Policies, Quota Rate Limiting, Analytics & Monetization" },
  { cid: "3.8.1", t: "BigQuery Internals: Dremel Execution Tree, Capacitor Columnar Storage, Colossus & Jupiter Network" },
  { cid: "3.8.2", t: "BigQuery Optimization & Governance: Partitioning, Clustering, Slots (Editions), BI Engine & BigLake" },
  { cid: "3.8.3", t: "Cloud Dataflow (Apache Beam): Unified Batch/Streaming DAGs, Watermarks, Windowing & Autoscaling" },
  { cid: "3.8.4", t: "Dataproc & Cloud Composer (Managed Airflow): Ephemeral Spark Clusters, Serverless Spark & DAG Orchestration" },
  { cid: "3.8.5", t: "Vertex AI & Gemini Enterprise: Feature Store, Model Registry, Vector Search, Pipelines & Grounding" },
  { cid: "3.9.1", t: "Cloud Key Management Service (KMS): CMEK, Cloud HSM, Cloud EKM External Keys & Key Rotation" },
  { cid: "3.9.2", t: "Secret Manager & Certificate Authority Service (CAS): Versioned Secrets, Private PKI & Workload Rotation" },
  { cid: "3.9.3", t: "Security Command Center (SCC): Posture Management, Vulnerability Findings, Event Threat Detection & Attack Paths" },
  { cid: "3.9.4", t: "Identity-Aware Proxy (IAP) & BeyondCorp Enterprise: Context-Aware Zero-Trust Access Without VPNs" },
  { cid: "3.9.5", t: "Confidential Computing & Assured Workloads: AMD SEV-SNP / Intel TDX Memory Encryption & Compliance Controls" },
  { cid: "3.10.1", t: "Cloud Monitoring & PromQL: Metrics Scopes, Uptime Checks, SLO Burn-Rate Alerts & Managed Prometheus" },
  { cid: "3.10.2", t: "Cloud Logging & Log Analytics: Log Router Sinks, Exclusion Filters, BigQuery Analytics & Audit Logs" },
  { cid: "3.10.3", t: "Cloud Trace, Cloud Profiler & Error Reporting: OpenTelemetry Distributed Tracing & Continuous Flamegraphs" },
  { cid: "3.10.4", t: "Cloud DNS & Traffic Director: Private DNS Zones, DNSSEC, Forwarding & Envoy-Based Service Mesh" },
  { cid: "3.10.5", t: "Multi-Region Reliability & DR: RPO/RTO Tiers, Active-Active Spanner/Cloud Run & Backup and DR Service" },
  { cid: "3.11.1", t: "Terraform on Google Cloud: google/google-beta Providers, GCS Remote State Locking & Infrastructure Manager" },
  { cid: "3.11.2", t: "Cloud Foundation Toolkit & Blueprints: Modular Landing Zones, Policy Validation & Terraform Vet" },
  { cid: "3.11.3", t: "Cloud Build & Cloud Deploy: Declarative Delivery Pipelines, Skaffold Canary Rollouts & Rollbacks" },
  { cid: "3.11.4", t: "GKE Enterprise (Anthos) & Hybrid Multi-Cloud: Fleet Management, Connect Gateway & Cloud Service Mesh" },
  { cid: "3.11.5", t: "GCP FinOps & Cost Engineering: Committed Use Discounts (CUDs), Active Assist Recommender & Billing BigQuery Export" },
];

const gcpSearchItems = gcpConcepts.map((item) => ({
  k: "cloud",
  c: `gcp-${item.cid}`,
  t: `Google Cloud Platform · ${item.cid}: ${item.t}`,
  s: "Google Cloud Platform (GCP) Architecture",
  a: `tech_gcp.html`,
}));

const linuxConcepts = [
  { cid: "4.1.1", t: "Linux Kernel Architecture, Syscalls, User Space vs Kernel Space & Modules" },
  { cid: "4.1.2", t: "Linux Boot Sequence: UEFI/BIOS, GRUB2, Initramfs & PID 1 Initialization" },
  { cid: "4.1.3", t: "Linux Filesystem Hierarchy Standard (FHS): /etc, /var, /proc, /sys, /dev & /run" },
  { cid: "4.1.4", t: "Virtual Filesystem (VFS), Inodes, Hard Links vs Symbolic Links & Dentries" },
  { cid: "4.1.5", t: "Filesystem Engines: ext4 Journaling, XFS Allocation Groups, Btrfs, ZFS & tmpfs" },
  { cid: "4.2.1", t: "Block Devices (/dev/sdX, /dev/nvmeXnY), GPT vs MBR Partitioning & Loop Devices" },
  { cid: "4.2.2", t: "Mounting Filesystems, /etc/fstab UUID Automation, Mount Options & findmnt" },
  { cid: "4.2.3", t: "Logical Volume Management (LVM): PVs, VGs, Thin Pools & Online Resizing" },
  { cid: "4.2.4", t: "Software RAID (mdadm: RAID 0/1/5/6/10), NVMe Multipathing & dm-crypt / LUKS" },
  { cid: "4.2.5", t: "Storage I/O Stack: Page Cache, I/O Schedulers (none/mq-deadline/bfq) & iostat" },
  { cid: "4.3.1", t: "Users, Groups, /etc/passwd, /etc/shadow, PAM Authentication & sudoers" },
  { cid: "4.3.2", t: "Discretionary Access Control (DAC): Octal/Symbolic chmod, chown & Default umask" },
  { cid: "4.3.3", t: "Special Permission Bits: SUID (4000), SGID (2000), Sticky Bit (1000) & Auditing" },
  { cid: "4.3.4", t: "POSIX Access Control Lists (getfacl/setfacl), Default Inheritance & chattr" },
  { cid: "4.3.5", t: "Mandatory Access Control: SELinux Contexts, AppArmor, Capabilities & seccomp" },
  { cid: "4.4.1", t: "Process Lifecycle: fork(), clone(), execve(), wait(), Zombie (Z) & Orphan States" },
  { cid: "4.4.2", t: "Linux Kernel Signals: SIGTERM (15), SIGKILL (9), SIGHUP (1), SIGINT & Signal Traps" },
  { cid: "4.4.3", t: "CPU Scheduling Internals: CFS vs EEVDF, nice/renice, Real-Time & taskset Affinity" },
  { cid: "4.4.4", t: "Systemd Service Architecture: Unit Files, Targets, Dependencies & Watchdogs" },
  { cid: "4.4.5", t: "Structured Logging & Auditing: journalctl Queries, rsyslog, Logrotate & auditd" },
  { cid: "4.5.1", t: "Virtual Memory Architecture: 4KB Pages, Multi-Level Page Tables, MMU & TLB" },
  { cid: "4.5.2", t: "Process Address Space: Text, Data, Heap (brk/mmap), Stack & /proc/PID/maps" },
  { cid: "4.5.3", t: "Page Cache, Buffer Cache, Swap, vm.swappiness & Transparent HugePages (THP)" },
  { cid: "4.5.4", t: "Memory Overcommit, Dirty Page Writeback & OOM Killer (oom_score_adj)" },
  { cid: "4.5.5", t: "NUMA Architecture, Kernel Slab/Slub Allocator & Memory Forensics (vmstat/smem)" },
  { cid: "4.6.1", t: "Linux Namespaces (pid, net, mnt, ipc, uts, user, cgroup) & unshare / nsenter" },
  { cid: "4.6.2", t: "Control Groups v2 (cgroups v2): Unified Hierarchy, CPU/Memory Limits & PSI" },
  { cid: "4.6.3", t: "Union & Overlay Filesystems: OverlayFS (lowerdir, upperdir, workdir, merged)" },
  { cid: "4.6.4", t: "Rootless Isolation & Sandboxing: User Namespace UID Mapping, chroot & pivot_root" },
  { cid: "4.6.5", t: "Kernel Virtualization Internals: KVM, QEMU, Virtio Drivers & Firecracker MicroVMs" },
  { cid: "4.7.1", t: "Modern iproute2 Networking: ip addr, ip link, ip route, Policy Routing & ARP" },
  { cid: "4.7.2", t: "Virtual Interfaces & L2 Topologies: veth Pairs, Linux Bridges, 802.1Q VLANs & Bonding" },
  { cid: "4.7.3", t: "Socket & TCP State Forensics: ss -tulpn, lsof -i, TIME_WAIT & Ephemeral Ports" },
  { cid: "4.7.4", t: "DNS Resolution Stack: /etc/hosts, /etc/resolv.conf, systemd-resolved, NSSwitch & dig" },
  { cid: "4.7.5", t: "Kernel Firewalls & NAT: Netfilter Hooks, iptables, nftables, conntrack & ufw" },
  { cid: "4.8.1", t: "Deep Packet Inspection: tcpdump BPF Filters, Pcap Capture & Wireshark Forensics" },
  { cid: "4.8.2", t: "Kernel TCP/IP sysctl Tuning: Socket Buffers, somaxconn, SYN Backlog & BBR" },
  { cid: "4.8.3", t: "OpenSSH Power Engineering: Ed25519 Keys, ssh-agent, ~/.ssh/config & sshd_config" },
  { cid: "4.8.4", t: "SSH Tunneling & Bastion Pivoting: Local (-L), Remote (-R), SOCKS5 (-D) & ProxyJump" },
  { cid: "4.8.5", t: "High-Speed File Sync & Network Utilities: rsync Delta Sync, scp/sftp, curl & socat" },
  { cid: "4.9.1", t: "Shell Internals & POSIX Streams: FDs (0, 1, 2), Redirections & Process Substitution" },
  { cid: "4.9.2", t: "Regex & Parallel File Search: BRE/ERE/PCRE, grep, ripgrep (rg) & find + xargs" },
  { cid: "4.9.3", t: "Stream Transformation & Extraction: sed, awk (BEGIN/END/NR/NF), jq & yq" },
  { cid: "4.9.4", t: "Defensive Production Bash Scripting: set -euo pipefail, trap, Arrays & shellcheck" },
  { cid: "4.9.5", t: "Inter-Process Communication (IPC): Pipes, FIFOs, Unix Domain Sockets & /dev/shm" },
  { cid: "4.10.1", t: "Terminal Multiplexing & Job Control: tmux Sessions, Panes, nohup & disown" },
  { cid: "4.10.2", t: "Modal Editing & Binary Diffing: vim/neovim, diff/patch, strings & xxd/hexdump" },
  { cid: "4.10.3", t: "Package Managers & Dynamic Linking: apt/dpkg, dnf/rpm, GPG Repos & ldd/ldconfig" },
  { cid: "4.10.4", t: "Scheduled Automation: cron/anacron, Systemd Timers (.timer), at & flock Locking" },
  { cid: "4.10.5", t: "Server Provisioning & Config Automation: cloud-init, Ansible & Golden Images" },
  { cid: "4.11.1", t: "Brendan Gregg's USE Method & Triage: Load Averages, vmstat, mpstat, pidstat & sar" },
  { cid: "4.11.2", t: "Syscall & Library Tracing: strace, ltrace, lsof +L1 Deleted Open Files & Core Dumps" },
  { cid: "4.11.3", t: "Hardware & Kernel Profiling: Linux perf (perf record/top), Call Graphs & Flame Graphs" },
  { cid: "4.11.4", t: "eBPF & bpftrace: Kernel Verifier, kprobes/uprobes/Tracepoints, XDP & Cilium" },
  { cid: "4.11.5", t: "Production sysctl Hardening, Pressure Stall Information (PSI) & Runbooks" },
];

const linuxSearchItems = linuxConcepts.map((item) => ({
  k: "cloud",
  c: `linux-${item.cid}`,
  t: `Linux Engineering · ${item.cid}: ${item.t}`,
  s: "Linux & Terminal Power Engineering",
  a: `tech_linux.html`,
}));

const dockerK8sConcepts = [
  // Docker (6.1.1 to 6.11.5)
  { cid: "6.1.1", t: "Linux Kernel Namespaces: PID, NET, MNT, IPC, UTS, USER & Cgroup Isolation", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.1.2", t: "Control Groups (cgroups v1 vs v2): CPU Quota, Memory Limits, PSI & OOM Killer", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.1.3", t: "Union Filesystems & Storage Drivers: OverlayFS (lowerdir, upperdir, merged, copy-up)", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.1.4", t: "OCI Specifications & Runtimes: OCI Image/Runtime Spec, runc, crun, containerd & CRI-O", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.1.5", t: "Containers vs VMs vs MicroVMs: Hypervisors, Kata Containers, Firecracker & gVisor", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.2.1", t: "Docker Engine Architecture: dockerd, containerd, containerd-shim & REST Socket API", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.2.2", t: "Container Lifecycle & Execution: run, exec, attach, Logs, Signals & Zombie PID 1", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.2.3", t: "Image Anatomy & Content-Addressable Layers: Manifests, Config JSON, Digests & Tarballs", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.2.4", t: "Container Registries & Distribution: Docker Hub, ECR/GAR/ACR, OCI Artifacts & Mirroring", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.2.5", t: "Garbage Collection & Prune Hygiene: Dangling Images, Build Cache, Volumes & System df", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.3.1", t: "Dockerfile Directives & Semantics: FROM, RUN, COPY vs ADD, ENV vs ARG & WORKDIR", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.3.2", t: "Process Entrypoints & Signal Handling: ENTRYPOINT vs CMD, Exec vs Shell Form & tini", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.3.3", t: "Multi-Stage Builds: Builder/Runtime Split, --target Stages & 90%+ Image Shrinkage", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.3.4", t: "BuildKit Architecture: Parallel DAG, Cache Mounts (--mount=type=cache) & Build Secrets", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.3.5", t: "Layer Cache Optimization & .dockerignore: Ordering Instructions, Cache Busting & Context Size", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.4.1", t: "Multi-Architecture Builds with Buildx: linux/amd64, linux/arm64, QEMU & Manifest Lists", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.4.2", t: "Minimal Base Images: Scratch, Google Distroless, Chainguard, Alpine (musl) vs Debian Slim", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.4.3", t: "Bake & Reproducible Builds: docker buildx bake, HCL/Compose Targets & OCI Annotations", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.4.4", t: "Language-Specific Packaging Patterns: Go Static Binaries, JVM JLink/CDS, Python uv & Node", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.4.5", t: "Image Inspection & Forensics: docker history, dive Layer Analysis & skopeo Registry Copy", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.5.1", t: "Least-Privilege Execution: Non-Root USER, Read-Only RootFS (--read-only) & no-new-privileges", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.5.2", t: "Linux Capabilities (cap-drop ALL / cap-add), Seccomp Syscall Profiles & AppArmor/SELinux", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.5.3", t: "Rootless Docker & User Namespace Remapping: Subuid/Subgid Mapping & Socket Security", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.5.4", t: "Vulnerability Scanning & SBOMs: Trivy, Grype, Docker Scout, Syft & CycloneDX/SPDX", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.5.5", t: "Image Signing & Provenance: Sigstore Cosign, SLSA Build Attestations & Digest Pinning", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.6.1", t: "Docker Network Drivers: Bridge (docker0 vs User-Defined), Host, None, Macvlan & IPvlan", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.6.2", t: "Port Publishing, iptables NAT/MASQUERADE & Embedded DNS Resolver (127.0.0.11)", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.6.3", t: "Multi-Host Overlay Networking: VXLAN Encapsulation (UDP 4789), Ingress Routing & VIPs", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.6.4", t: "Network Isolation & Internal Networks: --internal Flag, ICC Controls & Multi-Homed Containers", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.6.5", t: "Container Network Forensics: nsenter, ip netns, veth Pair Tracing & tcpdump", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.7.1", t: "Docker Storage Matrix: Named Volumes, Bind Mounts, tmpfs & OverlayFS Ephemeral Layers", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.7.2", t: "Bind Mount Semantics & SELinux Labels: Consistency Flags, :z/:Z Relabeling & Subpath Mounts", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.7.3", t: "Volume Plugins & Remote Backends: NFS, AWS EFS/EBS, Azure Files & CSI Drivers", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.7.4", t: "Database I/O & Copy-on-Write Pitfalls: Why OverlayFS Degrades Postgres/MySQL vs Volumes", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.7.5", t: "Volume Permissions, Backup & Migration: UID/GID Alignment, Tar Pipelines & Orphan Pruning", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.8.1", t: "Compose Specification (compose.yaml): Services, Networks, Volumes, Profiles & Interpolation", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.8.2", t: "Startup Sequencing & Healthchecks: depends_on condition: service_healthy & HEALTHCHECK", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.8.3", t: "Compose Watch, Hot Reload & Dev Containers: develop.watch, devcontainer.json & Overrides", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.8.4", t: "Secrets & Configs in Compose: File-Based Secrets, env_file & Multi-Environment Merging", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.8.5", t: "Resource Constraints & Scaling in Compose: deploy.resources Limits, GPU Passthrough & Replicas", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.9.1", t: "Daemon Configuration (/etc/docker/daemon.json): Live-Restore, Storage Drivers & MTU", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.9.2", t: "Logging Drivers & Log Rotation: json-file max-size/max-file, local, journald & Fluentd", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.9.3", t: "CPU, Memory & Block I/O Resource Limits: --cpus, --memory-swap, --oom-kill-disable & blkio", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.9.4", t: "Runtime Telemetry & Event Streams: docker stats, cAdvisor, Prometheus Metrics & docker events", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.9.5", t: "Docker Swarm & Alternative Runtimes: Swarm Raft Mode vs Podman Daemonless & containerd/nerdctl", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.10.1", t: "Docker-in-Docker (DinD) vs Docker Socket Binding vs Rootless BuildKit/Kaniko in CI", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.10.2", t: "Distributed Build Caching in CI: Registry Cache, GitHub Actions GHA Cache & S3 Backends", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.10.3", t: "Ephemeral Integration Testing with Testcontainers: Dynamic Ports, Ryuk Reaper & Reuse", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.10.4", t: "Automated Image Promotion & Tagging Strategies: SemVer, Git SHA Tags & Immutable Digests", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.10.5", t: "Container Release Gates: Policy Checks (OPA/Conftest), CVE Thresholds & Canary Smoke Tests", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.11.1", t: "Exit Code & Crash Forensics: Exit 137 (OOM/SIGKILL), 139 (SIGSEGV), 143 (SIGTERM) & Logs", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.11.2", t: "Debugging Distroless & Scratch Containers: docker debug, Ephemeral Toolboxes & nsenter", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.11.3", t: "Graceful Shutdown & Zero-Downtime Container Restarts: Stop Signals, Drain & --init", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.11.4", t: "GPU & AI Workload Containers: NVIDIA Container Toolkit, CDI Specs & Shared Memory (/dev/shm)", s: "Docker & Containerization Deep-Dive" },
  { cid: "6.11.5", t: "Docker Production Checklist & Container Architecture Design Reviews", s: "Docker & Containerization Deep-Dive" },
  // Kubernetes (7.1.1 to 7.11.5)
  { cid: "7.1.1", t: "Control Plane Overview: kube-apiserver Admission/Auth Pipeline, Aggregation & Watch API", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.1.2", t: "etcd Distributed Store: Raft Quorum (2N+1), MVCC Revisions, Compaction, Defrag & Snapshots", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.1.3", t: "kube-scheduler & Controller-Manager: Filtering/Scoring Pipeline, Informers & Reconciliation Loops", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.1.4", t: "Worker Node Components: kubelet Pod Sync, CRI (containerd/CRI-O), PLEG & cgroup Drivers", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.1.5", t: "kube-proxy Modes & Declarative Model: iptables vs IPVS vs eBPF, Server-Side Apply & kubeconfig", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.2.1", t: "Pod Anatomy & Phases: Pause/Infra Container, Shared Network/IPC Namespace & Pod Conditions", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.2.2", t: "Multi-Container Pod Patterns: Init Containers, Native Sidecars (1.28+), Ambassadors & Adapters", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.2.3", t: "Container Probes: Startup, Liveness & Readiness Probes (HTTP, TCP, Exec, gRPC) & Tuning", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.2.4", t: "Pod Lifecycle Hooks & Graceful Termination: preStop, terminationGracePeriodSeconds & Endpoint Drain", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.2.5", t: "Ephemeral Debug Containers & Troubleshooting: kubectl debug, CrashLoopBackOff & ImagePullBackOff", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.3.1", t: "ReplicaSets & Deployments: Pod Template Hash, Revision History, Rollout & Instant Rollbacks", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.3.2", t: "Deployment Update Strategies: RollingUpdate (maxSurge, maxUnavailable), Recreate, Blue-Green & Canary", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.3.3", t: "StatefulSets: Ordered Ordinal Pods, Headless Service DNS & VolumeClaimTemplates Persistence", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.3.4", t: "StatefulSet Operations: PodManagementPolicy (OrderedReady vs Parallel), Partitioned Updates & Scaling", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.3.5", t: "DaemonSets, Jobs & CronJobs: Node Agents, Parallelism/Completions, backoffLimit & concurrencyPolicy", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.4.1", t: "Kubernetes Network Model & CNI Plugins: Flannel, Calico (BGP/VXLAN) & Cilium (eBPF/XDP)", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.4.2", t: "Services & EndpointSlices: ClusterIP, NodePort, LoadBalancer, ExternalName & Headless Services", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.4.3", t: "CoreDNS Architecture: cluster.local FQDN, SRV Records, ndots:5 Amplification & NodeLocal DNSCache", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.4.4", t: "Ingress Controllers: IngressClass, NGINX/Traefik/ALB Ingress, Path Routing & TLS Termination", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.4.5", t: "Kubernetes Gateway API: GatewayClass, Gateway, HTTPRoute, GRPCRoute & Role-Oriented Traffic Splitting", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.5.1", t: "Service Mesh Architecture: Sidecar Proxy (Envoy/Istio/Linkerd) vs Ambient Mesh (ztunnel/Waypoint)", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.5.2", t: "Zero-Trust mTLS & Workload Identity: SPIFFE/SPIRE SVIDs, Automatic Cert Rotation & PeerAuthentication", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.5.3", t: "L7 Traffic Management: Canary Weighting, Header Routing, Shadow Mirroring & Fault Injection", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.5.4", t: "Mesh Resilience Controls: Timeouts, Retries, Outlier Detection & Circuit Breaking", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.5.5", t: "Ingress-to-Mesh Integration: Gateway API Mesh Support, Distributed Tracing Headers & Overhead", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.6.1", t: "ConfigMaps & Downward API: Env Injection, SubPath vs Atomic Symlink Mounts & Immutable ConfigMaps", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.6.2", t: "Secrets Security: Opaque/TLS/Dockerconfigjson, KMS Envelope Encryption, SealedSecrets & External Secrets", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.6.3", t: "Container Storage Interface (CSI): PV, PVC, StorageClass Dynamic Provisioning & WaitForFirstConsumer", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.6.4", t: "Access Modes & Topology: RWO, ROX, RWX, ReadWriteOncePod, Volume Expansion & CSI Snapshots", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.6.5", t: "Ephemeral & Local Storage: emptyDir (Memory/Disk), Generic Ephemeral Volumes & Local PVs", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.7.1", t: "Node Placement: nodeSelector, nodeAffinity (Required vs Preferred) & Inter-Pod Affinity/Anti-Affinity", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.7.2", t: "Taints, Tolerations & Dedicated Pools: NoSchedule, PreferNoSchedule, NoExecute & GPU/Spot Nodes", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.7.3", t: "High Availability Placement: PodTopologySpreadConstraints (maxSkew, zone/node) & PodDisruptionBudgets (PDB)", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.7.4", t: "Resource Governance & Eviction: Requests vs Limits, QoS Classes (Guaranteed/Burstable/BestEffort), LimitRanges & PriorityClasses", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.7.5", t: "Autoscaling Stack: HPA v2, VPA, KEDA Event-Driven Scaling, Cluster Autoscaler & Karpenter", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.8.1", t: "Authentication & RBAC: X.509, OIDC, Bound ServiceAccount Tokens, Roles & ClusterRoleBindings", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.8.2", t: "Pod Security Standards (PSS) & Admission (PSA): Privileged, Baseline & Restricted Namespace Modes", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.8.3", t: "NetworkPolicies & Micro-Segmentation: Ingress/Egress Selectors, Default-Deny & Cilium L7 Policies", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.8.4", t: "Admission Control & Policy as Code: ValidatingAdmissionPolicy (CEL), Kyverno & OPA Gatekeeper", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.8.5", t: "Runtime Threat Detection & Benchmarking: Falco eBPF Syscall Alerts, kube-bench CIS & Trivy Operator", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.9.1", t: "Helm Package Manager: Charts, Go Templates, values.yaml Overrides, Hooks, OCI Charts & Rollbacks", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.9.2", t: "Kustomize Declarative Overlays: Base/Overlay Patching, Strategic Merge, JSON6902 & ConfigMapGenerator", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.9.3", t: "GitOps Continuous Delivery: ArgoCD & Flux Reconciliation, App-of-Apps, ApplicationSets & Drift Heal", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.9.4", t: "Extending Kubernetes API: CustomResourceDefinitions (CRDs), OpenAPI Schemas & Conversion Webhooks", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.9.5", t: "Operators & Controller Pattern: Kubebuilder / Operator SDK, Informer Cache, Workqueues & Finalizers", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.10.1", t: "Metrics & Alerting Stack: Prometheus Operator, ServiceMonitor/PodMonitor, cAdvisor & Alertmanager", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.10.2", t: "Logging & Distributed Tracing: Fluent Bit/Vector DaemonSets, Loki, OpenTelemetry Collector & Jaeger/Tempo", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.10.3", t: "Cluster Lifecycle & Upgrades: kubeadm Upgrades, Node Drain/Cordon, etcd Backup/Restore & Velero DR", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.10.4", t: "Managed Kubernetes Platforms: Amazon EKS, Azure AKS, Google GKE Autopilot & Cluster API (CAPI)", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.10.5", t: "Kubernetes FinOps & Cost Attribution: OpenCost/Kubecost, Namespace Chargeback, Spot Nodes & Right-Sizing", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.11.1", t: "Failure Mode Triage: Pending Pods, OOMKilled, Evicted, ImagePullBackOff & Node NotReady", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.11.2", t: "Networking & DNS Forensics: Conntrack Exhaustion, CoreDNS Latency, MTU Blackholes & Packet Captures", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.11.3", t: "Multi-Tenancy Architectures: Namespace-as-a-Service, vCluster Virtual Clusters & Control Plane Isolation", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.11.4", t: "Multi-Cluster & Fleet Management: Submariner, Cilium ClusterMesh, Karmada & Global Load Balancing", s: "Kubernetes (K8s) Container Orchestration" },
  { cid: "7.11.5", t: "Kubernetes Production Readiness Checklist & Staff Cluster Architecture Reviews", s: "Kubernetes (K8s) Container Orchestration" },
];

const dockerK8sSearchItems = dockerK8sConcepts.map((item) => ({
  k: "cloud",
  c: `dk8s-${item.cid}`,
  t: `Container Orchestration · ${item.cid}: ${item.t}`,
  s: item.s,
  a: `tech_docker_k8s.html`,
}));

const terraformConcepts = [
  { cid: "8.1.1", t: "IaC Declarative Paradigm: Desired State, Idempotency & Immutable Infrastructure" },
  { cid: "8.1.2", t: "Terraform Plugin Architecture: Core RPC Protocol, Providers, Provisioners & Lockfiles" },
  { cid: "8.1.3", t: "HCL2 Syntax Foundations: Blocks, Arguments, Expressions, Locals & Output Masking" },
  { cid: "8.1.4", t: "Strict Type Constraints & Input Validation: Primitives, Collections, Objects & Optional Attributes" },
  { cid: "8.1.5", t: "The Core CLI Workflow: init, validate, fmt, plan (-out / -detailed-exitcode), apply & destroy" },
  { cid: "8.2.1", t: "Dependency Graph (DAG) Engine: Implicit Interpolation, depends_on & Graph Visualization" },
  { cid: "8.2.2", t: "Iteration & Conditional Provisioning: count Index Pitfalls vs for_each Map/Set Stability" },
  { cid: "8.2.3", t: "Dynamic Blocks, Splat Expressions ([*]) & for List/Map Comprehensions" },
  { cid: "8.2.4", t: "Built-In HCL Functions: merge(), flatten(), cidrsubnet(), coalesce(), try() & templatestring" },
  { cid: "8.2.5", t: "Data Sources, Cross-Stack Read Patterns & Avoiding terraform_remote_state Coupling" },
  { cid: "8.3.1", t: "State File Internals: terraform.tfstate v4 Schema, Lineage, Serial & Resource Addressing" },
  { cid: "8.3.2", t: "Refresh, Plan & Drift Mechanics: -refresh-only, -refresh=false & State Sync Pipelines" },
  { cid: "8.3.3", t: "Remote Backends & Distributed Locking: S3 (use_lockfile / DynamoDB), GCS & Azure Blob" },
  { cid: "8.3.4", t: "Sensitive State Protection: KMS Encryption, Ephemeral Resources (1.10+) & Write-Only Arguments" },
  { cid: "8.3.5", t: "Environment Isolation Topologies: Workspaces vs Directory-Separated Root Modules & Partial Configs" },
  { cid: "8.4.1", t: "Standard Module Structure: Root vs Child Modules, Clean Contracts & Dependency Inversion" },
  { cid: "8.4.2", t: "Module Sources & Semantic Versioning: Public Registry, Private Git Tags, Monorepos & Ref Pinning" },
  { cid: "8.4.3", t: "Composition Patterns: Facade Modules, Object Inputs, Submodules & Factory Loops" },
  { cid: "8.4.4", t: "Provider Configuration Inside Modules: proxy configuration_aliases & Cross-Account Delegation" },
  { cid: "8.4.5", t: "Module Documentation & Release Automation: terraform-docs, Semantic Release & Breaking Upgrades" },
  { cid: "8.5.1", t: "Resource Lifecycle Rules: create_before_destroy, prevent_destroy, ignore_changes & replace_triggered_by" },
  { cid: "8.5.2", t: "Preconditions, Postconditions & Check Blocks (1.5+): Continuous Infrastructure Assertions" },
  { cid: "8.5.3", t: "Declarative Refactoring: moved Blocks (1.1+) & removed Blocks (1.7+) Without Destruction" },
  { cid: "8.5.4", t: "Brownfield Adoption: Declarative import Blocks (1.5+) & -generate-config-out Automation" },
  { cid: "8.5.5", t: "Surgical CLI State Recovery: state list/show/mv/rm, force-unlock & Targeted -replace" },
  { cid: "8.6.1", t: "Provider Lifecycle, Aliases, Default Tags & Multi-Region/Multi-Account STS AssumeRole" },
  { cid: "8.6.2", t: "AWS, Azure & GCP Provider Idioms: azurerm vs azapi, google-beta & IAM Policy Builders" },
  { cid: "8.6.3", t: "Managing Kubernetes & Helm via Terraform: Cluster vs Workload State Separation Traps" },
  { cid: "8.6.4", t: "Cloud-Agnostic vs Cloud-Native IaC: terraform_data, null_resource, local-exec & Provisioner Anti-Patterns" },
  { cid: "8.6.5", t: "Immutable Golden Images & Hybrid Pipelines: Packer + Terraform + cloud-init / User Data" },
  { cid: "8.7.1", t: "Terragrunt Architecture: DRY Backend Generation, Provider Injection & Hierarchical locals" },
  { cid: "8.7.2", t: "Cross-Module DAG Orchestration: dependency Blocks, Mock Outputs & terragrunt run-all" },
  { cid: "8.7.3", t: "Terragrunt Stacks & Unit Catalogs: Scaling Environments Across Dev, Staging & Production" },
  { cid: "8.7.4", t: "Terraform Stacks (HCP) & Component Orchestration: Multi-Region Deferred Changes" },
  { cid: "8.7.5", t: "Alternative IaC Ecosystems: OpenTofu (State Encryption & Early Eval), Pulumi, AWS CDK & Crossplane" },
  { cid: "8.8.1", t: "PR-Driven IaC GitOps: Speculative Plans, Plan Artifact Persistence & Merge-Gated Applies" },
  { cid: "8.8.2", t: "Secretless Cloud Authentication in CI: GitHub Actions & GitLab OIDC Federation" },
  { cid: "8.8.3", t: "Self-Hosted IaC Orchestrators: Atlantis Pull Request Automation, Spacelift, env0 & Scalr" },
  { cid: "8.8.4", t: "HCP Terraform (Terraform Cloud) & Enterprise: Run Triggers, Private Agents & Variable Sets" },
  { cid: "8.8.5", t: "Kubernetes-Native IaC GitOps: Tofu Controller / Weave TF-Controller & Crossplane Reconciliation" },
  { cid: "8.9.1", t: "Static Security & Linting Pipelines: TFLint, Trivy (tfsec), Checkov & pre-commit Hooks" },
  { cid: "8.9.2", t: "Policy as Code with Open Policy Agent (OPA / Rego) & Conftest Over Plan JSON" },
  { cid: "8.9.3", t: "HashiCorp Sentinel Policy Framework: Advisory, Soft-Mandatory & Hard-Mandatory Guardrails" },
  { cid: "8.9.4", t: "Secrets Management Patterns: HashiCorp Vault, AWS Secrets Manager & Zero-Secret State Design" },
  { cid: "8.9.5", t: "Provider Supply-Chain Security: GPG Signature Verification, Private Mirrors & .terraform.lock.hcl" },
  { cid: "8.10.1", t: "Native HCL Testing Framework (1.6+): .tftest.hcl Files, run Blocks & Assert Conditions" },
  { cid: "8.10.2", t: "Zero-Cost Unit Testing: Mock Providers, Override Blocks & Ephemeral Test Fixtures" },
  { cid: "8.10.3", t: "Real-Cloud Integration Testing: Terratest (Go) Parallel Suites & Ephemeral Sandboxes" },
  { cid: "8.10.4", t: "Automated FinOps in PRs: Infracost Diffs, Budget Thresholds & Usage File Modeling" },
  { cid: "8.10.5", t: "Continuous Drift Detection & Remediation: Scheduled Exit-Code Checks, Driftctl & Auto-PRs" },
  { cid: "8.11.1", t: "Designing Blast-Radius Boundaries: Monolith vs Layered State (Network, Data, Compute, App)" },
  { cid: "8.11.2", t: "Multi-Account Landing Zones: AWS Control Tower/AFT, Azure LZ & GCP Cloud Foundation Toolkit" },
  { cid: "8.11.3", t: "Large-State Performance Tuning: -parallelism, Provider Rate Limits, Splitting State & Targeted Plans" },
  { cid: "8.11.4", t: "Zero-Downtime Infrastructure Migrations: Blue/Green Networking, DB Cutovers & Alias Swaps" },
  { cid: "8.11.5", t: "Production Incident Runbooks: Corrupted State Recovery, Circular Dependencies & Lock Contention" },
];

const terraformSearchItems = terraformConcepts.map((item) => ({
  k: "cloud",
  c: `tf-${item.cid}`,
  t: `Terraform IaC · ${item.cid}: ${item.t}`,
  s: "Infrastructure as Code (IaC) with Terraform",
  a: `tech_terraform.html`,
}));

const cicdConcepts = [
  { cid: "9.1.1", t: "CI vs Continuous Delivery vs Continuous Deployment: Merge Gates, Release Candidates & Blast Radius" },
  { cid: "9.1.2", t: "Trunk-Based Development, Short-Lived Branches, Merge Queues & Stacked PRs" },
  { cid: "9.1.3", t: "Semantic Versioning (SemVer), Conventional Commits & Automated Changelogs" },
  { cid: "9.1.4", t: "Build-Once-Promote-Everywhere Principle, Immutable Artifacts & Environment Parity" },
  { cid: "9.1.5", t: "Monorepo vs Polyrepo CI Topologies: Path Filtering, Affected Graphs & Sparse Checkout" },
  { cid: "9.2.1", t: "Deterministic & Hermetic Builds: Lockfiles, Reproducible Toolchains & Nix Flakes" },
  { cid: "9.2.2", t: "Monorepo Build & Remote Caching Engines: Bazel Remote Execution, Turborepo & Nx" },
  { cid: "9.2.3", t: "Automated Testing Pyramid in CI: Unit, Testcontainers Integration & Smoke Gates" },
  { cid: "9.2.4", t: "Consumer-Driven Contract Testing (Pact), OpenAPI Diffing & Schema Compatibility Gates" },
  { cid: "9.2.5", t: "Parallel Test Sharding, Intelligent Test Selection & Flaky Test Quarantine" },
  { cid: "9.3.1", t: "GitHub Actions Core: Events, Job DAGs (needs:), Matrix Builds & Concurrency Controls" },
  { cid: "9.3.2", t: "Reusable Workflows (workflow_call), Composite Actions & Mandatory Commit-SHA Pinning" },
  { cid: "9.3.3", t: "Secretless Cloud Federation: GitHub Actions OIDC (id-token: write) with AWS, Azure & GCP" },
  { cid: "9.3.4", t: "Ephemeral Self-Hosted Runners on Kubernetes: Actions Runner Controller (ARC) Scale Sets" },
  { cid: "9.3.5", t: "Pipeline Acceleration: BuildKit GHA/Registry Caching, Dependency Caches & Artifacts" },
  { cid: "9.4.1", t: "GitLab CI/CD Internals: .gitlab-ci.yml DAG (needs:), Child Pipelines & Review Apps" },
  { cid: "9.4.2", t: "Jenkins Scale Architecture: Controller-Agent Topology, Ephemeral K8s Pods & JCasC" },
  { cid: "9.4.3", t: "Declarative Jenkinsfiles, Groovy Shared Libraries & Credential Isolation" },
  { cid: "9.4.4", t: "Cloud-Native CI with Kubernetes CRDs: Tekton Tasks, Pipelines, Workspaces & Triggers" },
  { cid: "9.4.5", t: "Code-Native & Hybrid CI Engines: Dagger Programmable Pipelines & Local-CI Parity" },
  { cid: "9.5.1", t: "Enterprise Artifact Registries: JFrog Artifactory, Sonatype Nexus, GHCR & Proxy Caching" },
  { cid: "9.5.2", t: "OCI Container Pipelines: Multi-Stage Buildx, Distroless Images & Digest (@sha256) Promotion" },
  { cid: "9.5.3", t: "Binary & Chart Distribution: GoReleaser, PyPI/npm Provenance & Helm OCI Registries" },
  { cid: "9.5.4", t: "Infrastructure & Database CI/CD: Terraform Gates & Zero-Downtime Expand-Contract Migrations" },
  { cid: "9.5.5", t: "Artifact Lifecycle Governance: Retention Policies, Tag Immutability & Garbage Collection" },
  { cid: "9.6.1", t: "Rolling Updates & Recreate Strategies: maxSurge, Readiness Probes & PodDisruptionBudgets" },
  { cid: "9.6.2", t: "Blue/Green Deployments: Instant Traffic Cutover, Parallel Readiness & Fast Rollbacks" },
  { cid: "9.6.3", t: "Canary Releases & Automated Metric Analysis: Argo Rollouts, Flagger & Prometheus Gates" },
  { cid: "9.6.4", t: "Traffic Shadowing (Dark Mirroring), Ring Deployments & Blast-Radius Cell Architecture" },
  { cid: "9.6.5", t: "Feature Flags & Release Decoupling: OpenFeature, Dark Launches & Kill-Switch Hygiene" },
  { cid: "9.7.1", t: "Shift-Left Static & Composition Analysis: SAST (CodeQL, Semgrep) & SCA (Trivy, Snyk)" },
  { cid: "9.7.2", t: "Secret Scanning & Pre-Receive Prevention: Gitleaks, TruffleHog & GitHub Push Protection" },
  { cid: "9.7.3", t: "Software Bill of Materials (SBOM): Syft/Trivy CycloneDX & SPDX Vulnerability Matching" },
  { cid: "9.7.4", t: "Cryptographic Provenance & Signing: SLSA v1.0, Sigstore Cosign Keyless OIDC & Rekor" },
  { cid: "9.7.5", t: "Dynamic Secrets, DAST & Policy Gates: HashiCorp Vault JWT Auth, ZAP & OPA/Kyverno" },
  { cid: "9.8.1", t: "Push CI vs Pull GitOps Models: OpenGitOps Principles, Reconciliation & Drift Healing" },
  { cid: "9.8.2", t: "ArgoCD Architecture: Repo Server, Application CRD, Sync Waves, Hooks & RBAC" },
  { cid: "9.8.3", t: "Multi-Cluster & Multi-Tenant ArgoCD: ApplicationSets, App-of-Apps & PR Generators" },
  { cid: "9.8.4", t: "Flux CD GitOps Toolkit: Source/Kustomize/Helm Controllers & Image Automation" },
  { cid: "9.8.5", t: "GitOps Secret Management: External Secrets Operator (ESO), Sealed Secrets & SOPS/Age" },
  { cid: "9.9.1", t: "Golden Paths & Paved Roads: Standardizing CI/CD Templates, Scaffolds & Guardrails" },
  { cid: "9.9.2", t: "Internal Developer Portals (IDP): Backstage Software Templates, Catalog & TechDocs" },
  { cid: "9.9.3", t: "Ephemeral Environments on Demand: PR Preview Namespaces, vCluster & TTL Teardown" },
  { cid: "9.9.4", t: "Environment Promotion Topologies: Folder-per-Env vs Kargo Multi-Stage GitOps Promotion" },
  { cid: "9.9.5", t: "Engineering Scorecards, Compliance Checks & Developer Experience (DevEx) Metrics" },
  { cid: "9.10.1", t: "DORA Four Key Metrics: Deployment Frequency, Lead Time, Change Failure Rate & MTTR" },
  { cid: "9.10.2", t: "OpenTelemetry CI/CD Tracing: Build Spans, Queue Wait Times & Bottleneck Flamegraphs" },
  { cid: "9.10.3", t: "Post-Deploy Continuous Verification: Synthetic Probes & Error-Budget Burn Alerts" },
  { cid: "9.10.4", t: "CI/CD FinOps & Runner Optimization: Spot/Preemptible Fleets, Cache ROI & Right-Sizing" },
  { cid: "9.10.5", t: "Immutable Release Audit Trails: Change Logs, SOX/SOC2 Separation of Duties & Evidence" },
  { cid: "9.11.1", t: "Securing CI Runners & Workflows: pull_request_target Traps, Script Injection & Egress" },
  { cid: "9.11.2", t: "Mainline Recovery: Automated git bisect, Auto-Revert Bots & Roll-Forward vs Rollback" },
  { cid: "9.11.3", t: "Multi-Region & Edge Deployment Orchestration: Staged Wave Rollouts & Bake Times" },
  { cid: "9.11.4", t: "Disaster Recovery for CI/CD Control Planes: Backing Up Registries, Git & ArgoCD State" },
  { cid: "9.11.5", t: "Production Release Incident Runbooks: Stuck Rollouts, Poisoned Caches & Hotfix Lanes" },
];

const cicdSearchItems = cicdConcepts.map((item) => ({
  k: "cloud",
  c: `cicd-${item.cid}`,
  t: `CI/CD & DevOps · ${item.cid}: ${item.t}`,
  s: "CI/CD Pipelines & DevOps Automation",
  a: `tech_cicd.html`,
}));

const kafkaConcepts = [
  { cid: "10.1.1", t: "Distributed Commit Log: Append-Only Segments, Offsets & Sequential Disk I/O" },
  { cid: "10.1.2", t: "Broker Internals: Linux OS Page Cache, Zero-Copy sendfile() & Reactor Thread Pools" },
  { cid: "10.1.3", t: "KRaft Consensus Architecture: ZooKeeper Elimination, Raft Controller Quorum & Metadata Log" },
  { cid: "10.1.4", t: "Topics, Partitions & Key-Based Sharding: Ordering Guarantees, Partition Sizing & Hot Keys" },
  { cid: "10.1.5", t: "Kafka Binary Wire Protocol: Request Pipelining, Correlation IDs & Request Purgatory" },
  { cid: "10.2.1", t: "Partition Replication: Leader/Follower Model, In-Sync Replicas (ISR) & Eligible Leader Replicas" },
  { cid: "10.2.2", t: "High Watermark (HW), Leader Epoch & Deterministic Log Truncation Consistency" },
  { cid: "10.2.3", t: "Log Segments, Index Files (.index, .timeindex) & Retention Policies (Time/Size)" },
  { cid: "10.2.4", t: "Log Compaction (cleanup.policy=compact): Tombstones, Cleaner Threads & State Materialization" },
  { cid: "10.2.5", t: "Rack-Aware Replication, Follower Fetching (KIP-392) & Cross-AZ Bandwidth Optimization" },
  { cid: "10.3.1", t: "Producer Pipeline: Interceptors, Partitioners, RecordAccumulator & Sender Thread" },
  { cid: "10.3.2", t: "Batching & Compression Tuning: linger.ms, batch.size, LZ4/Zstd/Snappy & Throughput vs Latency" },
  { cid: "10.3.3", t: "Durability & Ack Semantics: acks=0/1/all, min.insync.replicas & delivery.timeout.ms" },
  { cid: "10.3.4", t: "Idempotent Producers (PID, Sequence Numbers) & Transactional EOS (TransactionCoordinator)" },
  { cid: "10.3.5", t: "Large Payloads, Claim-Check Pattern & Producer Backpressure (buffer.memory / max.block.ms)" },
  { cid: "10.4.1", t: "Consumer Group Coordination: GroupCoordinator, __consumer_offsets, Poll Loop & Heartbeats" },
  { cid: "10.4.2", t: "Partition Assignment & Rebalancing: Eager, CooperativeStickyAssignor & KIP-848 Protocol" },
  { cid: "10.4.3", t: "Offset Commit Strategies: Auto-Commit Risks, Manual commitSync/commitAsync & Static Membership" },
  { cid: "10.4.4", t: "Poison Pills, Non-Blocking Retry Topics & Dead-Letter Queues (DLQ) with Backpressure" },
  { cid: "10.4.5", t: "Queues for Kafka (KIP-932 Share Groups): Cooperative Work-Queue Scaling Beyond Partitions" },
  { cid: "10.5.1", t: "Schema Registry & 5-Byte Wire Format: Avro, Protobuf, JSON Schema & ID Caching" },
  { cid: "10.5.2", t: "Schema Evolution & Compatibility Modes: BACKWARD, FORWARD, FULL & TRANSITIVE Rules" },
  { cid: "10.5.3", t: "Subject Naming Strategies: TopicName, RecordName & TopicRecordName Multi-Event Topics" },
  { cid: "10.5.4", t: "Data Contracts, Schema Rules & Client-Side Field Level Encryption (CSFLE)" },
  { cid: "10.5.5", t: "Schema Registry High Availability, _schemas Compacted Topic & CI/CD Compatibility Gates" },
  { cid: "10.6.1", t: "Kafka Connect Architecture: Standalone vs Distributed Workers, Tasks & Internal Topics" },
  { cid: "10.6.2", t: "Change Data Capture (CDC) with Debezium: WAL Log Mining, Binlog & Signal Snapshots" },
  { cid: "10.6.3", t: "Transactional Outbox Pattern: Eliminating Dual-Write Races with Debezium Routing" },
  { cid: "10.6.4", t: "Single Message Transforms (SMTs), Predicates, Converters & Connect Dead-Letter Queues" },
  { cid: "10.6.5", t: "Sink Connector Delivery Guarantees, Parallelism Tuning & Offset Management" },
  { cid: "10.7.1", t: "Kafka Streams Topology: KStream, KTable, GlobalKTable & Stream-Table Duality" },
  { cid: "10.7.2", t: "Stateful Processing: Embedded RocksDB State Stores, Changelog Topics & Standby Replicas" },
  { cid: "10.7.3", t: "Time Semantics & Windowing: Event Time, Tumbling, Hopping, Session & Grace Periods" },
  { cid: "10.7.4", t: "Stream Joins & Repartitioning: Stream-Stream, Stream-Table, FK Joins & Co-Partitioning" },
  { cid: "10.7.5", t: "Interactive Queries, Processor API Punctuators, ksqlDB & Apache Flink on Kafka" },
  { cid: "10.8.1", t: "Tiered Storage (KIP-405) & RemoteLogManager: S3/GCS Object Offloading & Fast Recovery" },
  { cid: "10.8.2", t: "Diskless & Object-First Kafka Architectures: WarpStream, AutoMQ & Zero-AZ-Fee Designs" },
  { cid: "10.8.3", t: "Multi-Cluster Geo-Replication: MirrorMaker 2 (MM2), Active-Active & Loop Prevention" },
  { cid: "10.8.4", t: "Disaster Recovery Failover: Offset Translation (RemoteClusterUtils), RPO/RTO & Failback" },
  { cid: "10.8.5", t: "Kubernetes-Native Kafka: Strimzi Operator, KRaft NodePools, Local NVMe & PDBs" },
  { cid: "10.9.1", t: "Transport & Authentication: TLS 1.3 Encryption, SASL (SCRAM/OAUTHBEARER) & mTLS" },
  { cid: "10.9.2", t: "Authorization & Auditing: StandardAuthorizer ACLs, Prefixed Resources & Super Users" },
  { cid: "10.9.3", t: "Multi-Tenant Isolation: Client Produce/Fetch Byte Quotas & Request CPU Throttling" },
  { cid: "10.9.4", t: "Encryption at Rest, Envelope KMS Encryption & Network Isolation (AWS PrivateLink)" },
  { cid: "10.9.5", t: "Cluster Governance & GitOps Topic Management: Terraform Kafka Provider & Self-Service" },
  { cid: "10.10.1", t: "Broker Health Invariants: UnderReplicatedPartitions, OfflinePartitions & Request Idle %" },
  { cid: "10.10.2", t: "Consumer Lag Forensics: Committed vs End Offsets, Burrow & Prometheus Lag Exporter" },
  { cid: "10.10.3", t: "Automated Partition Rebalancing & Self-Healing: Cruise Control & Reassignment Throttles" },
  { cid: "10.10.4", t: "Capacity Sizing & OS Tuning: Partition Budgets, File Descriptors, XFS & vm.dirty_ratio" },
  { cid: "10.10.5", t: "Benchmarking & Chaos Testing: kafka-producer-perf-test, Consumer Perf & Trogdor" },
  { cid: "10.11.1", t: "Event-Driven Microservices: Choreography vs Orchestration, Event Sourcing & CQRS" },
  { cid: "10.11.2", t: "Ordering vs Scalability: Per-Key Concurrency & Confluent Parallel Consumer" },
  { cid: "10.11.3", t: "Rebalance Storm & Consumer Stall Runbook: max.poll.interval.ms & Worker Thread Pools" },
  { cid: "10.11.4", t: "Disk Exhaustion & ISR Shrink Runbooks: Emergency Retention & Throttle Recovery" },
  { cid: "10.11.5", t: "Zero-Downtime Upgrades & ZooKeeper-to-KRaft Dual-Write Migration Playbooks" },
];

const kafkaSearchItems = kafkaConcepts.map((item) => ({
  k: "cloud",
  c: `kafka-${item.cid}`,
  t: `Apache Kafka · ${item.cid}: ${item.t}`,
  s: "Apache Kafka Distributed Streaming",
  a: `tech_kafka.html`,
}));

const sparkConcepts = [
  { cid: "11.1.1", t: "Spark Cluster Architecture: Driver Program, Cluster Managers (K8s, YARN) & Executors" },
  { cid: "11.1.2", t: "Execution Hierarchy: Applications, Jobs, Stages, Tasks & Data Locality" },
  { cid: "11.1.3", t: "Narrow vs Wide Dependencies & Shuffle Mechanics (Sort Shuffle & BypassMergeSort)" },
  { cid: "11.1.4", t: "Spark Connect (Client-Server gRPC) & Decoupled Spark 4.0 Architecture" },
  { cid: "11.1.5", t: "Dynamic Resource Allocation, External Shuffle Service & Shuffle Tracking on K8s" },
  { cid: "11.2.1", t: "RDD Internals: Immutability, Partitioning, Compute() & Deterministic Lineage Graphs" },
  { cid: "11.2.2", t: "Lazy Transformations vs Eager Actions: Pipelining, reduceByKey vs groupByKey & collect()" },
  { cid: "11.2.3", t: "Fault Tolerance: Lineage Graph Recomputation vs Reliable Checkpointing (HDFS/S3)" },
  { cid: "11.2.4", t: "Shared Variables: Broadcast Variables (TorrentBroadcast) & Distributed Accumulators" },
  { cid: "11.2.5", t: "RDD Persistence & Serialization: StorageLevels (MEMORY_AND_DISK) & Kryo Serializer" },
  { cid: "11.3.1", t: "Structured APIs: DataFrames, Typed Datasets, Encoders & Unified Spark SQL Engine" },
  { cid: "11.3.2", t: "Catalyst Optimizer: Analysis, Logical Optimization, Physical Planning & CBO" },
  { cid: "11.3.3", t: "Tungsten Execution Engine: Off-Heap Binary Memory, Cache-Aware Layout & Codegen" },
  { cid: "11.3.4", t: "Adaptive Query Execution (AQE): Partition Coalescing, Join Switching & Skew Mitigation" },
  { cid: "11.3.5", t: "Spark SQL Advanced Analytics: Window Functions, QUALIFY, Higher-Order Functions & EXPLAIN" },
  { cid: "11.4.1", t: "Distributed Join Strategies: Broadcast Hash (BHJ), Shuffle Hash (SHJ) & Sort-Merge (SMJ)" },
  { cid: "11.4.2", t: "Non-Equi & Cartesian Traps: Broadcast Nested Loop Join (BNLJ) & Cross-Join Explosion" },
  { cid: "11.4.3", t: "Partition Sizing & Shuffle Tuning: coalesce() vs repartition() & Push-Based Shuffle" },
  { cid: "11.4.4", t: "Diagnosing & Fixing Data Skew: Key Salting, Null Isolation & AQE Skew Join" },
  { cid: "11.4.5", t: "Skewed Aggregations & Deduplication: Two-Stage Salted Aggregations & dropDuplicates" },
  { cid: "11.5.1", t: "Unified Memory Management: Execution vs Storage Pools (spark.memory.fraction) & Eviction" },
  { cid: "11.5.2", t: "Executor Pod Anatomy: Heap (Xmx), MemoryOverhead, Off-Heap & Python Worker RSS" },
  { cid: "11.5.3", t: "Disk Spilling Forensics: UnsafeExternalSorter Spill Memory vs Disk & Local NVMe IOPS" },
  { cid: "11.5.4", t: "Executor Sizing & Concurrency Math: Fat vs Thin Executors, 5-Core Rule & G1GC Tuning" },
  { cid: "11.5.5", t: "Speculative Execution, Fair vs FIFO Scheduler Pools & Multi-Tenant Governance" },
  { cid: "11.6.1", t: "PySpark Execution Internals: Py4J Bridge, Arrow Vectorized UDFs (@pandas_udf) & Pandas API" },
  { cid: "11.6.2", t: "Python UDTFs & Custom Stateful Group Processing (applyInPandas / applyInPandasWithState)" },
  { cid: "11.6.3", t: "PySpark Dependency Packaging: Conda/venv Tarballs, PEX, Docker Images & --py-files" },
  { cid: "11.6.4", t: "Native SQL Expressions vs Python UDF Traps & Avoiding Driver toPandas() OOMs" },
  { cid: "11.6.5", t: "Unit & Integration Testing PySpark: pytest, assertDataFrameEqual & Chispa" },
  { cid: "11.7.1", t: "Columnar Storage Internals: Apache Parquet Row Groups, Pages & Vectorized Reader" },
  { cid: "11.7.2", t: "Apache ORC & Compression Codecs: Zstandard (Zstd), Snappy, LZ4 & Dictionary Encoding" },
  { cid: "11.7.3", t: "Cloud Object-Store Tuning (S3A / ABFSS / GCS): Magic Committers & Small Files Prevention" },
  { cid: "11.7.4", t: "Partitioning & Bucketing: Dynamic Partition Pruning (DPP) & Pre-Shuffled bucketBy()" },
  { cid: "11.7.5", t: "Schema Evolution & Nested Columnar Data: Struct Pruning, mergeSchema & Variant Type" },
  { cid: "11.8.1", t: "Lakehouse Architecture: ACID Transactions, Optimistic Concurrency & Snapshot Time Travel" },
  { cid: "11.8.2", t: "Apache Iceberg with Spark: Hidden Partitioning, Partition Evolution & Compaction" },
  { cid: "11.8.3", t: "Delta Lake with Spark: _delta_log Transaction Log, MERGE INTO & Deletion Vectors" },
  { cid: "11.8.4", t: "Apache Hudi with Spark: Copy-on-Write (CoW) vs Merge-on-Read (MoR) & Indexing" },
  { cid: "11.8.5", t: "Physical Data Layout Optimization: Z-Ordering, Liquid Clustering & Vacuum Cleanup" },
  { cid: "11.9.1", t: "Spark Structured Streaming: Unbounded Tables, Triggers (availableNow) & Output Modes" },
  { cid: "11.9.2", t: "Event-Time Processing: Watermarking (withWatermark), Late Data & Window Aggregations" },
  { cid: "11.9.3", t: "Stateful Operators & RocksDB StateStoreProvider: mapGroupsWithState & Changelog Sync" },
  { cid: "11.9.4", t: "Stream-Stream Joins, Stream-Static Joins & Watermarked Streaming Deduplication" },
  { cid: "11.9.5", t: "Exactly-Once End-to-End Streaming: Kafka Offsets, WAL Checkpoints & Idempotent Sinks" },
  { cid: "11.10.1", t: "Native Vectorized Engines: Databricks Photon (C++), Apache Gluten + Velox & RAPIDS GPU" },
  { cid: "11.10.2", t: "Spark on Kubernetes: Spark Operator CRDs, Pod Templates, NVMe & Volcano Gang Scheduling" },
  { cid: "11.10.3", t: "Cloud Serverless & Managed Spark: AWS Glue/EMR Serverless, Dataproc & Databricks" },
  { cid: "11.10.4", t: "Unified Metastore & Governance: Unity Catalog, Apache Polaris (Iceberg REST) & ACLs" },
  { cid: "11.10.5", t: "Distributed ML & AI with Spark: Spark MLlib, Ray on Spark (RayDP) & AI Batch Pipelines" },
  { cid: "11.11.1", t: "Spark UI Forensics: DAG Visualization, SQL Physical Plan Metrics, Skew & Spill" },
  { cid: "11.11.2", t: "Spark History Server, Event Log Tuning & Flame Graphs / Executor Thread Dumps" },
  { cid: "11.11.3", t: "Spark FinOps & Spot/Preemptible Resilience: Graceful Decommissioning & Shuffle Migration" },
  { cid: "11.11.4", t: "Production Incident Runbook: Driver/Executor OOMKilled, FetchFailed & Metastore Lag" },
  { cid: "11.11.5", t: "Production Pipeline Architecture & Spark 4.0 Playbook: Idempotent Backfills & SLAs" },
];

const sparkSearchItems = sparkConcepts.map((item) => ({
  k: "cloud",
  c: `spark-${item.cid}`,
  t: `Apache Spark · ${item.cid}: ${item.t}`,
  s: "Apache Spark Big Data Engine",
  a: `tech_spark.html`,
}));

const postgresConcepts = [
  { cid: "12.1.1", t: "Relational Theory & Integrity: Keys, Foreign Keys, CHECK, Exclusion Constraints & Domains" },
  { cid: "12.1.2", t: "Normalization (1NF-BCNF) vs Strategic Denormalization & Materialized Views" },
  { cid: "12.1.3", t: "Declarative Table Partitioning (Range, List, Hash), Pruning & Time-Series Retention" },
  { cid: "12.1.4", t: "Semi-Structured & Hybrid Data: JSONB Binary Storage, TOAST Compression, Arrays & UUIDv7" },
  { cid: "12.1.5", t: "Geospatial, Vector & Time-Series Extensions: PostGIS, pgvector (HNSW) & TimescaleDB" },
  { cid: "12.2.1", t: "Physical Storage Internals: 8KB Slotted Pages, CTID, FSM/VM Maps & Shared Buffers" },
  { cid: "12.2.2", t: "Multi-Version Concurrency Control (MVCC): xmin/xmax Headers, Snapshots & HOT Updates" },
  { cid: "12.2.3", t: "Write-Ahead Logging (WAL): ARIES Steal/No-Force, Checkpoints, Full-Page Writes & LSNs" },
  { cid: "12.2.4", t: "VACUUM & Autovacuum Internals: Dead Tuple Bloat, Visibility Map & XID Freeze" },
  { cid: "12.2.5", t: "Table & Index Bloat, pg_repack Online Compaction, Fillfactor & Subtransaction Traps" },
  { cid: "12.3.1", t: "ACID Isolation Levels: Read Committed, Repeatable Read (SI) & Serializable (SSI)" },
  { cid: "12.3.2", t: "PostgreSQL Lock Hierarchy: 8-Mode Table Locks, Row Locks (SKIP LOCKED) & Deadlocks" },
  { cid: "12.3.3", t: "Lightweight Locks (LWLocks), Spinlocks, Lock Queue Starvation & pg_advisory_lock" },
  { cid: "12.3.4", t: "Lock-Free Zero-Downtime DDL: lock_timeout, CONCURRENTLY, NOT VALID & Expand-Contract" },
  { cid: "12.3.5", t: "Transactional App Patterns: Optimistic Versioning, ON CONFLICT Upserts & Outbox Pattern" },
  { cid: "12.4.1", t: "B-Tree Index Internals: Lehman-Yao B-Trees, Composite Order, INCLUDE & Index-Only Scans" },
  { cid: "12.4.2", t: "Specialized Index Engines: GIN, GiST (R-Tree/PostGIS), SP-GiST, BRIN & Hash" },
  { cid: "12.4.3", t: "Partial Indexes, Expression Indexes & Filtered Uniqueness (WHERE deleted_at IS NULL)" },
  { cid: "12.4.4", t: "Full-Text Search Engine: tsvector, tsquery, GIN fastupdate, pg_trgm & Ranking" },
  { cid: "12.4.5", t: "Index Maintenance & Bloat Forensics: Unused Index Pruning & REINDEX CONCURRENTLY" },
  { cid: "12.5.1", t: "Query Lifecycle & Cost-Based Optimizer: Parser, Rewriter, pg_statistic & CREATE STATISTICS" },
  { cid: "12.5.2", t: "Mastering EXPLAIN (ANALYZE, BUFFERS): Scan Types, Shared Hit/Read & Row Misestimates" },
  { cid: "12.5.3", t: "Join Execution Algorithms: Nested Loop, Hash Join (work_mem Batches) & Merge Join" },
  { cid: "12.5.4", t: "Advanced SQL Execution: CTE Inlining, LATERAL Joins, Window Functions & GROUPING SETS" },
  { cid: "12.5.5", t: "Prepared Statements, Plan Caching (Generic vs Custom Plans) & Parallel Query Workers" },
  { cid: "12.6.1", t: "Physical Streaming Replication: WAL Sender/Receiver, Replication Slots & Sync vs Async" },
  { cid: "12.6.2", t: "Logical Replication Internals: pgoutput Decoding, Publications/Subscriptions & Upgrades" },
  { cid: "12.6.3", t: "Change Data Capture (CDC): Debezium WAL Mining, Slot Lag & PG 17 Failover Slots" },
  { cid: "12.6.4", t: "High Availability Consensus: Patroni + etcd Leader Leases, Watchdog Fencing & HAProxy" },
  { cid: "12.6.5", t: "Kubernetes-Native PostgreSQL: CloudNativePG (CNPG) Operator & Declarative Failover" },
  { cid: "12.7.1", t: "Process-Per-Connection Limits & PgBouncer: Session, Transaction & Statement Pooling" },
  { cid: "12.7.2", t: "Read-Scaling Topologies: Read Replicas, Replication Lag & hot_standby_feedback" },
  { cid: "12.7.3", t: "Horizontal Sharding: Citus Distributed Tables, Reference Tables & postgres_fdw" },
  { cid: "12.7.4", t: "Cloud-Native & Serverless Postgres: AWS Aurora Storage, Neon Branching & AlloyDB" },
  { cid: "12.7.5", t: "Multi-Master & Distributed SQL Trade-Offs: CockroachDB / YugabyteDB vs Native Postgres" },
  { cid: "12.8.1", t: "Physical vs Logical Backups: pg_basebackup, Parallel pg_dump/pg_restore & Trade-Offs" },
  { cid: "12.8.2", t: "Enterprise PITR & Continuous WAL Archiving: pgBackRest Delta Restores & S3 Repos" },
  { cid: "12.8.3", t: "Zero-Data-Loss DR Drills: Recovery Targets (time / lsn), Timelines & Automated Restore Tests" },
  { cid: "12.8.4", t: "Blue/Green Major Version Upgrades: pg_upgrade --link & Logical Replication Cutovers" },
  { cid: "12.8.5", t: "Storage Snapshots vs WAL Streaming: EBS/ZFS Crash-Consistent Snapshots & RPO/RTO" },
  { cid: "12.9.1", t: "Authentication & Transport: pg_hba.conf, SCRAM-SHA-256, TLS 1.3 mTLS & IAM/OIDC" },
  { cid: "12.9.2", t: "Least-Privilege RBAC & Schema Ownership: Roles, Default Privileges & SECURITY DEFINER" },
  { cid: "12.9.3", t: "Row-Level Security (RLS) Multi-Tenancy: USING / WITH CHECK, BYPASSRLS & Index Tuning" },
  { cid: "12.9.4", t: "Auditing, Encryption & Compliance: pgaudit, pgcrypto, KMS & Dynamic PII Masking" },
  { cid: "12.9.5", t: "SQL Injection Defense, Role Connection Caps & Extension Supply-Chain Hardening" },
  { cid: "12.10.1", t: "Query Telemetry: pg_stat_statements, pg_stat_io (PG 16+), Total Time & Cache Hit Ratio" },
  { cid: "12.10.2", t: "Wait-Event & Contention Diagnostics: pg_stat_activity, LWLock/IO Stalls & Blocking Trees" },
  { cid: "12.10.3", t: "Memory & Optimizer Tuning: shared_buffers, work_mem, maintenance_work_mem & NVMe Costs" },
  { cid: "12.10.4", t: "Linux Kernel, I/O & Storage Tuning: HugePages, vm.dirty_background_bytes, XFS & Async I/O" },
  { cid: "12.10.5", t: "Continuous Profiling & Benchmarking: pgbench, pganalyze & Prometheus postgres_exporter" },
  { cid: "12.11.1", t: "Job Queues & Rate Limiters in Postgres: FOR UPDATE SKIP LOCKED & Advisory Locks" },
  { cid: "12.11.2", t: "High-Write Ingestion & Time-Series Patterns: COPY, UNNEST Batching & Unlogged Tables" },
  { cid: "12.11.3", t: "Connection Storm, Lock-Queue Pileup & Idle-in-Transaction Triage Runbook" },
  { cid: "12.11.4", t: "XID Wraparound Emergency, Inactive Slot Disk-Full & Autovacuum Rescue Runbook" },
  { cid: "12.11.5", t: "Data Corruption, Checksums & Failover Playbook: pg_checksums, amcheck & Recovery" },
];

const postgresSearchItems = postgresConcepts.map((item) => ({
  k: "cloud",
  c: `postgres-${item.cid}`,
  t: `PostgreSQL · ${item.cid}: ${item.t}`,
  s: "Database Engineering & PostgreSQL Internals",
  a: `tech_postgres.html`,
}));

const redisConcepts = [
  { cid: "13.1.1", t: "Single-Threaded Event Loop & I/O Multiplexing (epoll/kqueue, aeEventLoop & I/O Threads)" },
  { cid: "13.1.2", t: "RESP2 & RESP3 Wire Protocol, Command Pipelining & RTT Elimination" },
  { cid: "13.1.3", t: "Memory Allocator Internals (jemalloc), Fragmentation Ratio, redisObject & Listpack" },
  { cid: "13.1.4", t: "Valkey, Redis Licensing Evolution & Fork Copy-on-Write (COW) Memory Overhead" },
  { cid: "13.1.5", t: "Key Expiration Internals: Lazy Expiration, Active Probabilistic Sampling & TTL Overhead" },
  { cid: "13.2.1", t: "Strings (SDS Dynamic Strings), Atomic Counters (INCR/DECR) & Bitfields (SETBIT/BITFIELD)" },
  { cid: "13.2.2", t: "Hashes (listpack vs hashtable), Hash Field Expiration (HEXPIRE) & Object Compression" },
  { cid: "13.2.3", t: "Lists (quicklist), Blocking Queues (BLPOP/BLMOVE) & Bounded Ring Buffers (LTRIM)" },
  { cid: "13.2.4", t: "Sets (intset vs hashtable) & Set Algebra (SINTER, SINTERCARD, SUNION, SDIFF)" },
  { cid: "13.2.5", t: "Sorted Sets (ZSET: Dual dict + skiplist O(log N)), Leaderboards & Lex Ranges" },
  { cid: "13.3.1", t: "Redis Streams Internals: Radix Trees, Consumer Groups (XREADGROUP), PEL & XAUTOCLAIM" },
  { cid: "13.3.2", t: "HyperLogLog (12KB Sparse/Dense Registers) & Cardinality Estimation at Scale" },
  { cid: "13.3.3", t: "Probabilistic Filters: Bloom Filters, Cuckoo Filters, Count-Min Sketch & Top-K" },
  { cid: "13.3.4", t: "Geospatial Indexing: 52-Bit Geohash on Sorted Sets & GEOSEARCH Bounding Boxes" },
  { cid: "13.3.5", t: "Redis Query Engine & Vector Search: JSON Documents, HNSW ANN & Hybrid RAG" },
  { cid: "13.4.1", t: "Caching Topologies: Cache-Aside (Lazy), Read-Through, Write-Through & Write-Behind" },
  { cid: "13.4.2", t: "Eviction Policies & Memory Pressure: Approximated allkeys-lru, allkeys-lfu & volatile-ttl" },
  { cid: "13.4.3", t: "Cache Failure Modes: Penetration, Avalanche (Jittered TTLs) & Stampede / Thundering Herd" },
  { cid: "13.4.4", t: "Stampede & Consistency Defenses: Singleflight Mutexes, XFetch & Debezium CDC Invalidation" },
  { cid: "13.4.5", t: "Multi-Tier Caching (L1 + L2) & Server-Assisted CLIENT TRACKING Invalidations" },
  { cid: "13.5.1", t: "RDB Snapshots (BGSAVE Fork), Copy-on-Write Memory Spikes & Fast Binary Restarts" },
  { cid: "13.5.2", t: "Append-Only File (AOF), Multi-Part AOF (Redis 7+) & Recovery Startup Precedence" },
  { cid: "13.5.3", t: "AOF fsync Policies (always, everysec, no) & no-appendfsync-on-rewrite Latency" },
  { cid: "13.5.4", t: "Hybrid RDB-AOF Preamble (aof-use-rdb-preamble) & BGREWRITEAOF Compaction Triggers" },
  { cid: "13.5.5", t: "Diskless Replication (repl-diskless-sync) & Ephemeral Cache vs Durable Store Trade-Offs" },
  { cid: "13.6.1", t: "Primary-Replica Streaming: PSYNC2 Replication IDs, Offsets & repl-backlog-size" },
  { cid: "13.6.2", t: "Synchronous Durability Boundaries: WAIT, WAITAOF & CAP Trade-Offs Under Async Sync" },
  { cid: "13.6.3", t: "Redis Sentinel Architecture: Gossip, SDOWN vs ODOWN Quorum Voting & Failover" },
  { cid: "13.6.4", t: "Split-Brain Prevention: min-replicas-to-write, min-replicas-max-lag & Client Refresh" },
  { cid: "13.6.5", t: "Active-Active Geo-Replication (CRDTs) vs Cross-Region Replicas & DR Failover" },
  { cid: "13.7.1", t: "Redis Cluster Architecture: 16,384 Hash Slots (CRC16), Gossip Bus & Epochs" },
  { cid: "13.7.2", t: "Hash Tags ({user:123}:profile), CROSSSLOT Constraints & Multi-Key Atomic Routing" },
  { cid: "13.7.3", t: "Live Slot Migration & Resharding: IMPORTING/MIGRATING States & MOVED vs ASK Redirects" },
  { cid: "13.7.4", t: "Cluster Failover, Slot Coverage (cluster-require-full-coverage) & Replica Migration" },
  { cid: "13.7.5", t: "Scaling Beyond Single-Cluster Limits: Consistent Hashing, Envoy Proxy & Valkey 8" },
  { cid: "13.8.1", t: "Redis Transactions (MULTI/EXEC), Optimistic Concurrency (WATCH CAS) & No-Rollback" },
  { cid: "13.8.2", t: "Server-Side Atomicity: Lua Scripts (EVAL/EVALSHA) & Deterministic Execution Rules" },
  { cid: "13.8.3", t: "Redis 7 Functions (FUNCTION LOAD / FCALL): Persistent Libraries & Cluster Safety" },
  { cid: "13.8.4", t: "Distributed Locks: SET NX PX, Atomic Lua Unlock, Lease Watchdogs & Fencing Tokens" },
  { cid: "13.8.5", t: "Redlock Algorithm & Consensus Controversy (Kleppmann vs Antirez) vs Etcd Leases" },
  { cid: "13.9.1", t: "Classic Pub/Sub vs Sharded Pub/Sub (SPUBLISH) vs Streams & Keyspace Notifications" },
  { cid: "13.9.2", t: "Distributed Rate Limiting: Sliding Window Log (ZSET), Token Bucket Lua & Counters" },
  { cid: "13.9.3", t: "Session Stores, Idempotency Keys, Distributed Semaphores & Job Deduplication" },
  { cid: "13.9.4", t: "Client Pool Sizing, Pipelining vs Multiplexing (Lettuce / StackExchange / redis-py)" },
  { cid: "13.9.5", t: "Output Buffer Limits (client-output-buffer-limit), Slow Subscribers & OOM Guards" },
  { cid: "13.10.1", t: "Redis ACLs (ACL SETUSER): Command Categories, Key Patterns & Least Privilege" },
  { cid: "13.10.2", t: "Transport & Network Isolation: TLS 1.3 mTLS, Protected Mode & PrivateLink" },
  { cid: "13.10.3", t: "Multi-Tenant Key Namespacing, Memory Accounting & Preventing Noisy Neighbors" },
  { cid: "13.10.4", t: "Cloud Managed Caching: AWS ElastiCache / MemoryDB, Azure Managed Redis & Valkey" },
  { cid: "13.10.5", t: "Kubernetes Redis/Valkey Operations: StatefulSets, Operators & PodDisruptionBudgets" },
  { cid: "13.11.1", t: "Latency Forensics: SLOWLOG GET, LATENCY DOCTOR & Non-Blocking SCAN / UNLINK" },
  { cid: "13.11.2", t: "Keyspace & Big-Key Analysis: --bigkeys, --hotkeys (LFU) & Prometheus redis_exporter" },
  { cid: "13.11.3", t: "Linux Kernel Tuning: vm.overcommit_memory=1, Disabling THP, somaxconn & NUMA" },
  { cid: "13.11.4", t: "Hot-Key & Big-Key Storm Runbook: Read-Replica Sharding, L1 Caching & Key Splitting" },
  { cid: "13.11.5", t: "OOM, Fork Stall & Cluster Split-Brain Incident Playbooks: Failover & Cache Warmup" },
];

const redisSearchItems = redisConcepts.map((item) => ({
  k: "cloud",
  c: `redis-${item.cid}`,
  t: `Redis · ${item.cid}: ${item.t}`,
  s: "In-Memory Caching with Redis",
  a: `tech_redis.html`,
}));

const javaConcepts = [
  { cid: "14.1.1", t: "ClassLoader Subsystem, Bytecode Execution, JIT (C1/C2) & GraalVM Native Image" },
  { cid: "14.1.2", t: "JVM Runtime Data Areas: Heap, Thread Stacks, Metaspace, Code Cache & Direct Memory" },
  { cid: "14.1.3", t: "Garbage Collection Internals: Generational Hypothesis, G1 GC, ZGC & Shenandoah" },
  { cid: "14.1.4", t: "Modern Java (17/21/25): Records, Sealed Classes, Pattern Matching & Stream Gatherers" },
  { cid: "14.1.5", t: "Object Memory Layout (JOL), Compact Object Headers (JEP 450/519) & Escape Analysis" },
  { cid: "14.2.1", t: "Java Memory Model (JMM): Happens-Before, volatile, synchronized & VarHandle CAS" },
  { cid: "14.2.2", t: "Concurrent Primitives: ThreadPoolExecutor Sizing, ForkJoinPool, ReentrantLock & StampedLock" },
  { cid: "14.2.3", t: "Async Composition: CompletableFuture Pipelines & Project Reactor (Mono / Flux)" },
  { cid: "14.2.4", t: "Project Loom (Java 21+): Virtual Threads, Carrier Pinning & Structured Concurrency" },
  { cid: "14.2.5", t: "Thread-Safe Collections & Context: ConcurrentHashMap, ScopedValue & ThreadLocal Leaks" },
  { cid: "14.3.1", t: "Spring IoC Container & Bean Lifecycle: ApplicationContext, BeanPostProcessor & Scopes" },
  { cid: "14.3.2", t: "Spring AOP & Dynamic Proxies: JDK Proxy vs CGLIB Subclassing & Self-Invocation" },
  { cid: "14.3.3", t: "Spring Boot Auto-Configuration: AutoConfiguration.imports, @Conditional & Starters" },
  { cid: "14.3.4", t: "Configuration, Profiles & Validation: @ConfigurationProperties & Jakarta Validation" },
  { cid: "14.3.5", t: "Fast Startup Engines: Spring AOT, AppCDS Class Data Sharing & Project CRaC" },
  { cid: "14.4.1", t: "Spring Web MVC vs WebFlux: Tomcat + Virtual Threads vs Netty Event Loop" },
  { cid: "14.4.2", t: "Filters, HandlerInterceptors, Jackson Tuning & RFC 9457 ProblemDetail Errors" },
  { cid: "14.4.3", t: "HTTP Clients: RestClient, @HttpExchange Interfaces, WebClient & Connection Pooling" },
  { cid: "14.4.4", t: "Spring for GraphQL (BatchMapping DataLoader) & High-Throughput gRPC-Java" },
  { cid: "14.4.5", t: "Spring Cloud Gateway, OpenAPI 3.1 (springdoc) & Edge Traffic Policies" },
  { cid: "14.5.1", t: "Hibernate Persistence Context: Entity States, Dirty Checking & OSIV Anti-Pattern" },
  { cid: "14.5.2", t: "Eliminating the N+1 Query Problem: JOIN FETCH, @EntityGraph, @BatchSize & DTOs" },
  { cid: "14.5.3", t: "Declarative Transactions (@Transactional): Propagation, Rollback Rules & Locking" },
  { cid: "14.5.4", t: "HikariCP Connection Pool Sizing, JDBC Batching & Spring Data JDBC / jOOQ" },
  { cid: "14.5.5", t: "Schema Evolution in CI/CD: Flyway vs Liquibase Zero-Downtime Migrations" },
  { cid: "14.6.1", t: "Spring Security Architecture: SecurityFilterChain, DelegatingFilterProxy & Method Security" },
  { cid: "14.6.2", t: "Stateless JWT, OAuth2 Resource Server & OIDC: JWKS Rotation, RBAC & Scopes" },
  { cid: "14.6.3", t: "OAuth2 Client, BFF Token Relay, CSRF/CORS Hardening & Security Headers" },
  { cid: "14.6.4", t: "Secrets Management & Multi-Tenancy: Spring Cloud Vault, KMS & Tenant Isolation" },
  { cid: "14.6.5", t: "Supply-Chain Security & Dependency Auditing: OWASP Dependency-Check & SBOMs" },
  { cid: "14.7.1", t: "Resilience4j Fault Tolerance: Circuit Breakers, Jittered Retries, Bulkheads & TimeLimiters" },
  { cid: "14.7.2", t: "Distributed Caching in Spring: @Cacheable, Caffeine L1 + Redis L2 & Stampede Prevention" },
  { cid: "14.7.3", t: "Spring for Apache Kafka: Producer acks=all, @KafkaListener Concurrency & DLT Retries" },
  { cid: "14.7.4", t: "Distributed Data Consistency: Transactional Outbox (Debezium), Sagas & Idempotency" },
  { cid: "14.7.5", t: "Spring Batch & Distributed Scheduling: Chunk Processing, Restartability & ShedLock" },
  { cid: "14.8.1", t: "Spring Boot Actuator: Kubernetes Probes (Liveness/Readiness) & Graceful Shutdown" },
  { cid: "14.8.2", t: "Micrometer Observation API & OpenTelemetry: Distributed Tracing & Context Propagation" },
  { cid: "14.8.3", t: "High-Cardinality Metrics & Structured Logging: Prometheus Histograms, Logback & MDC" },
  { cid: "14.8.4", t: "Spring AI Framework: ChatClient, Tool Calling, Pgvector RAG & MCP Integration" },
  { cid: "14.8.5", t: "Continuous Profiling & Alerting: Grafana Pyroscope, SLO Burn Alerts & GC Telemetry" },
  { cid: "14.9.1", t: "Spring Boot Testing Pyramid: @WebMvcTest / @DataJpaTest Slices & Context Caching" },
  { cid: "14.9.2", t: "Integration Testing with Testcontainers: PostgreSQL, Kafka & @ServiceConnection" },
  { cid: "14.9.3", t: "Mocking & HTTP Verification: Mockito, @MockitoBean, WireMock & MockRestServiceServer" },
  { cid: "14.9.4", t: "Consumer-Driven Contracts & Architecture Fitness: Spring Cloud Contract & ArchUnit" },
  { cid: "14.9.5", t: "Concurrency & Load Testing: Awaitility Async Assertions & JMH Microbenchmarks" },
  { cid: "14.10.1", t: "Maven vs Gradle Build Performance: Build Caching, Parallel Builds & Dependency Locking" },
  { cid: "14.10.2", t: "Modular Monoliths & Hexagonal Architecture: Ports/Adapters & Spring Modulith" },
  { cid: "14.10.3", t: "OCI Container Packaging: Paketo Buildpacks, Google Jib & Distroless jlink Images" },
  { cid: "14.10.4", t: "Kubernetes JVM Sizing: Cgroup Awareness, -XX:MaxRAMPercentage & CPU Throttling" },
  { cid: "14.10.5", t: "Native Compilation vs JIT: GraalVM Native Image Metadata & PGO Trade-Offs" },
  { cid: "14.11.1", t: "Production Profiling: Java Flight Recorder (JFR) & async-profiler Flame Graphs" },
  { cid: "14.11.2", t: "Live Troubleshooting with jcmd: Thread Dumps, Heap Histograms & Native Memory Tracking" },
  { cid: "14.11.3", t: "Memory Leak & OOM Runbook: Eclipse MAT Dominator Trees & Metaspace/Direct Leaks" },
  { cid: "14.11.4", t: "Thread Starvation, HikariCP Pool Exhaustion & Virtual Thread Pinning Triage" },
  { cid: "14.11.5", t: "GC Pause Storm & CPU Spike Playbook: Allocation Rate Reduction & ZGC Tuning" },
];

const javaSearchItems = javaConcepts.map((item) => ({
  k: "cloud",
  c: `java-${item.cid}`,
  t: `Java & Spring Boot · ${item.cid}: ${item.t}`,
  s: "Java & Spring Boot Microservices",
  a: `tech_java.html`,
}));

const fastapiConcepts = [
  { cid: "15.1.1", t: "CPython Memory Model, Reference Counting, Cyclic GC & GIL / Free-Threaded Python (PEP 703)" },
  { cid: "15.1.2", t: "AsyncIO Event Loop Internals: Coroutines, Tasks, Futures, epoll/kqueue & uvloop" },
  { cid: "15.1.3", t: "Blocking Event Loops vs Executors: anyio.to_thread, Multiprocessing & TaskGroup" },
  { cid: "15.1.4", t: "Modern Python Type System: Generics (PEP 695), Protocols, ParamSpec, Mypy & Pyright" },
  { cid: "15.1.5", t: "Modern Python Packaging & Tooling: pyproject.toml, uv Workspaces, Ruff & Lockfiles" },
  { cid: "15.2.1", t: "WSGI vs ASGI Protocol: Scope/Receive/Send Channels, HTTP/2 & Lifespan Spec" },
  { cid: "15.2.2", t: "Starlette Foundations: Routing Trie, Request/Response Streaming & State" },
  { cid: "15.2.3", t: "Production ASGI Servers: Uvicorn, Hypercorn, Granian (Rust) & Gunicorn Workers" },
  { cid: "15.2.4", t: "Pure ASGI Middleware vs BaseHTTPMiddleware Buffering & ContextVar Traps" },
  { cid: "15.2.5", t: "Lifespan Context Managers (app.state), Graceful Shutdown & Worker Recycling" },
  { cid: "15.3.1", t: "APIRouter Modularization, Parameter Extraction (Path/Query/Header/File) & Upload Streaming" },
  { cid: "15.3.2", t: "Dependency Injection (Depends) DAG Resolution, Scopes & use_cache Optimization" },
  { cid: "15.3.3", t: "Yield Dependencies, Resource Teardown, Exception Propagation & BackgroundTasks" },
  { cid: "15.3.4", t: "OpenAPI 3.1 Schema Generation, response_model Filtering & SDK Codegen" },
  { cid: "15.3.5", t: "Global Exception Handlers, RFC 9457 ProblemDetails & Custom Response Classes" },
  { cid: "15.4.1", t: "pydantic-core Rust Internals, model_validate_json & ConfigDict Hardening" },
  { cid: "15.4.2", t: "Strict Mode, Field/Model Validators (Before/After/Wrap) & Discriminated Unions" },
  { cid: "15.4.3", t: "Custom Serialization: Aliases, @computed_field, TypeAdapter & ORJSONResponse" },
  { cid: "15.4.4", t: "12-Factor Configuration with pydantic-settings, Nested Env & SecretStr Masking" },
  { cid: "15.4.5", t: "Domain-Driven DTO Boundaries: Input Schemas, Patch Models (exclude_unset) & Generics" },
  { cid: "15.5.1", t: "Async Drivers (asyncpg vs psycopg3), create_async_engine & Pool Sizing (NullPool + PgBouncer)" },
  { cid: "15.5.2", t: "SQLAlchemy 2.0 Mapped[] Declarations, AsyncSession Unit of Work & expire_on_commit" },
  { cid: "15.5.3", t: "Eliminating Async N+1 Queries: lazy='raise', selectinload, joinedload & Keyset Pagination" },
  { cid: "15.5.4", t: "Transaction Boundaries, Isolation Levels, FOR UPDATE SKIP LOCKED & Bulk Core Queries" },
  { cid: "15.5.5", t: "Alembic Async Migrations: env.py, Autogenerate Diffs & Zero-Downtime Expand-Contract" },
  { cid: "15.6.1", t: "OAuth2 Flows, Asymmetric JWT Verification (RS256/JWKS) & Argon2id Hashing" },
  { cid: "15.6.2", t: "Composable RBAC/ABAC Security() Dependencies, Scopes & Multi-Tenant Contexts" },
  { cid: "15.6.3", t: "API Keys, HMAC Webhook Signature Verification & Idempotency Key Middleware" },
  { cid: "15.6.4", t: "Edge Hardening: Strict CORS, CSRF/Cookie Sessions, Security Headers & SSRF Defenses" },
  { cid: "15.6.5", t: "Distributed Rate Limiting & Circuit Breakers with redis.asyncio Lua Scripts" },
  { cid: "15.7.1", t: "Async Redis Caching Patterns: Cache-Aside, Singleflight Stampede Locks & Serialization" },
  { cid: "15.7.2", t: "Async Task Queues: ARQ & Taskiq vs Celery Architecture, Brokers & Concurrency" },
  { cid: "15.7.3", t: "Durable Messaging: Retries, Dead-Letter Queues, Cron Schedules & Transactional Outbox" },
  { cid: "15.7.4", t: "Kafka & Event Streaming in Python: aiokafka / FastStream Consumer Groups & Backpressure" },
  { cid: "15.7.5", t: "Outbound Resilience: httpx.AsyncClient Connection Pooling, Timeouts & Tenacity Retries" },
  { cid: "15.8.1", t: "Stateful WebSockets in FastAPI: Connection Managers, Heartbeats & Redis Pub/Sub Fanout" },
  { cid: "15.8.2", t: "Server-Sent Events (SSE) & Chunked Streaming for LLM Tokens & Live Telemetry" },
  { cid: "15.8.3", t: "Modern GraphQL with Strawberry + FastAPI: Typed Schemas, DataLoaders & Subscriptions" },
  { cid: "15.8.4", t: "High-Performance gRPC Python (grpc.aio), Protobuf Contracts & FastAPI Gateways" },
  { cid: "15.8.5", t: "GenAI / LLM FastAPI Patterns: Async Client Pools, Guardrails, MCP Servers & Streaming" },
  { cid: "15.9.1", t: "Async Testing Pyramid: pytest-asyncio, httpx.AsyncClient(ASGITransport) & Overrides" },
  { cid: "15.9.2", t: "Isolated Database Tests: Savepoint Rollbacks, async_sessionmaker Fixtures & Parallel xdist" },
  { cid: "15.9.3", t: "Real Infrastructure Testing with Testcontainers (PostgreSQL, Redis, Kafka)" },
  { cid: "15.9.4", t: "Deterministic HTTP Mocking (respx), Polyfactory & Hypothesis Property Testing" },
  { cid: "15.9.5", t: "OpenAPI Contract & Regression Testing with Schemathesis, Coverage & CI Gates" },
  { cid: "15.10.1", t: "Structured JSON Logging (structlog), ContextVar Request IDs & PII Redaction" },
  { cid: "15.10.2", t: "OpenTelemetry Python: Auto-Instrumenting FastAPI, asyncpg, httpx & W3C Trace Propagation" },
  { cid: "15.10.3", t: "Prometheus RED Metrics, Histogram Buckets & Label Cardinality Discipline" },
  { cid: "15.10.4", t: "Kubernetes Health Probes (/healthz Liveness vs /readyz Readiness) & Dependency Checks" },
  { cid: "15.10.5", t: "Continuous & Live Profiling: py-spy Flamegraphs, Memray Leak Hunting & Event-Loop Lag" },
  { cid: "15.11.1", t: "Multi-Stage Distroless/Slim Docker Builds with uv Bytecode Compilation & Non-Root Users" },
  { cid: "15.11.2", t: "Kubernetes FastAPI Tuning: Single-Worker Pods vs Gunicorn, HPA & preStop Draining" },
  { cid: "15.11.3", t: "Clean / Hexagonal FastAPI Architecture: Routers, Services, Repositories & Modular Monoliths" },
  { cid: "15.11.4", t: "Event-Loop Blockage, MissingGreenlet & Connection Pool Exhaustion Triage" },
  { cid: "15.11.5", t: "Memory Leak (RSS / MALLOC_ARENA_MAX), OOMKill 137 & Latency Spike Runbooks" },
];

const fastapiSearchItems = fastapiConcepts.map((item) => ({
  k: "cloud",
  c: `fastapi-${item.cid}`,
  t: `Python & FastAPI · ${item.cid}: ${item.t}`,
  s: "Python & FastAPI Backend Engineering",
  a: `tech_fastapi.html`,
}));

const mlConcepts = [
  { cid: "2.1.1", t: "Linear Algebra for ML: Matrices, Eigenvalues, SVD, Norms & Projections" },
  { cid: "2.1.2", t: "Multivariate Calculus & Automatic Differentiation: Gradients, Jacobians, Hessians & Backprop Chain Rule" },
  { cid: "2.1.3", t: "Convex vs Non-Convex Optimization: Saddle Points, Condition Numbers & Gradient Descent Variants" },
  { cid: "2.1.4", t: "Adaptive Optimizers: Momentum, RMSprop, Adam, AdamW Decoupled Weight Decay & Learning Rate Schedules" },
  { cid: "2.1.5", t: "Information Theory & Loss Functions: Entropy, KL Divergence, Cross-Entropy, Huber & Focal Loss" },
  { cid: "2.2.1", t: "Linear Regression: OLS Normal Equations, Ridge (L2), Lasso (L1) & ElasticNet Regularization" },
  { cid: "2.2.2", t: "Generalized Linear Models & Logistic Regression: Logit Link, MLE, Softmax & Calibration" },
  { cid: "2.2.3", t: "Support Vector Machines (SVMs): Maximum Margin Hyperplanes, Hinge Loss & Kernel Trick (RBF)" },
  { cid: "2.2.4", t: "Non-Parametric & Generative Classifiers: k-Nearest Neighbors (k-NN), KD-Trees & Naive Bayes" },
  { cid: "2.2.5", t: "Bias-Variance Decomposition: Irreducible Error, Double Descent & Capacity Learning Curves" },
  { cid: "2.3.1", t: "Decision Trees (CART): Gini Impurity, Information Gain, Variance Reduction & Cost-Complexity Pruning" },
  { cid: "2.3.2", t: "Bagging & Random Forests: Bootstrap Aggregating, Out-of-Bag (OOB) Error & Feature Subsampling" },
  { cid: "2.3.3", t: "Gradient Boosted Decision Trees (GBDT): Functional Gradient Descent, Residuals & Shrinkage" },
  { cid: "2.3.4", t: "XGBoost & LightGBM Internals: Second-Order Taylor Splits, Histogram Binning, GOSS & EFB" },
  { cid: "2.3.5", t: "CatBoost & Tabular Deep Learning: Ordered Target Statistics, Oblivious Trees & TabNet/FT-Transformer" },
  { cid: "2.4.1", t: "Centroid & Density Clustering: K-Means++, Lloyd's Algorithm, DBSCAN & HDBSCAN" },
  { cid: "2.4.2", t: "Probabilistic & Hierarchical Clustering: Gaussian Mixture Models (GMM), EM Algorithm & Agglomerative Trees" },
  { cid: "2.4.3", t: "Linear Dimensionality Reduction: Principal Component Analysis (PCA), SVD & Whitening" },
  { cid: "2.4.4", t: "Non-Linear Manifold Learning: t-SNE, UMAP Topological Graphs & Autoencoder Bottlenecks" },
  { cid: "2.4.5", t: "Anomaly & Outlier Detection: Isolation Forests, Local Outlier Factor (LOF) & One-Class SVM" },
  { cid: "2.5.1", t: "Encoding & Scaling Pipelines: Target/WOE Encoding, Splines, Quantile & Robust Scalers" },
  { cid: "2.5.2", t: "Missingness Mechanisms (MCAR/MAR/MNAR), Iterative Imputation (MICE) & Scikit-Learn ColumnTransformer" },
  { cid: "2.5.3", t: "Class Imbalance Engineering: Stratified Splits, Class Weights, SMOTE/ADASYN & Threshold Moving" },
  { cid: "2.5.4", t: "Cross-Validation Topologies: Stratified K-Fold, GroupKFold, Nested CV & TimeSeriesSplit" },
  { cid: "2.5.5", t: "Data Leakage Prevention: Target Leakage, Temporal Leakage & Fit/Transform Pipeline Boundaries" },
  { cid: "2.6.1", t: "PyTorch Architecture: Strided Tensors, Autograd Computation Graphs, nn.Module & Custom Hooks" },
  { cid: "2.6.2", t: "Activation & Normalization Layers: ReLU, GELU, SwiGLU, BatchNorm vs LayerNorm & RMSNorm" },
  { cid: "2.6.3", t: "Stability & Initialization: Xavier/Kaiming Init, Residual Skip Connections, Dropout & Gradient Clipping" },
  { cid: "2.6.4", t: "Data Loading & Acceleration: DataLoader Workers, Pin Memory, Mixed Precision (AMP FP16/BF16) & torch.compile" },
  { cid: "2.6.5", t: "Transfer Learning & Self-Supervised Pretraining: Linear Probing, Contrastive Learning (SimCLR/CLIP) & MAE" },
  { cid: "2.7.1", t: "Convolutional Neural Networks (CNNs): Receptive Fields, Depthwise Separable Convs, ResNet & ConvNeXt" },
  { cid: "2.7.2", t: "Sequence Modeling: RNN Vanishing Gradients, LSTM/GRU Gating & Bidirectional Sequence Encoders" },
  { cid: "2.7.3", t: "Transformer Architecture: Scaled Dot-Product Attention, Multi-Head Attention, RoPE & KV Caching" },
  { cid: "2.7.4", t: "Vision Transformers (ViT) & Diffusion Models: Patch Embeddings, U-Net Denoising & Latent Diffusion" },
  { cid: "2.7.5", t: "Graph Neural Networks (GNNs) & Recommenders: Message Passing (GCN/GAT), Two-Tower & Matrix Factorization" },
  { cid: "2.8.1", t: "Classification & Ranking Metrics: ROC-AUC vs PR-AUC, Matthews Correlation (MCC), NDCG & MRR" },
  { cid: "2.8.2", t: "Regression & Probabilistic Metrics: RMSE, MAE, MAPE, Quantile Pinball Loss & Brier Score" },
  { cid: "2.8.3", t: "Probability Calibration: Reliability Diagrams, Platt Scaling, Isotonic Regression & Temperature Scaling" },
  { cid: "2.8.4", t: "Model Explainability (XAI): Shapley Values (SHAP), LIME, Permutation Importance & Partial Dependence" },
  { cid: "2.8.5", t: "Hyperparameter Optimization: Bayesian Search (Optuna TPE), Hyperband, Successive Halving & Population-Based Training" },
  { cid: "2.9.1", t: "GPU Architecture for ML: Tensor Cores, HBM Memory Bandwidth, Arithmetic Intensity & FlashAttention" },
  { cid: "2.9.2", t: "Data Parallelism: PyTorch DistributedDataParallel (DDP), Ring-AllReduce & Gradient Accumulation" },
  { cid: "2.9.3", t: "Sharded & Model Parallelism: PyTorch FSDP, DeepSpeed ZeRO (Stages 1-3), Tensor & Pipeline Parallelism" },
  { cid: "2.9.4", t: "Distributed Computing Frameworks: Ray Train/Tune, Horovod & Elastic Fault-Tolerant Checkpointing" },
  { cid: "2.9.5", t: "Profiling & Bottleneck Diagnostics: PyTorch Profiler, NVIDIA Nsight Systems & Memory Snapshot Analysis" },
  { cid: "2.10.1", t: "Experiment Tracking & Model Registry: MLflow, Weights & Biases, Model Lineage & Stage Promotion" },
  { cid: "2.10.2", t: "Data & Artifact Versioning: DVC, LakeFS Content-Addressable Storage & Deterministic Reproducibility" },
  { cid: "2.10.3", t: "Feature Stores Architecture: Feast, Tecton, Online vs Offline Parity & Point-in-Time Correct Joins" },
  { cid: "2.10.4", t: "ML Pipeline Orchestration: Kubeflow Pipelines, ZenML, Metaflow & Continuous Training (CT) Triggers" },
  { cid: "2.10.5", t: "CI/CD/CT for ML: Automated Data Validation (Great Expectations), Shadow Eval Gates & Model Cards" },
  { cid: "2.11.1", t: "Serving Topologies: FastAPI Async Batching, Triton Inference Server, TorchServe & Ray Serve" },
  { cid: "2.11.2", t: "Model Compression & Quantization: Post-Training Quantization (INT8/FP8/AWQ), QAT, Pruning & Distillation" },
  { cid: "2.11.3", t: "High-Throughput Runtimes: ONNX Runtime, TensorRT Graph Fusion, vLLM PagedAttention & Speculative Decoding" },
  { cid: "2.11.4", t: "Production ML Monitoring: Data Drift (KS/PSI/MMD), Concept Drift, Delayed Labels & Prediction Logging" },
  { cid: "2.11.5", t: "Safe Rollouts & Responsible AI: Shadow Deployments, Multi-Armed Bandits, Fairness Metrics & Adversarial Robustness" },
];

const mlSearchItems = mlConcepts.map((item) => ({
  k: "ai",
  c: `ml-${item.cid}`,
  t: `Machine Learning Engineering · ${item.cid}: ${item.t}`,
  s: "Machine Learning Engineering (MLE)",
  a: `tech_ml.html`,
}));

const dataScienceConcepts = [
  { cid: "3.1.1", t: "Univariate Distributions: Skewness, Kurtosis, Heavy Tails, Box-Cox/Yeo-Johnson & Q-Q Plots" },
  { cid: "3.1.2", t: "Bivariate & Multivariate Correlation: Pearson, Spearman Rank, Kendall Tau & Distance Correlation" },
  { cid: "3.1.3", t: "Data Cleaning, Deduplication & Missingness Diagnostics: MCAR/MAR/MNAR & Automated Profiling" },
  { cid: "3.1.4", t: "Outlier & Anomaly Detection for Analytics: IQR/MAD Robust Z-Scores, Isolation Forests & LOF" },
  { cid: "3.1.5", t: "High-Dimensional EDA & Structure Discovery: PCA Biplots, Factor Analysis, t-SNE & UMAP Projections" },
  { cid: "3.2.1", t: "Probability Axioms, Conditional Independence, Law of Total Probability & Simpson's Paradox" },
  { cid: "3.2.2", t: "Discrete Distributions: Bernoulli, Binomial, Geometric, Negative Binomial & Poisson Arrival Processes" },
  { cid: "3.2.3", t: "Continuous Distributions: Normal, Exponential, Gamma, Beta, Weibull & Power-Law / Pareto Tails" },
  { cid: "3.2.4", t: "Multivariate Distributions, Covariance Matrices, Joint/Marginal/Conditional Densities & Copulas" },
  { cid: "3.2.5", t: "Stochastic Processes: Markov Chains, Stationary Distributions, Poisson Processes & Renewal Theory" },
  { cid: "3.3.1", t: "Sampling Designs: Simple Random, Stratified, Cluster, Systematic & Post-Stratification Weighting" },
  { cid: "3.3.2", t: "Sampling Distributions, Central Limit Theorem (CLT), Law of Large Numbers & Standard Errors" },
  { cid: "3.3.3", t: "Point Estimation Properties: Unbiasedness, Consistency, Efficiency, Cramér-Rao Bound & Fisher Information" },
  { cid: "3.3.4", t: "Maximum Likelihood Estimation (MLE) & Method of Moments (MoM): Score Equations & EM Algorithm" },
  { cid: "3.3.5", t: "Resampling Methods: Non-Parametric Bootstrap, Jackknife, Permutation Tests & Confidence Intervals" },
  { cid: "3.4.1", t: "Hypothesis Testing Framework: Null/Alternative, p-Values, Type I/II Errors, Power & Confidence Intervals" },
  { cid: "3.4.2", t: "Parametric Mean Tests: One-Sample, Two-Sample Student's vs Welch's t-Test, Paired t-Test & Cohen's d" },
  { cid: "3.4.3", t: "Variance & Multi-Group Testing: One-Way/Two-Way ANOVA, F-Test, Tukey's HSD & Levene's Test" },
  { cid: "3.4.4", t: "Non-Parametric Tests: Chi-Square Goodness/Independence, Fisher's Exact, Mann-Whitney U, Wilcoxon & Kruskal-Wallis" },
  { cid: "3.4.5", t: "Multiple Hypothesis Testing & FDR Control: Family-Wise Error Rate (Bonferroni/Holm) vs Benjamini-Hochberg" },
  { cid: "3.5.1", t: "Ordinary Least Squares (OLS) Assumptions: Gauss-Markov Theorem, Residual Diagnostics, Heteroscedasticity & Robust SEs" },
  { cid: "3.5.2", t: "Multicollinearity & Model Selection: VIF, Adjusted R², AIC/BIC, Mallows' Cp & Stepwise Pitfalls" },
  { cid: "3.5.3", t: "Generalized Linear Models (GLMs): Exponential Family, Link Functions, Logistic, Poisson & Negative Binomial Regression" },
  { cid: "3.5.4", t: "Count, Zero-Inflated & Ordinal Models: Hurdle Models, Zero-Inflated Poisson (ZIP) & Proportional Odds" },
  { cid: "3.5.5", t: "Panel Data & Mixed-Effects Models: Fixed Effects, Random Effects, Hausman Test & Clustered Standard Errors" },
  { cid: "3.6.1", t: "Bayesian Foundations: Prior, Likelihood, Posterior, Credible Intervals vs Frequentist Confidence Intervals" },
  { cid: "3.6.2", t: "Conjugate Priors & Analytical Posteriors: Beta-Binomial, Gamma-Poisson & Normal-Normal Updating" },
  { cid: "3.6.3", t: "Markov Chain Monte Carlo (MCMC): Metropolis-Hastings, Gibbs Sampling, HMC & No-U-Turn Sampler (NUTS)" },
  { cid: "3.6.4", t: "Probabilistic Programming & Diagnostics: PyMC/Stan, R-hat Convergence, ESS, Posterior Predictive Checks & WAIC/LOO" },
  { cid: "3.6.5", t: "Hierarchical Bayesian Models & Empirical Bayes: Partial Pooling, Shrinkage & Bayesian Decision Theory" },
  { cid: "3.7.1", t: "A/B Test Design & Sizing: Minimum Detectable Effect (MDE), Statistical Power, Triggering & Novelty Effects" },
  { cid: "3.7.2", t: "Randomization Units, Consistent Hashing, Carryover & Sample Ratio Mismatch (SRM) Diagnostics" },
  { cid: "3.7.3", t: "Variance Reduction Techniques: CUPED (Pre-Experiment Covariates), Stratification & CUPAC" },
  { cid: "3.7.4", t: "Sequential Testing & Always-Valid Inference: Peeking Problem, Alpha Spending, mSPRT & Group Sequential Designs" },
  { cid: "3.7.5", t: "Multi-Armed Bandits & Network Interference: Thompson Sampling, UCB, Cluster Randomization & Switchback Tests" },
  { cid: "3.8.1", t: "Potential Outcomes Framework (Rubin Causal Model): ATE, ATT, SUTVA, Ignorability & Positivity" },
  { cid: "3.8.2", t: "Structural Causal Models (DAGs): Confounders, Mediators, Colliders & Backdoor/Frontdoor Criteria (Pearl)" },
  { cid: "3.8.3", t: "Observational Adjustment: Propensity Score Matching, Inverse Probability Weighting (IPW) & Doubly Robust (AIPW)" },
  { cid: "3.8.4", t: "Quasi-Experimental Designs: Difference-in-Differences (DiD), Parallel Trends, Synthetic Control & Regression Discontinuity (RDD)" },
  { cid: "3.8.5", t: "Instrumental Variables (IV / 2SLS) & Heterogeneous Treatment Effects: CATE, Causal Forests & Uplift Modeling" },
  { cid: "3.9.1", t: "Time Series Decomposition & Stationarity: Trend, Seasonality, STL Decomposition, ACF/PACF & ADF/KPSS Tests" },
  { cid: "3.9.2", t: "Classical Forecasting Models: Exponential Smoothing (Holt-Winters ETS), ARIMA, SARIMA & SARIMAX" },
  { cid: "3.9.3", t: "Modern & Hierarchical Forecasting: Meta Prophet, TBATS, Temporal Cross-Validation & Hierarchical Reconciliation" },
  { cid: "3.9.4", t: "Time Series Anomaly Detection & Changepoints: PELT Changepoints, CUSUM, EWMA Control Charts & Residual Z-Scores" },
  { cid: "3.9.5", t: "Survival & Reliability Analysis: Censoring, Kaplan-Meier Curves, Log-Rank Test & Cox Proportional Hazards" },
  { cid: "3.10.1", t: "Product Metric Frameworks: North Star Metrics, Guardrail Metrics, Funnel Conversion & Retention Cohorts" },
  { cid: "3.10.2", t: "Customer Lifetime Value (CLV) & Churn Modeling: BG/NBD, Gamma-Gamma Monetary Models & Hazard Rates" },
  { cid: "3.10.3", t: "RFM Segmentation, Market Basket Analysis (Apriori/FP-Growth) & Recommendation Attribution" },
  { cid: "3.10.4", t: "Pricing Elasticity, Demand Modeling & Price Optimization: Log-Log Elasticity & Conjoint Analysis" },
  { cid: "3.10.5", t: "Operations Research & Optimization: Linear Programming (Simplex), MILP, Monte Carlo Simulation & Queuing Theory" },
  { cid: "3.11.1", t: "Vectorized Data Manipulation at Scale: Pandas 2.x (PyArrow), Polars LazyFrames & DuckDB In-Process Analytics" },
  { cid: "3.11.2", t: "Analytical SQL Mastery: Window Functions (LAG/LEAD/RANK), CTEs, Rollups, Funnel Queries & Sessionization" },
  { cid: "3.11.3", t: "Statistical Computing Libraries: SciPy.stats, Statsmodels Formula API, Pingouin & Scikit-Learn Transformers" },
  { cid: "3.11.4", t: "Effective Data Visualization & Grammar of Graphics: Matplotlib, Seaborn, Plotly & Altair/Vega-Lite" },
  { cid: "3.11.5", t: "Executive Communication & Data Storytelling: Avoiding Misleading Charts, Uncertainty Framing & Decision Memos" },
];

const dataScienceSearchItems = dataScienceConcepts.map((item) => ({
  k: "ai",
  c: `ds-${item.cid}`,
  t: `Data Science & Applied Analytics · ${item.cid}: ${item.t}`,
  s: "Data Science & Applied Analytics",
  a: `tech_data_science.html`,
}));

const dataEngConcepts = [
  { cid: "4.1.1", t: "OLTP vs OLAP vs HTAP: Row-Oriented B-Trees, Columnar Storage & Vectorized Execution" },
  { cid: "4.1.2", t: "Columnar File Formats Internals: Apache Parquet, ORC, Row Groups, Pages & Statistics Pruning" },
  { cid: "4.1.3", t: "Data Serialization & Exchange Formats: Apache Avro, Protobuf, Apache Arrow & Arrow Flight" },
  { cid: "4.1.4", t: "Cloud Object Storage Engineering: S3/GCS/ADLS Consistency, Partition Layouts & Small-File Mitigation" },
  { cid: "4.1.5", t: "Modern Data Architectures: Medallion (Bronze/Silver/Gold), Data Mesh, Data Fabric & Lambda vs Kappa" },
  { cid: "4.2.1", t: "Snowflake Architecture: Shared-Nothing Compute, Micro-Partitions, Clustering & Time Travel" },
  { cid: "4.2.2", t: "Google BigQuery Internals: Dremel Execution Tree, Colossus, Capacitor & Slot Reservations" },
  { cid: "4.2.3", t: "Amazon Redshift & Serverless Warehousing: MPP Slice Distribution, Sort Keys & AQUA Caching" },
  { cid: "4.2.4", t: "Real-Time OLAP Engines: ClickHouse MergeTree, Apache Druid & Apache Pinot" },
  { cid: "4.2.5", t: "In-Process & Federated Query Engines: DuckDB, Trino (Presto) & StarRocks" },
  { cid: "4.3.1", t: "Lakehouse Paradigm: Decoupled Storage + ACID Metadata Logs & Optimistic Concurrency Control" },
  { cid: "4.3.2", t: "Apache Iceberg Internals: Metadata Files, Manifest Lists, Hidden Partitioning & Puffin Indexes" },
  { cid: "4.3.3", t: "Delta Lake Internals: _delta_log Checkpoints, Liquid Clustering, UniForm & Deletion Vectors" },
  { cid: "4.3.4", t: "Apache Hudi Internals: Timeline, Copy-on-Write vs Merge-on-Read & Record-Level Indexing" },
  { cid: "4.3.5", t: "Open Lakehouse Catalogs & Table Maintenance: Unity Catalog, Polaris, Nessie & Compaction Strategies" },
  { cid: "4.4.1", t: "Spark Cluster Architecture & Spark Connect: Driver, Executors, YARN/K8s & Decoupled gRPC" },
  { cid: "4.4.2", t: "Spark Execution Model: Narrow vs Wide Dependencies, Sort Shuffle & Adaptive Query Execution (AQE)" },
  { cid: "4.4.3", t: "Catalyst Optimizer & Tungsten Engine: Logical/Physical Plans, Codegen & Unified Memory" },
  { cid: "4.4.4", t: "High-Performance PySpark: Arrow Vectorized UDFs, Join Strategies (BHJ/SMJ) & Skew Salting" },
  { cid: "4.4.5", t: "Batch Pipeline Tuning: Dynamic Partition Pruning, Bucketing, Caching & Spark UI Forensics" },
  { cid: "4.5.1", t: "Ingestion Patterns: Batch Extract, Incremental Watermarks, Push vs Pull & Backfill Design" },
  { cid: "4.5.2", t: "Log-Based Change Data Capture (CDC): Debezium, PostgreSQL WAL (pgoutput) & MySQL Binlog" },
  { cid: "4.5.3", t: "Managed ELT & Open Ingestion Connectors: Airbyte, Fivetran, Meltano & dlt (data load tool)" },
  { cid: "4.5.4", t: "File & Event Auto-Ingestion: Snowpipe, Databricks Auto Loader (cloudFiles) & S3 Event Notifications" },
  { cid: "4.5.5", t: "Zero-ETL, Reverse ETL & Unstructured Data Pipelines" },
  { cid: "4.6.1", t: "Dimensional Modeling: Kimball Star Schema, Snowflake Schema, Fact Grain & Bus Matrix" },
  { cid: "4.6.2", t: "Slowly Changing Dimensions (SCD Types 0-6), Bridge Tables & Data Vault 2.0" },
  { cid: "4.6.3", t: "dbt Core & Mesh Architecture: Staging/Intermediate/Mart Layers, ref(), source() & Jinja Macros" },
  { cid: "4.6.4", t: "dbt Data Quality, Unit Testing, Snapshots & Semantic Layer (MetricFlow)" },
  { cid: "4.6.5", t: "Advanced Analytical SQL Engineering: Window Functions, QUALIFY, Recursive CTEs & Query Plans" },
  { cid: "4.7.1", t: "Apache Airflow Architecture: Scheduler, DAGs, Operators, Sensors (Deferrable) & TaskFlow API" },
  { cid: "4.7.2", t: "Airflow Scheduling Semantics: Data Intervals, Logical Dates, Dynamic Task Mapping & Backfills" },
  { cid: "4.7.3", t: "Software-Defined Assets & Declarative Orchestration: Dagster, Partitions & IO Managers" },
  { cid: "4.7.4", t: "Modern Workflow Engines: Prefect, Temporal & Cloud Orchestrators (Step Functions / Cloud Workflows)" },
  { cid: "4.7.5", t: "DataOps CI/CD: Slim CI, SQLFluff Linting, Ephemeral Staging Environments & Write-Audit-Publish" },
  { cid: "4.8.1", t: "Apache Kafka Deep Dive for Data Engineers: Partitions, KRaft, Log Compaction & Tiered Storage" },
  { cid: "4.8.2", t: "Stream Semantics: Event Time vs Processing Time, Watermarks, Late Data & Windowing" },
  { cid: "4.8.3", t: "Stateful Stream Processing with Apache Flink: Chandy-Lamport Checkpoints, RocksDB & CEP" },
  { cid: "4.8.4", t: "Spark Structured Streaming, Kafka Streams & Streaming Databases (RisingWave / Materialize)" },
  { cid: "4.8.5", t: "Schema Registry, Exactly-Once End-to-End & Streaming-to-Lakehouse Sinks" },
  { cid: "4.9.1", t: "Data Contracts, Schema Evolution & Breaking-Change Prevention" },
  { cid: "4.9.2", t: "Data Quality Testing Frameworks: Great Expectations, Soda, Pandera & Anomaly Monitors" },
  { cid: "4.9.3", t: "Data Observability & Incident Management: Freshness, Volume, Schema Drift & Circuit Breakers" },
  { cid: "4.9.4", t: "Metadata Catalogs & OpenLineage: DataHub, OpenMetadata, Amundsen & Column-Level Lineage" },
  { cid: "4.9.5", t: "Data Privacy, PII Governance, Masking & Compliance (GDPR/CCPA/HIPAA)" },
  { cid: "4.10.1", t: "Managed Cloud Lakehouse Platforms: Databricks Lakehouse, Microsoft Fabric & AWS Glue/EMR" },
  { cid: "4.10.2", t: "Data Infrastructure as Code: Terraform for Warehouses, Unity Catalog, Kafka & Airflow" },
  { cid: "4.10.3", t: "Data Platform Security: Network Isolation, Private Link, IAM RBAC/ABAC & Encryption (CMEK/HSM)" },
  { cid: "4.10.4", t: "Warehouse & Lakehouse FinOps: Compute Attribution, Auto-Suspend, Clustering ROI & Tiered Storage" },
  { cid: "4.10.5", t: "Disaster Recovery, Multi-Region Replication & Data Sovereignty" },
  { cid: "4.11.1", t: "Feature Engineering Pipelines & Feature Stores: Feast, Tecton & Point-in-Time Correct Joins" },
  { cid: "4.11.2", t: "Unstructured & Multimodal AI Data Pipelines: Document Chunking, Vector Ingestion & Ray Data" },
  { cid: "4.11.3", t: "Idempotency, Reproducibility & Backfill Engineering at Petabyte Scale" },
  { cid: "4.11.4", t: "End-to-End Architecture Blueprints: E-Commerce, FinTech Ledger, IoT Telemetry & AdTech Attribution" },
  { cid: "4.11.5", t: "Data Engineering Performance Benchmarking, Cost-Latency Trade-offs & System Design Interviews" },
];

const dataEngSearchItems = dataEngConcepts.map((item) => ({
  k: "ai",
  c: `de-${item.cid}`,
  t: `Data Engineering & Lakehouse · ${item.cid}: ${item.t}`,
  s: "Data Engineering & Lakehouse Architecture",
  a: `tech_data_eng.html`,
}));

const aiMasterclassConcepts = [
  { cid: "1.1.1", t: "Autoregressive Pre-Training, Next-Token Prediction & Chinchilla Scaling Laws" },
  { cid: "1.1.2", t: "Tokenization Internals: Byte-Pair Encoding (BPE), Tiktoken, SentencePiece & Multilingual Fertility" },
  { cid: "1.1.3", t: "Multi-Head Self-Attention, GQA, MLA & Rotary Positional Embeddings (RoPE)" },
  { cid: "1.1.4", t: "Modern LLM Blocks: Pre-Norm RMSNorm, SwiGLU, Mixture of Experts (MoE) & State-Space Models (Mamba)" },
  { cid: "1.1.5", t: "Multimodal & Reasoning Models: Vision-Language Models (VLMs), Native Audio/Video & Test-Time Compute" },
  { cid: "1.2.1", t: "Decoding & Sampling Mechanics: Temperature, Top-k, Top-p (Nucleus), Min-p & Beam Search" },
  { cid: "1.2.2", t: "KV Cache Physics, Prefill vs Decode Phases, TTFT & TPOT Latency Budgets" },
  { cid: "1.2.3", t: "Production LLM Serving Engines: vLLM PagedAttention, Continuous Batching & SGLang RadixAttention" },
  { cid: "1.2.4", t: "Speculative Decoding, FlashAttention IO-Awareness & Disaggregated Prefill-Decode" },
  { cid: "1.2.5", t: "LLM Quantization & Local Runtimes: FP8, INT4 (AWQ, GPTQ, GGUF) & Ollama / llama.cpp" },
  { cid: "1.3.1", t: "System Prompts, Instruction Hierarchy, XML/Markdown Delimiters & Few-Shot Exemplars" },
  { cid: "1.3.2", t: "Reasoning Elicitation: Chain-of-Thought (CoT), Self-Consistency, Tree of Thoughts & ReAct" },
  { cid: "1.3.3", t: "Constrained Decoding & Structured Outputs: JSON Schema, CFG Grammars, Pydantic & Instructor" },
  { cid: "1.3.4", t: "Context Engineering: Lost-in-the-Middle Mitigation, Context Compression & Prompt Caching" },
  { cid: "1.3.5", t: "Programmatic Prompt Optimization & Prompt Lifecycle Management: DSPy, Registries & Versioning" },
  { cid: "1.4.1", t: "Dense, Sparse & Late-Interaction Embeddings: Bi-Encoders, SPLADE, ColBERT & Matryoshka (MRL)" },
  { cid: "1.4.2", t: "Vector Similarity Metrics & Indexing Geometry: Cosine, Dot Product, L2 & Quantization (SQ/PQ/BQ)" },
  { cid: "1.4.3", t: "ANN Index Algorithms: HNSW Graphs, IVF-PQ, DiskANN (Vamana) & Filtered Search" },
  { cid: "1.4.4", t: "Production Vector Engines: Qdrant, Milvus, Weaviate, Pinecone & PostgreSQL pgvector" },
  { cid: "1.4.5", t: "Multimodal & Document-Visual Embeddings: CLIP, SigLIP & ColPali Vision-First PDF Retrieval" },
  { cid: "1.5.1", t: "Document Ingestion & Parsing Pipelines: Unstructured, Docling, OCR & Table/Layout Extraction" },
  { cid: "1.5.2", t: "Chunking Topologies: Fixed/Recursive, Semantic, Parent-Child & Late Chunking" },
  { cid: "1.5.3", t: "Hybrid Retrieval & Fusion: Dense Vectors + BM25 Lexical Search, Reciprocal Rank Fusion (RRF) & Cross-Encoders" },
  { cid: "1.5.4", t: "Query Transformation & Contextual Retrieval: HyDE, Query Decomposition, Step-Back & Anthropic Contextual RAG" },
  { cid: "1.5.5", t: "Agentic RAG, GraphRAG & Long-Context vs RAG Architecture Trade-offs" },
  { cid: "1.6.1", t: "Function Calling Mechanics: JSON Tool Schemas, Parallel Tool Execution & Strict Mode" },
  { cid: "1.6.2", t: "Model Context Protocol (MCP): Hosts, Clients, Servers, Resources, Tools & Prompts" },
  { cid: "1.6.3", t: "Agent2Agent (A2A) Protocol, Remote Tool Discovery & Dynamic Tool Indexing" },
  { cid: "1.6.4", t: "Secure Execution Sandboxes: Firecracker MicroVMs, gVisor, Docker Sandboxes & E2B Code Interpreters" },
  { cid: "1.6.5", t: "Idempotent Tool Design, Error Recovery, Retries & Confirmation Gates" },
  { cid: "1.7.1", t: "Agentic Workflow Patterns: Routing, Parallelization, Orchestrator-Workers & Evaluator-Optimizer" },
  { cid: "1.7.2", t: "Planning & Reasoning Loops: Plan-and-Execute, Reflection, LATS & State Machines" },
  { cid: "1.7.3", t: "Agent Memory Systems: Short-Term Context, Episodic, Semantic & Procedural Memory (Mem0 / Letta / MemGPT)" },
  { cid: "1.7.4", t: "Multi-Agent Orchestration Frameworks: LangGraph, CrewAI, AutoGen & OpenAI Agents SDK" },
  { cid: "1.7.5", t: "Coding Agents, Computer Use & Long-Horizon Reliability Engineering" },
  { cid: "1.8.1", t: "Decision Matrix: Prompting vs Context/RAG vs Fine-Tuning vs Continued Pre-Training" },
  { cid: "1.8.2", t: "Dataset Engineering for Post-Training: Curation, Deduplication, Synthetic Generation & ChatML Formatting" },
  { cid: "1.8.3", t: "Supervised Fine-Tuning (SFT), LoRA, QLoRA & DoRA Internals" },
  { cid: "1.8.4", t: "Preference Alignment & Reasoning RL: RLHF (PPO), DPO, KTO, ORPO & GRPO" },
  { cid: "1.8.5", t: "Model Merging, Knowledge Distillation & Training Infrastructure (Axolotl, Unsloth, Torchtune)" },
  { cid: "1.9.1", t: "Reference-Based, Semantic & Deterministic Eval Metrics: Exact Match, AST Check, Recall@k & MRR/nDCG" },
  { cid: "1.9.2", t: "The RAG Triad & Automated Eval Frameworks: Ragas, DeepEval, TruLens & Braintrust" },
  { cid: "1.9.3", t: "LLM-as-a-Judge Engineering: Rubrics, Pairwise Calibration, Position/Verbosity Bias & Judge Alignment" },
  { cid: "1.9.4", t: "Golden Datasets, Synthetic Eval Generation & Trajectory/Agent Evaluation" },
  { cid: "1.9.5", t: "Eval-Driven Development (EDD) & CI/CD Regression Gates (Promptfoo, LangSmith, Arize Phoenix)" },
  { cid: "1.10.1", t: "OWASP Top 10 for LLM Applications: Direct & Indirect Prompt Injection & Data Poisoning" },
  { cid: "1.10.2", t: "Input/Output Guardrails: NeMo Guardrails, Llama Guard, ShieldGemma & Semantic Rails" },
  { cid: "1.10.3", t: "Agentic Security: Confused Deputy, Excessive Agency, SSRF & Least-Privilege Tool Scopes" },
  { cid: "1.10.4", t: "PII Redaction, Data Residency, Zero-Data-Retention (ZDR) & Secret Scanning" },
  { cid: "1.10.5", t: "Automated AI Red-Teaming, Adversarial Jailbreak Testing & Governance (Garak, PyRIT, EU AI Act)" },
  { cid: "1.11.1", t: "LLM Observability & OpenTelemetry GenAI Tracing: Langfuse, LangSmith, Arize Phoenix & Span Trees" },
  { cid: "1.11.2", t: "AI Cost Engineering: Model Routing/Cascades, Semantic Caching & Batch APIs" },
  { cid: "1.11.3", t: "Resilience & AI Gateways: LiteLLM, Portkey, Token-Bucket Rate Limits, Fallbacks & Circuit Breakers" },
  { cid: "1.11.4", t: "Real-Time Voice, Multimodal Streaming & Edge AI Systems (WebRTC, Realtime API, WebLLM)" },
  { cid: "1.11.5", t: "End-to-End Staff AI Systems Design: Enterprise RAG, Deep Research Agents & Coding Copilots" },
];

const aiMasterclassSearchItems = aiMasterclassConcepts.map((item) => ({
  k: "ai",
  c: `ai-${item.cid}`,
  t: `AI Engineering · ${item.cid}: ${item.t}`,
  s: "AI Engineering (Generative AI, LLMs & Agents)",
  a: `tech_ai.html`,
}));

const allSearchItems = [
  ...data.items.map((item) => ({
    k: item.domain,
    c: item.key,
    t: item.title,
    s: item.section,
    a: item.link,
  })),
  ...beejSearchItems,
  ...gitSearchItems,
  ...apiSearchItems,
  ...obsSearchItems,
  ...webSearchItems,
  ...secSearchItems,
  ...awsSearchItems,
  ...azureSearchItems,
  ...gcpSearchItems,
  ...linuxSearchItems,
  ...dockerK8sSearchItems,
  ...terraformSearchItems,
  ...cicdSearchItems,
  ...kafkaSearchItems,
  ...sparkSearchItems,
  ...postgresSearchItems,
  ...redisSearchItems,
  ...javaSearchItems,
  ...fastapiSearchItems,
  ...aiMasterclassSearchItems,
  ...mlSearchItems,
  ...dataScienceSearchItems,
  ...dataEngSearchItems,
];

write(
  "search-index.json",
  `${JSON.stringify(allSearchItems)}\n`,
);
write("index.html", simpleHubHtml(data));
write("hub.html", redirectHtml("index.html"));
write("content-audit.md", buildContentAudit(data));
write(".nojekyll", "");
write(".github/workflows/pages.yml", pagesWorkflow());
write("README.md", readme(data));
for (const source of sourceDefs) transformSourcePage(source);

console.log(`Learning hub generated: ${data.stats.domains} sites, ${data.stats.sections} sections, ${data.stats.items} items, ${data.stats.resources} resources.`);
