/*	Build:
	gcc -o demo demo.c $(pkg-config --cflags --libs gtk+-3.0 webkit2gtk-4.1)
*/

#include <gtk/gtk.h>
#include <webkit2/webkit2.h>

static const char *DISCORD_URL = "https://discord.com/app";
static const char *WINDOW_TITLE = "Discord";
static const int DEFAULT_WIDTH = 1280;
static const int DEFAULT_HEIGHT = 720;


int main(int argc, char *argv[])
{
    gtk_init(&argc, &argv);

    // Create main window
    GtkWidget *window = gtk_window_new(GTK_WINDOW_TOPLEVEL);
    gtk_window_set_title(GTK_WINDOW(window), WINDOW_TITLE);
    gtk_window_set_default_size(GTK_WINDOW(window), DEFAULT_WIDTH, DEFAULT_HEIGHT);
    g_signal_connect(window, "destroy", G_CALLBACK(gtk_main_quit), NULL);

    // Create webview and load Discord
    WebKitWebView *webview = WEBKIT_WEB_VIEW(webkit_web_view_new());
    webkit_web_view_load_uri(webview, DISCORD_URL);

    gtk_container_add(GTK_CONTAINER(window), GTK_WIDGET(webview));
    gtk_widget_show_all(window);

    gtk_main();

    return 0;
}