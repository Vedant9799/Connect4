from ._anvil_designer import OverviewTemplate
from anvil import *
import anvil.server
import anvil.users

class Overview(OverviewTemplate):

  def __init__(self, **properties):
    self.init_components(**properties)
    self.build_page()

  def build_page(self):
    self.content_panel.add_component(
      Label(text="OVERVIEW", role="display", align="center",
            foreground="#FFD700")
    )
    self.content_panel.add_component(Spacer(height=16))

    self.add_section(
      "Building an AI to Master Connect 4: A Deep Learning Journey",
      """## Introduction

Welcome to our Connect 4 AI project! In this article, we'll take you through our journey of training neural networks to play Connect 4 at a competitive level. We built two distinct architectures - a Convolutional Neural Network (CNN) and a Transformer - and deployed them on a scalable cloud infrastructure. This project demonstrates the full stack of modern AI development: from data generation to model training, from dockerization to cloud deployment."""
    )

    self.add_section(
      "How to Play Connect Four",
      """Connect Four is a two-player strategy game played on a 6×7 grid. In our implementation, the human player competes against an AI model (CNN or Transformer).

### Objective

The goal is to be the first player to connect four of your pieces in a row. A winning sequence can be:

* Horizontal
* Vertical
* Diagonal (both directions)

### Gameplay Rules

1. The game begins with an empty 6×7 board.
2. Players take turns selecting a column (0–6).
3. When a column is selected, the piece automatically drops to the lowest available row in that column.
4. The human player and the AI use different colored discs.
5. The game ends when:
   * A player forms four connected pieces, or
   * The board is completely filled (draw).

### Playing Against the AI

* Select your move by clicking a column.
* The AI responds automatically after your move.
* The AI's move is generated using either the CNN or Transformer model, depending on the selected configuration.

### Winning and Draw Conditions

* If four consecutive pieces are aligned, the game declares a winner.
* If all 42 positions are filled without a four-in-a-row, the game ends in a draw."""
    )

    self.add_section(
      "The Challenge: Teaching AI to Play Connect 4",
      """Connect 4 is a solved game, meaning there exists a perfect strategy. However, discovering this strategy through brute force is computationally expensive. Instead, we took inspiration from DeepMind's AlphaGo project and used Monte Carlo Tree Search (MCTS) to generate training data. Our goal was to train neural networks that could learn to play Connect 4 by imitating MCTS's strategic decisions."""
    )

    self.add_section(
      "Why Two Architectures?",
      """We chose to build both a CNN and a Transformer to compare two fundamentally different approaches:

* **CNNs** excel at detecting spatial patterns and local features, making them ideal for grid-based games
* **Transformers** use attention mechanisms to capture global relationships across the entire board"""
    )

    self.add_section(
      "AWS Integration",
      """To deploy our Connect 4 AI models, we integrated an AWS backend with our Anvil frontend using Anvil Uplink. On the backend, we hosted:

* Our trained model files (`resnet20_final_updated.h5` and `best_transformer.keras`)
* A Python server script (`anvil_test.py`) responsible for loading the models and handling inference requests
* A `requirements.txt` file defining all Python dependencies (TensorFlow, NumPy, Anvil Uplink, etc.)
* A `Dockerfile` to containerize the application for consistent deployment

The server script loads the models into memory at startup, converts the incoming 6x7 board into the required `(6,7,2)` tensor format, applies canonical board logic, masks invalid moves, and returns the predicted column. We connected the frontend to AWS using Anvil Uplink, which establishes a persistent Python-to-Python connection without needing REST APIs or open ports."""
    )

    self.add_section(
      "Challenges Faced",
      """During deployment, we faced several challenges:

**1. TensorFlow / Keras version mismatches** due to Python 3.12 incompatibilities. We resolved this by aligning TensorFlow, Keras, and NumPy versions and updating our `requirements.txt` to stable, compatible releases.

**2. Custom layer deserialization errors** when loading the transformer model. This was fixed by properly registering custom classes and ensuring consistent model loading formats.

**3. Memory constraints** on the initial 1 GB AWS Lightsail instance when loading TensorFlow and both models simultaneously. To solve this, we upgraded the instance to a higher RAM configuration (1 GB RAM, 2 vCPUs, 40 GB SSD), ensuring stable model loading and inference performance.

These adjustments allowed us to achieve a reliable, continuously running AI backend integrated seamlessly with our web interface."""
    )

  def add_section(self, title, body):
    self.content_panel.add_component(
      Label(text=title, role="headline", foreground="#FFD700")
    )
    self.content_panel.add_component(
      RichText(content=body, foreground="#E0E0E0")
    )
    self.content_panel.add_component(Spacer(height=20))
