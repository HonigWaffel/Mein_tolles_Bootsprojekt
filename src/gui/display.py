from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock
from datetime import datetime
from kivy.graphics import Color, Rectangle


class HomeView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        with self.canvas.before:
            Color(1,1,1,1)
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_rect, pos=self._update_rect)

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

        # Anzeige von Datum und Uhrzeit
        self.datum_label = Label(text='',
                                   font_size = 20,
                                   color='#000000',
                                   size_hint = (0.3,0.05),
                                   pos_hint= {'right':1, 'top':0.98}, 
                                   halign = 'right') # Text rechtsbündig
        self.add_widget(self.datum_label)
        self.uhrzeit_label = Label(text='',
                                   font_size = 20,
                                   color='#000000',
                                   size_hint = (0.3,0.05),
                                   pos_hint= {'right':1, 'top':0.95}, 
                                   halign = 'right') # Text rechtsbündig)
        self.add_widget(self.uhrzeit_label)

        # Tiefe
        self.depth_label = Label(text = 'DEPTH',
                                 font_size = 50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'left':1, 'top': 0.7})
        self.add_widget(self.depth_label)

        self.depth_value = Label(text = '0.0 m',
                                 font_size = 70,
                                 color = "#006666",
                                 size_hint = (0.4, 0.15),
                                 pos_hint = {'left':1, 'top': 0.6})
        self.add_widget(self.depth_value)

        # LOG
        self.speed_label = Label(text='LOG',
                                 font_size=50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'right': 0.7, 'top': 0.7})
        self.add_widget(self.speed_label)

        self.speed_value = Label(text = '0.0 kn',
                                 font_size = 70,
                                 color = "#006666",
                                 size_hint = (0.4, 0.15),
                                 pos_hint = {'right': 0.7, 'top': 0.6})
        self.add_widget(self.speed_value)

        # Wind
        self.wind_label = Label(text='WIND',
                                 font_size = 50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'right':1, 'top':0.7})
        self.add_widget(self.wind_label)

        self.wind_wert = Label(text='0.0 kn',
                                font_size = 70,
                                color = '#006666',
                                size_hint = (0.4, 0.15),
                                pos_hint = {'right':1, 'top':0.6})
        self.add_widget(self.wind_wert)
        
        # Menü-Button
        self.button_menu = Button(text = 'MENÜ',
                                  size_hint = (0.08, 0.08),
                                  bold = True,
                                  background_color = "#33cccc",
                                  pos_hint = {'right': 1, 'bottom': 1})
        self.button_menu.bind(on_press=self.open_menu)
        self.add_widget(self.button_menu)

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_data, self.app.config_data.UPDATE_INTERVAL_MS/1000)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def open_menu(self, *args):
        self.app.screen_manager.current = 'menuview'

    def update_data(self, dt):
        # Werte aus Parser holen, falls vorhanden
        speed = getattr(self.app.parser, 'speed', 0.0)
        depth = getattr(self.app.parser, 'depth', 0.0)

        self.speed_value.text = f'{speed:.2f} kn'
        self.depth_value.text = f'{depth:.2f} m'

        self.update_uhrzeit()   

    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text

