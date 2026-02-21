from ._anvil_designer import LoginTemplate
import anvil.server
import anvil
import anvil.users
from anvil import alert, open_form

class Login(LoginTemplate):

  def __init__(self, **properties):
    self.init_components(**properties)

    # Disable the login button until fields are filled
    self.login.enabled = False

    # Set up event handlers for field validation
    self.email.set_event_handler('change', self.toggle_login_button)
    self.password.set_event_handler('change', self.toggle_login_button)

  def toggle_login_button(self, **event_args):
    """Enable login button only when both fields have content."""
    if self.email.text and self.password.text:
      self.login.enabled = True
    else:
      self.login.enabled = False

  @anvil.handle("login", "click")
  def login_button_click(self, **event_args):
    try:
      anvil.users.login_with_email(
        self.email.text,
        self.password.text
      )
      open_form('Main')

    except anvil.users.AuthenticationFailed:
      alert("Login failed: Incorrect email or password")
