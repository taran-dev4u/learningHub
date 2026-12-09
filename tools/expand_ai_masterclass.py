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


# 55 Concepts across 11 Subsections (1.1.1 to 1.11.5)
AI_SUBSECTIONS = [
    {
        "num": "1.1",
        "title": "Transformer Internals, Tokenization & Foundation Model Architecture",
        "desc": "Autoregressive pre-training & Chinchilla scaling laws, BPE/Tiktoken subword tokenization, Multi-Head/GQA/MLA attention & RoPE positional embeddings, modern RMSNorm/SwiGLU/MoE/Mamba blocks, and multimodal VLMs & test-time reasoning models.",
        "concepts": [
            ("1.1.1", "Autoregressive Pre-Training, Next-Token Prediction & Chinchilla Scaling Laws",
             "Causal language modeling with next-token cross-entropy loss, compute-optimal Chinchilla token-to-parameter ratios (20x tokens), emergent capabilities, and pre-training vs post-training compute budgets.",
             "https://www.youtube.com/watch?v=L-czurV9i2E", "00:00", "Code & Tech with Yash", "https://docs.anthropic.com/en/docs/about-claude/models/overview"),
            ("1.1.2", "Tokenization Internals: Byte-Pair Encoding (BPE), Tiktoken, SentencePiece & Multilingual Fertility",
             "Subword vocabulary merging, UTF-8 byte-level fallback avoiding OOV tokens, special control tokens, token fragmentation bugs, and multilingual fertility impact on API latency and cost.",
             "https://www.youtube.com/watch?v=zduSFxRajkE", "00:00", "Andrej Karpathy", "https://github.com/openai/tiktoken"),
            ("1.1.3", "Multi-Head Self-Attention, GQA, MLA & Rotary Positional Embeddings (RoPE)",
             "Scaled dot-product Q/K/V attention, Grouped-Query Attention (GQA) & DeepSeek Multi-Head Latent Attention (MLA) shrinking KV memory, and RoPE / YaRN relative rotational context extension.",
             "https://www.youtube.com/watch?v=Mn_9W1nCFLo", "00:00", "Umar Jamil", "https://huggingface.co/docs/transformers/model_doc/llama2"),
            ("1.1.4", "Modern LLM Blocks: Pre-Norm RMSNorm, SwiGLU, Mixture of Experts (MoE) & State-Space Models (Mamba)",
             "Pre-LN RMSNorm gradient stability, gated SwiGLU feed-forward blocks, sparse MoE top-k router load-balancing vs active parameter speedups, and linear-time Mamba SSM / hybrid architectures.",
             "https://www.youtube.com/watch?v=8Q_tqwpTpVU", "00:00", "Umar Jamil", "https://huggingface.co/blog/moe"),
            ("1.1.5", "Multimodal & Reasoning Models: Vision-Language Models (VLMs), Native Audio/Video & Test-Time Compute",
             "Patch-based ViT vision encoders & early-fusion native multimodality, RL-trained reasoning traces (o1/o3/R1/Claude Thinking), and scaling test-time compute over hidden Chain-of-Thought tokens.",
             "https://www.youtube.com/watch?v=RveLjcNl0ds", "00:00", "Shaw Talebi", "https://platform.openai.com/docs/guides/reasoning"),
        ],
    },
    {
        "num": "1.2",
        "title": "LLM Inference Physics, Decoding & High-Throughput Serving",
        "desc": "Logit sampling & decoding mechanics, KV cache memory math & TTFT/TPOT latency SLOs, vLLM PagedAttention & SGLang RadixAttention serving engines, speculative decoding & FlashAttention, and FP8/AWQ/GGUF quantization.",
        "concepts": [
            ("1.2.1", "Decoding & Sampling Mechanics: Temperature, Top-k, Top-p (Nucleus), Min-p & Beam Search",
             "Logit temperature scaling, softmax probability truncation via Top-k/Top-p/Min-p, repetition & frequency penalties, seed determinism nuances, and inspecting token logprobs.",
             "https://www.youtube.com/watch?v=VlmDWthjEzc", "00:00", "AI Foundry Hub", "https://platform.openai.com/docs/api-reference/chat/create"),
            ("1.2.2", "KV Cache Physics, Prefill vs Decode Phases, TTFT & TPOT Latency Budgets",
             "Compute-bound parallel prefill vs memory-bandwidth-bound sequential decode, exact KV cache VRAM sizing formula, Time-To-First-Token (TTFT), and Time-Per-Output-Token (TPOT) SLOs.",
             "https://www.youtube.com/watch?v=o0gkdZBtwEg", "00:00", "IBM Technology", "https://docs.vllm.ai/en/latest/design/arch_overview.html"),
            ("1.2.3", "Production LLM Serving Engines: vLLM PagedAttention, Continuous Batching & SGLang RadixAttention",
             "OS-style virtual memory paging eliminating KV cache fragmentation, iteration-level continuous batching, SGLang RadixAttention prefix-tree KV sharing, and TensorRT-LLM.",
             "https://www.youtube.com/watch?v=McLdlg5Gc9s", "00:00", "IBM Technology", "https://docs.vllm.ai/en/latest/features/automatic_prefix_caching.html"),
            ("1.2.4", "Speculative Decoding, FlashAttention IO-Awareness & Disaggregated Prefill-Decode",
             "Lossless draft-model token speculation verified in one target forward pass (Medusa/EAGLE), FlashAttention SRAM tiling avoiding HBM round-trips, and separating prefill/decode GPU pools.",
             "https://www.youtube.com/watch?v=VkWlLSTdHs8", "00:00", "IBM Technology", "https://docs.vllm.ai/en/latest/features/spec_decode.html"),
            ("1.2.5", "LLM Quantization & Local Runtimes: FP8, INT4 (AWQ, GPTQ, GGUF) & Ollama / llama.cpp",
             "Post-training weight & KV cache quantization, activation-aware outlier scaling (AWQ) vs Hessian GPTQ, GGUF K-quant formats for CPU/Apple Silicon, and local inference with Ollama & llama.cpp.",
             "https://www.youtube.com/watch?v=WmvZwR4rKJg", "00:00", "Tales Of Tensors", "https://docs.vllm.ai/en/latest/features/quantization/index.html"),
        ],
    },
    {
        "num": "1.3",
        "title": "Prompt Engineering, Context Engineering & Structured Outputs",
        "desc": "Instruction hierarchy & delimiter architecture, reasoning elicitation (CoT, Self-Consistency, ToT), FSM constrained decoding & Pydantic structured outputs, context window engineering & prompt caching, and programmatic optimization with DSPy.",
        "concepts": [
            ("1.3.1", "System Prompts, Instruction Hierarchy, XML/Markdown Delimiters & Few-Shot Exemplars",
             "Enforcing trust boundaries across system/developer/user roles, separating untrusted inputs with XML delimiters, dynamic few-shot exemplar selection, and negative constraint pitfalls.",
             "https://www.youtube.com/watch?v=sW5xoicq5TY", "00:00", "Analytics Vidhya", "https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview"),
            ("1.3.2", "Reasoning Elicitation: Chain-of-Thought (CoT), Self-Consistency, Tree of Thoughts & ReAct",
             "Step-by-step intermediate scratchpads, majority-vote self-consistency across sampled paths, branching Tree-of-Thoughts backtracking, and interleaving reasoning with external actions.",
             "https://www.youtube.com/watch?v=2kvCNlpDFK0", "00:00", "Google Cloud Tech", "https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/chain-of-thought"),
            ("1.3.3", "Constrained Decoding & Structured Outputs: JSON Schema, CFG Grammars, Pydantic & Instructor",
             "Deterministic finite-state machine (FSM) logit masking (XGrammar, Outlines) guaranteeing 100% valid JSON Schema/CFG adherence, Pydantic model extraction, and Instructor validation retries.",
             "https://www.youtube.com/watch?v=qcnSdRnMF38", "00:00", "Call Stack", "https://platform.openai.com/docs/guides/structured-outputs"),
            ("1.3.4", "Context Engineering: Lost-in-the-Middle Mitigation, Context Compression & Prompt Caching",
             "U-shaped positional attention bias (Lost in the Middle), salience-first context ordering, LLMLingua token pruning, and prefix-invariant Anthropic/OpenAI Prompt Caching cutting TTFT & cost up to 90%.",
             "https://www.youtube.com/watch?v=u57EnkQaUTY", "00:00", "IBM Technology", "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching"),
            ("1.3.5", "Programmatic Prompt Optimization & Prompt Lifecycle Management: DSPy, Registries & Versioning",
             "Replacing brittle prompt strings with declarative DSPy Signatures and automated MIPROv2/BootstrapFewShot compilers, immutable prompt registries, and decoupled code/prompt deployments.",
             "https://www.youtube.com/watch?v=_ROckQHGHsU", "00:00", "Neural Breakdown with AVB", "https://dspy.ai/"),
        ],
    },
    {
        "num": "1.4",
        "title": "Embeddings, Vector Databases & Approximate Nearest Neighbor (ANN) Search",
        "desc": "Dense, sparse (SPLADE), late-interaction (ColBERT) & Matryoshka embeddings, similarity metrics & SQ/PQ/BQ vector quantization, HNSW/IVF-PQ/DiskANN algorithms, production vector stores (Qdrant/Milvus/Weaviate/Pinecone/pgvector), and ColPali visual retrieval.",
        "concepts": [
            ("1.4.1", "Dense, Sparse & Late-Interaction Embeddings: Bi-Encoders, SPLADE, ColBERT & Matryoshka (MRL)",
             "Fixed-dimension semantic bi-encoders vs SPLADE learned sparse lexical expansion, ColBERT token-level MaxSim late interaction, and Matryoshka Representation Learning (MRL) dimension truncation.",
             "https://www.youtube.com/watch?v=BT_4eQ64aYE", "00:00", "AI Foundry Hub", "https://huggingface.co/blog/matryoshka"),
            ("1.4.2", "Vector Similarity Metrics & Indexing Geometry: Cosine, Dot Product, L2 & Quantization (SQ/PQ/BQ)",
             "Unit-normalized cosine vs inner-product equivalence, Scalar Quantization (int8, 4x shrink), Product Quantization codebooks, and Binary Quantization Hamming speedups with oversampling rescore.",
             "https://www.youtube.com/watch?v=6xQL4w4KtPg", "00:00", "How AI Is Built", "https://qdrant.tech/documentation/guides/quantization/"),
            ("1.4.3", "ANN Index Algorithms: HNSW Graphs, IVF-PQ, DiskANN (Vamana) & Filtered Search",
             "Hierarchical Navigable Small World (HNSW) multi-layer skip graphs (M, efConstruction, efSearch), IVF-PQ inverted clustering, SSD-backed DiskANN, and inline ACORN metadata filtering.",
             "https://www.youtube.com/watch?v=8BNvDszlmNE", "00:00", "Mixpeek", "https://www.pinecone.io/learn/series/faiss/hnsw/"),
            ("1.4.4", "Production Vector Engines: Qdrant, Milvus, Weaviate, Pinecone & PostgreSQL pgvector",
             "Rust-based Qdrant WAL + payload indexes, distributed Milvus shared-storage segments, serverless Pinecone namespaces, and ACID-transactional hybrid SQL + HNSW retrieval inside PostgreSQL pgvector.",
             "https://www.youtube.com/watch?v=gl1r1XV0SLw", "00:00", "IBM Technology", "https://github.com/pgvector/pgvector"),
            ("1.4.5", "Multimodal & Document-Visual Embeddings: CLIP, SigLIP & ColPali Vision-First PDF Retrieval",
             "Joint vision-language contrastive latent spaces (CLIP/SigLIP) and bypassing fragile OCR/layout parsing with ColPali VLM page-image multi-vector retrieval over charts, tables, and diagrams.",
             "https://www.youtube.com/watch?v=wgjqDsdX9CE", "00:00", "Professor Py: AI Engineering", "https://huggingface.co/blog/manu/colpali"),
        ],
    },
    {
        "num": "1.5",
        "title": "Retrieval-Augmented Generation (RAG): Core & Advanced Architectures",
        "desc": "High-fidelity document parsing (Docling/Unstructured), chunking topologies including parent-child & late chunking, hybrid BM25 + dense RRF & cross-encoder reranking, HyDE & Anthropic Contextual Retrieval, and GraphRAG & Agentic RAG.",
        "concepts": [
            ("1.5.1", "Document Ingestion & Parsing Pipelines: Unstructured, Docling, OCR & Table/Layout Extraction",
             "Reading-order layout segmentation, preserving nested Markdown/HTML tables, VLM-assisted PDF extraction via Docling, content-hash incremental re-indexing, and RBAC ACL metadata propagation.",
             "https://www.youtube.com/watch?v=zSA7ylHP6AY", "00:00", "IBM Technology", "https://docling-project.github.io/docling/"),
            ("1.5.2", "Chunking Topologies: Fixed/Recursive, Semantic, Parent-Child & Late Chunking",
             "Recursive structural splitting with overlap, embedding-similarity breakpoint chunking, small-to-big parent-document expansion, and Jina Late Chunking preserving cross-chunk pronoun context.",
             "https://www.youtube.com/watch?v=8OJC21T2SL4", "00:00", "Greg Kamradt", "https://jina.ai/news/late-chunking-in-long-context-embedding-models/"),
            ("1.5.3", "Hybrid Retrieval & Fusion: Dense Vectors + BM25 Lexical Search, Reciprocal Rank Fusion (RRF) & Cross-Encoders",
             "Fixing exact-SKU, error-code, and acronym misses by pairing BM25 sparse search with dense embeddings, merging ranked lists via RRF, and two-stage Cross-Encoder reranking.",
             "https://www.youtube.com/watch?v=r0Dciuq0knU", "00:00", "IBM Technology", "https://qdrant.tech/documentation/search-tuning/hybrid-search/"),
            ("1.5.4", "Query Transformation & Contextual Retrieval: HyDE, Query Decomposition, Step-Back & Anthropic Contextual RAG",
             "Hypothetical Document Embeddings (HyDE), multi-query sub-decomposition, step-back abstraction, and Anthropic Contextual Retrieval prepending situational context to every chunk before embedding + BM25.",
             "https://www.youtube.com/watch?v=tmiBae2goJM", "00:00", "Prompt Engineering", "https://www.anthropic.com/news/contextual-retrieval"),
            ("1.5.5", "Agentic RAG, GraphRAG & Long-Context vs RAG Architecture Trade-offs",
             "Corrective RAG (CRAG) self-grading & query reformulation, Microsoft GraphRAG Leiden entity-community summaries for global corpus sensemaking, and latency/cost break-even vs 1M+ token windows.",
             "https://www.youtube.com/watch?v=zZswoghDF3k", "00:00", "10 Minutes of AI", "https://microsoft.github.io/graphrag/"),
        ],
    },
    {
        "num": "1.6",
        "title": "Tool Use, Function Calling & Model Context Protocol (MCP)",
        "desc": "JSON tool schemas & parallel function calling, Model Context Protocol (MCP) hosts/clients/servers, Agent2Agent (A2A) interoperability & semantic tool discovery, Firecracker/gVisor/E2B execution sandboxes, and idempotent tool error recovery.",
        "concepts": [
            ("1.6.1", "Function Calling Mechanics: JSON Tool Schemas, Parallel Tool Execution & Strict Mode",
             "Schema-driven tool declarations, parallel multi-tool invocation loops keyed by call_id, strict schema enforcement, context-token bloat from large toolsets, and crisp parameter descriptions.",
             "https://www.youtube.com/watch?v=FtWHUC3fyUc", "00:00", "DPO", "https://platform.openai.com/docs/guides/function-calling"),
            ("1.6.2", "Model Context Protocol (MCP): Hosts, Clients, Servers, Resources, Tools & Prompts",
             "Standardized open protocol for model-to-tool integration: JSON-RPC 2.0 over stdio and Streamable HTTP transports, capability negotiation, Tools vs Resources vs Prompts, and client sampling.",
             "https://www.youtube.com/watch?v=CQywdSdi5iA", "00:00", "Anthropic", "https://modelcontextprotocol.io/docs/learn/architecture"),
            ("1.6.3", "Agent2Agent (A2A) Protocol, Remote Tool Discovery & Dynamic Tool Indexing",
             "Cross-vendor agent collaboration via Agent Cards, async task state machines & SSE artifact streaming, and dynamic semantic tool retrieval when catalogs exceed hundreds of APIs.",
             "https://www.youtube.com/watch?v=Tud9HLTk8hg", "00:00", "IBM Technology", "https://a2a-protocol.org/latest/"),
            ("1.6.4", "Secure Execution Sandboxes: Firecracker MicroVMs, gVisor, Docker Sandboxes & E2B Code Interpreters",
             "Isolating untrusted LLM-generated Python/Bash execution with hardware-virtualized Firecracker microVMs or gVisor user-space kernels, egress firewall rules, filesystem snapshots, and execution timeouts.",
             "https://www.youtube.com/watch?v=8hWb6yvcBCA", "00:00", "base case", "https://e2b.dev/docs"),
            ("1.6.5", "Idempotent Tool Design, Error Recovery, Retries & Confirmation Gates",
             "Designing tools with idempotency keys, returning structured self-healing error hints to the model rather than stack traces, dry-run diff previews, and human-in-the-loop approval gates.",
             "https://www.youtube.com/watch?v=9iS-YYLIXiw", "00:00", "IBM Technology", "https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/implement-tool-use"),
        ],
    },
    {
        "num": "1.7",
        "title": "Autonomous AI Agents, Memory & Multi-Agent Orchestration",
        "desc": "Composable agentic workflows vs autonomous loops, Plan-and-Execute & tree-search reasoning, episodic/semantic/procedural agent memory (Mem0/Letta), stateful multi-agent orchestration (LangGraph/CrewAI/Agents SDK), and coding & computer-use agents.",
        "concepts": [
            ("1.7.1", "Agentic Workflow Patterns: Routing, Parallelization, Orchestrator-Workers & Evaluator-Optimizer",
             "Anthropic's composable workflow taxonomy: deterministic prompt chaining, intent routing, fan-out/fan-in voting, dynamic orchestrator-workers, and knowing when workflows beat open-ended agents.",
             "https://www.youtube.com/watch?v=D7_ipDqhtwk", "00:00", "AI Engineer", "https://www.anthropic.com/engineering/building-effective-agents"),
            ("1.7.2", "Planning & Reasoning Loops: Plan-and-Execute, Reflection, LATS & State Machines",
             "Upfront task DAG decomposition vs interleaved ReAct loops, verbal Reflexion feedback buffers, Language Agent Tree Search (LATS) with value rollouts, and step-budget termination guards.",
             "https://www.youtube.com/watch?v=K0Bl2ecW5s8", "00:00", "SomethingTalk1 - AI Meets Engineering Thinking", "https://langchain-ai.github.io/langgraph/tutorials/plan-and-execute/plan-and-execute/"),
            ("1.7.3", "Agent Memory Systems: Short-Term Context, Episodic, Semantic & Procedural Memory (Mem0 / Letta / MemGPT)",
             "Virtual context paging (MemGPT/Letta), extracting & deduplicating user facts into graph/vector stores (Mem0/Zep), temporal contradiction resolution, and learned procedural skill memories.",
             "https://www.youtube.com/watch?v=qh5tP6PBZ6U", "00:00", "Stanford Online", "https://docs.letta.com/"),
            ("1.7.4", "Multi-Agent Orchestration Frameworks: LangGraph, CrewAI, AutoGen & OpenAI Agents SDK",
             "Cyclic stateful execution graphs with Postgres/Redis checkpoints, time-travel replay, supervisor vs decentralized swarm handoff topologies, and durable human-in-the-loop interrupts.",
             "https://www.youtube.com/watch?v=vJOGC8QJZJQ", "00:00", "codebasics", "https://langchain-ai.github.io/langgraph/"),
            ("1.7.5", "Coding Agents, Computer Use & Long-Horizon Reliability Engineering",
             "Repository-scale AST & ripgrep context retrieval, edit-test-fix verification loops (SWE-agent, Claude Code), GUI vision-action loops, context compaction, and preventing multi-step goal drift.",
             "https://www.youtube.com/watch?v=kx6314HoVPI", "00:00", "Stanford Online", "https://www.anthropic.com/engineering/claude-code-best-practices"),
        ],
    },
    {
        "num": "1.8",
        "title": "Fine-Tuning, Parameter-Efficient Adaptation (PEFT) & Alignment",
        "desc": "Prompting vs RAG vs Fine-Tuning decision framework, post-training dataset curation & synthetic data pipelines, SFT/LoRA/QLoRA/DoRA weight mechanics, RLHF/DPO/KTO/ORPO/GRPO preference & reasoning alignment, and model merging & distillation.",
        "concepts": [
            ("1.8.1", "Decision Matrix: Prompting vs Context/RAG vs Fine-Tuning vs Continued Pre-Training",
             "Separating dynamic factual recall (RAG) from behavioral formatting, domain tone, tool syntax, and frontier-to-small model latency/cost distillation; ROI thresholds before training.",
             "https://www.youtube.com/watch?v=zYGDpG-pTho", "00:00", "IBM Technology", "https://platform.openai.com/docs/guides/fine-tuning"),
            ("1.8.2", "Dataset Engineering for Post-Training: Curation, Deduplication, Synthetic Generation & ChatML Formatting",
             "LIMA quality-over-quantity curation, MinHash LSH & semantic deduplication, Evol-Instruct / Magpie synthetic data pipelines, decontamination against evals, and assistant-only loss masking.",
             "https://www.youtube.com/watch?v=Cb8DZraP9n0", "00:00", "Meta Developers", "https://huggingface.co/docs/trl/sft_trainer"),
            ("1.8.3", "Supervised Fine-Tuning (SFT), LoRA, QLoRA & DoRA Internals",
             "Low-rank weight decomposition (W + BA), rank r / alpha / target-module selection, NF4 double quantization + paged optimizers in QLoRA, and magnitude-direction decoupled DoRA adapters.",
             "https://www.youtube.com/watch?v=t1caDsMzWBk", "00:00", "Mark Hennings", "https://huggingface.co/docs/peft/conceptual_guides/lora"),
            ("1.8.4", "Preference Alignment & Reasoning RL: RLHF (PPO), DPO, KTO, ORPO & GRPO",
             "Reward-model training & PPO instability vs closed-form Direct Preference Optimization (DPO), unpaired binary KTO, and critic-free Group Relative Policy Optimization (GRPO) for verifiable math/code RL.",
             "https://www.youtube.com/watch?v=lBzw9ku86dg", "00:00", "Snorkel AI", "https://huggingface.co/docs/trl/dpo_trainer"),
            ("1.8.5", "Model Merging, Knowledge Distillation & Training Infrastructure (Axolotl, Unsloth, Torchtune)",
             "SLERP, TIES, and DARE weight merging (MergeKit), teacher-to-student logit & reasoning trace distillation, and high-throughput fine-tuning with Unsloth Triton kernels, Axolotl, and FSDP.",
             "https://www.youtube.com/watch?v=0ZFWRxeTVo0", "00:00", "Parag Dhawan", "https://docs.unsloth.ai/"),
        ],
    },
    {
        "num": "1.9",
        "title": "LLM Evaluation, Benchmarks & Continuous Regression Testing",
        "desc": "Deterministic, AST & retrieval evaluation metrics, the RAG Triad (Ragas/DeepEval/TruLens), calibrated LLM-as-a-Judge rubrics & bias mitigation, golden datasets & agent trajectory grading, and Eval-Driven Development (EDD) CI gates.",
        "concepts": [
            ("1.9.1", "Reference-Based, Semantic & Deterministic Eval Metrics: Exact Match, AST Check, Recall@k & MRR/nDCG",
             "Decoupling retrieval evaluation (Recall@k, Precision@k, MRR, nDCG) from generation, deterministic JSON/regex/AST assertions, and pass@k execution grading for code generation.",
             "https://www.youtube.com/watch?v=Zg0do894s9w", "00:00", "The AI Foundry", "https://www.evidentlyai.com/llm-guide/rag-evaluation"),
            ("1.9.2", "The RAG Triad & Automated Eval Frameworks: Ragas, DeepEval, TruLens & Braintrust",
             "Measuring Context Precision/Recall, Faithfulness (claim-level NLI groundedness vs hallucination), and Answer Relevance automatically via Ragas, DeepEval, and TruLens pipelines.",
             "https://www.youtube.com/watch?v=Iyb7Y89oR-A", "00:00", "The ThinkLab by Saurabh", "https://docs.ragas.io/en/stable/"),
            ("1.9.3", "LLM-as-a-Judge Engineering: Rubrics, Pairwise Calibration, Position/Verbosity Bias & Judge Alignment",
             "Designing binary pass/fail vs anchored rubrics, mitigating position, verbosity, and self-enhancement biases via A/B swap checks, and validating judge agreement (Cohen's kappa) against human SMEs.",
             "https://www.youtube.com/watch?v=trfUBIDeI1Y", "00:00", "IBM Technology", "https://deepeval.com/docs/metrics-llm-evals"),
            ("1.9.4", "Golden Datasets, Synthetic Eval Generation & Trajectory/Agent Evaluation",
             "Bootstrapping 100+ production error-bucket examples, adversarial persona synthesis, grading multi-step agent tool-call trajectories (order, arguments, final state), and dataset drift refreshes.",
             "https://www.youtube.com/watch?v=LOqM5WlD5BE", "00:00", "AgentCodeAcademy", "https://docs.smith.langchain.com/evaluation"),
            ("1.9.5", "Eval-Driven Development (EDD) & CI/CD Regression Gates (Promptfoo, LangSmith, Arize Phoenix)",
             "Running declarative Promptfoo assertion suites on every prompt/model PR, enforcing cost/latency/accuracy regression thresholds before merge, and shadow A/B production rollouts.",
             "https://www.youtube.com/watch?v=eO93hVDQij0", "00:00", "TestMu AI (Formerly LambdaTest)", "https://www.promptfoo.dev/docs/intro/"),
        ],
    },
    {
        "num": "1.10",
        "title": "AI Security, Guardrails, Red-Teaming & Compliance",
        "desc": "OWASP Top 10 for LLM applications & indirect prompt injection, programmable & classifier guardrails (NeMo/Llama Guard), agentic Confused Deputy & least-privilege security, Presidio PII redaction & Zero-Data-Retention, and automated red-teaming (Garak/PyRIT).",
        "concepts": [
            ("1.10.1", "OWASP Top 10 for LLM Applications: Direct & Indirect Prompt Injection & Data Poisoning",
             "Defending against untrusted RAG/email/web payloads hijacking model instructions (LLM01), system prompt leakage, training/RAG corpus poisoning, and spotlighting untrusted data boundaries.",
             "https://www.youtube.com/watch?v=gUNXZMcd2jU", "00:00", "IBM Technology", "https://genai.owasp.org/llm-top-10/"),
            ("1.10.2", "Input/Output Guardrails: NeMo Guardrails, Llama Guard, ShieldGemma & Semantic Rails",
             "Executing low-latency parallel safety classifiers (Llama Guard, ShieldGemma), Colang topical rails in NVIDIA NeMo Guardrails, groundedness fact-checking, and deterministic output validators.",
             "https://www.youtube.com/watch?v=-7VgYNiGxYw", "00:00", "Krish Naik", "https://docs.nvidia.com/nemo/guardrails/latest/index.html"),
            ("1.10.3", "Agentic Security: Confused Deputy, Excessive Agency, SSRF & Least-Privilege Tool Scopes",
             "Eliminating shared over-privileged service tokens via per-user OAuth delegation on MCP servers, scoping read/write tool permissions, blocking SSRF/markdown exfiltration, and human-in-the-loop gates.",
             "https://www.youtube.com/watch?v=soFWS8NBcSU", "00:00", "IBM Technology", "https://modelcontextprotocol.io/specification/draft/basic/security_best_practices"),
            ("1.10.4", "PII Redaction, Data Residency, Zero-Data-Retention (ZDR) & Secret Scanning",
             "Masking & reversible synthetic vaulting of PII/PHI/secrets via Microsoft Presidio before LLM egress, enforcing EU/US regional endpoints, PrivateLink isolation, and Zero-Data-Retention (ZDR) policies.",
             "https://www.youtube.com/watch?v=DQLvz1IPESw", "00:00", "The AI Opus", "https://microsoft.github.io/presidio/"),
            ("1.10.5", "Automated AI Red-Teaming, Adversarial Jailbreak Testing & Governance (Garak, PyRIT, EU AI Act)",
             "Probing multi-turn crescendo jailbreaks, encoding bypasses, and policy violations automatically with Microsoft PyRIT and NVIDIA Garak, plus EU AI Act / NIST AI RMF audit logging.",
             "https://www.youtube.com/watch?v=DabrWAKNQZc", "00:00", "Microsoft Developer", "https://docs.garak.ai/"),
        ],
    },
    {
        "num": "1.11",
        "title": "Production AI Systems: Observability, Cost Engineering & Architecture",
        "desc": "OpenTelemetry GenAI tracing (Langfuse/LangSmith/Arize Phoenix), model routing, semantic caching & Batch API cost engineering, LiteLLM multi-provider AI gateways & circuit breakers, real-time voice/WebRTC & edge AI, and staff-level AI system design.",
        "concepts": [
            ("1.11.1", "LLM Observability & OpenTelemetry GenAI Tracing: Langfuse, LangSmith, Arize Phoenix & Span Trees",
             "Capturing nested traces across retrieval, reranking, tool calls, and generations using OpenTelemetry GenAI semantic conventions, tracking TTFT/TPOT/cost, and closing implicit user-feedback loops.",
             "https://www.youtube.com/watch?v=fHGSxOhWO-g", "00:00", "Arize AI", "https://langfuse.com/docs"),
            ("1.11.2", "AI Cost Engineering: Model Routing/Cascades, Semantic Caching & Batch APIs",
             "Cascading easy queries to fast/cheap models before escalating to frontier models (RouteLLM/FrugalGPT), Redis embedding semantic caching for recurring queries, and 50%-discount async Batch APIs.",
             "https://www.youtube.com/watch?v=AtVTT_s8AGc", "00:00", "Redis", "https://redis.io/docs/latest/develop/interact/search-and-query/"),
            ("1.11.3", "Resilience & AI Gateways: LiteLLM, Portkey, Token-Bucket Rate Limits, Fallbacks & Circuit Breakers",
             "Unified OpenAI-compatible AI gateways (LiteLLM/Portkey) managing virtual keys, TPM/RPM token-bucket budgets, automatic multi-region/multi-provider failover, and jittered 429/503 retries.",
             "https://www.youtube.com/watch?v=mwP4sdp7gW0", "00:00", "Elestio", "https://docs.litellm.ai/docs/"),
            ("1.11.4", "Real-Time Voice, Multimodal Streaming & Edge AI Systems (WebRTC, Realtime API, WebLLM)",
             "Sub-300ms conversational voice pipelines (VAD + STT + streaming LLM + TTS vs native speech-to-speech WebRTC Realtime APIs), barge-in interruption handling, and on-device WebGPU/CoreML/ExecuTorch.",
             "https://www.youtube.com/watch?v=TcOytsfva0o", "00:00", "Cloudflare Developers", "https://platform.openai.com/docs/guides/realtime"),
            ("1.11.5", "End-to-End Staff AI Systems Design: Enterprise RAG, Deep Research Agents & Coding Copilots",
             "Architecting production AI systems at scale: ACL-enforced hybrid retrieval, async background agent queues with SSE progress streaming, token/GPU capacity math, and continuous eval flywheels.",
             "https://www.youtube.com/watch?v=4KiiKQ9RVvA", "00:00", "ByteMonk", "https://arize.com/docs/phoenix"),
        ],
    },
]

