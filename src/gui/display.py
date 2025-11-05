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
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.uix.dropdown import DropDown
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
import math


#####################################################
# Globale Konfiguration für Anzeige-Einstellungen

def safe_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0
    
class AnzeigeKonfiguration:
    def __init__(self):
        self.links_oben_anzeige = 'tiefe'
        self.mitte_oben_anzeige = 'speed'
        self.rechts_oben_anzeige = 'wind'
        self.links_mitte_anzeige = 'tiefe'
        self.mitte_mitte_anzeige = 'speed'
        self.rechts_mitte_anzeige = 'wind'
        self.links_unten_anzeige = 'wasser_temp'
        self.rechts_unten_anzeige = 'log'


    def update_konfiguration(self, links_oben, mitte_oben, rechts_oben, links_mitte, mitte_mitte, rechts_mitte, links_unten, rechts_unten):
        self.links_oben_anzeige = links_oben
        self.mitte_oben_anzeige = mitte_oben
        self.rechts_oben_anzeige = rechts_oben
        self.links_mitte_anzeige = links_mitte
        self.mitte_mitte_anzeige = mitte_mitte
        self.rechts_mitte_anzeige = rechts_mitte
        self.links_unten_anzeige = links_unten
        self.rechts_unten_anzeige = rechts_unten

# Globale Instanz der Konfiguration
anzeige_config = AnzeigeKonfiguration()

