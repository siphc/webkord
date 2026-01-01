#!/usr/bin/env python3
"""
Minimal WebKitGTK wrapper for Discord with request blocking.
Requires: python3-gi, gir1.2-webkit2-4.1, gir1.2-gtk-3.0

Usage:
    python3 discord_wrapper.py             # Normal mode
    python3 discord_wrapper.py --discover  # Log unblocked third-party requests
"""

import argparse
import gi
import json
import sys
import tempfile
import os

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")

from gi.repository import Gtk, WebKit2, GLib

DISCORD_URL = "https://discord.com/app"
WINDOW_TITLE = "Discord"
DEFAULT_WIDTH = 1280
DEFAULT_HEIGHT = 720
BLOCKLIST_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blocklist.txt")

# Domains to ignore in discovery mode (known-good, high-volume)
IGNORE_DOMAINS = {
    "discord.com",
    "discordapp.com",
    "cdn.discordapp.com",
    "media.discordapp.net",
    "gateway.discord.gg",
    "discord.gg",
	"data"
}


def load_blocklist(path):
    """Load blocklist from file, returning list of patterns."""
    patterns = []
    try:
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    patterns.append(line)
    except FileNotFoundError:
        print(f"Warning: Blocklist not found at {path}", file=sys.stderr)
    return patterns


def patterns_to_content_blocker_json(patterns):
    """Convert simple patterns to WebKit content blocker JSON format."""
    rules = []
    for pattern in patterns:
        escaped = pattern.replace(".", r"\.")
        escaped = escaped.replace("/", r"\/")
        rules.append({
            "trigger": {"url-filter": f".*{escaped}.*"},
            "action": {"type": "block"}
        })
    return json.dumps(rules)


def extract_domain(uri):
    """Extract domain from URI for filtering."""
    try:
        if "://" in uri:
            uri = uri.split("://", 1)[1]
        domain = uri.split("/", 1)[0]
        domain = domain.split(":")[0]
        return domain
    except Exception:
        return None


class DiscordWrapper:
    def __init__(self, blocklist_path, discover_mode=False):
        self.patterns = load_blocklist(blocklist_path)
        self.discover_mode = discover_mode
        self.window = None
        self.webview = None
        self.content_manager = None
        self.filter_store = None
        self.seen_urls = set()

    def setup_content_filter(self, callback):
        """Compile and register content filter from blocklist."""
        if not self.patterns:
            callback()
            return

        store_path = os.path.join(tempfile.gettempdir(), "discord-wrapper-filters")
        os.makedirs(store_path, exist_ok=True)
        self.filter_store = WebKit2.UserContentFilterStore.new(store_path)

        blocker_json = patterns_to_content_blocker_json(self.patterns)
        json_bytes = GLib.Bytes.new(blocker_json.encode("utf-8"))

        self.filter_store.save(
            "discord-blocklist", 		# identifier
            json_bytes,					# source (bytes in JSON format)
            None,						# cancellable (ignoring)
            self._on_filter_saved,		# callback function
            callback					# passed into the callback function
        )

    def _on_filter_saved(self, store, result, callback):
        """Handle filter compilation result."""
        try:
            content_filter = store.save_finish(result)
            self.content_manager.add_filter(content_filter)
        except GLib.Error as e:
            print(f"Warning: Failed to compile content filter: {e.message}", file=sys.stderr)
        callback()

    def _is_blocked(self, uri):
        """Check if URI matches any blocklist pattern."""
        for pattern in self.patterns:
            if pattern in uri:
                return True
        return False

    def _should_log(self, uri):
        """Determine if this URI should be logged for discovery."""
        if uri in self.seen_urls:
            return False
        domain = extract_domain(uri)
        if domain in IGNORE_DOMAINS:
            return False
        if self._is_blocked(uri):
            return False
        return True

    def setup_discovery_logging(self):
        """Log unblocked third-party requests for blocklist discovery."""
        def on_resource_started(webview, resource, request):
            uri = request.get_uri()
            if self._should_log(uri):
                self.seen_urls.add(uri)
                print(f"[UNBLOCKED] {uri}", file=sys.stderr)

        self.webview.connect("resource-load-started", on_resource_started)

    def configure_settings(self):
        """Apply performance and privacy settings."""
        settings = self.webview.get_settings()

        settings.set_enable_page_cache(False)
        settings.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.NEVER)
        settings.set_enable_smooth_scrolling(False)

    def build_ui(self):
        """Create window and webview."""
        self.window = Gtk.Window(title=WINDOW_TITLE)
        self.window.set_default_size(DEFAULT_WIDTH, DEFAULT_HEIGHT)
		# closing the window ("destroy") exits the program
        self.window.connect("destroy", Gtk.main_quit)

        self.content_manager = WebKit2.UserContentManager()
        self.webview = WebKit2.WebView.new_with_user_content_manager(self.content_manager)
        self.configure_settings()

        if self.discover_mode:
            self.setup_discovery_logging()

        self.window.add(self.webview)

    def start(self):
        """Initialize and run the application."""
        self.build_ui()

        def on_filter_ready():
            self.webview.load_uri(DISCORD_URL)
            self.window.show_all()

        self.setup_content_filter(on_filter_ready)
        Gtk.main()


def main():
    parser = argparse.ArgumentParser(description="Lightweight Discord client")
    parser.add_argument(
        "--discover",
        action="store_true",
        help="Log unblocked third-party requests (for finding new endpoints to block)"
    )
    args = parser.parse_args()

    if args.discover:
        print("Discovery mode: logging unblocked third-party requests", file=sys.stderr)
        print(f"Ignoring domains: {', '.join(sorted(IGNORE_DOMAINS))}", file=sys.stderr)
        print("-" * 60, file=sys.stderr)

    app = DiscordWrapper(BLOCKLIST_PATH, discover_mode=args.discover)
    app.start()


if __name__ == "__main__":
    main()