
from textual import on
from textual.widget import Widget
from textual.widgets import Input, Label, Button
from textual.containers import Container, Horizontal, Middle, VerticalScroll, Vertical, VerticalGroup
from copy import deepcopy
import json


class ValueParameter(Widget):
    DEFAULT_CSS = '''
    ValueParameter {
        width: 1fr;
        height: auto;
    }
    '''

    TYPE_MAP = {
        int: 'integer',
        float: 'number',
        str: 'text',
    }

    def __init__(self, template, config):
        super().__init__()

        assert type(template) in (int, float, str)
        assert type(config) in (int, float, str)

        self._value = config
        self._type = type(template)

    def compose(self):
        yield Input(value=str(self._value), type=ValueParameter.TYPE_MAP[self._type])

    def get_json(self):
        return self._type(self.query_one(Input).value)
    
    @on(Input.Changed)
    def input_changed(self):
        self.query_ancestor(ConfigWidget).update_save_status()


class DictParameter(Widget):
    DEFAULT_CSS = '''
    DictParameter {
        height: auto;
    }
    DictParameter Label {
        align-horizontal: left;
        content-align-vertical: middle;
        min-height: 3;
        margin-right: 5;
    }

    DictParameter Horizontal {
        height: auto;
    }
    '''

    def __init__(self, template, config):
        super().__init__()

        assert type(template) is dict
        assert type(config) is dict

        self._children = { name: build_widget_tree(template[name], value) for name, value in config.items() }
        for name, value in template.items():
            if name not in self._children:
                self._children[name] = build_widget_tree(value, deepcopy(value))

    def compose(self):
        for name, child in self._children.items():
            with Horizontal():
                yield Label(name)
                yield child
    
    def get_json(self):
        return { name: child.get_json() for name, child in self._children.items() }


class ListParameter(Widget):
    DEFAULT_CSS = '''
    ListParameter {
        height: auto;
        width: auto;
    }
    #values {
        height: auto;
    }
    ListParameter Button {
        height: auto;
        width: 1fr;
    }
    '''

    def __init__(self, template, config):
        super().__init__()


        assert type(template) is list
        assert len(template) > 0
        assert type(config) is list

        self._template = template
        self._config = config
        self._children = [ build_widget_tree(template[0], value) for i, value in enumerate(self._config) ]

    def compose(self):
        yield Button('+', id='add')
        with VerticalGroup(id='values'):
            for value in self._children:
                yield self.make_row(value)
        

    def make_row(self, value: Widget):
        return Horizontal(value, Button('X', id='remove', classes='remove'))

    @on(Button.Pressed, '#add')
    async def _on_add(self):
        value = build_widget_tree(self._template[0], deepcopy(self._template[0]))
        self._children.append(value)
        container = self.query_one('#values', VerticalGroup)
        await container.mount(self.make_row(value))
        self.query_ancestor(ConfigWidget).update_save_status()

    @on(Button.Pressed, '.remove')
    async def _on_remove(self, event):
        row = event.button.parent
        value_widget = row.children[0]
        self._children = [v for v in self._children if v is not value_widget]
        await row.remove()
        self.query_ancestor(ConfigWidget).update_save_status()
    
    def get_json(self):
        return [child.get_json() for child in self._children]


def build_widget_tree(template, config):
    if   type(template) in (int, float, str):
        return ValueParameter(template, config)
    elif type(template) is dict:
        return DictParameter(template, config)
    elif type(template) is list:
        return ListParameter(template, config)
    else:
        raise Exception(f'Unknown config node: {type(template)}: {template}')


class ConfigWidget(Widget):
    DEFAULT_CSS = '''
        #bottom-bar {
            align: right bottom;
            height: auto;
        }
    '''

    def __init__(self, config):
        super().__init__()

        self._config = config

        self.widgets = build_widget_tree(self._config.template, self._config.config)

    def compose(self):
        with VerticalScroll():
            yield self.widgets
        with Container(id='bottom-bar'):
            yield Button('Save', id='save')

    @on(Button.Pressed, '#save')
    def save(self):
        new_config = self.widgets.get_json()

        if self._config.config == new_config:
            self.notify('Nothing new to save!', severity='warning')
            return

        self._config.config = new_config
        self._config.save()
        self.notify('Saved', severity='information')
    
    def update_save_status(self):
        if self.widgets.get_json() == self._config.config:
            self.query_one(Button).variant = 'default'
        else:
            self.query_one(Button).variant = 'success'
