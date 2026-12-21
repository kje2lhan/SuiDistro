"""Regression tests for the website's versioned download links."""

from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from hooks.sui_version import on_config, on_files, on_page_markdown


@pytest.fixture
def site_config(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "Changelog.md").write_text("### Sui 0.75Z\n### Sui 0.75Y\n", encoding="utf-8")
    for name in (
        "Sui075-0.75Z-full-jar-with-dependencies.jar",
        "Sui075-0.75Z-full-minimal.jar",
        "Sui075-0.75Y-full-jar-with-dependencies.jar",
        "sui-mainframe-integration-1.0.0-SNAPSHOT-jar-with-dependencies.jar",
    ):
        (tmp_path / name).touch()
    return {
        "docs_dir": str(docs),
        "nav": [{"Release notes": [{"Changelog": "Changelog.md"}]}],
        "extra": {"download_base": "https://raw.githubusercontent.com/kje2lhan/SuiDistro/main"},
    }


def test_downloads_match_current_version(site_config):
    extra = on_config(site_config)["extra"]
    assert extra["sui_version"] == "0.75Z"
    assert extra["sui_full_url"].endswith("/Sui075-0.75Z-full-jar-with-dependencies.jar")
    assert extra["sui_minimal_url"].endswith("/Sui075-0.75Z-full-minimal.jar")
    assert extra["zui_url"].endswith(
        "/sui-mainframe-integration-1.0.0-SNAPSHOT-jar-with-dependencies.jar"
    )
    markdown = "{{ sui_full_url }} {{ sui_minimal_url }} {{ zui_url }} {{ other }}"
    rendered = on_page_markdown(markdown, None, site_config, None)
    for key in ("sui_full_url", "sui_minimal_url", "zui_url"):
        assert extra[key] in rendered
    assert "{{ other }}" in rendered
    assert "/releases/latest/download/" not in rendered


def test_full_jar_preferred_over_legacy_name(site_config):
    root = Path(site_config["docs_dir"]).parent
    legacy = root / "Sui075-0.75Z-jar-with-dependencies.jar"
    legacy.touch()
    assert "-full-" in on_config(site_config)["extra"]["sui_full_url"]
    (root / "Sui075-0.75Z-full-jar-with-dependencies.jar").unlink()
    assert on_config(site_config)["extra"]["sui_full_url"].endswith("/" + legacy.name)


@pytest.mark.parametrize(
    "filename",
    [
        "Sui075-0.75Z-full-jar-with-dependencies.jar",
        "Sui075-0.75Z-full-minimal.jar",
        "sui-mainframe-integration-1.0.0-SNAPSHOT-jar-with-dependencies.jar",
    ],
)
def test_missing_download_fails_build(site_config, filename):
    (Path(site_config["docs_dir"]).parent / filename).unlink()
    with pytest.raises(ValueError, match="Expected one committed JAR"):
        on_config(site_config)


def test_new_changelog_entry_selects_new_jars(site_config):
    docs = Path(site_config["docs_dir"])
    (docs / "Changelog.md").write_text("### Sui 0.76A\n### Sui 0.75Z\n", encoding="utf-8")
    for variant in ("full-jar-with-dependencies", "full-minimal"):
        (docs.parent / f"Sui076-0.76A-{variant}.jar").touch()
    extra = on_config(site_config)["extra"]
    assert extra["sui_version"] == "0.76A"
    assert "/Sui076-0.76A-" in extra["sui_full_url"]
    assert "/Sui076-0.76A-" in extra["sui_minimal_url"]


def test_release_notes_are_discovered_and_sorted(site_config):
    docs = Path(site_config["docs_dir"])
    for version in ("0.76B", "0.76A", "0.75Z", "0.100A", "0.76B10", "0.76B2"):
        (docs / f"ReleaseNotes-{version}.md").touch()
    nav = on_config(site_config)["nav"][0]["Release notes"]
    assert [next(iter(entry)) for entry in nav] == [
        "Changelog", "0.100A", "0.76B10", "0.76B2", "0.76B", "0.76A", "0.75Z"
    ]


def test_site_fixes_links_and_legacy_anchor_without_modifying_sources(site_config):
    class File:
        src_uri = "ReleaseNotes-0.75Z.md"

    class Page:
        file = File()

    markdown = (
        "[README](../README.md) [Connection](ConnDB.md#timeout) "
        "[Layout](MainWindowLayout.md)\n"
        "### Requirements and gating (`Sui.java`)"
    )
    rendered = on_page_markdown(markdown, Page(), site_config, None)
    assert "github.com/kje2lhan/SuiDistro/blob/main/README.md" in rendered
    assert "github.com/kje2lhan/SuiDistro/blob/main/docs/ConnDB.md#timeout" in rendered
    assert "github.com/kje2lhan/SuiDistro/blob/main/docs/MainWindowLayout.md" in rendered
    assert "{#requirements-and-gating}" in rendered
    assert on_page_markdown(rendered, Page(), site_config, None) == rendered


def test_website_files_override_release_managed_files(site_config):
    files_module = pytest.importorskip("mkdocs.structure.files")
    root = Path(site_config["docs_dir"]).parent
    website = root / "website"
    website.mkdir()
    (website / "index.md").write_text("Website home", encoding="utf-8")
    (root / "docs" / "index.md").write_text("Release home", encoding="utf-8")
    site_config.update(site_dir=str(root / "site"), use_directory_urls=True)
    files = files_module.Files([
        files_module.File("index.md", site_config["docs_dir"], site_config["site_dir"], True)
    ])
    on_files(files, site_config)
    assert len(files) == 1
    assert Path(files.get_file_from_path("index.md").abs_src_path).read_text() == "Website home"


def test_strict_build_with_new_release_and_guide(tmp_path):
    pytest.importorskip("mkdocs")
    pytest.importorskip("material")
    root = Path(__file__).resolve().parents[1]
    for directory in ("docs", "website", "hooks"):
        shutil.copytree(root / directory, tmp_path / directory)
    shutil.copy(root / "mkdocs.yml", tmp_path)
    changelog = tmp_path / "docs" / "Changelog.md"
    changelog.write_text(
        "### Sui 0.99A\n\n" + changelog.read_text(encoding="utf-8"), encoding="utf-8"
    )
    (tmp_path / "docs" / "ReleaseNotes-0.99A.md").write_text("# New release\n", encoding="utf-8")
    (tmp_path / "docs" / "NewGuide.md").write_text("# New guide\n", encoding="utf-8")
    for name in (
        "Sui099-0.99A-full-jar-with-dependencies.jar",
        "Sui099-0.99A-full-minimal.jar",
        "sui-mainframe-integration-1.0.0-SNAPSHOT-jar-with-dependencies.jar",
    ):
        (tmp_path / name).touch()
    subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--strict"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )
    site = tmp_path / "site"
    home = (site / "index.html").read_text(encoding="utf-8")
    download = (site / "download" / "index.html").read_text(encoding="utf-8")
    assert "ReleaseNotes-0.99A/" in home
    assert "Sui099-0.99A-full-jar-with-dependencies.jar" in download
    assert (site / "NewGuide" / "index.html").is_file()
    assert (site / "CNAME").read_text(encoding="utf-8").strip() == "sui.nu"
