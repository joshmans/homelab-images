# homelab-images

Three small container images for a homelab, built on current Alpine.

| Image | What it is | Folder |
|---|---|---|
| `ghcr.io/joshmans/homelablabelmaker` | Drive caddy label maker (static site, port 80) | `labelmaker/` |
| `ghcr.io/joshmans/speedflux` | Speed test and ping logger for InfluxDB | `speedflux/` |
| `ghcr.io/joshmans/apcupsd-cgi` | UPS dashboard plus the stock apcupsd pages (port 80) | `apcupsd-cgi/` |

## speedflux

Settings: `INFLUX_DB_ADDRESS`, `INFLUX_DB_PORT`, `INFLUX_DB_USER`, `INFLUX_DB_PASSWORD`,
`INFLUX_DB_DATABASE`, `INFLUX_DB_TAGS`, `SPEEDTEST_INTERVAL` (minutes), `SPEEDTEST_SERVER_ID`,
`PING_INTERVAL` (seconds, 0 disables), `PING_TARGETS`, `LOG_TYPE`.

The Ookla speedtest CLI is not part of the image. The container downloads it from Ookla on
first start and verifies its checksum. Using it means accepting Ookla's licence and privacy
terms, which the container does on your behalf.

## apcupsd-cgi

Set `UPSHOSTS` and `UPSNAMES` (space separated, matching order). Mount `/config` to edit:

- `settings.json`: title, refresh, theme, `temperatureUnit` (`F` or `C`), `defaultView`
  (`dashboard` or `classic`), which values show
- `custom.css`: dashboard styling
- `multimon.conf`, `apcupsd.css`: the classic pages

## Credits and licences

- `labelmaker/` is based on the label maker created by
  [/u/tollsjo](https://www.reddit.com/user/tollsjo) for /r/homelab and packaged by
  [DavidSpek](https://github.com/DavidSpek/homelablabelmaker), licensed
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes here (layout,
  more vendors and label sizes) are under the same licence. Bundled libraries keep their
  own licences. Vendor names and logos belong to their owners.
- `speedflux/` replaces [breadlysm/speedtest-to-influxdb](https://github.com/breadlysm/speedtest-to-influxdb)
  and keeps its data layout; see `speedflux/LICENSE` (MIT).
- `apcupsd-cgi/` uses [apcupsd](http://www.apcupsd.org/) (GPL-2.0); its default page
  configuration follows [bnhf/apcupsd-cgi](https://github.com/bnhf/apcupsd-cgi).
