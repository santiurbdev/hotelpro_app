from config import DB_CONFIG
from views.gui.main_window import HotelProApp


if __name__ == "__main__":
    app = HotelProApp(DB_CONFIG)
    app.mainloop()
