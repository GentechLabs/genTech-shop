"""GenTech Shop — Gaming intelligence MCP server.

Provides 4 tools for gaming data: deals, releases, POE2 builds, hub status.
"""

import json
import os
from datetime import datetime, timezone
from typing import Optional

from mcp.server.fastmcp import FastMCP

# ─── Vault Path ───────────────────────────────────────────────────────────────

VAULT_PATH = os.environ.get("GENTECH_VAULT", "/root/vaults/gentech")
GAMING_DIR = os.path.join(VAULT_PATH, "Gaming")

# ─── Server Init ──────────────────────────────────────────────────────────────

mcp = FastMCP("genTech-shop")


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _read_json(path: str) -> dict:
    """Read and parse a JSON file, returning empty dict on failure."""
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _vault_path(*parts: str) -> str:
    """Build an absolute vault path from parts."""
    return os.path.join(VAULT_PATH, *parts)


def _gaming_path(*parts: str) -> str:
    """Build a path inside the Gaming directory."""
    return os.path.join(GAMING_DIR, *parts)


# ─── Tool 1: gaming_deals ─────────────────────────────────────────────────────

@mcp.tool()
def gaming_deals(username: str = "jordan", platform: str = "steam") -> str:
    """Check current wishlist deals and discounts for a user.

    Args:
        username: User to check deals for ("jordan" or "vanito")
        platform: Platform to check (default: "steam")

    Returns:
        JSON string with current deals and prices
    """
    username = username.lower().strip()

    # Map usernames to wishlist files
    wishlist_files = {
        "jordan": "wishlist-jordan.html",
        "vanito": "wishlist-vanito.html",
        "vanito2": "wishlist-vanito.html",
    }

    filename = wishlist_files.get(username)
    if not filename:
        return json.dumps({"error": f"Unknown user '{username}'", "deals": []})

    filepath = _gaming_path(filename)
    try:
        with open(filepath) as f:
            content = f.read()
    except FileNotFoundError:
        # Try alternate locations
        alt_paths = [
            _vault_path("Gaming", filename),
            _vault_path("Gaming", "wishlist-vanito.html"),
        ]
        for alt in alt_paths:
            try:
                with open(alt) as f:
                    content = f.read()
                    break
            except FileNotFoundError:
                continue
        else:
            return json.dumps({"error": f"No wishlist found for '{username}'", "deals": []})

    # Parse HTML wishlist — extract game entries
    import re
    deals = []

    # Try Steam wishlist format (table rows with links and prices)
    rows = re.findall(
        r"<tr[^>]*>.*?</tr>",
        content,
        re.IGNORECASE | re.DOTALL
    )
    for row in rows:
        title_match = re.search(r'<a[^>]*>([^<]+)</a>', row)
        price_match = re.search(r'\$?([\d.]+)', row)
        if title_match:
            deals.append({
                "game": title_match.group(1).strip(),
                "price": f"${price_match.group(1)}" if price_match else "N/A",
                "platform": platform,
            })

    # If no table rows, try extracting links directly
    if not deals:
        links = re.findall(r'<a\s+href=[\'"]([^\'"]+)[\'"][^>]*>([^<]+)</a>', content)
        for url, title in links:
            if "store.steampowered" in url:
                deals.append({
                    "game": title.strip(),
                    "url": url,
                    "platform": "steam",
                })

    if not deals:
        deals.append({
            "note": f"Wishlist file found ({len(content)} bytes), but no structured deals parsed"
        })

    return json.dumps({"username": username, "platform": platform, "deals": deals}, indent=2)


# ─── Tool 2: release_calendar ─────────────────────────────────────────────────

@mcp.tool()
def release_calendar(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    genres: Optional[str] = None,
) -> str:
    """Get upcoming game releases for tracked titles.

    Args:
        from_date: Start date (YYYY-MM-DD), defaults to today
        to_date: End date (YYYY-MM-DD), defaults to +3 months
        genres: Comma-separated genre filter (optional)

    Returns:
        JSON string with upcoming game releases
    """
    # Read installed games to know what titles we track
    installed = _read_json(_gaming_path("installed-games.json"))
    owned_games = installed.get("games", [])

    # Read patch data for POE2 context
    patch_data = _read_json(_gaming_path("patch-data.json"))

    # Build tracked titles list
    tracked = [g.get("name", "") for g in owned_games if isinstance(g, dict)]
    if not tracked:
        # Fallback: use POE2 builds as tracked titles
        characters = _read_json(_gaming_path("poe2-characters.json"))
        for c in characters.get("characters", []):
            tracked.append(c.get("alias", c.get("class", "")))

    # Read meta builds for additional tracked content
    meta = _read_json(_gaming_path("poe2-meta-builds.json"))

    result = {
        "tracked_titles": tracked[:20],
        "meta_builds": list(meta.keys())[:10] if isinstance(meta, dict) else [],
        "current_patch": patch_data.get("current_version", "unknown"),
        "period": {
            "from": from_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "to": to_date or "",
        },
        "note": "Release calendar data sourced from tracked wishlist + POE2 builds. Web enrichment available for detailed release dates.",
    }

    return json.dumps(result, indent=2)


