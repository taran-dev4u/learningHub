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
ML_SUBSECTIONS = [
    {
        "num": "2.1",
        "title": "Mathematical Foundations, Optimization & Loss Landscapes",
        "desc": "Linear algebra decompositions (eigenvalues, SVD), vector calculus & automatic differentiation, convex vs non-convex loss geometry, adaptive optimizers (AdamW), and information-theoretic loss functions.",
        "concepts": [
            ("2.1.1", "Linear Algebra for ML: Matrices, Eigenvalues, SVD, Norms & Projections",
             "Vector spaces, L1/L2/Frobenius norms, orthogonal projections, eigendecomposition of symmetric matrices, and Singular Value Decomposition (SVD) powering low-rank approximations and pseudoinverses.",
             "https://www.youtube.com/watch?v=hCqhIwb4TtU", "00:00", "Luis Serrano Academy", "https://numpy.org/doc/stable/reference/routines.linalg.html"),
            ("2.1.2", "Multivariate Calculus & Automatic Differentiation: Gradients, Jacobians, Hessians & Backprop Chain Rule",
             "Partial derivatives, Jacobian and Hessian curvature matrices, reverse-mode vs forward-mode automatic differentiation, and computational graph vector-Jacobian products (VJPs).",
             "https://www.youtube.com/watch?v=tIeHLnjs5U8", "00:00", "3Blue1Brown", "https://pytorch.org/docs/stable/autograd.html"),
            ("2.1.3", "Convex vs Non-Convex Optimization: Saddle Points, Condition Numbers & Gradient Descent Variants",
             "Convexity guarantees vs high-dimensional saddle points, ill-conditioned Hessian ravines, and trade-offs between Batch GD, Stochastic Gradient Descent (SGD), and Mini-Batch SGD.",
             "https://www.youtube.com/watch?v=sDv4f4s2SB8", "00:00", "StatQuest with Josh Starmer", "https://pytorch.org/docs/stable/optim.html"),
            ("2.1.4", "Adaptive Optimizers: Momentum, RMSprop, Adam, AdamW Decoupled Weight Decay & Learning Rate Schedules",
             "First/second moment exponential moving averages, bias correction, why Adam couples L2 penalty poorly vs AdamW decoupled weight decay, and cosine annealing with linear warmup.",
             "https://www.youtube.com/watch?v=MD2fYip6QsQ", "00:00", "Sourish Kundu", "https://pytorch.org/docs/stable/generated/torch.optim.AdamW.html"),
            ("2.1.5", "Information Theory & Loss Functions: Entropy, KL Divergence, Cross-Entropy, Huber & Focal Loss",
             "Shannon entropy, relative entropy (KL divergence) asymmetry, log-loss cross-entropy for classification, robust Huber loss for outlier regression, and Focal Loss for extreme class imbalance.",
             "https://www.youtube.com/watch?v=ErfnhcEV1O8", "00:00", "Aurélien Géron", "https://pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html"),
        ],
    },
    {
        "num": "2.2",
        "title": "Supervised Learning: Linear Models, SVMs & Instance-Based Methods",
        "desc": "Classical parametric and non-parametric predictors: regularized regression (Ridge/Lasso/ElasticNet), logistic GLMs, maximum-margin SVMs with RBF kernels, k-NN/Naive Bayes, and double-descent bias-variance curves.",
        "concepts": [
            ("2.2.1", "Linear Regression: OLS Normal Equations, Ridge (L2), Lasso (L1) & ElasticNet Regularization",
             "Closed-form normal equations vs coordinate/gradient descent, multicollinearity stabilization via L2 Ridge shrinkage, sparse feature selection via L1 Lasso geometry, and combined ElasticNet.",
             "https://www.youtube.com/watch?v=ctmNq7FgbvI", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/linear_model.html"),
            ("2.2.2", "Generalized Linear Models & Logistic Regression: Logit Link, MLE, Softmax & Calibration",
             "Canonical link functions, log-odds linearity, maximum likelihood estimation (IRLS / L-BFGS), multinomial Softmax cross-entropy, and naturally calibrated posterior probabilities.",
             "https://www.youtube.com/watch?v=BfKanl1aSG0", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression"),
            ("2.2.3", "Support Vector Machines (SVMs): Maximum Margin Hyperplanes, Hinge Loss & Kernel Trick (RBF)",
             "Primal and dual Lagrangian formulation, soft-margin slack parameter C, support vector sparsity, and implicit infinite-dimensional feature mapping using Polynomial and Gaussian RBF kernels.",
             "https://www.youtube.com/watch?v=Qc5IyLW_hns", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/svm.html"),
            ("2.2.4", "Non-Parametric & Generative Classifiers: k-Nearest Neighbors (k-NN), KD-Trees & Naive Bayes",
             "Curse of dimensionality in distance metrics (Euclidean, Cosine, Mahalanobis), spatial indexing with KD-Trees/Ball-Trees, and generative Naive Bayes conditional independence with Laplace smoothing.",
             "https://www.youtube.com/watch?v=HVXime0nQeI", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/neighbors.html"),
            ("2.2.5", "Bias-Variance Decomposition: Irreducible Error, Double Descent & Capacity Learning Curves",
             "Decomposing expected generalization error into squared bias, variance, and Bayes irreducible noise; diagnosing underfitting vs overfitting via learning curves and modern overparameterized double descent.",
             "https://www.youtube.com/watch?v=EuBBz3bI-aA", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/learning_curve.html"),
        ],
    },
    {
        "num": "2.3",
        "title": "Tree-Based Models, Ensemble Methods & Tabular Mastery",
        "desc": "Decision tree splitting criteria & pruning, Random Forest bagging & OOB error, GBDT functional gradient boosting, XGBoost/LightGBM algorithmic internals, and CatBoost/tabular neural architectures.",
        "concepts": [
            ("2.3.1", "Decision Trees (CART): Gini Impurity, Information Gain, Variance Reduction & Cost-Complexity Pruning",
             "Greedy recursive binary partitioning, Gini vs Shannon entropy impurities, MSE reduction for regression trees, axis-aligned decision boundaries, and minimal cost-complexity pruning (ccp_alpha).",
             "https://www.youtube.com/watch?v=_L39rN6gz7Y", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/tree.html"),
            ("2.3.2", "Bagging & Random Forests: Bootstrap Aggregating, Out-of-Bag (OOB) Error & Feature Subsampling",
             "Variance reduction via bootstrap sampling, decorrelating trees by sampling m=sqrt(p) features per split, free Out-of-Bag generalization estimates, and Extremely Randomized Trees (ExtraTrees).",
             "https://www.youtube.com/watch?v=J4Wdy0Wc_xQ", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/ensemble.html#forest"),
            ("2.3.3", "Gradient Boosted Decision Trees (GBDT): Functional Gradient Descent, Residuals & Shrinkage",
             "Sequential additive modeling in function space, fitting weak decision tree learners to negative loss gradients (pseudo-residuals), learning-rate shrinkage, and subsampling (Stochastic GBDT).",
             "https://www.youtube.com/watch?v=3CC4N4z3GJc", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/ensemble.html#gradient-boosted-trees"),
            ("2.3.4", "XGBoost & LightGBM Internals: Second-Order Taylor Splits, Histogram Binning, GOSS & EFB",
             "XGBoost regularized Newton-Raphson second-order gain formula and sparsity-aware default directions vs LightGBM leaf-wise growth, histogram binning, Gradient-Based One-Side Sampling (GOSS), and Exclusive Feature Bundling.",
             "https://www.youtube.com/watch?v=L1BkQNs5d0s", "00:00", "AI in 60 Seconds", "https://xgboost.readthedocs.io/en/stable/"),
            ("2.3.5", "CatBoost & Tabular Deep Learning: Ordered Target Statistics, Oblivious Trees & TabNet/FT-Transformer",
             "Preventing prediction shift with CatBoost ordered boosting and online target encoding, symmetric oblivious decision trees for ultra-fast CPU/GPU inference, and neural tabular baselines (FT-Transformer, TabNet).",
             "https://www.youtube.com/watch?v=KXOTSkPL2X4", "00:00", "StatQuest with Josh Starmer", "https://catboost.ai/en/docs/"),
        ],
    },
    {
        "num": "2.4",
        "title": "Unsupervised Learning, Clustering & Dimensionality Reduction",
        "desc": "Centroid and density-based clustering (K-Means++, DBSCAN, HDBSCAN), probabilistic GMM/EM & hierarchical linkage, linear PCA/SVD, non-linear t-SNE/UMAP manifolds, and Isolation Forest/LOF anomaly detection.",
        "concepts": [
            ("2.4.1", "Centroid & Density Clustering: K-Means++, Lloyd's Algorithm, DBSCAN & HDBSCAN",
             "Smart K-Means++ initialization, inertia elbow & Silhouette validation, discovering arbitrary non-convex shapes and noise with DBSCAN (eps, min_samples), and varying-density hierarchical HDBSCAN.",
             "https://www.youtube.com/watch?v=RDZUdRSDOok", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/clustering.html"),
            ("2.4.2", "Probabilistic & Hierarchical Clustering: Gaussian Mixture Models (GMM), EM Algorithm & Agglomerative Trees",
             "Soft cluster assignment via multivariate Gaussians, Expectation-Maximization (E-step responsibilities, M-step covariance updates), BIC/AIC component selection, and Ward/complete/average dendrogram linkage.",
             "https://www.youtube.com/watch?v=7xHsRkOdVwo", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/mixture.html"),
            ("2.4.3", "Linear Dimensionality Reduction: Principal Component Analysis (PCA), SVD & Whitening",
             "Maximizing projected variance via covariance eigenvectors, SVD numerical stability, explained variance ratio scree plots, incremental/randomized PCA for large matrices, and ZCA/PCA whitening.",
             "https://www.youtube.com/watch?v=FgakZw6K1QQ", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/decomposition.html#pca"),
            ("2.4.4", "Non-Linear Manifold Learning: t-SNE, UMAP Topological Graphs & Autoencoder Bottlenecks",
             "Preserving local neighborhoods via Student-t KL divergence in t-SNE (perplexity traps), Riemannian fuzzy simplicial sets in UMAP preserving global topology faster, and learned latent embeddings via autoencoders.",
             "https://www.youtube.com/watch?v=eN0wFzBA4Sc", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/manifold.html"),
            ("2.4.5", "Anomaly & Outlier Detection: Isolation Forests, Local Outlier Factor (LOF) & One-Class SVM",
             "Isolating anomalies with shorter average random tree path lengths in Isolation Forests, density-ratio Local Outlier Factor (LOF) for local clusters, and One-Class SVM boundary estimation.",
             "https://www.youtube.com/watch?v=Y1x51i1936M", "00:00", "Elder Research, a MANTECH company", "https://scikit-learn.org/stable/modules/outlier_detection.html"),
        ],
    },
    {
        "num": "2.5",
        "title": "Feature Engineering, Preprocessing, Imbalance & Validation",
        "desc": "Numerical scaling & high-cardinality categorical encoding, missing-data imputation strategies, class imbalance resampling & thresholding, leakage-proof cross-validation topologies, and scikit-learn Pipeline engineering.",
        "concepts": [
            ("2.5.1", "Encoding & Scaling Pipelines: Target/WOE Encoding, Splines, Quantile & Robust Scalers",
             "Handling high-cardinality categoricals with smoothed Out-of-Fold Target Encoding and Weight of Evidence (WOE), non-linear B-spline/cyclical sin-cos transforms, and outlier-resistant Quantile/Robust scalers.",
             "https://www.youtube.com/watch?v=589nCGeWG1w", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/preprocessing.html"),
            ("2.5.2", "Missingness Mechanisms (MCAR/MAR/MNAR), Iterative Imputation (MICE) & Scikit-Learn ColumnTransformer",
             "Diagnosing MCAR vs MAR vs MNAR missingness, missingness indicator flags, Multivariate Imputation by Chained Equations (IterativeImputer), KNNImputer, and heterogeneous ColumnTransformer DAGs.",
             "https://www.youtube.com/watch?v=hmwjK0rlA7E", "00:00", "CodeNode Tech", "https://scikit-learn.org/stable/modules/impute.html"),
            ("2.5.3", "Class Imbalance Engineering: Stratified Splits, Class Weights, SMOTE/ADASYN & Threshold Moving",
             "Why accuracy misleads on 1% positive classes, cost-sensitive sample_weight / scale_pos_weight, synthetic minority oversampling (SMOTE) inside CV folds only, and post-training decision threshold optimization.",
             "https://www.youtube.com/watch?v=yPI5kKtI5_Q", "00:00", "Engineering Insider", "https://imbalanced-learn.org/stable/"),
            ("2.5.4", "Cross-Validation Topologies: Stratified K-Fold, GroupKFold, Nested CV & TimeSeriesSplit",
             "Preventing user/entity overlap with GroupKFold, eliminating HPO selection optimism via Nested Cross-Validation, and preserving temporal causality with expanding/sliding TimeSeriesSplit walk-forward folds.",
             "https://www.youtube.com/watch?v=fSytzGwwBVw", "00:00", "StatQuest with Josh Starmer", "https://scikit-learn.org/stable/modules/cross_validation.html"),
            ("2.5.5", "Data Leakage Prevention: Target Leakage, Temporal Leakage & Fit/Transform Pipeline Boundaries",
             "Identifying post-outcome proxy features and future-looking aggregations, strict fit_transform(train) vs transform(val/test) encapsulation inside sklearn.pipeline.Pipeline, and training-serving skew elimination.",
             "https://www.youtube.com/watch?v=Lg49whvL3S8", "00:00", "Victor Geislinger", "https://scikit-learn.org/stable/common_pitfalls.html"),
        ],
    },
    {
        "num": "2.6",
        "title": "Deep Learning Core, PyTorch Internals & Training Dynamics",
        "desc": "PyTorch strided tensor storage & Autograd graphs, activation/normalization layers (GELU/SwiGLU/LayerNorm/RMSNorm), initialization & residual stability, AMP/torch.compile acceleration, and self-supervised transfer learning.",
        "concepts": [
            ("2.6.1", "PyTorch Architecture: Strided Tensors, Autograd Computation Graphs, nn.Module & Custom Hooks",
             "Contiguous memory storage vs strided zero-copy views, dynamic define-by-run Autograd DAGs, gradient accumulation pitfalls (zero_grad), custom torch.autograd.Function, and forward/backward hooks.",
             "https://www.youtube.com/watch?v=6FTiIRy64oc", "00:00", "AI Hints", "https://pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html"),
            ("2.6.2", "Activation & Normalization Layers: ReLU, GELU, SwiGLU, BatchNorm vs LayerNorm & RMSNorm",
             "Dying ReLU vs smooth GELU and gated SwiGLU units; batch-dependent running stats in BatchNorm vs batch-independent LayerNorm and zero-mean-free RMSNorm favored in modern Transformers.",
             "https://www.youtube.com/watch?v=dXB-KQYkzNU", "00:00", "deeplizard", "https://pytorch.org/docs/stable/nn.html#normalization-layers"),
            ("2.6.3", "Stability & Initialization: Xavier/Kaiming Init, Residual Skip Connections, Dropout & Gradient Clipping",
             "Variance-preserving Xavier/Glorot and Kaiming He initializations, Pre-LN vs Post-LN residual highways, inverted Dropout, and global norm gradient clipping to prevent exploding gradients.",
             "https://www.youtube.com/watch?v=cbvJHUneXPg", "00:00", "Data Unfolded", "https://pytorch.org/docs/stable/nn.init.html"),
            ("2.6.4", "Data Loading & Acceleration: DataLoader Workers, Pin Memory, Mixed Precision (AMP FP16/BF16) & torch.compile",
             "Eliminating CPU I/O starvation with num_workers and pin_memory, automatic mixed precision (BF16 dynamic range vs FP16 GradScaler), and TorchDynamo + Triton kernel fusion via torch.compile.",
             "https://www.youtube.com/watch?v=QUZ4KEDxhCM", "00:00", "IBM Technology", "https://pytorch.org/docs/stable/amp.html"),
            ("2.6.5", "Transfer Learning & Self-Supervised Pretraining: Linear Probing, Contrastive Learning (SimCLR/CLIP) & MAE",
             "Differential learning rates for backbone fine-tuning vs frozen linear probing, InfoNCE contrastive alignment (SimCLR, OpenAI CLIP), and Masked Autoencoders (MAE) reconstructing masked patches.",
             "https://www.youtube.com/watch?v=UqJauYELn6c", "00:00", "Deepia", "https://pytorch.org/tutorials/beginner/transfer_learning_tutorial.html"),
        ],
    },
    {
        "num": "2.7",
        "title": "Modern Neural Architectures: Vision, Sequences, Transformers & GNNs",
        "desc": "Spatial CNNs (ResNet/ConvNeXt), sequence gating (LSTM/GRU), Transformer Multi-Head Attention & RoPE, Vision Transformers (ViT) & Diffusion models, and Graph Neural Networks & recommender architectures.",
        "concepts": [
            ("2.7.1", "Convolutional Neural Networks (CNNs): Receptive Fields, Depthwise Separable Convs, ResNet & ConvNeXt",
             "Translation equivariance, receptive field growth, parameter efficiency of MobileNet depthwise separable convolutions, ResNet bottleneck residual blocks, and modernized ConvNeXt macro designs.",
             "https://www.youtube.com/watch?v=TlbO5iHLe5c", "00:00", "Gaurav Goyal", "https://pytorch.org/vision/stable/models.html"),
            ("2.7.2", "Sequence Modeling: RNN Vanishing Gradients, LSTM/GRU Gating & Bidirectional Sequence Encoders",
             "Backpropagation through time (BPTT) vanishing/exploding dynamics, constant error carousel cell states in LSTMs (forget/input/output gates), streamlined GRU reset/update gates, and BiLSTMs.",
             "https://www.youtube.com/watch?v=AsNTP8Kwu80", "00:00", "StatQuest with Josh Starmer", "https://pytorch.org/docs/stable/generated/torch.nn.LSTM.html"),
            ("2.7.3", "Transformer Architecture: Scaled Dot-Product Attention, Multi-Head Attention, RoPE & KV Caching",
             "O(N^2) query-key-value attention scaling, multi-head subspace projections, Grouped-Query Attention (GQA), Rotary Position Embeddings (RoPE), and autoregressive KV caching during decoding.",
             "https://www.youtube.com/watch?v=-g2NVWh9Bso", "00:00", "Vizuara", "https://pytorch.org/docs/stable/generated/torch.nn.MultiheadAttention.html"),
            ("2.7.4", "Vision Transformers (ViT) & Diffusion Models: Patch Embeddings, U-Net Denoising & Latent Diffusion",
             "Splitting images into linear patch tokens for ViT/SigLIP, forward Markov noising and reverse score-matching denoising (DDPM/DDIM), and Latent Diffusion conditioned via cross-attention.",
             "https://www.youtube.com/watch?v=vAmKB7iPkWw", "00:00", "Umar Jamil", "https://huggingface.co/docs/diffusers/index"),
            ("2.7.5", "Graph Neural Networks (GNNs) & Recommenders: Message Passing (GCN/GAT), Two-Tower & Matrix Factorization",
             "Neighborhood aggregation in Graph Convolutional Networks (GCN) and Graph Attention Networks (GAT), over-smoothing traps, Two-Tower retrieval embeddings, and Deep & Cross Networks (DCNv2) for ranking.",
             "https://www.youtube.com/watch?v=JAB_plj2rbA", "00:00", "Stanford Online", "https://pytorch-geometric.readthedocs.io/en/latest/"),
        ],
    },
    {
        "num": "2.8",
        "title": "Model Evaluation, Calibration, Explainability & Experimentation",
        "desc": "Imbalanced classification & IR ranking metrics (PR-AUC, MCC, NDCG), probabilistic & quantile losses, probability calibration (Platt/Isotonic/Temperature), SHAP/LIME explainability, and Bayesian/Hyperband HPO.",
        "concepts": [
            ("2.8.1", "Classification & Ranking Metrics: ROC-AUC vs PR-AUC, Matthews Correlation (MCC), NDCG & MRR",
             "Why ROC-AUC looks misleadingly high under severe class imbalance vs Precision-Recall AUC, balanced Matthews Correlation Coefficient (MCC), and ranked list metrics (NDCG@k, MAP, MRR).",
             "https://www.youtube.com/watch?v=EvilCkHf2rA", "00:00", "MYTECHEDU - THE FUTURE OF AI", "https://scikit-learn.org/stable/modules/model_evaluation.html"),
            ("2.8.2", "Regression & Probabilistic Metrics: RMSE, MAE, MAPE, Quantile Pinball Loss & Brier Score",
             "Sensitivity of RMSE to outliers vs MAE robustness, MAPE zero-division traps (use sMAPE/WAPE), asymmetric Quantile Pinball Loss for prediction intervals, and Brier Score proper scoring rules.",
             "https://www.youtube.com/watch?v=w1RySTwe6Dk", "00:00", "AI_INFO", "https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics"),
            ("2.8.3", "Probability Calibration: Reliability Diagrams, Platt Scaling, Isotonic Regression & Temperature Scaling",
             "Diagnosing overconfident neural/tree logits via Expected Calibration Error (ECE) and reliability curves; post-hoc sigmoid Platt scaling, non-parametric Isotonic regression, and single-parameter Temperature Scaling.",
             "https://www.youtube.com/watch?v=AunotauS5yI", "00:00", "ritvikmath", "https://scikit-learn.org/stable/modules/calibration.html"),
            ("2.8.4", "Model Explainability (XAI): Shapley Values (SHAP), LIME, Permutation Importance & Partial Dependence",
             "Game-theoretic local/global attributions via TreeSHAP and KernelSHAP, local surrogate LIME explanations, permutation importance pitfalls under correlated features, and ICE/Partial Dependence Plots.",
             "https://www.youtube.com/watch?v=5kqWt7BaVko", "00:00", "Data Science Foundry", "https://shap.readthedocs.io/en/latest/"),
            ("2.8.5", "Hyperparameter Optimization: Bayesian Search (Optuna TPE), Hyperband, Successive Halving & Population-Based Training",
             "Why grid search fails in high dimensions: Tree-structured Parzen Estimators (TPE) in Optuna, multi-fidelity early trial pruning with ASHA/Hyperband, and dynamic Population-Based Training (PBT).",
             "https://www.youtube.com/watch?v=l2HTAR2HqDk", "00:00", "AI Star Pick", "https://optuna.readthedocs.io/en/stable/"),
        ],
    },
    {
        "num": "2.9",
        "title": "Distributed Training, GPU Systems & Hardware Scaling",
        "desc": "GPU Tensor Cores & IO-aware FlashAttention, multi-GPU Ring-AllReduce DDP, sharded FSDP & DeepSpeed ZeRO memory optimization, Ray Train/Tune orchestration, and PyTorch Profiler / Nsight diagnostics.",
        "concepts": [
            ("2.9.1", "GPU Architecture for ML: Tensor Cores, HBM Memory Bandwidth, Arithmetic Intensity & FlashAttention",
             "Compute-bound vs memory-bandwidth-bound ops (Roofline model), SRAM vs HBM transfers, operator fusion, and IO-aware tiled FlashAttention avoiding O(N^2) HBM materialization.",
             "https://www.youtube.com/watch?v=Q1Y-vkXqCKM", "00:00", "Parallel Routines", "https://pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html"),
            ("2.9.2", "Data Parallelism: PyTorch DistributedDataParallel (DDP), Ring-AllReduce & Gradient Accumulation",
             "Bandwidth-optimal Ring-AllReduce gradient synchronization overlapped with backward pass buckets, DistributedSampler epoch shuffling, SyncBatchNorm, and micro-batch gradient accumulation.",
             "https://www.youtube.com/watch?v=-LAtx9Q6DA8", "00:00", "PyTorch Foundation", "https://pytorch.org/tutorials/intermediate/ddp_tutorial.html"),
            ("2.9.3", "Sharded & Model Parallelism: PyTorch FSDP, DeepSpeed ZeRO (Stages 1-3), Tensor & Pipeline Parallelism",
             "Eliminating redundant optimizer/gradient/parameter copies via ZeRO-1/2/3 and PyTorch FSDP AllGather/ReduceScatter, intra-node NVLink Tensor Parallelism (Megatron), and 1F1B Pipeline Parallelism.",
             "https://www.youtube.com/watch?v=4pIpM0QvEtg", "00:00", "SH AI Academy", "https://pytorch.org/docs/stable/fsdp.html"),
            ("2.9.4", "Distributed Computing Frameworks: Ray Train/Tune, Horovod & Elastic Fault-Tolerant Checkpointing",
             "Scaling heterogeneous CPU preprocessing + multi-node GPU workers with Ray Train/Data, torchrun elastic node restarts on spot preemptions, and asynchronous distributed checkpointing.",
             "https://www.youtube.com/watch?v=FhXfEXUUQp0", "00:00", "The Data and AI Guy", "https://docs.ray.io/en/latest/train/train.html"),
            ("2.9.5", "Profiling & Bottleneck Diagnostics: PyTorch Profiler, NVIDIA Nsight Systems & Memory Snapshot Analysis",
             "Capturing CPU/CUDA kernel traces with torch.profiler and TensorBoard/Perfetto, spotting GPU idle gaps, host-to-device sync stalls, and diagnosing OOM fragmentation via PyTorch CUDA memory snapshots.",
             "https://www.youtube.com/watch?v=rCC7H1KXkYU", "00:00", "Glass Box Computing", "https://pytorch.org/tutorials/recipes/recipes/profiler_recipe.html"),
        ],
    },
    {
        "num": "2.10",
        "title": "MLOps: Experiment Tracking, Feature Stores & Orchestration",
        "desc": "Experiment tracking & Model Registries (MLflow/W&B), data/artifact versioning (DVC/LakeFS), online/offline Feature Stores (Feast), Kubeflow/Metaflow DAGs, and CI/CD/CT automated validation gates.",
        "concepts": [
            ("2.10.1", "Experiment Tracking & Model Registry: MLflow, Weights & Biases, Model Lineage & Stage Promotion",
             "Logging params, metrics, conda/pip environments, and signatures; central Model Registry governance with aliases (@champion/@challenger), approval workflows, and full training-to-deploy lineage.",
             "https://www.youtube.com/watch?v=ZfzcehNxWhg", "00:00", "AI Runtime", "https://mlflow.org/docs/latest/index.html"),
            ("2.10.2", "Data & Artifact Versioning: DVC, LakeFS Content-Addressable Storage & Deterministic Reproducibility",
             "Git-coupled pointer files for large datasets/weights in DVC over S3/GCS, zero-copy Git-like data branching with LakeFS, and deterministic seed/CUDA cuDNN reproducibility.",
             "https://www.youtube.com/watch?v=yJz2-LqO9qo", "00:00", "PyData", "https://dvc.org/doc"),
            ("2.10.3", "Feature Stores Architecture: Feast, Tecton, Online vs Offline Parity & Point-in-Time Correct Joins",
             "Dual-store architecture synchronizing Parquet/Snowflake/BigQuery offline training stores with Redis/DynamoDB online inference stores, eliminating training-serving skew via point-in-time ASOF joins.",
             "https://www.youtube.com/watch?v=56JLIRXqFNk", "00:00", "olivenodes", "https://docs.feast.dev/"),
            ("2.10.4", "ML Pipeline Orchestration: Kubeflow Pipelines, ZenML, Metaflow & Continuous Training (CT) Triggers",
             "Containerized reproducible DAG steps, artifact caching, conditional retrain triggers on data volume or drift thresholds, and Kubernetes-native GPU resource scheduling.",
             "https://www.youtube.com/watch?v=5iOQcGfcZe4", "00:00", "Abhishek.Veeramalla", "https://www.kubeflow.org/docs/components/pipelines/"),
            ("2.10.5", "CI/CD/CT for ML: Automated Data Validation (Great Expectations), Shadow Eval Gates & Model Cards",
             "Testing code, data schemas (Great Expectations/Pandera), and model quality in CI/CD; slicing evaluation across critical cohorts, automated champion/challenger promotion gates, and Model Cards.",
             "https://www.youtube.com/watch?v=L_FCkW6jhHc", "00:00", "SVAN", "https://docs.greatexpectations.io/docs/home/"),
        ],
    },
    {
        "num": "2.11",
        "title": "Production Inference, Optimization, Monitoring & Responsible AI",
        "desc": "High-concurrency serving (Triton/FastAPI/Ray Serve), quantization & distillation (INT8/FP8/AWQ), ONNX Runtime/TensorRT/vLLM engines, statistical drift observability, and shadow/bandit rollouts & fairness.",
        "concepts": [
            ("2.11.1", "Serving Topologies: FastAPI Async Batching, Triton Inference Server, TorchServe & Ray Serve",
             "Choosing batch offline scoring vs real-time streaming vs synchronous microservices; NVIDIA Triton dynamic micro-batching, multi-model GPU sharing, and Ray Serve Pythonic composition pipelines.",
             "https://www.youtube.com/watch?v=NQDtfSi5QF4", "00:00", "NVIDIA Developer", "https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/index.html"),
            ("2.11.2", "Model Compression & Quantization: Post-Training Quantization (INT8/FP8/AWQ), QAT, Pruning & Distillation",
             "Static/dynamic INT8 & FP8 calibration, activation-aware weight quantization (AWQ/GPTQ), Quantization-Aware Training (QAT) straight-through estimators, structured pruning, and student-teacher knowledge distillation.",
             "https://www.youtube.com/watch?v=eHasQ1yzXEw", "00:00", "Mindframe Labs", "https://pytorch.org/docs/stable/quantization.html"),
            ("2.11.3", "High-Throughput Runtimes: ONNX Runtime, TensorRT Graph Fusion, vLLM PagedAttention & Speculative Decoding",
             "Exporting framework-agnostic ONNX graphs, NVIDIA TensorRT layer/tensor fusion & kernel auto-tuning, vLLM PagedAttention eliminating KV-cache fragmentation, and draft-model speculative decoding.",
             "https://www.youtube.com/watch?v=McLdlg5Gc9s", "00:00", "IBM Technology", "https://onnxruntime.ai/docs/"),
            ("2.11.4", "Production ML Monitoring: Data Drift (KS/PSI/MMD), Concept Drift, Delayed Labels & Prediction Logging",
             "Detecting covariate shift (Kolmogorov-Smirnov, PSI, Wasserstein, embedding MMD), concept drift P(y|X) degradation, proxy metrics when ground-truth labels lag by weeks, and Evidently AI dashboards.",
             "https://www.youtube.com/watch?v=cgc3dSEAel0", "00:00", "Krish Naik", "https://docs.evidentlyai.com/"),
            ("2.11.5", "Safe Rollouts & Responsible AI: Shadow Deployments, Multi-Armed Bandits, Fairness Metrics & Adversarial Robustness",
             "Dark-launching shadow traffic before cutover, Thompson Sampling contextual bandits, Demographic Parity vs Equalized Odds fairness audits, and adversarial evasion/poisoning defenses.",
             "https://www.youtube.com/watch?v=arBmQisb2u4", "00:00", "USENIX", "https://fairlearn.org/main/user_guide/index.html"),
        ],
    },
]

ML_RESOURCES_HTML = '''<div class="resources-section">
<div class="head" onclick="this.parentElement.classList.toggle('open')">
<h4>📚 Learn this domain</h4>
<div><span class="count">6 curated resources</span><span class="chevron">▶</span></div>
</div>
<div class="resources-body">
<div class="res-grid">
<a class="res-link" href="https://scikit-learn.org/stable/user_guide.html" rel="noopener" target="_blank"><span class="res-icon">📖</span><span class="res-title">Scikit-Learn Official User Guide</span><span class="res-source">Scikit-Learn</span></a>
<a class="res-link" href="https://pytorch.org/docs/stable/index.html" rel="noopener" target="_blank"><span class="res-icon">🔥</span><span class="res-title">PyTorch Official Documentation</span><span class="res-source">PyTorch</span></a>
<a class="res-link" href="https://xgboost.readthedocs.io/en/stable/" rel="noopener" target="_blank"><span class="res-icon">🌲</span><span class="res-title">XGBoost Official Documentation</span><span class="res-source">XGBoost</span></a>
<a class="res-link" href="https://mlflow.org/docs/latest/index.html" rel="noopener" target="_blank"><span class="res-icon">🧪</span><span class="res-title">MLflow MLOps &amp; Registry Docs</span><span class="res-source">MLflow</span></a>
<a class="res-link" href="https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/index.html" rel="noopener" target="_blank"><span class="res-icon">⚡</span><span class="res-title">NVIDIA Triton Inference Server Docs</span><span class="res-source">NVIDIA</span></a>
<a class="res-link" href="https://www.youtube.com/watch?v=i_LwzRVP7bg" rel="noopener" target="_blank"><span class="res-icon">🎥</span><span class="res-title">Machine Learning for Everybody – Full Course</span><span class="res-source">freeCodeCamp.org</span></a>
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
                f'<a href="{html_lib.escape(docurl)}" target="_blank" rel="noopener" title="Official Documentation">🌐Doc</a>'
                f'</div>'
            )
            out.append('</li>')

        out.append('</ol>')
        out.append('</div>')
    return '\n'.join(out)


def build_section_2_inner(include_focus_bar=False):
    focus_bar = ""
    if include_focus_bar:
        focus_bar = '''<div class="domain-focus-bar">
<div class="domain-focus-badge">🧠 Track 2 of 4</div>
<div class="domain-focus-title">Machine Learning Engineering (MLE)</div>
<div class="domain-focus-nav">
<button class="domain-focus-btn" onclick="navigateDomain(-1)" title="Previous Track">← Prev Track</button>
<button class="domain-focus-btn" onclick="switchDomain('all')" title="View All Tracks">View All (4)</button>
<button class="domain-focus-btn" onclick="navigateDomain(1)" title="Next Track">Next Track →</button>
<a class="domain-focus-link" href="tech_ml.html">Open Full Masterclass ↗</a>
</div>
</div>
'''

    banner = '''<div id="ml-eng"></div>
<div class="section-banner" style="background:linear-gradient(135deg, hsl(272, 75%, 45%), hsl(305, 70%, 36%))">
<div class="num">2</div>
<div class="info">
<div class="label">Track 2 of 4</div>
<h2>2. Machine Learning Engineering (MLE)</h2>
<div class="meta">11 subsections · 55 concepts</div>
</div>
<div class="ppg">
<div class="pct-text" data-pp-text="2">0 / 55</div>
<div class="pp-track"><div class="pp-fill" data-pp-fill="2"></div></div>
</div>
</div>
<div class="section-desc">
<div class="tagline">End-to-end production machine learning engineering: mathematical foundations &amp; AdamW optimization, linear/SVM/kernel models, XGBoost/LightGBM/CatBoost tabular mastery, clustering &amp; PCA/UMAP, leak-free validation pipelines, PyTorch internals &amp; Transformers/ViT/GNNs, calibration/SHAP/Optuna, DDP/FSDP/ZeRO GPU scaling, MLflow/Feast/Kubeflow MLOps, and Triton/ONNX/TensorRT/vLLM serving &amp; drift monitoring.</div>
<div class="row"><b>Core Focus:</b> Second-order GBDT splitting vs CatBoost ordered boosting, leak-free ColumnTransformer CV pipelines, PyTorch Autograd/AMP/torch.compile, FlashAttention &amp; FSDP/ZeRO-3 memory sharding, Feast point-in-time joins, and Triton dynamic batching with INT8/FP8 quantization.</div>
<div class="row"><b>Production Trade-offs:</b> Tabular GBDTs vs deep learning, ROC-AUC vs PR-AUC under severe imbalance, Platt/Isotonic calibration cost, DDP vs FSDP communication overhead, and accuracy vs latency in ONNX/TensorRT/vLLM compression.</div>
</div>'''

    subs_html = render_subsections_html(ML_SUBSECTIONS)
    return f"{focus_bar}{banner}\n{ML_RESOURCES_HTML}\n{subs_html}\n"


def wire_progress_and_theme(html):
    # Ensure .pp-fill / .pct-text inside section banners also update on updateProgress()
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


def expand_tech_ml():
    p = os.path.join(ROOT, 'tech_ml.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    html = re.sub(
        r'<div class="edition">[^<]+</div>',
        '<div class="edition">Algorithms, PyTorch, Distributed GPU, MLOps &amp; Serving &middot; 11 Subsections &middot; 55 Concepts</div>',
        html,
        count=1
    )
    html = re.sub(
        r'<p class="subtitle">[^<]+</p>',
        '<p class="subtitle">End-to-end production machine learning engineering: mathematical foundations &amp; optimizers, linear/SVM models, XGBoost/LightGBM/CatBoost, clustering &amp; PCA/UMAP, leak-free feature pipelines, PyTorch autograd &amp; Transformers/ViT/GNNs, calibration/SHAP/Optuna, DDP/FSDP/ZeRO GPU scaling, MLflow/Feast/Kubeflow MLOps, and Triton/ONNX/TensorRT/vLLM low-latency serving &amp; drift monitoring.</p>',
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
        raise ValueError("Could not find section-2 in tech_ml.html")
    sec2_open = re.match(r'<section class="section domain-section"[^>]*>', sec2_match.group(1)).group(0)
    sec2_new = f"{sec2_open}\n{build_section_2_inner(include_focus_bar=False)}</section>"
    html = html.replace(sec2_match.group(1), sec2_new, 1)

    html = wire_progress_and_theme(html)
    atomic_write(p, html)
    print("Saved tech_ml.html successfully (11 subsections, 55 concepts)!")


def expand_ai_data_hub():
    p = os.path.join(ROOT, 'ai_data.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Update card-ml-eng in Command Deck
    card_match = re.search(
        r'(<div class="domain-card[^"]*"[^>]*id="card-ml-eng"[\s\S]*?)(?=<div class="domain-card")',
        html
    )
    if not card_match:
        raise ValueError("Could not find card-ml-eng in ai_data.html")
    old_card = card_match.group(1)
    new_card = re.sub(
        r'<p class="domain-card-desc">[\s\S]*?</p>',
        '<p class="domain-card-desc">Math &amp; optimizers, linear/SVM/GBDT ensembles, clustering &amp; PCA/UMAP, leak-free pipelines, PyTorch/Transformers/GNNs, SHAP/Optuna, DDP/FSDP/ZeRO, MLflow/Feast/Kubeflow &amp; Triton/vLLM serving.</p>',
        old_card,
        count=1
    )
    new_card = re.sub(
        r'<div class="domain-card-chips">[\s\S]*?</div>',
        '''<div class="domain-card-chips">
<span class="domain-card-chip">11 Subsections</span>
<span class="domain-card-chip">55 Concepts</span>
<span class="domain-card-chip highlight">PyTorch, XGBoost, FSDP, MLOps &amp; Triton</span>
</div>''',
        new_card,
        count=1
    )
    html = html.replace(old_card, new_card, 1)
    print("Updated card-ml-eng in ai_data.html")

    # 2. Update section-2 inside ai_data.html
    sec2_match = re.search(r'(<section class="section domain-section"[^>]*id="section-2"[\s\S]*?</section>)', html)
    if not sec2_match:
        raise ValueError("Could not find section-2 in ai_data.html")
    sec2_open = re.match(r'<section class="section domain-section"[^>]*>', sec2_match.group(1)).group(0)
    sec2_new = f"{sec2_open}\n{build_section_2_inner(include_focus_bar=True)}</section>"
    html = html.replace(sec2_match.group(1), sec2_new, 1)
    print("Updated section-2 in ai_data.html")

    # 3. Re-derive actual subsection and concept totals across ai_data.html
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
        r'(<div class="stat"><div class="n">)\d+\+(</div><div class="l">Resources</div></div>)',
        r'\g<1>120+\g<2>',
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
    expand_tech_ml()
    expand_ai_data_hub()
    print("Finished expanding Machine Learning Engineering Masterclass!")
