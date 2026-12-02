"""Documentation is executed: every Python block runs, and quoted figures are real."""

from __future__ import annotations

import json
import re

import pytest
from conftest import EXPORTS_DIR, ROOT

from state_owned_ases.manifest import dataset_summary
from state_owned_ases.schema import COLUMNS, Dataset

pytestmark = pytest.mark.behavior

DOC_FILES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
PYTHON_BLOCK = re.compile(r"^```python\n(.*?)^```", re.MULTILINE | re.DOTALL)


def python_blocks() -> list[tuple[str, str]]:
    return [
        (f"{path.name}#{i}", block)
        for path in DOC_FILES
        for i, block in enumerate(PYTHON_BLOCK.findall(path.read_text(encoding="utf-8")))
    ]


def test_docs_have_python_examples() -> None:
    assert len(python_blocks()) >= 4


@pytest.mark.parametrize(("where", "code"), python_blocks(), ids=lambda v: v[:20])
def test_python_block_runs(
    where: str, code: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(ROOT)
    exec(compile(code, where, "exec"), {"__name__": "__docs__"})  # noqa: S102
    assert capsys.readouterr().out, f"{where} printed nothing"


def test_readme_dictionary_lists_every_column() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    documented = re.findall(r"^\| `(\w+)` \|", readme, re.MULTILINE)
    assert tuple(documented) == COLUMNS


def test_quoted_figures_match_data(majority: Dataset, minority: Dataset) -> None:
    big, small = dataset_summary(majority), dataset_summary(minority)
    index = (ROOT / "docs" / "index.md").read_text(encoding="utf-8")
    for label, key in [
        ("ASes", "records"),
        ("Organizations (AS2Org IDs)", "organizations"),
        ("Owning countries", "ownership_countries"),
        ("ASes of foreign subsidiaries", "foreign_subsidiary_ases"),
    ]:
        assert f"| {label} | {big[key]} | {small[key]} |" in index
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"{big['records']} ASes of companies" in readme
    assert f"partial list of {small['records']} minority" in readme
    assert f"{big['foreign_subsidiary_ases']} ASes of state-owned operators" in readme


def test_no_python_blocks_left_unexecuted() -> None:
    # Guard against blocks the regex would miss (e.g. "```py" or indented fences).
    for path in DOC_FILES:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*```py(?!thon)", text, re.MULTILINE), path


def test_zenodo_metadata_matches_citation_file() -> None:
    """Zenodo reads ``.zenodo.json`` instead of ``CITATION.cff``; they must not drift."""
    zenodo = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    folded = " ".join(citation.split())

    assert zenodo["upload_type"] == "dataset"
    assert f'title: "{zenodo["title"]}"' in citation
    assert zenodo["description"] in folded
    assert f"license: {zenodo['license'].upper()}" in citation
    for keyword in zenodo["keywords"]:
        assert f"  - {keyword}\n" in citation
    top_level_authors = citation.split("repository-code:")[0]
    names = re.findall(r"family-names: (.+)\n\s+given-names: (.+)\n", top_level_authors)
    assert [creator["name"] for creator in zenodo["creators"]] == [
        f"{family}, {given}" for family, given in names
    ]
    paper_doi = zenodo["related_identifiers"][0]["identifier"]
    assert f"doi: {paper_doi}" in citation


def test_hugging_face_card_matches_exports() -> None:
    """The Hugging Face dataset card repeats counts, checksums and columns from the exports."""
    card = (ROOT / "huggingface" / "README.md").read_text(encoding="utf-8")
    manifest = json.loads((EXPORTS_DIR / "MANIFEST.json").read_text(encoding="utf-8"))

    for dataset in manifest["datasets"]:
        parquet = next(f for f in dataset["files"] if f["format"] == "parquet")
        assert f"    path: {parquet['path']}\n" in card
        assert f"| `{parquet['path']}` | `{parquet['sha256']}` |" in card
        counts = " | ".join(
            str(dataset[key])
            for key in (
                "records",
                "organizations",
                "conglomerates",
                "ownership_countries",
                "foreign_subsidiary_ases",
            )
        )
        assert f"| {counts} |" in card
    documented = re.findall(r"^\| `(\w+)` \|", card, re.MULTILINE)
    assert tuple(documented) == COLUMNS