class HomeView(FloatLayout):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app            = app
        self.tiefe          = 0.00
        self.speed          = 0.00
        self.wasser_temp    = 0.00
        self.log            = 0.00
        self.wind           = 0.00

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

    ########## Dynamische Anzeige-Bereiche auf Basis der Anzeigen-Konfiguration ############
    # Links-Oben Bereich

        self.links_oben_label = Label(text='',
                             font_size = 50,
                             color = "#000000",
                             size_hint = (0.4, 0.08),
                             pos_hint = {'x':0, 'top':0.85}
                             )
        self.add_widget(self.links_oben_label)
        self.links_oben_wert = Label(text='',
                                font_size = 70,
                                color = '#006666',
                                size_hint = (0.4, 0.12),
                                pos_hint = {'x':0, 'top':0.75})
        self.add_widget(self.links_oben_wert)

       
        # Mitte-Oben Bereich
        self.mitte_oben_label = Label(text='',
                                 font_size=50,
                                 color="#000000",
                                 size_hint=(0.4, 0.08),
                                 pos_hint={'right':0.7, 'top':0.85})
        self.add_widget(self.mitte_oben_label)

        self.mitte_oben_wert = Label(text='',
                                font_size=70,
                                color='#006666',
                                size_hint=(0.4, 0.12),
                                pos_hint={'right':0.7, 'top':0.75})
        self.add_widget(self.mitte_oben_wert)
        

        # Rechts-Oben Bereich
        self.rechts_oben_label = Label(text='',
                                  font_size=50,
                                  color="#000000",
                                  size_hint=(0.4, 0.08),
                                  pos_hint={'right':1, 'top':0.85})
        self.add_widget(self.rechts_oben_label)

        self.rechts_oben_wert = Label(text='',
                                 font_size=70,
                                 color='#006666',
                                 size_hint=(0.4, 0.12),
                                 pos_hint={'right':1, 'top':0.75})
        self.add_widget(self.rechts_oben_wert)
       

        # Links-Mitte Bereich
        self.links_mitte_label = Label(text='',
                             font_size = 50,
                             color = "#000000",
                             size_hint = (0.4, 0.08),
                             pos_hint = {'x':0, 'top':0.55}
                             )
        self.add_widget(self.links_mitte_label)

        self.links_mitte_wert = Label(text='',
                                font_size = 70,
                                color = '#006666',
                                size_hint = (0.4, 0.12),
                                pos_hint = {'x':0, 'top':0.47})
        self.add_widget(self.links_mitte_wert)


        # Mitte-Mitte Bereich
        self.mitte_mitte_label = Label(text='',
                                 font_size=50,
                                 color="#000000",
                                 size_hint=(0.4, 0.08),
                                 pos_hint={'right':0.7, 'top':0.55})
        self.add_widget(self.mitte_mitte_label)

        self.mitte_mitte_wert = Label(text='',
                                font_size=70,
                                color='#006666',
                                size_hint=(0.4, 0.12),
                                pos_hint={'right':0.7, 'top':0.47})
        self.add_widget(self.mitte_mitte_wert)


        # Rechts-Mitte Bereich
        self.rechts_mitte_label = Label(text='',
                                  font_size=50,
                                  color="#000000",
                                  size_hint=(0.4, 0.08),
                                  pos_hint={'right':1, 'top':0.55})
        self.add_widget(self.rechts_mitte_label)

        self.rechts_mitte_wert = Label(text='',
                                 font_size=70,
                                 color='#006666',
                                 size_hint=(0.4, 0.12),
                                 pos_hint={'right':1, 'top':0.47})
        self.add_widget(self.rechts_mitte_wert)

        # Links-Unten Bereich
        self.links_unten_label = Label(text='',
                                  font_size=30,
                                  color="#000000",
                                  size_hint=(0.4, 0.08),
                                  pos_hint={'x':0, 'top':0.23})
        self.add_widget(self.links_unten_label)

        self.links_unten_wert = Label(text='',
                                 font_size=50,
                                 color='#006666',
                                 size_hint=(0.4, 0.12),
                                 pos_hint={'x':0, 'top':0.20})
        self.add_widget(self.links_unten_wert)

        # Rechts-Unten Bereich
        self.rechts_unten_label = Label(text='',
                                  font_size=30,
                                  color="#000000",
                                  size_hint=(0.4, 0.08),
                                  pos_hint={'right':1, 'top':0.23})
        self.add_widget(self.rechts_unten_label)

        self.rechts_unten_wert = Label(text='',
                                 font_size=50,
                                 color='#006666',
                                 size_hint=(0.4, 0.12),
                                 pos_hint={'right':1, 'top':0.20})
        self.add_widget(self.rechts_unten_wert)
        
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
        
        # Anzeigen initialisieren
        self.update_anzeige_titel()
        self.update_anzeigen()

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def open_menu(self, *args):
        self.app.screen_manager.current = 'menuview'

    def update_data(self, dt):
        # Werte aus Parser holen, falls vorhanden
        self.speed          = safe_float(getattr(self.app.parser, 'speed', 0.0))
        self.tiefe          = safe_float(getattr(self.app.parser, 'depth', 0.0))
        self.wasser_temp    = safe_float(getattr(self.app.parser, 'watertemp', 0.0))
        self.log            = safe_float(getattr(self.app.parser, 'log', 0.0))
        self.wind           = safe_float(getattr(self.app.parser, 'wind', 0.0))
        
        self.update_uhrzeit()
        self.update_anzeigen()   
    


    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text
    
    # Aktualisierung der Anzeige-Titel
    def update_anzeige_titel(self):
        titel_mapping = {
            'tiefe': 'TIEFE',
            'wasser_temp': 'WASSER',
            'log': 'LOG',
            'wind': 'WIND',
            'speed': 'STW',
            'leer': ''
        }
        
        self.links_oben_label.text = titel_mapping.get(anzeige_config.links_oben_anzeige, '')
        self.mitte_oben_label.text = titel_mapping.get(anzeige_config.mitte_oben_anzeige, '')
        self.rechts_oben_label.text = titel_mapping.get(anzeige_config.rechts_oben_anzeige, '')
        self.links_mitte_label.text = titel_mapping.get(anzeige_config.links_mitte_anzeige, '')
        self.mitte_mitte_label.text = titel_mapping.get(anzeige_config.mitte_mitte_anzeige, '')
        self.rechts_mitte_label.text = titel_mapping.get(anzeige_config.rechts_mitte_anzeige, '')
        self.links_unten_label.text = titel_mapping.get(anzeige_config.links_unten_anzeige, '')
        self.rechts_unten_label.text = titel_mapping.get(anzeige_config.rechts_unten_anzeige, '')

    # Aktualisierung der Anzeigenwerte
    def update_anzeigen(self):
        self.update_anzeige_titel()
        # Links-Oben Anzeige
        if anzeige_config.links_oben_anzeige == 'tiefe':

            self.links_oben_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.links_oben_anzeige == 'speed':
            
            self.links_oben_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.links_oben_anzeige == 'wasser_temp':
            
            self.links_oben_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.links_oben_anzeige == 'log':
            
            self.links_oben_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.links_oben_anzeige == 'wind':
            
            self.links_oben_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.links_oben_anzeige == 'leer':
            self.links_oben_wert.text = ''

        # Mitte-Oben Anzeige
        if anzeige_config.mitte_oben_anzeige == 'tiefe':
            
            self.mitte_oben_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.mitte_oben_anzeige == 'speed':
            
            self.mitte_oben_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.mitte_oben_anzeige == 'wasser_temp':
            
            self.mitte_oben_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.mitte_oben_anzeige == 'log':
            
            self.mitte_oben_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.mitte_oben_anzeige == 'wind':
            
            self.mitte_oben_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.mitte_oben_anzeige == 'leer':
            self.mitte_oben_wert.text = ''

        # Rechts-Oben Anzeige
        if anzeige_config.rechts_oben_anzeige == 'tiefe':
            
            self.rechts_oben_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.rechts_oben_anzeige == 'speed':
            
            self.rechts_oben_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.rechts_oben_anzeige == 'wasser_temp':
            
            self.rechts_oben_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.rechts_oben_anzeige == 'log':
            
            self.rechts_oben_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.rechts_oben_anzeige == 'wind':
            
            self.rechts_oben_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.rechts_oben_anzeige == 'leer':
            self.rechts_oben_wert.text = ''
        
        #################
        # Links-Mitte Anzeige
        if anzeige_config.links_mitte_anzeige == 'tiefe':
            
            self.links_mitte_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.links_mitte_anzeige == 'speed':
            
            self.links_mitte_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.links_mitte_anzeige == 'wasser_temp':
            
            self.links_mitte_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.links_mitte_anzeige == 'log':
            
            self.links_mitte_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.links_mitte_anzeige == 'wind':
            
            self.links_mitte_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.links_mitte_anzeige == 'leer':
            self.links_mitte_wert.text = ''

        # Mitte-Mitte Anzeige
        if anzeige_config.mitte_mitte_anzeige == 'tiefe':
            
            self.mitte_mitte_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.mitte_mitte_anzeige == 'speed':
            
            self.mitte_mitte_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.mitte_mitte_anzeige == 'wasser_temp':
            
            self.mitte_mitte_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.mitte_mitte_anzeige == 'log':
            
            self.mitte_mitte_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.mitte_mitte_anzeige == 'wind':
            
            self.mitte_mitte_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.mitte_mitte_anzeige == 'leer':
            self.mitte_mitte_wert.text = ''

        # Rechts-Mitte Anzeige
        if anzeige_config.rechts_mitte_anzeige == 'tiefe':
            
            self.rechts_mitte_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.rechts_mitte_anzeige == 'speed':
            
            self.rechts_mitte_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.rechts_mitte_anzeige == 'wasser_temp':
            
            self.rechts_mitte_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.rechts_mitte_anzeige == 'log':
            
            self.rechts_mitte_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.rechts_mitte_anzeige == 'wind':
            
            self.rechts_mitte_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.rechts_mitte_anzeige == 'leer':
            self.rechts_mitte_wert.text = ''

         #################
        # Links-Unten Anzeige
        if anzeige_config.links_unten_anzeige == 'tiefe':
            
            self.links_unten_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.links_unten_anzeige == 'speed':
            
            self.links_unten_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.links_unten_anzeige == 'wasser_temp':
            
            self.links_unten_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.links_unten_anzeige == 'log':
            
            self.links_unten_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.links_unten_anzeige == 'wind':
            
            self.links_unten_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.links_unten_anzeige == 'leer':
            self.links_unten_wert.text = ''

        # Rechts-Unten Anzeige
        if anzeige_config.rechts_unten_anzeige == 'tiefe':
            
            self.rechts_unten_wert.text = f'{(self.tiefe):.2f} m'
        elif anzeige_config.rechts_unten_anzeige == 'speed':
            
            self.rechts_unten_wert.text = f'{(self.speed):.2f} kn'
        elif anzeige_config.rechts_unten_anzeige == 'wasser_temp':
            
            self.rechts_unten_wert.text = f'{(self.wasser_temp):.2f} °C'
        elif anzeige_config.rechts_unten_anzeige == 'log':
            
            self.rechts_unten_wert.text = f'{(self.log):.2f} nm'
        elif anzeige_config.rechts_unten_anzeige == 'wind':
            
            self.rechts_unten_wert.text = f'{(self.wind):.2f} kn'
        elif anzeige_config.rechts_unten_anzeige == 'leer':
            self.rechts_unten_wert.text = ''

