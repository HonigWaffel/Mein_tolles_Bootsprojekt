from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.clock import Clock
import random


class HomeView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        # Header
        self.head = Label(
            text='BOOTSDATEN',
            font_size=40,
            color="#000000",
            size_hint=(1, 0.1),
            pos_hint={'top': 1}
        )
        self.add_widget(self.head)

        # Depth Label
        self.tiefe_label = Label(
            text='DEPTH',
            font_size=50,
            color="#000000",
            size_hint=(0.4, 0.1),
            pos_hint={'x': 0.1, 'top': 0.7}
        )
        self.add_widget(self.tiefe_label)

        self.tiefe_wert = Label(
            text='0.0 m',
            font_size=70,
            color='#006666',
            size_hint=(0.4, 0.15),
            pos_hint={'x': 0.1, 'top': 0.6}
        )
        self.add_widget(self.tiefe_wert)

        # Speed Label
        self.speed_label = Label(
            text='SPEED',
            font_size=50,
            color="#000000",
            size_hint=(0.4, 0.1),
            pos_hint={'right': 0.9, 'top': 0.7}
        )
        self.add_widget(self.speed_label)

        self.speed_wert = Label(
            text='0.0 kn',
            font_size=70,
            color='#006666',
            size_hint=(0.4, 0.15),
            pos_hint={'right': 0.9, 'top': 0.6}
        )
        self.add_widget(self.speed_wert)

        # Menü-Button
        self.button_1 = Button(
            text='MENÜ',
            size_hint=(0.08, 0.08),
            bold=True,
            background_color='#33cccc',
            pos_hint={'right': 1, 'bottom': 1}
        )
        self.button_1.bind(on_press=self.button_behavior)
        self.add_widget(self.button_1)

        # Daten regelmäßig aktualisieren
        Clock.schedule_interval(self.update_daten, 1)

    def button_behavior(self, *args):
        self.app.screen_manager.current = 'menuview'

    def update_daten(self, dt):
        if hasattr(self.app, 'parser') and self.app.parser is not None:
            tiefe = getattr(self.app.parser, 'depth', 0.0)
            speed = getattr(self.app.parser, 'speed', 0.0)
        else:
            # Dummy-Daten, falls kein Parser vorhanden
            tiefe = round(random.uniform(1.0, 20.0), 1)
            speed = round(random.uniform(1.0, 12.0), 1)

        self.tiefe_wert.text = f'{tiefe:.2f} m'
        self.speed_wert.text = f'{speed:.1f} kn'


class MenuView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        # Header
        self.menue = Label(
            text='MENÜ',
            font_size=30,
            color='#33cccc',
            size_hint=(1, 0.2),
            pos_hint={'top': 1}
        )
        self.add_widget(self.menue)

        # Exit-Button
        self.button_2 = Button(
            text='EXIT',
            size_hint=(0.08, 0.08),
            bold=True,
            background_color='#33cccc',
            pos_hint={'right': 1, 'bottom': 1}
        )
        self.button_2.bind(on_press=self.button_behavior)
        self.add_widget(self.button_2)

    def button_behavior(self, *args):
        self.app.screen_manager.current = 'homeview'


class Schiffsmonitor(App):
    def __init__(self, config, parser=None, **kwargs):
        super().__init__(**kwargs)
        self.config = config
        self.parser = parser  # Parser optional

    def build(self):
        # Hintergrundfarbe
        Window.clearcolor = (1, 1, 1, 1)
        self.screen_manager = ScreenManager()

        # HomeView
        self.home_view = HomeView(app=self)
        home_screen = Screen(name='homeview')
        home_screen.add_widget(self.home_view)
        self.screen_manager.add_widget(home_screen)

        # MenuView
        self.menu_view = MenuView(app=self)
        menu_screen = Screen(name='menuview')
        menu_screen.add_widget(self.menu_view)
        self.screen_manager.add_widget(menu_screen)

        return self.screen_manager
