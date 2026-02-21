from ._anvil_designer import ArticleTemplate
from anvil import *
import anvil.server
import anvil.users

class Article(ArticleTemplate):

  def __init__(self, **properties):
    self.init_components(**properties)
    self.build_page()

  def build_page(self):
    # Page title
    self.content_panel.add_component(
      Label(text="ARTICLE", role="display", align="center",
            foreground="#FFD700")
    )
    self.content_panel.add_component(
      Label(text="Building a Connect-4 AI: CNNs vs Transformers",
            role="headline", align="center", foreground="#E0E0E0")
    )
    self.content_panel.add_component(
      Label(text="A Deep Dive into Neural Network Architectures for Board Game AI",
            align="center", foreground="#AAAAAA", italic=True)
    )
    self.content_panel.add_component(Spacer(height=24))

    # ── Section 1 ──────────────────────────────────────────────────────────
    self.add_section(
      "Problem Setup: Defining the Best Move",
      """Connect-4 is a two-player strategy game played on a 6-row by 7-column vertical grid. Players alternate dropping colored discs into columns, and the first to align four discs horizontally, vertically, or diagonally wins. Our goal is to train neural networks that, given any board position, predict the optimal column to play next.

But what makes a move "best"? In our framework, the best move is defined by Monte Carlo Tree Search (MCTS) with 500 iterations per position. MCTS explores the game tree by simulating thousands of random playouts from each position, identifying moves that lead to the highest win rates. This approach, inspired by AlphaGo, provides expert-level labels for supervised learning without requiring human gameplay data."""
    )

    # ── Section 2 ──────────────────────────────────────────────────────────
    self.add_section(
      "Input Encoding: Representing the Board",
      """Internally, each Connect-4 game state is stored as a flat array of 42 integers, one per cell in the 6×7 grid. Cells take one of three values: **+1** for the current player's piece, **−1** for the opponent's piece, and **0** for empty cells. While compact, this single-channel representation mixes friendly and opponent pieces, making it harder for networks to distinguish patterns independently.

We transform this into a **two-channel binary tensor of shape 6×7×2**. Channel 0 contains a binary mask of the current player's pieces, while Channel 1 contains a binary mask of the opponent's pieces. Empty cells are 0 in both channels. This decomposition gives the neural network clean, dedicated feature maps for each player, making pattern detection significantly more learnable.

### Perspective Normalization

Training data comes from games played by both players, meaning some board states were recorded from the perspective of player +1 and others from player −1. For the model to generalise, it must always reason as "me vs. opponent" regardless of which token was used. A board with **sum = 0** has equal pieces for each player, indicating it is already from the correct perspective. A non-zero sum means the opponent has moved most recently, so the board is negated to flip ownership."""
    )

    # ── Section 3 ──────────────────────────────────────────────────────────
    self.add_section(
      "Output: Best-Move Logic",
      """The final layer produces a vector of 7 values via **softmax activation**. Softmax converts raw logits into a valid probability distribution: all 7 values are non-negative and sum to exactly 1.0. Each value represents the model's estimated probability that the corresponding column is the optimal move given the current board state.

### Move Selection and Illegal Move Handling

At inference time, the best move is selected as the column with the highest probability—an **argmax** operation over the output vector. In a real game, some columns may be full. The output vector includes probabilities for all 7 columns regardless of legality. In the deployed application, illegal columns are **masked out** before argmax: their probabilities are set to 0 (or −∞ before softmax if handled at the logit level), and the highest probability legal column is then selected. This ensures the AI never attempts to place a piece in a full column.

### Why Classification Over Regression?

An alternative framing would predict the best column as a regression target (a single integer 0–6). We chose classification for two reasons. First, the correct move is a categorical label, not a continuous value, so sparse categorical cross-entropy is the natural loss function. Second, the full probability distribution provides richer information than a single argmax—a flat distribution signals an uncertain position while a peaked one signals a clearly dominant move."""
    )

    # ── Section 4 ──────────────────────────────────────────────────────────
    self.add_section(
      "CNN Architecture: ResNet-20",
      """### Why ResNet Instead of a Standard CNN?

A natural starting point for board game AI is a standard convolutional neural network. However, as we increased depth to capture more strategic patterns, we encountered the **vanishing gradient problem**. In a plain deep CNN, gradients must flow backwards through every layer during training. Each multiplication shrinks or grows the gradient slightly, and over many layers, these changes compound: gradients at early layers become vanishingly small, meaning those layers learn almost nothing.

ResNet solves this with **skip connections**. Instead of learning a direct mapping H(x), each residual block learns only the residual F(x) = H(x) − x, then adds the original input back: *output = F(x) + x*. This shortcut path gives gradients a direct, unobstructed route back to early layers. Even in a 20-layer network, the gradient signal arrives at the first layer without vanishing.

### Architecture Details

Our ResNet-20 is adapted for the 6×7 Connect-4 board with four phases, totalling **1,095,015 parameters** (1,092,263 trainable + 2,752 non-trainable BatchNorm statistics).

**Phase 1 — Entry Block (736 parameters)**

A single convolutional layer maps the 6×7×2 input to 32 feature maps using a 3×3 kernel with 'same' padding, He normal initialisation, L2 regularisation (weight decay = 1e-4), and Batch Normalisation followed by ReLU activation. The 608 convolutional weights come from 3×3×2×32 = 576 kernel values plus 32 biases; the remaining 128 are BatchNorm's learnable scale and shift parameters.

**Phase 2 — Three Residual Stacks (1,086,208 parameters)**

The network is organised into 3 stacks of 3 residual blocks each — 18 convolutional layers in total, plus the entry and output layers = 20 layers. Each residual block follows the pattern: Conv→BN→ReLU→Conv→BN, then adds the skip connection before a final ReLU. Filter counts double at each new stack (32 → 64 → 128), giving the network increasing representational capacity. When filters double between stacks, a lightweight 1×1 projection convolution on the shortcut path matches dimensions so the addition remains valid.

* **Stack 1 — 32 filters — 3 blocks — 56,256 parameters.** Each 3×3 conv over 32 channels costs 3×3×32×32 + 32 = 9,248 weights; six such layers plus six BatchNorm layers give this stack's total.
* **Stack 2 — 64 filters — 3 blocks — 206,784 parameters.** The transition from 32→64 channels adds a 1×1 projection conv (2,112 parameters) alongside the first block's larger 3×3 kernels (18,496 and 36,928). The remaining two blocks each cost 74,112 parameters.
* **Stack 3 — 128 filters — 3 blocks — 823,168 parameters.** This stack dominates the model's capacity. The transition block (64→128) accounts for 230,784 parameters including its projection; the final two blocks cost 296,192 each. This is where the model learns the most complex, high-level strategic patterns.

**Phase 3 — Pooling & Regularisation (0 parameters)**

After the residual stacks, AveragePooling2D (pool size 2) reduces the 6×7×128 tensor to 3×3×128 = 1,152 values. The tensor is flattened and passed through **Dropout(0.5)** — during training, 50% of neurons are randomly zeroed at each step, preventing memorisation. Neither operation has learnable weights.

**Phase 4 — Output Head (8,071 parameters)**

A single fully-connected layer with 7 units and softmax activation produces the final output. The 8,071 parameters are 1,152×7 = 8,064 weights plus 7 biases. Each of the 7 units corresponds to one column in the Connect-4 board. Despite being the decision layer, this head is deliberately tiny — it forces all the representational work to happen in the convolutional stages rather than a large dense classifier."""
    )

    # ── Section 5 ──────────────────────────────────────────────────────────
    self.add_section(
      "Transformer Architecture",
      """### Tokenisation and Positional Encoding

Our Transformer architecture treats the 6×7 board as a **sequence of 42 positions**, using self-attention mechanisms to learn relationships between all board positions simultaneously. The 6×7×2 tensor is flattened into 42 sequential tokens, each representing a board position with its two-channel encoding.

A critical component is **learned positional embeddings** for all 42 positions. Unlike the CNN which inherently understands spatial relationships through local filters, the Transformer has no built-in notion of which tokens are "neighbours." Positional embeddings allow the model to understand which token corresponds to which board location—essential for recognising that positions (0,0) and (0,1) are adjacent while (0,0) and (5,6) are far apart.

### Why Attention for Board Games?

Self-attention enables the model to learn which board positions should influence each other, regardless of distance. In theory, this could capture long-range dependencies—for example, recognising that a piece in column 0 affects strategy in column 6. The model uses **4 transformer encoder layers** with **4 attention heads**, an embedding dimension of 64, and a feed-forward dimension of 128, totalling 137,351 parameters.

### Why the Transformer Struggled

Despite its theoretical flexibility, the Transformer achieved only **54.34% test accuracy**—significantly below the CNN's **70.07%**. Connect-4 fundamentally requires recognising four consecutive pieces in horizontal, vertical, or diagonal orientations. CNNs encode this spatial locality through local filters: a 3×3 convolutional filter naturally detects adjacent pieces, weight sharing means patterns learned once apply everywhere, and hierarchical layers build understanding from simple patterns to complex threats.

The Transformer must learn these relationships purely from data. Global attention provides flexibility but no spatial prior, requiring the model to discover which of the 42 positions are "neighbours" without architectural guidance. With 574K samples—substantial for Connect-4 but modest by Transformer standards—the model couldn't learn robust spatial attention patterns. Transformers typically require datasets orders of magnitude larger to match architectures with built-in inductive biases."""
    )

    # ── Section 6 ──────────────────────────────────────────────────────────
    self.add_section(
      "Training Data Generation",
      """To train our neural networks, we needed high-quality game data. Rather than playing random games, we used **MCTS with 500 iterations per position** to generate expert-level training samples. Our data generator follows a multi-stage pipeline:

1. **Random Opening** — Play 0–8 random moves (not recorded) to create diverse starting positions and avoid storing trivial early-game positions.
2. **MCTS Guidance** — Use MCTS with 500 iterations per move to recommend optimal plays.
3. **Quality Filtering** — Score each position based on game phase (mid-game preferred) and decision complexity (MCTS policy entropy), keeping only positions scoring ≥ 0.3.
4. **Canonical Representation** — Convert all boards to the current player's perspective.
5. **Data Augmentation** — Apply horizontal flipping to double the dataset size.
6. **Deduplication** — Remove duplicate board states using byte-level hashing.
7. **Agreement Filtering** — For positions seen 3+ times across games, require 65% MCTS agreement; use majority vote for final labels.

### Final Dataset Statistics

| Metric | Value |
|---|---|
| Unique Positions | 574,202 |
| Board Encoding | 6×7×2 binary |
| Train / Val / Test Split | 75% / 12.5% / 12.5% |
| Centre Column (3) Distribution | 18.5% |
| Edge Columns (0 & 6) Combined | 20.3% |"""
    )

    # ── Section 7 ──────────────────────────────────────────────────────────
    self.add_section(
      "Evaluation Methodology",
      """### Preventing Data Leakage

The most critical design decision in evaluation is preventing **data leakage**. All deduplication and majority-vote cleaning occurs before the dataset is split. Only after the data is fully cleaned does a stratified 85/15 train-validation/test split occur. Stratification ensures the distribution of move labels (columns 0–6) is preserved proportionally in both splits.

The 15% test set (86,131 samples) is locked away—it is never seen during training or hyperparameter selection. Augmentation (horizontal flipping) is applied exclusively to the training portion, so the test set contains only original, unaugmented board states. This prevents inflated accuracy from mirror images of test boards appearing during training.

### Metrics and Baselines

Our primary metric is **top-1 move accuracy**: the percentage of test positions where the model's argmax prediction matches the MCTS-derived label. A random baseline achieves approximately 14% (1 in 7 columns). The CNN achieved **70.07%** and the Transformer achieved **54.34%**, both representing substantial learned understanding of Connect-4 strategy.

| Model | Test Accuracy |
|---|---|
| Random Baseline | ~14% |
| Transformer (4-layer) | 54.34% |
| ResNet-20 (CNN) | **70.07%** |

### Training Dynamics

During CNN training, 20% of the training split is held out as an internal validation set. Two callbacks monitor validation loss:
* **EarlyStopping** (patience=5) halts training if val_loss doesn't improve for 5 consecutive epochs and restores weights from the best epoch.
* **ReduceLROnPlateau** (patience=3, factor=0.3) reduces the learning rate by 70% when val_loss plateaus.

The learning rate decayed from 0.001 → 0.0003 → 0.0001 → 0.0000625 over training, enabling progressively finer weight updates near convergence."""
    )

    # ── Training Dynamics Images ────────────────────────────────────────────
    self.content_panel.add_component(
      Label(text="CNN Training Dynamics and Generalization Performance (60 Epochs)",
            role="subheading", foreground="#FFD700")
    )
    self.content_panel.add_component(Spacer(height=8))
    self.content_panel.add_component(
      Image(source="_/theme/cnn_accuracy.png", height=320,
            display_mode="shrink_to_fit", horizontal_align="center")
    )
    self.content_panel.add_component(
      Label(text="Figure: CNN Training vs. Validation Accuracy over 60 Epochs",
            align="center", foreground="#888888", italic=True, font_size=12)
    )
    self.content_panel.add_component(Spacer(height=16))
    self.content_panel.add_component(
      Image(source="_/theme/cnn_loss.png", height=320,
            display_mode="shrink_to_fit", horizontal_align="center")
    )
    self.content_panel.add_component(
      Label(text="Figure: CNN Training vs. Validation Loss over 60 Epochs",
            align="center", foreground="#888888", italic=True, font_size=12)
    )
    self.content_panel.add_component(Spacer(height=12))
    self.content_panel.add_component(
      RichText(content="""The ResNet-20 model demonstrated **stable, consistent learning** across 60 epochs. Training accuracy improved steadily from approximately **42% in the first epoch** to a final **70.07% on the held-out test set**, reflecting genuine strategic learning rather than overfitting to surface patterns.

Validation accuracy closely tracked training accuracy throughout, with only a minor gap emerging in later epochs — a hallmark of well-regularised training. This tight alignment was achieved through three complementary mechanisms: **Dropout(0.5)** in the classification head, **L2 weight decay (1e-4)** on all convolutional kernels, and the **ReduceLROnPlateau** callback, which progressively reduced the learning rate from 0.001 → 0.0003 → 0.0001 → 0.0000625 as validation loss plateaued. This schedule allowed the model to make large updates early in training and increasingly fine-grained updates near convergence.

The loss curves mirror this behaviour: both training and validation loss decline smoothly, with no sign of the divergence that would indicate overfitting. **EarlyStopping** (patience=5) was active throughout but never triggered — the model continued improving through all 60 epochs, and the final weights represent the best generalising checkpoint. Together, these curves confirm that the CNN successfully distilled MCTS strategic knowledge into learned convolutional filters, reaching a test accuracy of **70.07%** — five times the random baseline of ~14%.""",
            foreground="#E0E0E0")
    )
    self.content_panel.add_component(Spacer(height=28))

    self.content_panel.add_component(
      Label(text="Transformer Training Dynamics: Accuracy Convergence and Generalization Performance Over 50 Epochs",
            role="subheading", foreground="#FFD700")
    )
    self.content_panel.add_component(Spacer(height=8))
    self.content_panel.add_component(
      Image(source="_/theme/transformer_accuracy.png", height=320,
            display_mode="shrink_to_fit", horizontal_align="center")
    )
    self.content_panel.add_component(
      Label(text="Figure: Transformer Training vs. Validation Accuracy over 50 Epochs",
            align="center", foreground="#888888", italic=True, font_size=12)
    )
    self.content_panel.add_component(Spacer(height=16))
    self.content_panel.add_component(
      Image(source="_/theme/transformer_loss.png", height=320,
            display_mode="shrink_to_fit", horizontal_align="center")
    )
    self.content_panel.add_component(
      Label(text="Figure: Transformer Training vs. Validation Loss over 50 Epochs",
            align="center", foreground="#888888", italic=True, font_size=12)
    )
    self.content_panel.add_component(Spacer(height=12))
    self.content_panel.add_component(
      RichText(content="""The Transformer model trained over 50 epochs, with accuracy rising from approximately **21% at epoch 1** to a final **54.34% on the test set** — a meaningful improvement over the random baseline, though substantially below the CNN's 70.07%.

A key observation is the **close alignment between training and validation accuracy** throughout all 50 epochs. Unlike the classic overfitting signature (training accuracy diverging upward while validation diverges downward), both curves rise in parallel and plateau together. This suggests the model is not memorising training samples — rather, it has reached the limit of what this architecture and dataset size can support. The plateau itself is architecturally informative: it reflects the Transformer's fundamental challenge on this task — without built-in spatial inductive biases, the model must learn board topology purely from data, and 574K samples are insufficient for it to fully converge on robust spatial attention patterns.

The loss curves reinforce this interpretation: validation loss tracks training loss closely and stabilises, with no divergence. The model generalises well within its capability range, but that ceiling is lower than the CNN's. These dynamics are consistent with a model that is **data-limited rather than overfit** — more training samples, particularly in the millions, would likely push the Transformer's accuracy higher and potentially close the gap with the CNN.""",
            foreground="#E0E0E0")
    )
    self.content_panel.add_component(Spacer(height=20))

    # ── Section 8 ──────────────────────────────────────────────────────────
    self.add_section(
      "Challenges and Lessons Learned",
      """### Data Generation Bugs

The initial dataset generation script contained several critical bugs. Board states were stored from both players' perspectives without canonicalisation, making the same position mean different things depending on whose turn it was—causing the networks to learn inconsistent patterns. We also mistakenly included `player_turn` as a feature (redundant with canonical representation), recorded positions after games were already won (creating impossible training samples), and performed horizontal flipping before fixing the perspective issue.

**Resolution:** We implemented proper canonical board transformation (always representing the board from the current player's perspective), removed the `player_turn` feature, added a critical check to stop recording after win detection, ensured augmentation happened after canonical transformation, and implemented quality scoring and agreement filtering.

### Transformer-Specific Challenges

The Transformer required a different input pipeline than the CNN, and we encountered issues with positional encoding where the model initially couldn't distinguish between board positions without explicit spatial information. Our first architecture (8 layers, 8 heads) mimicked NLP architectures but was too large for our dataset size, leading to severe overfitting where validation loss diverged from training loss after just 10 epochs.

We also faced severe serialisation issues. Custom layers (`PositionalIndex`, `ClassTokenIndex`) caused deserialisation errors because Keras stored only layer class names as JSON strings rather than full definitions. We resolved this by retraining with the optimised 4-layer architecture and saving directly as `.keras` format (which embeds full layer code), properly registering custom layers, and pinning TensorFlow to 2.19.0 and Python to 3.11.

### Key Takeaways

* **Inductive biases matter:** CNNs' built-in spatial locality is a huge advantage for grid-based games. Transformers' flexibility requires much more data to compensate.
* **Data quality > quantity:** Canonical representation, deduplication, and agreement filtering were more impactful than simply generating more games.
* **MCTS provides strong supervision:** 500 iterations per position generates expert-level labels that both architectures could learn from, though with different success rates."""
    )

    # ── Section 9 ──────────────────────────────────────────────────────────
    self.add_section(
      "Future Work",
      """Several directions could improve performance:

* **CNN — Value Head:** Adding value head prediction (win/loss probability) alongside policy could improve move selection in ambiguous positions.
* **Transformer — Spatial Structure:** Incorporating explicit spatial structure—perhaps through 2D positional encodings or a Vision Transformer (ViT) style patch embedding—could bridge the architectural gap.
* **Dataset Expansion:** Scaling to 5–10 million positions would particularly benefit the Transformer.
* **Ensemble:** Combining both architectures could leverage CNN's tactical precision and Transformer's global awareness."""
    )

  def add_section(self, title, body):
    self.content_panel.add_component(
      Label(text=title, role="headline", foreground="#FFD700")
    )
    self.content_panel.add_component(
      RichText(content=body, foreground="#E0E0E0")
    )
    self.content_panel.add_component(Spacer(height=20))
