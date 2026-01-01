# Program Flow
`main()` handles command-line arguments with `argparse`. On flag `--discover`, the program should print something like this to `stderr`:
```
Discovery mode: logging unblocked third-party requests
Ignoring domains: cdn.discordapp.com, discord.com, discord.gg, discordapp.com, gateway.discord.gg, media.discordapp.net
------------------------------------------------------------
```

We create a `DiscordWrapper` object with a list of pattern strings (e.g. `['sentry.io', '/api/v9/science', '/api/v9/metrics']`) and a boolean flag. Finally we hand flow over to the `start()` method.

`start()` calls `build_ui()` which sets up a WebKit window -> webview -> content manager + web context. `build_ui()` also configures WebKit.

At this point, if discovery mode is ON, the webview signal `resource-load-started` is mapped to a callback function that checks for strict domain match and uniqueness (no two identical requests are logged).

`start()` then calls `setup_content_filter()` which creates a `UserContentFilterStore` object and then compiles ("saves") the content filter to it. The `save()` function has a callback `_on_filter_saved()` when done, which retrives the compiled filter and applies it to the content manager created earlier.

At this point, we go back to `start()`, loads the web app, and renders the window.