# Verify uniqueness invariants at import/build time
all_cids = [c[0] for sub in AI_SUBSECTIONS for c in sub["concepts"]]
all_vids = [c[3] for sub in AI_SUBSECTIONS for c in sub["concepts"]]
all_docs = [c[6] for sub in AI_SUBSECTIONS for c in sub["concepts"]]
assert len(all_cids) == 55 and len(set(all_cids)) == 55, "Duplicate or missing CIDs!"
assert len(all_vids) == 55 and len(set(all_vids)) == 55, "Duplicate YouTube URLs!"
assert len(all_docs) == 55 and len(set(all_docs)) == 55, "Duplicate Doc URLs!"
assert all("wikipedia.org" not in d for d in all_docs), "Wikipedia stub detected!"

AI_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="ai_engineering.html"><span class="res-icon">📘</span><span class="res-title">AI Engineering from Scratch (542-Lesson Full Curriculum)</span><span class="res-source">Learning Hub</span></a>
<a class="res-link" href="https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview" rel="noopener" target="_blank"><span class="res-icon">🧠</span><span class="res-title">Anthropic Prompt &amp; Agent Engineering Guides</span><span class="res-source">Anthropic</span></a>
<a class="res-link" href="https://platform.openai.com/docs/guides/function-calling" rel="noopener" target="_blank"><span class="res-icon">⚡</span><span class="res-title">OpenAI API, Reasoning &amp; Agents Guides</span><span class="res-source">OpenAI</span></a>
<a class="res-link" href="https://modelcontextprotocol.io/docs/learn/architecture" rel="noopener" target="_blank"><span class="res-icon">🔌</span><span class="res-title">Model Context Protocol (MCP) Specification</span><span class="res-source">MCP</span></a>
<a class="res-link" href="https://docs.vllm.ai/en/latest/design/arch_overview.html" rel="noopener" target="_blank"><span class="res-icon">🚀</span><span class="res-title">vLLM PagedAttention &amp; Serving Docs</span><span class="res-source">vLLM</span></a>
<a class="res-link" href="https://genai.owasp.org/llm-top-10/" rel="noopener" target="_blank"><span class="res-icon">🛡️</span><span class="res-title">OWASP Top 10 for LLM Applications</span><span class="res-source">OWASP</span></a>
</div>
</div>
</div>'''

SISTER_GRID_HTML = '''  <div class="sister-guides-card">
    <div class="sister-title">🤖 Companion AI &amp; Data Masterclasses</div>
    <div class="sister-grid">
      <a class="sister-link" href="tech_ai.html">🤖 AI Engineering Masterclass (11 Subsections · 55 Concepts)</a>
      <a class="sister-link" href="ai_engineering.html">📘 AI Engineering from Scratch (542-Lesson Curriculum)</a>
      <a class="sister-link" href="tech_ml.html">🧠 Machine Learning Engineering Masterclass</a>
      <a class="sister-link" href="tech_data_science.html">📊 Data Science &amp; Applied Analytics Masterclass</a>
      <a class="sister-link" href="tech_data_eng.html">⚡ Data Engineering &amp; Lakehouse Masterclass</a>
      <a class="sister-link active-hub" href="ai_data.html">🌐 Unified AI &amp; Data Hub (4 Tracks) &rarr;</a>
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
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')

        out.append('</ol>')
        out.append('</div>')
    return '\n'.join(out)


