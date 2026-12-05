import json
from pathlib import Path
from urllib.request import urlopen

ADULT = "https://zxlik.github.io/tvbox-config/config.adult.json"
CN_FAST = "https://longge83.github.io/tvbox-merged/tvbox-cn-fast.json"
HARVESTER = "https://raw.githubusercontent.com/wwen1333/tvbox-source-harvester/main/output/tvbox.json"
CHINESE_LIVE = "https://iptv-org.github.io/iptv/languages/zho.m3u"
MAX_BYTES = 8 * 1024 * 1024


def fetch_config(source):
    with urlopen(source, timeout=30) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("Upstream configuration exceeds the download limit")

    config = json.loads(body)
    if not isinstance(config, dict):
        raise ValueError("Expected a TVBox configuration object")
    sites = config.get("sites")
    if not isinstance(sites, list) or not sites or not all(
        isinstance(site, dict) for site in sites
    ):
        raise ValueError("Upstream configuration has no valid site list")

    flags = config.get("flags")
    if flags == {}:
        config["flags"] = []
    elif flags is not None and not (
        isinstance(flags, list) and all(isinstance(flag, str) for flag in flags)
    ):
        raise ValueError("Unexpected flags format in upstream configuration")

    return config


def write_config(filename, config):
    output = Path(__file__).with_name(filename)
    contents = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    temporary = output.with_suffix(".tmp")
    temporary.write_text(contents, encoding="utf-8")
    temporary.replace(output)


def general_config():
    config = fetch_config(CN_FAST)
    sites = config["sites"]
    known_apis = {site.get("api", "").rstrip("/") for site in sites}
    known_keys = {site.get("key") for site in sites}
    for site in fetch_config(HARVESTER)["sites"]:
        api = site.get("api", "").rstrip("/")
        key = "harvester-" + str(site.get("key", ""))
        if site.get("type") not in (0, 1) or not api.startswith(("http://", "https://")):
            continue
        if api in known_apis or key in known_keys:
            continue
        sites.append({**site, "key": key})
        known_apis.add(api)
        known_keys.add(key)

    lives = config.setdefault("lives", [])
    if not any(live.get("url") == CHINESE_LIVE for live in lives):
        lives.append({"name": "IPTV-org 中文频道", "type": 0, "url": CHINESE_LIVE})
    return config


def combined_config(general, adult):
    combined = dict(general)
    known_keys = {site.get("key") for site in general["sites"]}
    sites = list(general["sites"])
    for number, site in enumerate(adult["sites"], start=1):
        key = f"zxlik-adult-{number}-{site.get('key') or 'site'}"
        while key in known_keys:
            key += "-zxlik"
        known_keys.add(key)
        sites.append({**site, "key": key})
    combined["sites"] = sites

    for field in ("lives", "parses", "rules", "flags", "ads"):
        entries = list(general.get(field) or [])
        for entry in adult.get(field) or []:
            if entry not in entries:
                entries.append(entry)
        if entries:
            combined[field] = entries
    return combined


def main():
    adult = fetch_config(ADULT)
    general = general_config()
    write_config("zxlik-adult-mytv.json", adult)
    write_config("mytv-general.json", general)
    write_config("mytv-all.json", combined_config(general, adult))


if __name__ == "__main__":
    main()
