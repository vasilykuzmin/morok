import os
import sys
import subprocess


class Tor:
    def __init__(self, config = None):
        self.config = config
        self.active = False
        self.tor_process = None

    def __del__(self):
        self.stop()

    def ingest_config(self, new_config):
        if self.active:
            self.stop()
            self.config = new_config
            self.start()
        else:
            self.config = new_config

    def start(self):
        assert self.config is not None, f'Tor\'s config is not set'
        assert not self.active, f'Tor is already running'

        with open(f'{self.config.config['HomePath']}/torrc', 'w') as f:
            f.write(self.config.render_torrc())

        self.tor_process = subprocess.Popen(
            [self.get_tor_path(), '-f', f'{self.config.config['HomePath']}/torrc'],
            stdout=subprocess.PIPE,
            text=True
        )
        os.set_blocking(self.tor_process.stdout.fileno(), False)

        self.active = True
    
    def stop(self):
        assert self.active, f'Tor is not active!'

        self.tor_process.terminate()
        self.active = False

    def get_stdout(self):
        assert self.active, f'Tor is not active!'

        fd = self.tor_process.stdout.fileno()
        try:
            chunk = os.read(fd, 65536)
        except BlockingIOError:
            chunk = b''
        
        return chunk.decode('utf-8')

    def get_tor_path(self):
        path = sys._MEIPASS + '/tor'
        assert os.path.exists(path), f'Tor binary does not exist at {path}'
        return path
