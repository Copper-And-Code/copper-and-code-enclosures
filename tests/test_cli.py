# SPDX-License-Identifier: MIT
import json
from dataclasses import replace

from cc_enclosures.__main__ import main
from cc_enclosures.layouts import coupon_button


def _manifest(folder):
    return json.loads((folder / "manifest.json").read_text())


def test_build_writes_files_and_a_manifest_with_the_checks(tmp_path):
    assert main(["build", "coupon_button", "--out", str(tmp_path)]) == 0
    out = tmp_path / "coupon_button"
    m = _manifest(out)
    assert m["ready"] is True
    assert {c["check"] for c in m["checks"]} == {"fits printer", "one solid", "closed mesh"}
    assert all(c["ok"] for c in m["checks"])
    assert m["parts"][0]["files"] == ["coupon_button_plate.step", "coupon_button_plate.stl"]
    assert all((out / f).is_file() for f in m["parts"][0]["files"])


def test_failed_check_is_written_into_the_manifest(tmp_path):
    assert main(["build", "coupon_button", "--out", str(tmp_path), "--bed-margin", "125"]) == 1
    m = _manifest(tmp_path / "coupon_button")
    assert m["ready"] is False
    assert [c["check"] for c in m["checks"] if not c["ok"]] == ["fits printer"]


def test_rebuild_removes_its_own_old_files_only(tmp_path):
    out = tmp_path / "coupon_button"
    out.mkdir()
    (out / "old_part.stl").write_text("from an earlier build")
    (out / "my_project.3mf").write_text("saved by the owner")
    (out / "manifest.json").write_text(json.dumps([{"part": "old", "files": ["old_part.stl"]}]))
    assert main(["build", "coupon_button", "--out", str(tmp_path)]) == 0
    assert not (out / "old_part.stl").exists()
    assert (out / "my_project.3mf").read_text() == "saved by the owner"


def test_missing_data_exits_2_and_writes_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(coupon_button, "BUTTON", replace(coupon_button.BUTTON, hole_d=None))
    assert main(["build", "coupon_button", "--out", str(tmp_path)]) == 2
    assert "panel button.hole_d" in capsys.readouterr().err
    assert not (tmp_path / "coupon_button").exists()
