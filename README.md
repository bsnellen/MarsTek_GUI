# MarsTek GUI

Project tracking for MarsTek battery tools and a future graphical interface.

## Current tasks

- [x] Add a Python API call to retrieve the battery SoC value.

## Battery SoC

Enable the Marstek Local API in the Marstek app. The computer and battery must be on the same local network.

```bash
python3 marstek_soc.py BATTERY_IP
```

The default UDP port is `30000`. Use `--port` or `--timeout` to override the defaults:

```bash
python3 marstek_soc.py BATTERY_IP --port 30000 --timeout 5
```

The command sends the official `Bat.GetStatus` JSON-RPC request and prints the returned `soc` percentage.