#############################################################################
"""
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

        # Dropdown-Menü Bereich
        self.dropdown_layout = BoxLayout(orientation='vertical',
                                         size_hint=(0.4, 0.2),
                                         pos_hint={'center_x': 0.5, 'center_y': 0.7},
                                         spacing=20)
        self.add_widget(self.dropdown_layout)

        # Haupt-Button für Dropdown
        self.main_dropdown_button = Button(text='Einstellungen',
                                           size_hint=(1, 0.3),
                                           bold=True,
                                           background_color='#33cccc')
        self.dropdown_layout.add_widget(self.main_dropdown_button)

        
        # Dropdown erstellen
        self.dropdown = DropDown()

        # Dropdown-Optionen
        options = [
            ('Anzeige Konfiguration', 'Anzeige Konfiguration'),
            ('Bootsanimation', 'Bootsanimation'),
            ('Helligkeit', 'Helligkeit'),
            ('Geräte', 'Geräte'),
            ('Systeminfo', 'info')
            
        ]
        for text, option_id in options:
            btn = Button(text=text,
                         size_hint_y=None,
                         height=44,
                         background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.dropdown_select(btn, opt))
            self.dropdown.add_widget(btn)

        # Dropdown an Haupt-Button binden
        self.main_dropdown_button.bind(on_release=self.dropdown.open)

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

    def open_dropdown(self, instance):
        dropdown = DropDown()
        options = [
            ('Anzeige Konfiguration', 'Anzeige Konfiguration'),
            ('Bootsanimation', 'Bootsanimation'),
            ('Helligkeit', 'Helligkeit'),
            ('Geräte', 'Geräte'),
            ('Systeminfo', 'info')
        ]
        for text, option_id in options:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=44,
                background_color=(0.2, 0.8, 0.8, 1)
            )
            btn.bind(on_release=lambda btn, opt=option_id, dd=dropdown: self.dropdown_select(btn, opt, dd))
            dropdown.add_widget(btn)

        dropdown.open(instance)


    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
    def back_home(self, *args):
        self.app.screen_manager.current = 'homeview'
    def Night_behavior(self, *args):
        self.app.screen_manager.current = 'nightview'


    
     # Funktion für Dropdown-Auswahl
    def dropdown_select(self, button, option_id, dropdown):
        dropdown.dismiss()
        
        # Funktionen für die verschiedenen Optionen
        if option_id == 'Helligkeit':
            self.open_settings()
        elif option_id == 'Anzeige Konfiguration':
            self.open_config()
        elif option_id == 'Bootsanimation':
            self.open_animation()
        elif option_id == 'info':
            self.show_info()


    # Funktionen für die Dropdown-Optionen
    def open_settings(self):
        self.app.screen_manager.current = 'nightview'
        # app.screen_manager.current = 'settingsview'

    def open_config(self):
        self.app.screen_manager.current = 'nightview'

    def open_animation(self):
        self.app.screen_manager.current = 'nightview'
    #   app.screen_manager.current = 'animationview'   

    def show_info(self):
        self.app.screen_manager.current = 'nightview'
"""
class MenuView(FloatLayout):   #Chats version
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_rect, pos=self._update_rect)

        # Menü-Überschrift
        self.menu_label = Label(
            text='MENÜ',
            font_size=40,
            color=(0, 0, 0, 1),
            size_hint=(1, 0.1),
            pos_hint={'top': 1}
        )
        self.add_widget(self.menu_label)

        # Dropdown-Menü Bereich
        self.dropdown_layout = BoxLayout(
            orientation='vertical',
            size_hint=(0.4, 0.2),
            pos_hint={'center_x': 0.5, 'center_y': 0.7},
            spacing=20
        )
        self.add_widget(self.dropdown_layout)

        # Haupt-Button für Dropdown
        self.main_dropdown_button = Button(
            text='Einstellungen',
            size_hint=(1, 0.3),
            bold=True,
            background_color=(0.2, 0.8, 0.8, 1)
        )
        self.main_dropdown_button.bind(on_release=self.open_dropdown)
        self.dropdown_layout.add_widget(self.main_dropdown_button)

        # Exit-Button
        self.button_exit = Button(
            text='EXIT',
            size_hint=(0.08, 0.08),
            bold=True,
            background_color=(0.2, 0.8, 0.8, 1),
            pos_hint={'right': 1, 'bottom': 1}
        )
        self.button_exit.bind(on_press=self.back_home)
        self.add_widget(self.button_exit)

        # Nachtmodus-Button
        self.button_Night = Button(
            text='Nachtmodus',
            size_hint=(0.15, 0.08),
            bold=True,
            background_color=(0.2, 0.8, 0.8, 1),
            pos_hint={'x': 0, 'bottom': 1}
        )
        self.button_Night.bind(on_press=self.Night_behavior)
        self.add_widget(self.button_Night)

    def open_dropdown(self, instance):
        dropdown = DropDown()
        options = [
            ('Anzeige Konfiguration', 'Anzeige Konfiguration'),
            ('Bootsanimation', 'Bootsanimation'),
            ('Helligkeit', 'Helligkeit'),
            ('Geräte', 'Geräte'),
            ('Systeminfo', 'info')
        ]
        """
        for text, option_id in options:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=44,
                background_color=(0.2, 0.8, 0.8, 1)
            )
            # WICHTIG: übergib option_id direkt als Default-Argument
            btn.bind(on_release=lambda btn, opt=option_id: self.dropdown_select(opt, dropdown))
            dropdown.add_widget(btn)
            """
        for text, option_id in options:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=44,
                background_color=(0.2, 0.8, 0.8, 1)
            )
            def on_select(btn, opt=option_id):
                Clock.schedule_once(lambda dt: dropdown.dismiss(), 0.1)
                self.dropdown_select(opt, dropdown)

            btn.bind(on_release=on_select)
            dropdown.add_widget(btn)

        dropdown.open(instance)

    def dropdown_select(self, option_id, dropdown):
        #dropdown.dismiss()  # sofort schließen
        # danach die Aktionen
        if option_id == 'Helligkeit':
            self.open_settings()
        elif option_id == 'Anzeige Konfiguration':
            self.open_config()
        elif option_id == 'Bootsanimation':
            self.open_animation()
        elif option_id == 'info':
            self.show_info()


    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def back_home(self, *args):
        self.app.screen_manager.current = 'homeview'

    def Night_behavior(self, *args):
        self.app.screen_manager.current = 'nightview'

    def open_settings(self):
        self.app.screen_manager.current = 'nightview'

    def open_config(self):
        self.app.screen_manager.current = 'nightview'

    def open_animation(self):
        self.app.screen_manager.current = 'nightview'
 
    def show_info(self):
        self.app.screen_manager.current = 'nightview'
        
