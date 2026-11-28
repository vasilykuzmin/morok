import sys
from textual import on
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Input, Label, Button
from textual.containers import Container, Horizontal, Middle, VerticalScroll
from copy import deepcopy


class NamedValueParameter(Widget):
    DEFAULT_CSS = '''
        NamedValueParameter {
            layout: horizontal;
            height: auto;
        }

        NamedValueParameter Label {
            content-align-vertical: middle;
            height: 3;
            width: 1fr;
        }

        NamedValueParameter Input {
            width: 1fr;
        }
    '''

    def __init__(self, name, description, _default, value=None, input_type='text'):
        self._name = name
        self._description = description
        self._default = _default
        if value is None:
            self._value = self._default
        else:
            self._value = value
        self._input_type = input_type

        super().__init__()
    
    def compose(self):
        yield Label(self._description)
        yield Input(placeholder=str(self._value), type=self._input_type)


class ListParameter(Widget):
    def __init__(self, name, description, values):
        self._name = name
        self._description = description
        self._values = values

        super().__init__()
    
    def compose(self):
        yield Label(self._description)
        yield from self._values


class RepeatedParameter(Widget):
    def __init__(self, name, description, new_value_builder):
        super().__init__()
        self._name = name
        self._description = description
        self._new_value_builder = new_value_builder
        self._values: list[Widget] = []

    def compose(self):
        yield Label(self._description)
        yield Button("+", id="add")
        with VerticalScroll(id="values"):
            for value in self._values:
                yield self.make_row(value)

    def make_row(self, value: Widget):
        return Horizontal(value, Button("X", classes="remove"))

    @on(Button.Pressed, "#add")
    async def _on_add(self):
        value = self._new_value_builder()
        self._values.append(value)
        container = self.query_one("#values", VerticalScroll)
        await container.mount(self.make_row(value))

    @on(Button.Pressed, ".remove")
    async def _on_remove(self, event):
        row = event.button.parent
        value_widget = row.children[0]
        self._values = [v for v in self._values if v is not value_widget]
        await row.remove()


class TopLevelParameter(Widget):
    def __init__(self, description, parameter):
        self._description = description
        self._parameter = parameter

        super().__init__()
    
    def compose(self):
        yield Label(self._description)
        yield self._parameter


class Config:
    def __init__(self):
        self.home_path = '/home/csud/.morok'

        self.tor_config = TopLevelParameter(
            'Tor configuraion:',
            ListParameter(
                'ListParameters',
                'List parameter:',
                [
                    NamedValueParameter('UseBridges', 'Use bridges', 0, None, 'integer'),
                    NamedValueParameter('CookieAuthentication', 'Cookie authentication', 0, None, 'integer'),
                    RepeatedParameter(
                        'Bridges',
                        'Bridges',
                        # lambda: NamedValueParameter('Bridge', 'Bridge', ''),
                        lambda: Label('ABOBA'),
                    )
                ]
            )
        )
    
    def render_torrc(self):
        return f'''
UseBridges 1
#Log debug stderr

CookieAuthentication 1
DormantCanceledByStartup 1
ClientTransportPlugin meek_lite,obfs2,obfs3,obfs4,scramblesuit,webtunnel exec {sys._MEIPASS}/lyrebird
ClientTransportPlugin snowflake exec {sys._MEIPASS}/lyrebird

Bridge snowflake 192.0.2.4:80 8838024498816A039FCBBAB14E6F40A0843051FA fingerprint=8838024498816A039FCBBAB14E6F40A0843051FA url=https://1098762253.rsc.cdn77.org/ fronts=www.cdn77.com,www.phpmyadmin.net ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn
Bridge snowflake 192.0.2.3:80 2B280B23E1107BB62ABFC40DDCC8824814F80A72 fingerprint=2B280B23E1107BB62ABFC40DDCC8824814F80A72 url=https://1098762253.rsc.cdn77.org/ fronts=www.cdn77.com,www.phpmyadmin.net ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn

# ampcache
Bridge snowflake 192.0.2.5:80 2B280B23E1107BB62ABFC40DDCC8824814F80A72 fingerprint=2B280B23E1107BB62ABFC40DDCC8824814F80A72 url=https://snowflake-broker.torproject.net/ ampcache=https://cdn.ampproject.org/ front=www.google.com ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn
Bridge snowflake 192.0.2.6:80 8838024498816A039FCBBAB14E6F40A0843051FA fingerprint=8838024498816A039FCBBAB14E6F40A0843051FA url=https://snowflake-broker.torproject.net/ ampcache=https://cdn.ampproject.org/ front=www.google.com ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn

# sqs
Bridge snowflake 192.0.2.5:80 2B280B23E1107BB62ABFC40DDCC8824814F80A72 fingerprint=2B280B23E1107BB62ABFC40DDCC8824814F80A72 sqsqueue=https://sqs.us-east-1.amazonaws.com/893902434899/snowflake-broker sqscreds=eyJhd3MtYWNjZXNzLWtleS1pZCI6IkFLSUE1QUlGNFdKSlhTN1lIRUczIiwiYXdzLXNlY3JldC1rZXkiOiI3U0RNc0pBNHM1RitXZWJ1L3pMOHZrMFFXV0lsa1c2Y1dOZlVsQ0tRIn0= ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn
Bridge snowflake 192.0.2.6:80 8838024498816A039FCBBAB14E6F40A0843051FA fingerprint=8838024498816A039FCBBAB14E6F40A0843051FA sqsqueue=https://sqs.us-east-1.amazonaws.com/893902434899/snowflake-broker sqscreds=eyJhd3MtYWNjZXNzLWtleS1pZCI6IkFLSUE1QUlGNFdKSlhTN1lIRUczIiwiYXdzLXNlY3JldC1rZXkiOiI3U0RNc0pBNHM1RitXZWJ1L3pMOHZrMFFXV0lsa1c2Y1dOZlVsQ0tRIn0= ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn
'''
