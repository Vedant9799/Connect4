from ._anvil_designer import AnalysisTemplate
from anvil import *
import anvil.server
import anvil.users

class Analysis(AnalysisTemplate):

  def __init__(self, **properties):
    self.init_components(**properties)
    self.build_page()

  def build_page(self):
    self.content_panel.add_component(
      Label(text="EXAMPLES & ANALYSIS", role="display", align="center",
            foreground="#FFD700")
    )
    self.content_panel.add_component(
      Label(text="Board Examples & Model Analysis",
            role="headline", align="center", foreground="#E0E0E0")
    )
    self.content_panel.add_component(
      Label(text="Visual Evidence of CNN and Transformer Behavior on Connect-4 Positions",
            align="center", foreground="#AAAAAA", italic=True)
    )
    self.content_panel.add_component(Spacer(height=24))

    # ── CNN Section ────────────────────────────────────────────────────────
    self.content_panel.add_component(
      Label(text="CNN Model: Game Scenario Analysis", role="headline",
            foreground="#FFD700")
    )
    self.content_panel.add_component(
      RichText(
        content="""The following examples demonstrate the CNN's (ResNet-20) performance across different game scenarios. The CNN achieved **70.07% test accuracy**, excelling at tactical pattern recognition while showing limitations in long-term strategic planning.""",
        foreground="#E0E0E0"
      )
    )
    self.content_panel.add_component(Spacer(height=12))

    # CNN Scenario 1
    self.add_scenario(
      "Scenario 1: Model Wins — Tactical Dominance",
      "Game Outcome: MODEL WINS (32 moves) — Diagonal four-in-a-row",
      "_/theme/cnn_scenario1.png",
      "Figure 1: CNN executes a winning diagonal strategy",
      """The model secured a convincing victory by executing its core strength: tactical pattern recognition and immediate threat creation. Early in the game, the model prioritized control of the middle columns, which statistically provide more winning combinations in Connect Four. By occupying columns 3, 4, and 5, it maximized both horizontal and diagonal possibilities. Around the midgame phase, the model constructed a multi-threat configuration: a developing diagonal alignment, horizontal pressure across the center row, and vertical stacking potential in an adjacent column. This created a forced situation in which the human player could not block all emerging threats simultaneously.

Technically, this reflects CNN's strength as a policy network trained on MCTS-generated data. The model has learned to strongly activate recognizable tactical motifs, especially diagonal build-ups supported from below. Once the board state matched familiar high-value patterns from training, the probability distribution over moves became sharply peaked toward the winning continuation. This game illustrates that the model performs exceptionally well in positions involving short tactical sequences (2–3 move combinations) and clear structural advantages, effectively capitalizing on even minor defensive inaccuracies."""
    )

    # CNN Scenario 2
    self.add_scenario(
      "Scenario 2: Model Loses — Diagonal Blindspot Exploited",
      "Game Outcome: HUMAN WINS (35 moves) — Diagonal four-in-a-row",
      "_/theme/cnn_scenario2.png",
      "Figure 2: Human exploits CNN's diagonal blindspot",
      """The model lost this game due to a critical failure in diagonal threat recognition combined with priority misjudgment. The human built a subtle diagonal pattern (columns 1-2-3-4 diagonally) that wasn't three-in-a-row until very late in the game. Around moves 28–30, the model focused on developing its own horizontal threat in row 3 instead of blocking the opponent's developing diagonal, which proved fatal.

This loss exposes three fundamental weaknesses:

**(1) Diagonal pattern blindness** — CNN's convolutional filters detect horizontal and vertical patterns more easily than diagonals.

**(2) Incomplete threat recognition** — the model reacts to immediate three-in-a-row threats but misses two separated pieces that could become dangerous.

**(3) Shallow lookahead** — the model saw its own 1-move threat but failed to calculate the opponent's 2–3 move winning sequence.

The model should have played a preventive move in column 2 to disrupt the diagonal before it became unstoppable, demonstrating that tactical pattern recognition without strategic foresight has clear limitations."""
    )

    # CNN Scenario 3
    self.add_scenario(
      "Scenario 3: Draw — Defensive Strength, Offensive Caution",
      "Game Outcome: DRAW (42 moves)",
      "_/theme/cnn_scenario3.png",
      "Figure 3: Draw resulting from conservative play style",
      """The model demonstrated excellent defensive capabilities throughout this game, successfully blocking all of the human's immediate threats and maintaining solid central control. However, the draw resulted from the model's overly conservative playing style—it consistently chose safe, reactive moves over aggressive, forcing sequences.

Around moves 20–28, the model had opportunities to create double threats (forks) that could have pressured the opponent into mistakes, but instead played defensively, responding to threats rather than creating its own. This reveals a key characteristic of supervised learning from MCTS data: the model excels at "not losing" through pattern recognition of dangerous positions but struggles with proactive winning strategies in balanced positions. The CNN essentially played to survive rather than to win, which is effective against aggressive opponents but leads to draws when both players are solid."""
    )

    # CNN Overall
    self.add_section(
      "CNN Overall Assessment",
      """**Strengths:** The CNN excels at defensive blocking, immediate threat recognition, creating tactical forks, and exploiting opponent errors. It reliably handles positions requiring 2–3 move calculation and dominates through central control.

**Weaknesses:** The model struggles with diagonal threat recognition, deep calculation (4+ moves), proactive winning strategies in balanced positions, and strategic sacrifices. It plays reactively rather than constructing long-term plans.

**Skill Level:** Defeats ~70% of casual players but struggles against experienced players who understand positional concepts. Estimated playing strength: intermediate club player.

**Playing Style:** Pattern recognition expert with tactical reliability but limited strategic vision — plays like a solid intermediate human who knows all the tactics but lacks creative strategic thinking."""
    )

    self.content_panel.add_component(Spacer(height=24))

    # ── Transformer Section ────────────────────────────────────────────────
    self.content_panel.add_component(
      Label(text="Transformer Model: Game Scenario Analysis", role="headline",
            foreground="#FFD700")
    )
    self.content_panel.add_component(
      RichText(
        content="""The following examples demonstrate the Transformer's performance across three game scenarios. The Transformer achieved **54.34% test accuracy** and showed a mix of global pattern recognition, defensive competence, and tactical limitations.""",
        foreground="#E0E0E0"
      )
    )
    self.content_panel.add_component(Spacer(height=12))

    # Transformer Scenario 1
    self.add_scenario(
      "Scenario 1: Transformer Wins — Global Pattern Recognition Success",
      "Game Outcome: TRANSFORMER WINS (33 moves) — Diagonal four-in-a-row (Yellow)",
      "_/theme/transformer_scenario1.png",
      "Figure 4: Transformer constructs a winning diagonal across widely separated columns",
      """The Transformer secured victory through precisely the strength its architecture provides: recognising global board patterns and constructing a winning diagonal that required coordinating pieces across widely separated columns. The winning diagonal spans columns 2, 3, 4, and 5 (ascending from row 3 to row 0), marked by the green line. What makes this win impressive is that the diagonal pieces weren't placed consecutively — they were interspersed with other moves, suggesting the Transformer maintained awareness of the developing pattern over multiple turns while simultaneously handling the human's threats.

Around moves 20–28, the model created pieces that don't look connected but form a winning pattern when viewed holistically. This is exactly where attention mechanisms excel: the self-attention layers could simultaneously track the pieces at columns 2, 3, and 4 while also monitoring the human's horizontal threats in rows 4–5. This win showcases the model's strategic depth — it wasn't just reacting to immediate threats but actively constructing a long-term winning plan across separated board regions."""
    )

    # Transformer Scenario 2
    self.add_scenario(
      "Scenario 2: Human Wins — Transformer's Diagonal Blindspot",
      "Game Outcome: HUMAN WINS (26 moves) — Diagonal four-in-a-row (Red)",
      "_/theme/transformer_scenario2.png",
      "Figure 5: Human constructs a diagonal from column 3 to column 6 that the Transformer fails to block",
      """The Transformer lost this game to the same weakness that plagued the CNN: incomplete diagonal threat recognition. The human (Red) constructed a diagonal winning pattern from column 3 (row 3) ascending through columns 4, 5, and 6 (row 0), marked by the green winning line. Despite the Transformer's theoretically superior global attention mechanism — which should detect long-range patterns better than CNNs — it failed to prioritise blocking this developing diagonal until move 26, when it was too late.

The model appears to have focused on central control and horizontal threats in rows 3–4, missing that the human's scattered diagonal pieces (moves 7, 19, 21) were building toward a coordinated attack. This reveals a critical insight: while the Transformer's attention mechanism can "see" all board positions simultaneously, it doesn't inherently understand which patterns are dangerous versus benign. The model likely attended to many positions equally rather than giving urgent priority to the emerging diagonal, demonstrating that global awareness without proper threat weighting still leads to tactical failures. The Transformer should have played defensively in column 3 or 5 around moves 18–20 to disrupt the diagonal before it became unstoppable."""
    )

    # Transformer Scenario 3
    self.add_scenario(
      "Scenario 3: Draw — Strategic Stalemate and Positional Understanding",
      "Game Outcome: DRAW (42 moves) — Board completely filled",
      "_/theme/transformer_scenario3.png",
      "Figure 6: Transformer navigates a fully filled board, blocking all threats for a perfect draw",
      """This draw represents the Transformer at its best: solid positional play with excellent defensive awareness. The completely filled board with no winner indicates that both players successfully blocked each other's threats throughout the entire game. The Transformer's draw demonstrates more sophisticated strategic understanding — the model maintained balanced control across multiple columns rather than over-committing to any single area, and the final board shows a relatively even distribution of pieces across all seven columns.

However, the draw also reveals the Transformer's fundamental limitation shared with the CNN: in ambiguous, balanced positions, the model defaults to safe, defensive moves rather than creating forcing sequences that pressure the opponent into mistakes. Around moves 30–38, when the board was filling up, the Transformer had opportunities to create complex multi-threat positions but instead played conservatively to ensure no immediate losses. This "play not to lose" mentality stems from the training data — MCTS favours moves that maximise win probability, which in balanced positions means minimising risk rather than forcing tactical complications. The Transformer's superior positional understanding kept it from making game-losing errors, but also prevented it from finding the creative winning attempts that could have broken the deadlock."""
    )

    # Transformer Overall
    self.add_section(
      "Transformer Overall Assessment",
      """**Strengths:** The Transformer demonstrates reasonable global pattern awareness and maintains balanced positional structures, particularly in the opening phase. Its attention mechanism allows it to consider relationships across the board rather than focusing only on local spatial patterns. It tends to play stable, structurally safe moves and avoids immediate blunders in simple tactical situations.

**Weaknesses:** In practice, the Transformer underperforms compared to the CNN. Despite its more sophisticated architecture, it achieved only 54.34% test accuracy and a lower practical win rate. It struggles with diagonal threat detection and often fails to convert advantageous positions into wins. The model also plays overly conservatively, prioritising positional safety over forcing tactical sequences.

**Skill Level:** The Transformer plays at an intermediate level but does not surpass the CNN in strength. While it produces stable moves, it lacks the tactical sharpness required to consistently defeat stronger opponents.

**Playing Style:** The Transformer behaves like a cautious positional player. It values board balance and structure but lacks decisive tactical aggression. Compared to the CNN, it appears less confident in sharp positions and struggles more in dynamic midgame scenarios."""
    )

    self.content_panel.add_component(Spacer(height=24))

    # ── Comparison Table ───────────────────────────────────────────────────
    self.add_section(
      "CNN vs Transformer: Pattern Comparison",
      """The following table summarises the systematic differences observed between the two architectures across multiple game scenarios.

| Dimension | CNN (ResNet-20) | Transformer |
|---|---|---|
| Test Accuracy | **70.07%** | 54.34% |
| Horizontal Threats | Strong detection | Moderate detection |
| Vertical Threats | Moderate detection | Weak — ignores stacking |
| Diagonal Threats | Weak — blindspot for developing patterns | Very weak |
| Centre Bias | Appropriate — contextual | Excessive — overrides situational awareness |
| Edge Play | Uses when appropriate | Rarely chooses (31–40% accuracy) |
| Against Stacking | Adapts — switches columns | Fails — won't choose empty columns |
| Playing Style | Defensive, reactive, punishes errors | Cautious, positional, lacks tactical aggression |"""
    )

    # ── Ambiguity & Long-Term Strategy ─────────────────────────────────────
    self.add_section(
      "Ambiguity & Long-Term Strategy Discussion",
      """### Label Noise: Multiple Good Moves

A fundamental challenge in training Connect-4 AI is that many positions have multiple valid best moves. MCTS with 500 iterations produces a single label per position, but often 2–3 columns might be equivalently strong. Our agreement filtering (requiring 65% consensus) addresses this partially, but positions with true strategic ambiguity still receive somewhat arbitrary labels.

This ambiguity explains part of the accuracy ceiling: a model achieving 100% match with MCTS labels wouldn't necessarily be "perfect" — it would simply be replicating one of several valid strategies. The 70% CNN accuracy (and 54% Transformer accuracy) should be interpreted in this light: significant portions of the "errors" may be strategically reasonable alternative moves rather than true mistakes.

### Lookahead Limitations

Both architectures are fundamentally reactive pattern matchers rather than strategic planners. They classify positions based on features learned from training data but don't simulate future moves. The CNN's diagonal blindspot (Scenario 2) demonstrates this clearly: the model couldn't "see" that the opponent's disconnected pieces would connect in 2–3 moves because it wasn't calculating that sequence — it was pattern matching against known threats.

True strategic depth would require either explicit lookahead (as in traditional minimax algorithms) or significantly more training data representing the consequences of early-game decisions. Neither model achieves this, which is why both can be defeated by opponents who play "unusual" but strategically sound sequences not well-represented in training.

### Architectural Implications

The CNN's superior performance (70% vs 54%) stems from its inductive bias: convolutional filters naturally detect local patterns, and Connect-4 is fundamentally about local alignments of 4 pieces. The Transformer's global attention is theoretically more flexible but requires far more data to discover what CNNs get "for free" through their architecture.

For board game AI specifically, this suggests that hybrid approaches — using CNN-style local pattern extraction combined with attention-based global reasoning — might outperform either architecture alone. Future work could explore Vision Transformer (ViT) style patch embeddings or convolutional attention mechanisms.

### Practical Implications for Deployment

For practical deployment, the CNN is clearly the better choice: it's faster, more robust to adversarial play patterns, and degrades more gracefully against unusual positions. The Transformer's weaknesses — diagonal blindspots, conservative play, and edge incompetence — make it less reliable against players who understand positional concepts.

The CNN's main vulnerability — diagonal blindspots — requires more sophisticated play to exploit and appears less frequently in casual games. For a deployed game AI, the CNN offers a better balance of challenge and robustness."""
    )

    # ── Beyond Supervised Learning ─────────────────────────────────────────
    self.add_section(
      "Beyond Supervised Learning: The Path Forward",
      """Our project highlights both the strengths and limitations of supervised learning for game AI. By training on over 500,000 MCTS-generated positions, we developed models that achieve competitive intermediate-level play without explicitly encoding game rules or strategies. The networks learned to recognise tactical patterns such as forks, diagonal threats, and winning configurations purely from statistical regularities in the data. However, supervised learning remains fundamentally limited by the strength of its training signal. Since the models imitate MCTS decisions, they cannot exceed the quality of the search used to generate the dataset. To reach expert or superhuman levels, future work should incorporate reinforcement learning through self-play, enabling the model to refine its strategy beyond imitation and discover stronger policies autonomously.

For Connect 4, the next steps would be:

**1. Reinforcement Learning via Self-Play:** Let the model play against itself millions of times, rewarding wins and punishing losses. This would encourage strategic creativity and risk-taking that supervised learning suppresses.

**2. Hybrid Systems:** Combine neural network evaluation with explicit search algorithms like minimax or MCTS. The neural network provides position evaluation, while search provides tactical calculation depth.

**3. Curriculum Learning:** Train on progressively difficult positions rather than uniform random sampling. Start with endgames (easier to solve), then mid-games, then openings.

**4. Explicit Temporal Modeling:** Add recurrent layers (LSTM/GRU) or temporal attention to track how positions evolve over move sequences, enabling tempo and parity understanding."""
    )

    # ── Conclusion ─────────────────────────────────────────────────────────
    self.add_section(
      "Conclusion",
      """Our Connect 4 AI project successfully demonstrates that modern neural networks can learn complex strategic games through pattern recognition alone, achieving competent intermediate-level play that defeats most casual players. The CNN provides reliable tactical execution with fast inference, while the Transformer offers superior positional understanding at higher computational cost. Both models share the same fundamental limitation: they excel at pattern matching and tactical calculation within their training distribution but struggle with strategic creativity, deep calculation, and abstract temporal concepts.

The journey from data generation through MCTS, to model training, to cloud deployment represents the complete modern machine learning pipeline. While our models may not achieve grandmaster-level play, they successfully bridge the gap between academic AI research and practical user-facing applications, making sophisticated neural networks accessible through a simple web interface. In that sense, the project achieves its true goal: demonstrating how deep learning transforms abstract training data into intelligent interactive systems."""
    )

  # ── Helpers ───────────────────────────────────────────────────────────────

  def add_scenario(self, title, outcome, image_url, caption, analysis):
    """Scenario block with an embedded board screenshot."""
    self.content_panel.add_component(
      Label(text=title, role="subheading", foreground="#FFD700")
    )
    self.content_panel.add_component(
      Label(text=outcome, foreground="#AAAAAA", italic=True)
    )
    self.content_panel.add_component(Spacer(height=8))
    self.content_panel.add_component(
      Image(source=image_url, height=320, display_mode="shrink_to_fit",
            horizontal_align="center")
    )
    self.content_panel.add_component(
      Label(text=caption, align="center", foreground="#888888",
            italic=True, font_size=12)
    )
    self.content_panel.add_component(Spacer(height=10))
    self.content_panel.add_component(
      RichText(content=analysis, foreground="#E0E0E0")
    )
    self.content_panel.add_component(Spacer(height=24))

  def add_section(self, title, body):
    self.content_panel.add_component(
      Label(text=title, role="headline", foreground="#FFD700")
    )
    self.content_panel.add_component(
      RichText(content=body, foreground="#E0E0E0")
    )
    self.content_panel.add_component(Spacer(height=20))
