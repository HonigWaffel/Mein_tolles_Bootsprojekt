from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.clock import Clock

class HomeView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        self.add_widget(Image(source='/home/Indy/Desktop/Master_Code/src/images/skalnurlogo.png',
                        size_hint = (0.12, 0.12),
                        pos_hint = {'x':0,'top': 1}))

        # Überschrift
        self.head = Label(text = 'BOOTSDATEN',
                          font_size = 40,
                          color = "#000000", #(0, 0, 0, 1),
                          size_hint = (1, 0.1),
                          pos_hint = {'top': 1})
        self.add_widget(self.head)

        # Tiefe
        self.depth_label = Label(text = 'DEPTH',
                                 font_size = 50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'x': 0.1, 'top': 0.7})
        self.add_widget(self.depth_label)

        self.depth_value = Label(text = '0.0 m',
                                 font_size = 70,
                                 color = "#006666",
                                 size_hint = (0.4, 0.15),
                                 pos_hint = {'x': 0.1, 'top': 0.6})
        self.add_widget(self.depth_value)

        # Speed
        self.speed_label = Label(text='SPEED',
                                 font_size=50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'right': 0.9, 'top': 0.7})
        self.add_widget(self.speed_label)

        self.speed_value = Label(text = '0.0 kn',
                                 font_size = 70,
                                 color = "#006666",
                                 size_hint = (0.4, 0.15),
                                 pos_hint = {'right': 0.9, 'top': 0.6})
        self.add_widget(self.speed_value)

        # Menü-Button
        self.button_menu = Button(text = 'MENÜ',
                                  size_hint = (0.08, 0.08),
                                  bold = True,
                                  background_color = "#33cccc",
                                  pos_hint = {'right': 1, 'bottom': 1})
        self.button_menu.bind(on_press=self.open_menu)
        self.add_widget(self.button_menu)

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_data, 1)

    def open_menu(self, *args):
        self.app.screen_manager.current = 'menuview'

    def update_data(self, dt):
        # Werte aus Parser holen, falls vorhanden
        speed = getattr(self.app.parser, 'speed', 0.0)
        depth = getattr(self.app.parser, 'depth', 0.0)

        self.speed_value.text = f'{speed:.1f} kn'
        self.depth_value.text = f'{depth:.2f} m'


class MenuView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        # Menü-Überschrift
        self.menu_label = Label(text = 'MENÜ',
                                font_size = 30,
                                color = "#33cccc",
                                size_hint = (1, 0.2),
                                pos_hint = {'top': 1})
        self.add_widget(self.menu_label)

        # Exit-Button
        self.button_exit = Button(text = 'EXIT',
                                size_hint = (0.08, 0.08),
                                bold = True,
                                background_color = "#33cccc",
                                pos_hint = {'right': 1, 'bottom': 1})
        self.button_exit.bind(on_press=self.back_home)
        self.add_widget(self.button_exit)

    def back_home(self, *args):
        self.app.screen_manager.current = 'homeview'


class Schiffsmonitor(App):
    def __init__(self, config, parser, **kwargs):
        super().__init__(**kwargs)
        self.config_data = config
        self.parser = parser
        self.screen_manager = ScreenManager()

    def build(self):
        # Vollbild & Maus ausblenden
        if getattr(self.config_data, 'FULLSCREEN', True):
            Window.fullscreen = True
        if getattr(self.config_data, 'HIDE_CURSOR', True):
            Window.show_cursor = False

        Window.clearcolor = (1, 1, 1, 1)

        # Screens erstellen
        home = HomeView(app=self)
        screen_home = Screen(name='homeview')
        screen_home.add_widget(home)
        self.screen_manager.add_widget(screen_home)

        menu = MenuView(app=self)
        screen_menu = Screen(name='menuview')
        screen_menu.add_widget(menu)
        self.screen_manager.add_widget(screen_menu)

        return self.screen_manager
