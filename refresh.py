import json
from pathlib import Path
from urllib.request import urlopen

SOURCE = "https://zxlik.github.io/tvbox-config/config.adult.json"
OUTPUT = Path(__file__).with_name("zxlik-adult-mytv.json")
MAX_BYTES = 8 * 1024 * 1024


def main():
    with urlopen(SOURCE, timeout=30) as response:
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

    contents = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    temporary = OUTPUT.with_suffix(".tmp")
    temporary.write_text(contents, encoding="utf-8")
    temporary.replace(OUTPUT)


if __name__ == "__main__":
    main()
