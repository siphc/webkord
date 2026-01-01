import gi

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")

from gi.repository import Gtk, WebKit2

DISCORD_URL = "https://discord.com/app"
WINDOW_TITLE = "Discord"
DEFAULT_WIDTH = 1280
DEFAULT_HEIGHT = 720


def main():
    # Create main window
    window = Gtk.Window(title=WINDOW_TITLE)
    window.set_default_size(DEFAULT_WIDTH, DEFAULT_HEIGHT)
    window.connect("destroy", Gtk.main_quit)

    # Create webview and load Discord
    webview = WebKit2.WebView()
    webview.load_uri(DISCORD_URL)

    window.add(webview)
    window.show_all()

    Gtk.main()


if __name__ == "__main__":
    main()