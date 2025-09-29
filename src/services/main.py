from services import config
from gui.display import SpeedDisplay

def main():
    app = SpeedDisplay(config)
    app.mainloop()

if __name__ == "__main__":
    main()
