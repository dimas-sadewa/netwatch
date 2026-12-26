# NetWatch

Lightweight Python CLI tool for monitoring host availability and ICMP latency.

## Status
- [x] Core ICMP ping & latency parser
- [ ] External host config (JSON) & uptime logging
- [ ] Automated Telegram alert on host down
- [ ] TCP port service checker

# NetWatch

Lightweight Python CLI tool for monitoring host availability, tracking ICMP latency, and logging uptime history.

## Features
- Cross-platform ICMP ping & latency parser (Windows/Linux)
- External JSON host configuration (`targets.json`)
- Automatic CSV uptime history logging (`logs/uptime.csv`)
- Customizable CLI flags (`--config`, `--log`, `--timeout`)

## Usage