# ─── Tool 3: poe2_build_health ────────────────────────────────────────────────

@mcp.tool()
def poe2_build_health(class_name: Optional[str] = None) -> str:
    """Check Path of Exile 2 patch health for tracked builds.

    Args:
        class_name: Filter by class name (e.g. "monk", "warrior"). Omit for all builds.

    Returns:
        JSON string with current patch status and per-build health
    """
    # Read patch history
    patch_log = _read_json(_gaming_path("POE-2", "patch-notes-log.json"))
    patch_data = _read_json(_gaming_path("patch-data.json"))
    build_health = _read_json(_gaming_path("build-health.json"))

    # Read character builds
    characters_data = _read_json(_gaming_path("poe2-characters.json"))
    characters = characters_data.get("characters", [])

    # Individual character files — each has different structure
    char_files = {
        "monk": "poe2-jordan-monk.json",
        "warrior": "poe2-warrior.json",
        "vanito": "poe2-vanito.json",
    }

    builds = []
    filter_class = class_name.lower().strip() if class_name else None

    for char_file_key, char_filename in char_files.items():
        if filter_class and filter_class != char_file_key:
            continue
        char_data = _read_json(_gaming_path(char_filename))

        # Handle varying structures
        # monk: {"character": {...}, "skills": [...], ...}
        # warrior: {"characters": [{...}]}
        # vanito: {"player": "...", "skills": [...], ...}
        if "character" in char_data:
            char_info = char_data["character"]
        elif "characters" in char_data and char_data["characters"]:
            char_info = char_data["characters"][0]
        else:
            char_info = char_data

        build_entry = {
            "id": char_file_key,
            "class": char_info.get("class", char_file_key.title()),
            "level": char_info.get("level", "?"),
            "ascendancy": char_info.get("ascendancy", ""),
            "last_updated": char_info.get("lastUpdated", char_data.get("lastUpdated", "")),
        }
        builds.append(build_entry)

    # Compile patch history
    patches = []
    if isinstance(patch_log, list):
        patches = patch_log[-10:]
    elif isinstance(patch_log, dict):
        patches_list = patch_log.get("patches", patch_log.get("history", []))
        patches = patches_list[-10:] if patches_list else [patch_log]

    result = {
        "current_patch": patch_data.get("current_version", patch_data.get("status", "unknown")),
        "patches_checked": len(patch_data.get("patches", [])),
        "build_health": {
            "status": build_health.get("build", {}).get("health_status", "unknown"),
            "score": build_health.get("build", {}).get("health_score", 0),
        },
        "builds": builds,
        "recent_patches": patches[:5] if patches else [],
    }

    return json.dumps(result, indent=2)


# ─── Tool 4: gaming_hub_status ────────────────────────────────────────────────

@mcp.tool()
def gaming_hub_status() -> str:
    """Get the current sync status and available data on the gaming hub.

    Returns:
        JSON string with hub sync status, data sources, and tracked items
    """
    # Scan Gaming directory for data sources
    data_sources = []
    if os.path.isdir(GAMING_DIR):
        for fname in sorted(os.listdir(GAMING_DIR)):
            fpath = os.path.join(GAMING_DIR, fname)
            if os.path.isfile(fpath) and fname.endswith(".json"):
                fsize = os.path.getsize(fpath)
                data_sources.append({"file": fname, "size_bytes": fsize})

    # Count character builds
    characters = _read_json(_gaming_path("poe2-characters.json"))
    build_count = len(characters.get("characters", []))

    # Read patch log for freshness
    patch_log = _read_json(_gaming_path("POE-2", "patch-notes-log.json"))

    # Hub HTML files
    hub_files = [f for f in os.listdir(GAMING_DIR) if f.endswith(".html")] if os.path.isdir(GAMING_DIR) else []

    # Get vault git info for last sync
    git_head = ""
    try:
        git_ref = _vault_path(".git", "refs", "heads", "main")
        if os.path.isfile(git_ref):
            with open(git_ref) as f:
                git_head = f.read().strip()[:12]
    except Exception:
        pass

    result = {
        "hub_url": "https://ProtoJay4789.github.io/gaming/",
        "data_sources": len(data_sources),
        "json_files": len(data_sources),
        "hub_pages": len(hub_files),
        "builds_tracked": build_count,
        "last_sync_hint": f"git HEAD {git_head}" if git_head else "see individual file timestamps",
        "data_sources_list": data_sources[:15],
        "hub_pages_list": sorted(hub_files),
    }

    return json.dumps(result, indent=2)


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    transport = sys.argv[1] if len(sys.argv) > 1 else "stdio"
    mcp.run(transport=transport)
