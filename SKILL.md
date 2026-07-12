---
name: genTech-shop
version: 0.1.0
description: Gaming intelligence for AI agents — deals, releases, POE2 builds, hub status
author: GenTech Labs
repository: https://github.com/ProtoJay4789/genTech-shop
tags:
  - gaming
  - steam
  - poe2
  - deals
  - mcp
  - agent-kit
---

# 🛒 GenTech Shop

Gaming intelligence tools for AI agents and humans.

## Tools

### `gaming_deals`
Check current Steam wishlist deals and discounts.
- **Input:** `username` ("jordan" | "vanito"), optional `platform`
- **Output:** Array of game deals with prices and discounts

### `release_calendar`
Upcoming game releases for tracked titles.
- **Input:** Optional `from_date`, `to_date`, `genres`
- **Output:** Array of upcoming releases

### `poe2_build_health`
Path of Exile 2 patch health for tracked builds.
- **Input:** Optional `class_name`
- **Output:** Current patch + per-build health status

### `gaming_hub_status`
Sync status and available data on the gaming hub.
- **Input:** None
- **Output:** Data sources, last sync, builds tracked

## Installation

```bash
git clone https://github.com/ProtoJay4789/genTech-shop.git
cd genTech-shop
pip install -e .
```

## Requirements

- Python 3.10+
- Access to GenTech vault data (local or remote)

## Related

- [GenTech Agent Kit](https://github.com/ProtoJay4789/genTech-agent-kit)
- [GenTech Labs Portfolio](https://github.com/ProtoJay4789/ProtoJay4789.github.io)