def build_section_1_inner(include_focus_bar=False):
    focus_bar = ""
    if include_focus_bar:
        focus_bar = '''<div class="domain-focus-bar">
<div class="domain-focus-badge">🤖 Track 1 of 4</div>
<div class="domain-focus-title">AI Engineering (Generative AI, LLMs &amp; Agents)</div>
<div class="domain-focus-nav">
<button class="domain-focus-btn" onclick="navigateDomain(-1)" title="Previous Track">← Prev Track</button>
<button class="domain-focus-btn" onclick="switchDomain('all')" title="View All Tracks">View All (4)</button>
<button class="domain-focus-btn" onclick="navigateDomain(1)" title="Next Track">Next Track →</button>
<a class="domain-focus-link" href="tech_ai.html">Open Masterclass ↗</a>
<a class="domain-focus-link" href="ai_engineering.html">542-Lesson Curriculum ↗</a>
</div>
</div>
'''

    banner = '''<div id="ai-eng"></div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(258, 76%, 46%), hsl(226, 78%, 42%))">
<div class="num">1</div>
<div class="info">
<div class="label">Track 1 of 4</div>
<h2>1. AI Engineering (Generative AI, LLMs &amp; Agents)</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="1">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="1"></div></div>
</div>
</div>
<div class="section-desc">
<div class="tagline">End-to-end production AI engineering: Transformer internals (GQA, MLA, RoPE, MoE &amp; Mamba), LLM inference physics (KV cache, vLLM PagedAttention, SGLang RadixAttention, speculative decoding &amp; FP8/AWQ quantization), context engineering &amp; FSM structured outputs, vector databases (HNSW, DiskANN, ColBERT &amp; ColPali), hybrid &amp; GraphRAG pipelines, Model Context Protocol (MCP) &amp; Firecracker sandboxes, LangGraph/Mem0 agent systems, LoRA/DPO/GRPO post-training, Ragas/Promptfoo EDD evaluation, OWASP/Presidio/PyRIT security, and OpenTelemetry tracing, semantic caching &amp; AI gateways.</div>
<div class="row"><b>Core Focus:</b> Prefill vs decode bottlenecks &amp; PagedAttention, constrained CFG/JSON decoding &amp; Anthropic prompt caching, BM25 + dense RRF + Contextual Retrieval + ColPali, MCP/A2A tool protocols &amp; microVM sandboxes, composable workflows vs autonomous LangGraph loops, LoRA/GRPO alignment, LLM-as-a-Judge calibration, and LiteLLM/Langfuse production telemetry.</div>
<div class="row"><b>Decision Trade-offs:</b> Prompting vs Context/RAG vs Fine-Tuning, 1M+ long-context windows vs Hybrid/GraphRAG, workflows vs autonomous agent loops, dense bi-encoders vs ColBERT/SPLADE/ColPali, and frontier models vs routed/distilled open-weight inference.</div>
</div>'''

    subs_html = render_subsections_html(AI_SUBSECTIONS)
    return f"{focus_bar}{banner}\n{AI_RESOURCES_HTML}\n{subs_html}\n"