######################################################
'''class ConfigView(FloatLayout):
    def __init__(self,app,**kwargs):
        super().__init__(**kwargs)
        self.app = app

        with self.canvas.before: 
            Color(1,1,1,1)
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_rect, pos=self._update_rect)

        self.config = Label(text='ANZEIGE KONFIGURATION',
                              font_size = 40,
                              color = "#000000",
                              size_hint = (1, 0.1),
                              pos_hint = {'top': 1})
                            
        self.add_widget(self.config) 

        # Haupt-Layout für obere + mittlere Anzeigebereiche
        self.anzeige_layout_oben = BoxLayout(orientation='horizontal',
                                        size_hint=(0.9, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.8},
                                        spacing=20)
        self.add_widget(self.anzeige_layout_oben)

        self.anzeige_layout_mitte = BoxLayout(orientation='horizontal',
                                        size_hint=(0.9, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.55},
                                        spacing=20)
        self.add_widget(self.anzeige_layout_mitte)

        self.anzeige_layout_unten = BoxLayout(orientation='horizontal',
                                        size_hint=(0.9, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.3},
                                        spacing=20)
        self.add_widget(self.anzeige_layout_unten)




        # Links-Oben Bereich
        self.linker_bereich_oben = BoxLayout(orientation='vertical',
                                        size_hint=(0.3, 1),
                                        spacing=2)
        self.anzeige_layout_oben.add_widget(self.linker_bereich_oben)

        self.links_oben_label = Label(text='Anzeige links-oben',
                                 font_size=20,
                                 color='#000000',
                                 size_hint=(1, 0.01))
        self.linker_bereich_oben.add_widget(self.links_oben_label)

        # Dropdown für links-oben Bereich
        self.dropdown_links_oben = DropDown()
        links_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        
        for text, option_id in links_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('links_oben', btn, opt))
            self.dropdown_links_oben.add_widget(btn)

        self.main_button_links_oben = Button(text='Tiefe',
                                        size_hint=(1, 0.01),
                                        background_color='#33cccc')
        self.main_button_links_oben.bind(on_release=self.dropdown_links_oben.open)
        self.linker_bereich_oben.add_widget(self.main_button_links_oben)

        # Anzeige für links-oben Bereich
        self.anzeige_links_oben = Label(text='Tiefe: 0.0 m',
                                   font_size=24,
                                   color='#006666',
                                   size_hint=(1, 0.01))
        self.linker_bereich_oben.add_widget(self.anzeige_links_oben)

########

        # Mitte-Oben Bereich
        self.mittlerer_bereich_oben = BoxLayout(orientation='vertical',
                                           size_hint=(0.3, 1),
                                           spacing=2)
        self.anzeige_layout_oben.add_widget(self.mittlerer_bereich_oben)

        self.mitte_oben_label = Label(text='Anzeige mitte-oben',
                                 font_size=20,
                                 color='#000000',
                                 size_hint=(1, 0.01))
        self.mittlerer_bereich_oben.add_widget(self.mitte_oben_label)

        # Dropdown für mitte-oben Bereich
        self.dropdown_mitte_oben = DropDown()
        mitte_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        for text, option_id in mitte_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('mitte_oben', btn, opt))
            self.dropdown_mitte_oben.add_widget(btn)

        self.main_button_mitte_oben = Button(text='STW',
                                        size_hint=(1, 0.01),
                                        background_color='#33cccc')
        self.main_button_mitte_oben.bind(on_release=self.dropdown_mitte_oben.open)
        self.mittlerer_bereich_oben.add_widget(self.main_button_mitte_oben)

        # Anzeige für mitte-oben Bereich
        self.anzeige_mitte_oben = Label(text='STW: 0.0 kn',
                                   font_size=24,
                                   color='#006666',
                                   size_hint=(1, 0.01))
        self.mittlerer_bereich_oben.add_widget(self.anzeige_mitte_oben)

###########

        # Rechts-Oben Bereich 
        self.rechter_bereich_oben = BoxLayout(orientation='vertical',
                                         size_hint=(0.3, 1),
                                         spacing=2)
        self.anzeige_layout_oben.add_widget(self.rechter_bereich_oben)

        self.rechts_oben_label = Label(text='Anzeige rechts-oben',
                                  font_size=20,
                                  color='#000000',
                                  size_hint=(1, 0.01))
        self.rechter_bereich_oben.add_widget(self.rechts_oben_label)

        # Dropdown für rechts-oben Bereich
        self.dropdown_rechts_oben = DropDown()
        rechts_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        
        for text, option_id in rechts_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')

            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('rechts_oben', btn, opt))
            self.dropdown_rechts_oben.add_widget(btn)

        self.main_button_rechts_oben = Button(text='Wind',
                                         size_hint=(1, 0.01),
                                         background_color='#33cccc')
        self.main_button_rechts_oben.bind(on_release=self.dropdown_rechts_oben.open)
        self.rechter_bereich_oben.add_widget(self.main_button_rechts_oben)

        # Anzeige für rechts-oben Bereich
        self.anzeige_rechts_oben = Label(text='Wind: 0.0 kn',
                                    font_size=24,
                                    color='#006666',
                                    size_hint=(1, 0.01))
        self.rechter_bereich_oben.add_widget(self.anzeige_rechts_oben)

############

        # Links-Mitte Bereich
        self.linker_bereich_mitte = BoxLayout(orientation='vertical',
                                        size_hint=(0.3, 1),
                                        spacing=2)
        self.anzeige_layout_mitte.add_widget(self.linker_bereich_mitte)

        self.links_mitte_label = Label(text='Anzeige links-mitte',
                                 font_size=20,
                                 color='#000000',
                                 size_hint=(1, 0.01))
        self.linker_bereich_mitte.add_widget(self.links_mitte_label)

        # Dropdown für links-mitte Bereich
        self.dropdown_links_mitte = DropDown()
        links_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        
        for text, option_id in links_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('links_mitte', btn, opt))
            self.dropdown_links_mitte.add_widget(btn)

        self.main_button_links_mitte = Button(text='Tiefe',
                                        size_hint=(1, 0.01),
                                        background_color='#33cccc')
        self.main_button_links_mitte.bind(on_release=self.dropdown_links_mitte.open)
        self.linker_bereich_mitte.add_widget(self.main_button_links_mitte)

        # Anzeige für links-mitte Bereich
        self.anzeige_links_mitte = Label(text='Tiefe: 0.0 m',
                                   font_size=24,
                                   color='#006666',
                                   size_hint=(1, 0.01))
        self.linker_bereich_mitte.add_widget(self.anzeige_links_mitte)

########

        # Mitte-Mitte Bereich
        self.mittlerer_bereich_mitte = BoxLayout(orientation='vertical',
                                           size_hint=(0.3, 1),
                                           spacing=2)
        self.anzeige_layout_mitte.add_widget(self.mittlerer_bereich_mitte)

        self.mitte_mitte_label = Label(text='Anzeige mitte-mitte',
                                 font_size=20,
                                 color='#000000',
                                 size_hint=(1, 0.01))
        self.mittlerer_bereich_mitte.add_widget(self.mitte_mitte_label)

        # Dropdown für mitte-mitte Bereich
        self.dropdown_mitte_mitte = DropDown()
        mitte_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        for text, option_id in mitte_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('mitte_mitte', btn, opt))
            self.dropdown_mitte_mitte.add_widget(btn)

        self.main_button_mitte_mitte = Button(text='STW',
                                        size_hint=(1, 0.01),
                                        background_color='#33cccc')
        self.main_button_mitte_mitte.bind(on_release=self.dropdown_mitte_mitte.open)
        self.mittlerer_bereich_mitte.add_widget(self.main_button_mitte_mitte)

        # Anzeige für mitte-mitte Bereich
        self.anzeige_mitte_mitte = Label(text='STW: 0.0 kn',
                                   font_size=24,
                                   color='#006666',
                                   size_hint=(1, 0.01))
        self.mittlerer_bereich_mitte.add_widget(self.anzeige_mitte_mitte)

###########

        # Rechts-mitte Bereich 
        self.rechter_bereich_mitte = BoxLayout(orientation='vertical',
                                         size_hint=(0.3, 1),
                                         spacing=2)
        self.anzeige_layout_mitte.add_widget(self.rechter_bereich_mitte)

        self.rechts_mitte_label = Label(text='Anzeige rechts-mitte',
                                  font_size=20,
                                  color='#000000',
                                  size_hint=(1, 0.01))
        self.rechter_bereich_mitte.add_widget(self.rechts_mitte_label)

        # Dropdown für rechts-mitte Bereich
        self.dropdown_rechts_mitte = DropDown()
        rechts_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        
        for text, option_id in rechts_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')

            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('rechts_mitte', btn, opt))
            self.dropdown_rechts_mitte.add_widget(btn)

        self.main_button_rechts_mitte = Button(text='Wind',
                                         size_hint=(1, 0.01),
                                         background_color='#33cccc')
        self.main_button_rechts_mitte.bind(on_release=self.dropdown_rechts_mitte.open)
        self.rechter_bereich_mitte.add_widget(self.main_button_rechts_mitte)

        # Anzeige für rechts-mitte Bereich
        self.anzeige_rechts_mitte = Label(text='Wind: 0.0 kn',
                                    font_size=24,
                                    color='#006666',
                                    size_hint=(1, 0.01))
        self.rechter_bereich_mitte.add_widget(self.anzeige_rechts_mitte)

#########
         # Links-Unten Bereich
        self.linker_bereich_unten = BoxLayout(orientation='vertical',
                                        size_hint=(0.3, 1),
                                        spacing=2)
        self.anzeige_layout_unten.add_widget(self.linker_bereich_unten)

        self.links_unten_label = Label(text='Anzeige links-unten',
                                 font_size=20,
                                 color='#000000',
                                 size_hint=(1, 0.01))
        self.linker_bereich_unten.add_widget(self.links_unten_label)

        # Dropdown für links-unten Bereich
        self.dropdown_links_unten = DropDown()
        links_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        
        for text, option_id in links_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('links_unten', btn, opt))
            self.dropdown_links_unten.add_widget(btn)

        self.main_button_links_unten = Button(text='Wassertemperatur',
                                        size_hint=(1, 0.01),
                                        background_color='#33cccc')
        self.main_button_links_unten.bind(on_release=self.dropdown_links_unten.open)
        self.linker_bereich_unten.add_widget(self.main_button_links_unten)

        # Anzeige für links-unten Bereich
        self.anzeige_links_unten = Label(text='Neigung: 0.0 m',
                                   font_size=24,
                                   color='#006666',
                                   size_hint=(1, 0.01))
        self.linker_bereich_unten.add_widget(self.anzeige_links_unten)

#########
         # Rechts-Unten Bereich
        self.rechter_bereich_unten = BoxLayout(orientation='vertical',
                                        size_hint=(0.3, 1),
                                        spacing=2)
        self.anzeige_layout_unten.add_widget(self.rechter_bereich_unten)

        self.rechts_unten_label = Label(text='Anzeige rechts-unten',
                                 font_size=20,
                                 color='#000000',
                                 size_hint=(1, 0.01))
        self.rechter_bereich_unten.add_widget(self.rechts_unten_label)

        # Dropdown für rechts-unten Bereich
        self.dropdown_rechts_unten = DropDown()
        links_options = [
            ('Tiefe', 'tiefe'),
            ('STW','speed'),
            ('Wind','wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG','log'),
            ('--', 'leer')
        ]
        
        for text, option_id in links_options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id: self.bereich_auswahl('rechts_unten', btn, opt))
            self.dropdown_rechts_unten.add_widget(btn)

        self.main_button_rechts_unten = Button(text='LOG',
                                        size_hint=(1, 0.01),
                                        background_color='#33cccc')
        self.main_button_rechts_unten.bind(on_release=self.dropdown_rechts_unten.open)
        self.rechter_bereich_unten.add_widget(self.main_button_rechts_unten)

        # Anzeige für rechts-unten Bereich
        self.anzeige_rechts_unten = Label(text='Neigung: 0.0 m',
                                   font_size=24,
                                   color='#006666',
                                   size_hint=(1, 0.01))
        self.rechter_bereich_unten.add_widget(self.anzeige_rechts_unten)

        # Timer für Live-Daten
        #Clock.schedule_interval(self.update_anzeigen, self.app.config_data.UPDATE_INTERVAL_MS/1000)

        # Speichern-Button
        self.save_button = Button(text='SPEICHERN & ZURÜCK',
                          size_hint=(0.4, 0.08),
                          bold=True,
                          background_color='#33cccc',
                          pos_hint={'center_x': 0.5, 'bottom': 0.2})
        self.save_button.bind(on_press=self.save_konfiguration)
        self.add_widget(self.save_button)

        # Standardwerte setzen
        self.aktuelle_links_oben_anzeige = anzeige_config.links_oben_anzeige
        self.aktuelle_mitte_oben_anzeige = anzeige_config.mitte_oben_anzeige
        self.aktuelle_rechts_oben_anzeige = anzeige_config.rechts_oben_anzeige
        self.aktuelle_links_mitte_anzeige = anzeige_config.links_mitte_anzeige
        self.aktuelle_mitte_mitte_anzeige = anzeige_config.mitte_mitte_anzeige
        self.aktuelle_rechts_mitte_anzeige = anzeige_config.rechts_mitte_anzeige
        self.aktuelle_links_unten_anzeige = anzeige_config.links_unten_anzeige
        self.aktuelle_rechts_unten_anzeige = anzeige_config.rechts_unten_anzeige

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    
    # Funktion zum Speichern der Konfiguration + Zurück zur Home_View
    def save_konfiguration(self, instance):
    # Globale Konfiguration aktualisieren
        anzeige_config.update_konfiguration(
            self.aktuelle_links_oben_anzeige,
            self.aktuelle_mitte_oben_anzeige,
            self.aktuelle_rechts_oben_anzeige,
            self.aktuelle_links_mitte_anzeige,
            self.aktuelle_mitte_mitte_anzeige,
            self.aktuelle_rechts_mitte_anzeige,
            self.aktuelle_links_unten_anzeige,
            self.aktuelle_rechts_unten_anzeige
        )   
        self.app.screen_manager.current ='homeview'

     # Funktion für Bereichs-Auswahl (Anzeige-Konfiguration)
    def bereich_auswahl(self, bereich, button, option_id):
        
        if bereich == 'links_oben':
            self.dropdown_links_oben.dismiss()
            self.main_button_links_oben.text = button.text
            self.aktuelle_links_oben_anzeige = option_id
        elif bereich == 'mitte_oben':
            self.dropdown_mitte_oben.dismiss()
            self.main_button_mitte_oben.text = button.text
            self.aktuelle_mitte_oben_anzeige = option_id
        elif bereich == 'rechts_oben':
            self.dropdown_rechts_oben.dismiss()
            self.main_button_rechts_oben.text = button.text
            self.aktuelle_rechts_oben_anzeige = option_id
        elif bereich == 'links_mitte':
            self.dropdown_links_mitte.dismiss()
            self.main_button_links_mitte.text = button.text
            self.aktuelle_links_mitte_anzeige = option_id
        elif bereich == 'mitte_mitte':
            self.dropdown_mitte_mitte.dismiss()
            self.main_button_mitte_mitte.text = button.text
            self.aktuelle_mitte_mitte_anzeige = option_id
        elif bereich == 'rechts_mitte':
            self.dropdown_rechts_mitte.dismiss()
            self.main_button_rechts_mitte.text = button.text
            self.aktuelle_rechts_mitte_anzeige = option_id
        elif bereich == 'links_unten':
            self.dropdown_links_unten.dismiss()
            self.main_button_links_unten.text = button.text
            self.aktuelle_links_unten_anzeige = option_id
        elif bereich == 'rechts_unten':
            self.dropdown_rechts_unten.dismiss()
            self.main_button_rechts_unten.text = button.text
            self.aktuelle_rechts_unten_anzeige = option_id
'''    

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
        # Werte aus Parser holen, sicher konvertieren
        speed = safe_float(getattr(self.app.parser, 'speed', 0.0))
        depth = safe_float(getattr(self.app.parser, 'depth', 0.0))
        wind  = safe_float(getattr(self.app.parser, 'wind' , 0.0))

        self.speed_value.text = f'{speed:.2f} kn'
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

        #config = ConfigView(app=self)
        #screen_config = Screen(name='configview')
        #screen_config.add_widget(config)
        #self.screen_manager.add_widget(screen_config)

        return self.screen_manager
