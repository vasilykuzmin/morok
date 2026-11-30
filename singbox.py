import os
import sys
import subprocess


class SingBox:
    def __init__(self, config = None):
        self.config = config
        self.active = False
        self.singbox_process = None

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
        assert self.config is not None, f'Singbox\'s config is not set'
        assert not self.active, f'Singbox is already running'

        if not os.path.exists(f'{self.config.config['HomePath']}/singbox'):
            os.makedirs(f'{self.config.config['HomePath']}/singbox')

        with open(f'{self.config.config['HomePath']}/singbox.json', 'w') as f:
            f.write(self.config.render_singbox())

        self.singbox_process = subprocess.Popen(
            [self.get_singbox_path(), 'run', '-c', f'{self.config.config['HomePath']}/singbox.json', '-D', f'{self.config.config['HomePath']}/singbox'],
            # stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        os.set_blocking(self.singbox_process.stderr.fileno(), False)

        self.active = True

    def stop(self):
        assert self.active, f'Singbox is not active!'

        self.singbox_process.terminate()
        self.active = False

    def get_stdout(self):
        assert self.active, f'Singbox is not active!'

        fd = self.singbox_process.stderr.fileno()
        try:
            chunk = os.read(fd, 65536)
        except BlockingIOError:
            chunk = b''
        
        return chunk.decode('utf-8')

    def get_singbox_path(self):
        path = sys._MEIPASS + '/sing-box'
        assert os.path.exists(path), f'Singbox binary does not exist at {path}'
        return path
