from datetime import datetime

from textual import events, on
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal
from textual.widgets import Button, Log, ContentSwitcher, Static

from config import Config
from configWidget import ConfigWidget
from tor import Tor
from singbox import SingBox


class Morok(App):
    CSS = '''
        #menu_bar {
            width: auto;
            margin-right: 1;
        }

        #menu_main {
            content-align: center middle;
            align: center middle;
        }
    '''

    def __init__(self):
        super().__init__()

        self.config = Config()
        self.tor = Tor(self.config)
        self.singbox = SingBox(self.config)

        self.active = False

        self.config_widget = ConfigWidget(self.config)

    def compose(self) -> ComposeResult:
        with Horizontal():
            with Container(id='menu_bar'):
                yield Button("MAIN", id='menu_main')
                yield Button("SETTINGS", id='menu_settings')
                yield Button("TOR LOG", id='menu_tor_log')
                yield Button("SING LOG", id='menu_singbox_log')

            with ContentSwitcher(initial='menu_main'):
                with Container(id='menu_main'):
                    yield Button("ON", id='main_activation', variant='success')
                with Container(id='menu_settings'):
                    yield self.config_widget
                with Container(id='menu_tor_log'):
                    yield Log(id='tor_log')
                with Container(id='menu_singbox_log'):
                    yield Log(id='singbox_log')

    def on_ready(self):
        self.update()
        self.set_interval(1, self.update)

    def update(self):
        if self.tor.active:
            self.query_one('#tor_log').write(self.tor.get_stdout())
        if self.singbox.active:
            self.query_one('#singbox_log').write(self.singbox.get_stdout())

    @on(Button.Pressed, "#menu_main,#menu_settings,#menu_tor_log,#menu_singbox_log")
    def switch_menu(self, event):
        self.query_one(ContentSwitcher).current = event.button.id

    @on(Button.Pressed, "#main_activation")
    def button_pressed(self):
        if not self.active:
            self.query_one('#main_activation').variant = 'error'
            self.query_one('#main_activation').label = 'OFF'
            self.active = True
            self.tor.start()
            self.singbox.start()
        else:
            self.query_one('#main_activation').variant = 'success'
            self.query_one('#main_activation').label = 'ON'
            self.active = False
            self.tor.stop()
            self.singbox.stop()


if __name__ == "__main__":
    app = Morok()
    try:
        app.run()
    except Exception as e:
        print(f'App terminated with exception: {e}')

    if app.tor.active:
        app.tor.stop()
    if app.singbox.active:
        app.singbox.stop()
