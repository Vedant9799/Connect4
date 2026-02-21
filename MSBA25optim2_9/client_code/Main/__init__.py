from ._anvil_designer import MainTemplate
from anvil import *
import anvil.server
import anvil.users

from ..Article import Article
from ..Game import Game
from ..Overview import Overview
from ..Analysis import Analysis

class Main(MainTemplate):

  def __init__(self, **properties):
    self.init_components(**properties)

    # Block access if not logged in
    if not anvil.users.get_user():
      open_form('Login')
      return

    # Load default page after login
    self.set_active(self.overview)
    self.load_page(Overview())

  def load_page(self, page):
    self.content_panel.clear()
    self.content_panel.add_component(page)

  # -------- Sidebar navigation --------

  @handle("overview", "click")
  def overview_click(self, **event_args):
    self.set_active(self.overview)
    self.load_page(Overview())

  @handle("article", "click")
  def article_click(self, **event_args):
    self.set_active(self.article)
    self.load_page(Article())

  @handle("analysis", "click")
  def analysis_click(self, **event_args):
    self.set_active(self.analysis)
    self.load_page(Analysis())

  @handle("game", "click")
  def game_click(self, **event_args):
    self.set_active(self.game)
    self.load_page(Game())

  @handle("logout", "click")
  def logout_click(self, **event_args):
    anvil.users.logout()
    open_form('Login')

  def set_active(self, active_button):
    for btn in [self.overview, self.article, self.analysis, self.game, self.logout]:
      btn.role = "outlined-button"
    active_button.role = "filled-button"
