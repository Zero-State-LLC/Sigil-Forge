"""Parser order, interview defaults and legacy diagnostics are public interfaces."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from sigil_forge import cli, kamea, ontology, planetary_seals, validate_hermes_skill, wizard
from sigil_forge.wallpaper import profiles

ROOT = Path(__file__).resolve().parents[1]


def test_parser_and_interview_use_the_same_ordered_options(monkeypatch):
    parsers = {}

    def capture(parser, *args, **kwargs):
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                parsers.update(action.choices)
        return argparse.Namespace(cmd="help")

    monkeypatch.setattr(argparse.ArgumentParser, "parse_args", capture)
    cli.main(["construct", "--help"])
    steps = {s["id"]: s["choices"] for s in wizard.STEPS if "choices" in s}
    assert steps["square"] == ["auto", *kamea.PLANET_ORDER]
    assert steps["spare_mode"] == list(ontology.SPARE_MODES)
    assert steps["kamea_encoding"] == list(kamea.KAMEA_ENCODINGS)
    assert steps["planetary_geometry"] == list(planetary_seals.GEOMETRY_MODES)
    assert steps["wp_surface"] == list(profiles.SURFACE_CANVAS)
    assert steps["wp_mode"] == list(profiles.MODE_SALIENCE)

    def choices(command, option):
        return parsers[command]._option_string_actions[option].choices

    for flag in ("mode", "kamea-encoding", "planetary-geometry", "proof", "kdf"):
        assert choices("construct", "--" + flag) == tuple(steps[flag.replace("-", "_")])
    assert choices("construct", "--planetary-seal-kind") == tuple(steps["planetary_seal"][1:])
    assert choices("wizard", "--path") == wizard.PATHS
    assert choices("construct", "--spare-mode") is None
    for cmd, option in [("construct", "--wp-mode"), ("wallpaper", "--mode")]:
        assert choices(cmd, option) == tuple(steps["wp_mode"])
        assert choices(cmd, "--placement") == profiles.PLACEMENTS
        assert choices(cmd, "--intensity") == profiles.INTENSITIES
        assert choices(cmd, "--preset") == tuple(profiles.STYLE_PRESETS)
        assert choices(cmd, "--surface") is None


@pytest.mark.parametrize("length", [0, 60, 61])
def test_health_reports_keep_aliases_and_error_order(length, monkeypatch, capsys):
    def validate(_path):
        return {"ok": True, "errors": ["initial"], "description_chars": length}

    monkeypatch.setattr(validate_hermes_skill, "validate", validate)
    for command in (cli.cmd_check, cli.cmd_doctor):
        command(argparse.Namespace())
        report = json.loads(capsys.readouterr().out)
        assert report["agent_contract_ok"] == report["hermes_ok"] == (length <= 60)
        assert report["description_ok"] == (0 < length <= 60)
        assert report["description_chars"] == length
        assert report["hermes_errors"] == (
            ["initial"] if length <= 60 else ["initial", "description length 61 > 60"]
        )


@pytest.mark.parametrize("command", [cli.cmd_check, cli.cmd_doctor])
def test_description_follows_the_validator_limit(command, monkeypatch, capsys):
    monkeypatch.setattr(validate_hermes_skill, "MAX_DESCRIPTION", 55)
    monkeypatch.setattr(validate_hermes_skill, "validate", lambda _: {"ok": True, "description_chars": 56})
    command(argparse.Namespace())
    report = json.loads(capsys.readouterr().out)
    assert report["hermes_errors"] == ["description length 56 > 55"]
    assert report["agent_contract_ok"] is report["description_ok"] is False


def test_diagnostics_can_report_a_missing_component(tmp_path):
    src = tmp_path / "src"
    shutil.copytree(ROOT / "src/sigil_forge", src / "sigil_forge",
                    ignore=shutil.ignore_patterns("kamea.py", "__pycache__"))
    env = {**os.environ, "PYTHONPATH": str(src), "HERMES_SKILL_DIR": str(ROOT)}
    for cmd in ("--help", "check", "doctor"):
        proc = subprocess.run(
            [sys.executable, "-S", "-m", "sigil_forge", cmd],
            cwd=tmp_path, env=env, text=True, capture_output=True,
        )
        if cmd == "--help":
            assert proc.returncode == 0 and "sigil-forge" in proc.stdout
        else:
            assert proc.returncode == 1
            report = json.loads(proc.stdout)
            assert any("kamea" in entry for entry in report["module_errors"])
