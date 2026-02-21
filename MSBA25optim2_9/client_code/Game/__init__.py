from ._anvil_designer import GameTemplate
from anvil import *
import anvil.server
import time

class Game(GameTemplate):

  def __init__(self, **properties):
    self.init_components(**properties)

    # --- 1. Dynamic Checkbox ---
    self.show_numbers_box = CheckBox(text="Show move order", checked=False,
                                     font_size=14, align="center",
                                     foreground="#E0E0E0")
    self.show_numbers_box.set_event_handler('change', self.toggle_numbers)
    self.column_panel_1.add_component(self.show_numbers_box, index=1)

    # --- 2. Dropdown Configuration ---
    self.color_drop.items = [("Red", 1), ("Yellow", 2)]
    self.color_drop.selected_value = 1
    self.color_drop.visible = True

    self.model_drop.items = [("CNN", "cnn"), ("Transformer", "transformer")]
    self.model_drop.selected_value = "cnn"

    self.player_drop.items = [("Me", "me"), ("Model", "model")]
    self.player_drop.selected_value = "me"

    # --- 3. Game State Initialization ---
    self.rows = 6
    self.cols = 7
    self.buttons = []
    self.arrow_icons = []
    self.board = []
    self.move_count = 0

    # Define Identity Values (Fixed)
    self.MODEL_VAL = 1
    self.USER_VAL = -1

    # --- 4. Bind Events ---
    self.color_drop.set_event_handler('change', self.reset_game)
    self.model_drop.set_event_handler('change', self.reset_game)
    self.player_drop.set_event_handler('change', self.reset_game)

    self.reset_game()

  def create_board(self):
    self.board_panel.clear()
    self.buttons = []
    temp_buttons = [[None for _ in range(self.cols)] for _ in range(self.rows)]
    self.arrow_icons = []
    self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

    board_container = FlowPanel(align="center")
    board_container.role = "game-board"
    board_container.background = "#0D47A1"
    board_container.width = "580px"

    self.board_panel.add_component(board_container)

    for c in range(self.cols):
      col_panel = LinearPanel(role="board-column")
      col_panel.spacing_above = "none"
      col_panel.spacing_below = "none"
      board_container.add_component(col_panel)

      # Buttons
      for r in range(self.rows):
        btn = Button(text="", background="#1A0A3E", width="60px")
        btn.tag.col = c
        btn.tag.row = r
        btn.role = "slot"
        btn.set_event_handler('click', self.column_clicked)

        col_panel.add_component(btn)
        temp_buttons[r][c] = btn

    self.buttons = temp_buttons

  def reset_game(self, **event_args):
    """
    Resets game.
    Internal Board: Model=1, User=-1.
    Visuals: Determined by color_drop.
    """
    self.game_over = False
    self.move_count = 0

    # 1. Determine Visual Colors based on User Choice
    user_choice = self.color_drop.selected_value
    if user_choice == 1:
      self.user_color_hex = "#FF1744" # Red
      self.model_color_hex = "#FFEA00" # Yellow
    else:
      self.user_color_hex = "#FFEA00" # Yellow
      self.model_color_hex = "#FF1744" # Red

    # 2. Determine Turn (Who starts?)
    starter = self.player_drop.selected_value
    if starter == "model":
      self.turn_id = self.MODEL_VAL
    else:
      self.turn_id = self.USER_VAL

    # UI Reset
    self.restart_btn.text = "Restart Game"
    self.restart_btn.role = "game-control-btn"
    self.create_board()
    self.update_status()

    # Trigger AI if it starts
    if self.turn_id == self.MODEL_VAL:
      self.computer_move()

  def toggle_numbers(self, **event_args):
    show_num = self.show_numbers_box.checked
    for r in range(self.rows):
      for c in range(self.cols):
        val = self.board[r][c]
        btn = self.buttons[r][c]
        if val != 0:
          if show_num and hasattr(btn.tag, 'move_num'):
            btn.text = str(btn.tag.move_num)
            btn.foreground = "white"
          else:
            btn.text = ""

  def animate_drop(self, target_row, col, color_hex):
    for r in range(target_row):
      btn = self.buttons[r][col]
      original_bg = btn.background
      btn.background = color_hex
      time.sleep(0.05)
      btn.background = original_bg

  def make_move(self, row, col):
    self.move_count += 1

    # 1. Update Internal Board with Identity (1 or -1)
    self.board[row][col] = self.turn_id

    # 2. Determine Visual Color based on Identity
    if self.turn_id == self.MODEL_VAL:
      color_hex = self.model_color_hex
    else:
      color_hex = self.user_color_hex

    # Animation & Set Piece
    self.animate_drop(row, col, color_hex)
    btn = self.buttons[row][col]
    btn.background = color_hex
    btn.tag.move_num = self.move_count

    if self.show_numbers_box.checked:
      btn.text = str(self.move_count)
      btn.foreground = "black"

    # Check Win
    if self.check_win(row, col):
      self.game_over = True
      if self.turn_id == self.MODEL_VAL:
        self.status_label.text = "YOU LOSE!"
        self.status_label.foreground = "#FF1744"
        alert("Game Over: The model beat you!", title="You Lose")
      else:
        self.status_label.text = "YOU WIN!"
        self.status_label.foreground = "#00E676"
        alert("Congratulations! You beat the model!", title="Winner!")
      self.restart_btn.text = "Play Again?"
      return

    # Check Draw
    if self.check_draw():
      self.game_over = True
      self.status_label.text = "DRAW!"
      self.status_label.foreground = "#FFD700"
      self.restart_btn.text = "Play Again?"
      return

    # Switch Turn
    self.turn_id *= -1
    self.update_status()

    # Trigger AI
    if self.turn_id == self.MODEL_VAL:
      time.sleep(0.2)
      self.computer_move()

  def column_clicked(self, **event_args):
    if self.game_over: return
    if self.turn_id == self.MODEL_VAL:
      Notification("It's the Computer's turn!").show()
      return

    clicked_col = event_args['sender'].tag.col
    for r in range(self.rows - 1, -1, -1):
      if self.board[r][clicked_col] == 0:
        self.make_move(r, clicked_col)
        return
    Notification("Column is full!").show()

  def update_status(self):
    if self.turn_id == self.MODEL_VAL:
      who = "Model's"
      self.status_label.foreground = "#FF6B35"
    else:
      who = "Your"
      self.status_label.foreground = "#00E5FF"
    self.status_label.text = f"Current Turn: {who}"

  def check_draw(self):
    for r in range(self.rows):
      for c in range(self.cols):
        if self.board[r][c] == 0: return False
    return True

  def check_win(self, r, c):
    player_val = self.board[r][c]

    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in directions:
      count = 1
      for direction in [1, -1]:
        for i in range(1, 4):
          nr, nc = r + (dr * i * direction), c + (dc * i * direction)
          if 0 <= nr < self.rows and 0 <= nc < self.cols and self.board[nr][nc] == player_val:
            count += 1
          else:
            break
      if count >= 4:
        return True
    return False

  def computer_move(self):
    import random
    selected_model = self.model_drop.selected_value
    ai_col = None

    try:
      if selected_model in ["cnn", "transformer"]:
        Notification(f"Contacting AWS ({selected_model})...").show()
        ai_col = anvil.server.call('get_model_move', selected_model, self.board)
    except Exception as e:
      print(f"Server Call Failed: {e}")
      Notification("Server Error. Using Random Move.").show()

    if ai_col is None:
      valid_cols = [c for c in range(self.cols) if self.board[0][c] == 0]
      if valid_cols:
        ai_col = random.choice(valid_cols)

    if ai_col is not None:
      for r in range(self.rows - 1, -1, -1):
        if self.board[r][ai_col] == 0:
          self.make_move(r, ai_col)
          return
