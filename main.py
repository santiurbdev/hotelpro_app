from config import DB_CONFIG
from views.gui.login_window import LoginWindow
from views.gui.main_view import HotelProApp


def main():
    app = HotelProApp(DB_CONFIG, current_user=None, start_hidden=True)

    def on_login_success(user_data: dict):
        app.set_current_user(user_data)
        app.deiconify()
        app.lift()

    LoginWindow(app, app.db, on_login_success)
    app.mainloop()


if __name__ == "__main__":
    main()