class MenuView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        with self.canvas.before:
            Color(1,1,1,1)
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_rect, pos=self._update_rect)
            
        # Menü-Überschrift
        self.menu_label = Label(text = 'MENÜ',
                                font_size = 40,
                                color = "#000000",
                                size_hint = (1, 0.1),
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

        # Nachmodus-Button
        self.button_Night = Button(text='Nachtmodus',
                               size_hint=(0.15, 0.08),
                               bold=True,
                               background_color = '#33cccc',
                               pos_hint ={'left':1, 'bottom':1})
        self.button_Night.bind(on_press=self.Night_behavior)
        self.add_widget(self.button_Night)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
    def back_home(self, *args):
        self.app.screen_manager.current = 'homeview'
        self.app.parser.send_night_mode_inactiv()
    def Night_behavior(self, *args):
        self.app.screen_manager.current = 'nightview'
        self.app.parser.send_night_mode_activ()



class NightView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        with self.canvas.before:
            Color(0,0,0,1)
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_rect, pos=self._update_rect)

        self.Night = Label(text='BOOTSDATEN',
                              font_size = 40,
                              color = "#FFFFFF",
                              size_hint = (1, 0.1),
                              pos_hint = {'top': 1})
        self.add_widget(self.Night) 

        # Anzeige von Datum und Uhrzeit
        self.datum_label = Label(text='',
                                   font_size = 20,
                                   color="#FFFFFF",
                                   size_hint = (0.3,0.05),
                                   pos_hint= {'right':1, 'top':0.98}, 
                                   halign = 'right') # Text rechtsbündig
        self.add_widget(self.datum_label)
        self.uhrzeit_label = Label(text='',
                                   font_size = 20,
                                   color="#FFFFFF",
                                   size_hint = (0.3,0.05),
                                   pos_hint= {'right':1, 'top':0.95}, 
                                   halign = 'right') # Text rechtsbündig)
        self.add_widget(self.uhrzeit_label)

        # Tiefe
        self.depth_label = Label(text = 'DEPTH',
                                 font_size = 50,
                                 color = "#FFFFFF",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'left':1, 'top': 0.7})
        self.add_widget(self.depth_label)

        self.depth_value = Label(text = '0.0 m',
                                 font_size = 70,
                                 color = "#FFFFFF",
                                 size_hint = (0.4, 0.15),
                                 pos_hint = {'left': 1, 'top': 0.6})
        self.add_widget(self.depth_value)

        # LOG
        self.speed_label = Label(text='LOG',
                                 font_size=50,
                                 color = "#FFFFFF",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'right': 0.7, 'top': 0.7})
        self.add_widget(self.speed_label)

        self.speed_value = Label(text = '0.0 kn',
                                 font_size = 70,
                                 color = "#FFFFFF",
                                 size_hint = (0.4, 0.15),
                                 pos_hint = {'right': 0.7, 'top': 0.6})
        self.add_widget(self.speed_value)

        # Wind
        self.wind_label = Label(text='WIND',
                                 font_size = 50,
                                 color = "#FFFFFF",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'right':1, 'top':0.7})
        self.add_widget(self.wind_label)

        self.wind_value = Label(text='0.0 kn',
                                font_size = 70,
                                color = "#FFFFFF",
                                size_hint = (0.4, 0.15),
                                pos_hint = {'right':1, 'top':0.6})
        self.add_widget(self.wind_value)

        # Exit-Button
        self.button_back = Button(text='EXIT',
                                size_hint = (0.08, 0.08),
                                bold = True,
                                background_color = "#000000",
                                color = '#FFFFFF',
                                pos_hint = {'right': 1, 'bottom': 1})
        self.button_back.bind(on_press=self.back_to_home)
        self.add_widget(self.button_back)

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_data, self.app.config_data.UPDATE_INTERVAL_MS/1000)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def update_data(self, dt):
        # Werte aus Parser holen, falls vorhanden
        speed   = getattr(self.app.parser, 'speed', 0.0)
        depth   = getattr(self.app.parser, 'depth', 0.0)
        wind    = getattr(self.app.parser, 'wind' , 0.0)

        self.speed_value.text = f'{speed:.1f} kn'
        self.depth_value.text = f'{depth:.2f} m'
        self.wind_value.text  = f'{wind:.2f} kn'

        self.update_uhrzeit()   

    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text
    
    def back_to_home(self, *args):
        # Hintergrund wieder auf weiß setzten
        Window.clearcolor = (1,1,1,1)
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

        night = NightView(app=self)
        screen_night = Screen(name='nightview')
        screen_night.add_widget(night)
        self.screen_manager.add_widget(screen_night)

        return self.screen_manager
