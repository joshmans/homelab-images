# SpeedFlux logger

Runs Ookla speed tests and pings on a schedule and writes the results to InfluxDB, ready for Grafana.
It keeps the measurements, fields and tags of
[breadlysm SpeedFlux](https://github.com/breadlysm/speedtest-to-influxdb), so existing dashboards keep working.

There is no web page. Check the container log to see results.

## Before you start

You need InfluxDB 1.x, or 2.x through its 1.x compatibility API. Create the database first.

## Settings

| Setting | Variable | Template default |
|---|---|---|
| InfluxDB address | `INFLUX_DB_ADDRESS` | (required) |
| InfluxDB port | `INFLUX_DB_PORT` | `8086` |
| InfluxDB user | `INFLUX_DB_USER` | empty |
| InfluxDB password | `INFLUX_DB_PASSWORD` | empty |
| Database | `INFLUX_DB_DATABASE` | `speedtest` |
| Minutes between speed tests | `SPEEDTEST_INTERVAL` | `150` |
| Seconds between pings (`0` turns them off) | `PING_INTERVAL` | `60` |
| Ping targets, comma separated | `PING_TARGETS` | `1.1.1.1,8.8.8.8` |
| Tags to record (`*` for all) | `INFLUX_DB_TAGS` | `isp, external_ip, server_id, server_name, server_location, speedtest_url` |
| Speed test server | `SPEEDTEST_SERVER_ID` | automatic |
| Log level (`info` or `debug`) | `LOG_TYPE` | `info` |

## Ookla licence

The Ookla speedtest CLI is not part of the image. The container downloads it from Ookla on first start
and verifies its checksum. Using it means accepting Ookla's licence and privacy terms, which the
container does on your behalf.

## Licence

MIT, see [LICENSE](https://github.com/joshmans/homelab-images/blob/main/speedflux/LICENSE).

Problems and requests: [open an issue](https://github.com/joshmans/homelab-images/issues).
