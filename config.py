import sys
import os
from copy import deepcopy
import json

class Config:
    def __init__(self, load_saved=True):
        self.template = {
            'HomePath': f'{os.path.expanduser('~')}/.morok',
            'TOR': {
                'DataDirectory': f'{os.path.expanduser('~')}/.morok/tor',
                'UseBridges': 1,
                'CookieAuthentication': 1,
                'DormantCanceledByStartup': 1,
                'ClientTransportPlugin': [
                    'meek_lite,obfs2,obfs3,obfs4,scramblesuit,webtunnel exec __tor_dir__/lyrebird',
                    'snowflake exec __tor_dir__/lyrebird',
                ],
                'Bridge': [
                    'snowflake 192.0.2.4:80 8838024498816A039FCBBAB14E6F40A0843051FA fingerprint=8838024498816A039FCBBAB14E6F40A0843051FA url=https://1098762253.rsc.cdn77.org/ fronts=www.cdn77.com,www.phpmyadmin.net ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn',
                    'snowflake 192.0.2.3:80 2B280B23E1107BB62ABFC40DDCC8824814F80A72 fingerprint=2B280B23E1107BB62ABFC40DDCC8824814F80A72 url=https://1098762253.rsc.cdn77.org/ fronts=www.cdn77.com,www.phpmyadmin.net ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn',
                    'snowflake 192.0.2.5:80 2B280B23E1107BB62ABFC40DDCC8824814F80A72 fingerprint=2B280B23E1107BB62ABFC40DDCC8824814F80A72 url=https://snowflake-broker.torproject.net/ ampcache=https://cdn.ampproject.org/ front=www.google.com ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn',
                    'snowflake 192.0.2.6:80 8838024498816A039FCBBAB14E6F40A0843051FA fingerprint=8838024498816A039FCBBAB14E6F40A0843051FA url=https://snowflake-broker.torproject.net/ ampcache=https://cdn.ampproject.org/ front=www.google.com ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.mixvoip.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn',
                    'snowflake 192.0.2.5:80 2B280B23E1107BB62ABFC40DDCC8824814F80A72 fingerprint=2B280B23E1107BB62ABFC40DDCC8824814F80A72 sqsqueue=https://sqs.us-east-1.amazonaws.com/893902434899/snowflake-broker sqscreds=eyJhd3MtYWNjZXNzLWtleS1pZCI6IkFLSUE1QUlGNFdKSlhTN1lIRUczIiwiYXdzLXNlY3JldC1rZXkiOiI3U0RNc0pBNHM1RitXZWJ1L3pMOHZrMFFXV0lsa1c2Y1dOZlVsQ0tRIn0= ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn',
                    'snowflake 192.0.2.6:80 8838024498816A039FCBBAB14E6F40A0843051FA fingerprint=8838024498816A039FCBBAB14E6F40A0843051FA sqsqueue=https://sqs.us-east-1.amazonaws.com/893902434899/snowflake-broker sqscreds=eyJhd3MtYWNjZXNzLWtleS1pZCI6IkFLSUE1QUlGNFdKSlhTN1lIRUczIiwiYXdzLXNlY3JldC1rZXkiOiI3U0RNc0pBNHM1RitXZWJ1L3pMOHZrMFFXV0lsa1c2Y1dOZlVsQ0tRIn0= ice=stun:stun.antisip.com:3478,stun:stun.epygi.com:3478,stun:stun.uls.co.za:3478,stun:stun.voipgate.com:3478,stun:stun.nextcloud.com:3478,stun:stun.bethesda.net:3478,stun:stun.nextcloud.com:443 utls-imitate=hellorandomizedalpn',
                ],
            },
            'SINGBOX': {
                'log': {
                    'level': 'info'
                },
            }
        }
        self.config = deepcopy(self.template)
        if load_saved:
            if os.path.isfile(self.config['HomePath'] + '/config.json'):
                self.load()

    def render_json(self):
        return json.dumps(self.config)

    def render_torrc(self):
        torrc = ''
        for key, value in self.config['TOR'].items():
            copy = str(deepcopy(value))

            assert type(key) is str, f'Invalid TOR config key type: {type(key)}: {key}'
            assert type(value) in (int, float, str, list), f'Invalid TOR config value type for key {key}: {type(value)}: {value}'

            if type(value) is list:
                for actual_value in value:
                    copy = str(deepcopy(actual_value))

                    assert type(copy) in (int, float, str), f'Invalid TOR config value type for key {key}: {type(copy)}: {copy}'

                    copy = copy.replace('__tor_dir__', str(sys._MEIPASS))

                    torrc += f'{key} {copy}\n'
            else:
                copy = copy.replace('__tor_dir__', str(sys._MEIPASS))

                torrc += f'{key} {copy}\n'
        return torrc

    def render_singbox(self):
        singbox_config = deepcopy(self.config['SINGBOX'])
        singbox_config['inbounds'] = [
            {
                'listen': '127.0.0.1',
                'listen_port': 2080,
                'tag': 'mixed-in',
                'type': 'mixed'
            }
        ]
        singbox_config['outbounds'] = [
            {
                "type": "socks",
                "tag": "proxy",
                "server": "127.0.0.1",
                "server_port": 9050,
            },
            {
                'tag': 'direct',
                'type': 'direct'
            }
        ]

        return json.dumps(singbox_config)

    def save(self):
        with open(self.config['HomePath'] + '/config.json', 'w') as f:
            f.write(self.render_json())
    
    def load(self):
        with open(self.config['HomePath'] + '/config.json', 'r') as f:
            self.config = json.loads(f.read())
