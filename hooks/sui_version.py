"""MkDocs hook: expose the current Sui version and substitute {{ key }} placeholders.

The version is read from the first "### Sui <version>" heading in docs/Changelog.md.
Download links use matching jars committed alongside the docs. Website-only files
live outside the release-managed docs directory. Release notes are added to the nav
automatically, and placeholders are only replaced for keys that exist in `extra`.
"""

import re
from pathlib import Path
from urllib.parse import quote

PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def on_config(config):
    changelog = Path(config["docs_dir"]) / "Changelog.md"
    match = re.search(r"^###\s+Sui\s+(\S+)", changelog.read_text(encoding="utf-8"), re.MULTILINE)
    config["extra"]["sui_version"] = match.group(1) if match else "unknown"
    version = config["extra"]["sui_version"]
    root = changelog.parent.parent
    patterns = {
        "sui_full_url": (
            f"Sui*-{version}-full-jar-with-dependencies.jar",
            f"Sui*-{version}-jar-with-dependencies.jar",
        ),
        "sui_minimal_url": (f"Sui*-{version}-*minimal.jar",),
        "zui_url": ("sui-mainframe-integration-*-jar-with-dependencies.jar",),
    }
    for key, candidates in patterns.items():
        for pattern in candidates:
            jars = sorted(path for path in root.glob(pattern) if path.is_file())
            if jars:
                break
        if len(jars) != 1:
            raise ValueError(f"Expected one committed JAR for {key} (Sui {version}), found {len(jars)}")
        config["extra"][key] = f'{config["extra"]["download_base"].rstrip("/")}/{quote(jars[0].name)}'

    def version_key(path):
        return [
            (1, int(part)) if part.isdigit() else (0, part.lower())
            for part in re.findall(r"\d+|\D+", path.stem.removeprefix("ReleaseNotes-"))
        ]

    notes = sorted(changelog.parent.glob("ReleaseNotes-*.md"), key=version_key, reverse=True)
    for section in config["nav"]:
        if "Release notes" in section:
            section["Release notes"].extend(
                {path.stem.removeprefix("ReleaseNotes-"): path.name} for path in notes
            )
            break
    else:
        raise ValueError("Missing Release notes section in navigation")
    return config


def on_files(files, config):
    from mkdocs.structure.files import File

    website = Path(config["docs_dir"]).parent / "website"
    if not website.is_dir():
        raise ValueError(f"Missing website files: {website}")
    for path in website.rglob("*"):
        if path.is_file():
            uri = path.relative_to(website).as_posix()
            existing = files.get_file_from_path(uri)
            if existing is not None:
                files.remove(existing)
            files.append(File(uri, str(website), config["site_dir"], config["use_directory_urls"]))
    return files


def on_page_markdown(markdown, page, config, files):
    extra = config["extra"]

    # These source documents are not published under docs_dir.
    for source, target in (
        ("../README.md", "README.md"),
        ("ConnDB.md", "docs/ConnDB.md"),
        ("MainWindowLayout.md", "docs/MainWindowLayout.md"),
    ):
        markdown = markdown.replace(
            f"]({source}", f"](https://github.com/kje2lhan/SuiDistro/blob/main/{target}"
        )
    if page is not None and page.file.src_uri == "ReleaseNotes-0.75Z.md":
        markdown = re.sub(
            r"^### Requirements and gating \(`Sui\.java`\)[ \t]*$",
            r"\g<0> {#requirements-and-gating}",
            markdown,
            flags=re.MULTILINE,
        )

    def replace(m):
        value = extra.get(m.group(1))
        return str(value) if isinstance(value, (str, int, float)) else m.group(0)

    return PLACEHOLDER.sub(replace, markdown)