def wire_progress_and_theme(html):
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
    return html


def build_tech_ai_html():
    # Use tech_data_eng.html as the exact structural/CSS/JS template for standalone AI/Data masterclasses
    tpl_path = os.path.join(ROOT, 'tech_data_eng.html')
    with open(tpl_path, 'r', encoding='utf-8') as f:
        html = f.read()

    html = re.sub(
        r'<title>[^<]+</title>',
        '<title>AI Engineering (Generative AI, LLMs &amp; Agents) Masterclass | Learning Hub</title>',
        html,
        count=1
    )
    html = re.sub(
        r'<span class="tech-bc-curr">[^<]+</span>',
        '<span class="tech-bc-curr">AI Engineering Masterclass</span>',
        html,
        count=1
    )
    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">LLMs, Inference, RAG, MCP, Agents, Post-Training &amp; Evals &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<h1>[^<]+</h1>',
        '<h1>AI Engineering (Generative AI, LLMs &amp; Agents) Masterclass</h1>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">Production Generative AI &amp; LLM systems engineering: Transformer internals (GQA, MLA, RoPE, MoE, Mamba), inference physics (vLLM PagedAttention, SGLang, speculative decoding, quantization), context engineering &amp; structured outputs, vector search &amp; ColPali, Hybrid/GraphRAG, Model Context Protocol (MCP) &amp; sandboxes, LangGraph/Mem0 agents, LoRA/DPO/GRPO alignment, Ragas/Promptfoo evals, OWASP/Presidio security, and OpenTelemetry observability &amp; AI gateways.</p>',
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

    sec_match = re.search(r'(<section class="section domain-section"[^>]*id="section-\d+"[\s\S]*?</section>)', html)
    if not sec_match:
        raise ValueError("Could not find main domain-section in template")
    sec_new = f'<section class="section domain-section" id="section-1" data-domain="ai-eng" style="--section-color:hsl(258, 76%, 46%)">\n{build_section_1_inner(include_focus_bar=False)}</section>'
    html = html.replace(sec_match.group(1), sec_new, 1)

    sister_match = re.search(r'<div class="sister-guides-card">[\s\S]*?</div>\s*</div>', html)
    if sister_match:
        html = html.replace(sister_match.group(0), SISTER_GRID_HTML.strip(), 1)

    html = wire_progress_and_theme(html)
    dest = os.path.join(ROOT, 'tech_ai.html')
    atomic_write(dest, html)
    print("Saved tech_ai.html successfully (11 subsections, 55 concepts)!")


