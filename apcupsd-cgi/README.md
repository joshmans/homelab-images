# apcupsd dashboard

A web status page for one or more UPSes monitored by apcupsd, on this server or others. It has a
dashboard you can configure, plus the classic apcupsd pages.

It does not talk to the UPS itself. Point it at running apcupsd network servers, such as the Unraid
APC UPS daemon (port `3551`).

## Setup

| Setting | Variable or path | Example |
|---|---|---|
| UPS hosts, space separated | `UPSHOSTS` | `192.168.1.10 192.168.1.11` |
| UPS names, in the same order | `UPSNAMES` | `Rack Office` |
| Settings files | `/config` | `/mnt/user/appdata/apcupsd-dashboard` |

Open the WebUI on port `3552` in the Unraid template (`80` inside the container).

## Customising

These files appear in the config folder on first start:

| File | What it changes |
|---|---|
| `settings.json` | Title, refresh time, theme, `temperatureUnit` (`F` or `C`), `defaultView` (`dashboard` or `classic`), which values show and when they warn |
| `custom.css` | Dashboard styling |
| `multimon.conf`, `apcupsd.css` | The classic pages |

## Credits and licences

Uses [apcupsd](http://www.apcupsd.org/) (GPL-2.0). The default page configuration follows
[bnhf/apcupsd-cgi](https://github.com/bnhf/apcupsd-cgi).

Problems and requests: [open an issue](https://github.com/joshmans/homelab-images/issues).