def sync_sister_cards_in_siblings():
    for fn in ['tech_ml.html', 'tech_data_science.html', 'tech_data_eng.html']:
        p = os.path.join(ROOT, fn)
        if not os.path.exists(p):
            continue
        with open(p, 'r', encoding='utf-8') as f:
            html = f.read()
        sister_match = re.search(r'  <div class="sister-guides-card">[\s\S]*?  </div>\s*(?=\n</div>)', html)
        if sister_match:
            html = html.replace(sister_match.group(0), SISTER_GRID_HTML, 1)
            atomic_write(p, html)
            print(f"Updated sister-guides-card in {fn}")


def expand_ai_data_hub():
    p = os.path.join(ROOT, 'ai_data.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-ai-eng in Command Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-ai-eng"[\s\S]*?)(?=<div class="domain-card[^"]*"[^>]*id="card-ml-eng")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-ai-eng in ai_data.html")
    old_card = card_match.group(1)
    new_card = '''<div class="domain-card" data-domain="ai-eng" id="card-ai-eng" onclick="switchDomain('ai-eng')">
<div class="domain-card-head">
<div class="domain-card-icon">🤖</div>
<div class="domain-card-meta">
<span class="domain-card-idx">Track 01 / 04</span>
<h3 class="domain-card-title">AI Engineering (Generative AI, LLMs &amp; Agents)</h3>
</div>
</div>
<p class="domain-card-desc">Transformers (GQA/MLA/RoPE/MoE/Mamba), vLLM PagedAttention &amp; quantization, context engineering &amp; structured outputs, HNSW/ColPali, Hybrid &amp; GraphRAG, MCP/A2A/sandboxes, LangGraph/Mem0 agents, LoRA/DPO/GRPO, Ragas/Promptfoo evals, OWASP security &amp; OpenTelemetry gateways.</p>
<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">LLMs, vLLM, RAG, MCP, Agents &amp; Evals</span>
</div>
<div class="domain-card-actions">
<button class="domain-btn-view" onclick="event.stopPropagation(); switchDomain('ai-eng')" type="button">Focus Track</button>
<a class="domain-btn-masterclass" href="tech_ai.html">Dedicated Masterclass ↗</a>
</div>
</div>'''
    html = html.replace(old_card, new_card, 1)
    print("Updated card-ai-eng in ai_data.html")

    # 2. Update section-1 inside ai_data.html
    sec1_match = re.search(r'(<section class="section domain-section"[^>]*id="section-1"[\s\S]*?</section>)', html)
    if not sec1_match:
        raise ValueError("Could not find section-1 in ai_data.html")
    sec1_open = re.match(r'<section class="section domain-section"[^>]*>', sec1_match.group(1)).group(0)
    sec1_new = f"{sec1_open}\n{build_section_1_inner(include_focus_bar=True)}</section>"
    html = html.replace(sec1_match.group(1), sec1_new, 1)
    print("Updated section-1 in ai_data.html")

    # 3. Update pill label for Track 1 & sister card if present
    html = html.replace(
        '<button class="d-nav-pill" data-target="ai-eng" onclick="switchDomain(\'ai-eng\')">🤖 AI</button>',
        '<button class="d-nav-pill" data-target="ai-eng" onclick="switchDomain(\'ai-eng\')">🤖 AI Engineering</button>',
        1
    )

    # 4. Re-derive actual subsection and concept totals across ai_data.html
    total_subs = len(re.findall(r'<div class="subsection">', html))
    total_concepts = len(re.findall(r'<li[^>]*\bdata-cid="', html))
    print(f"Computed ai_data.html totals: {total_subs} subsections, {total_concepts} concepts")

    html = re.sub(
        r'<div class="edition">[^<]*AI &amp; Data Hub[^<]*</div>',
        f'<div class="edition">v4 · AI &amp; Data Hub · 4 Strategic Tracks · {total_subs} Subsections · {total_concepts} Concepts</div>',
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
        r'(<div class="stat"><div class="n">)\d+(</div><div class="l">Masterclasses</div></div>)',
        r'\g<1>5\g<2>',
        html
    )
    html = re.sub(
        r'(<div class="stat"><div class="n">)\d+\+(</div><div class="l">Resources</div></div>)',
        r'\g<1>250+\g<2>',
        html
    )
    html = re.sub(
        r'<span class="pct" id="overall-pct">[^<]+</span>',
        f'<span class="pct" id="overall-pct">0 / {total_concepts}</span>',
        html
    )
    html = re.sub(
        r'placeholder="Search \d+ AI, ML, Data Science &amp; Data Engineering concepts…"',
        f'placeholder="Search {total_concepts} AI, ML, Data Science &amp; Data Engineering concepts…"',
        html
    )

    html = wire_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved ai_data.html successfully!")


if __name__ == '__main__':
    build_tech_ai_html()
    sync_sister_cards_in_siblings()
    expand_ai_data_hub()
    print("Finished expanding AI Engineering (Generative AI, LLMs & Agents) Masterclass!")
