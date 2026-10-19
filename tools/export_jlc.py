"""Regenerate the JLCPCB production files (Gerbers, BOM, CPL) without opening KiCad.

Runs the Fabrication Toolkit plugin (bennymeg/JLC-Plugin-for-KiCad) headlessly. The
plugin's own cli.py fails under KiCad 10 because pcbnew.GetBoard() is None outside the
GUI, so this script loads the board itself and calls the plugin's ProcessThread directly.

Must be run with KiCad's bundled Python:

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" tools\\export_jlc.py

Output lands in production/ as NEO-PIT_<rev>.zip, _bom.csv and _positions.csv.
Settings mirror fabrication-toolkit-options.json (auto-translate on, zone refill off).
"""
import csv
import importlib
import os
import re
import sys
import types

import pcbnew

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(REPO, "NEO-PIT.kicad_pcb")
PKG = "com_github_bennymeg_JLC-Plugin-for-KiCad"


def find_plugin():
    kicad_docs = os.path.join(os.path.expanduser("~"), "Documents", "KiCad")
    for ver in sorted(os.listdir(kicad_docs), reverse=True):
        path = os.path.join(kicad_docs, ver, "3rdparty", "plugins", PKG)
        if os.path.isdir(path):
            return path
    sys.exit("Fabrication Toolkit plugin not found; install it from the KiCad Plugin Manager")


def main():
    board = pcbnew.LoadBoard(BOARD)
    pcbnew.GetBoard = lambda: board

    # Register the package without running its __init__, which registers a GUI action plugin.
    plugin_dir = find_plugin()
    pkg = types.ModuleType(PKG)
    pkg.__path__ = [plugin_dir]
    sys.modules[PKG] = pkg
    thread = importlib.import_module(PKG + ".thread")
    opts = importlib.import_module(PKG + ".options")

    options = {
        opts.AUTO_TRANSLATE_OPT: True,
        opts.AUTO_FILL_OPT: False,
        opts.EXCLUDE_DNP_OPT: True,
        opts.EXTEND_EDGE_CUT_OPT: False,
        opts.ALTERNATIVE_EDGE_CUT_OPT: False,
        opts.ALL_ACTIVE_LAYERS_OPT: False,
        opts.ARCHIVE_NAME: "${TITLE}_${REVISION}",
        opts.EXTRA_LAYERS: "",
        opts.BACKUP_OPT: False,
    }
    # ProcessThread starts itself in __init__; wait for it before post-processing.
    thread.ProcessThread(wx=None, cli=BOARD, options=options, openBrowser=False, nonInteractive=True).join()
    for name in os.listdir(os.path.join(REPO, "production")):
        if name.endswith("_bom.csv"):
            merge_bom_by_lcsc(os.path.join(REPO, "production", name))
    print("Wrote production files to", os.path.join(REPO, "production"))


def merge_bom_by_lcsc(path):
    """Collapse BOM lines that share an LCSC part into one line.

    The toolkit groups by Value too, so e.g. J3/J4/J12 (same connector, different Value
    labels) come out as separate lines. JLCPCB merges duplicate LCSC lines in its BOM
    matcher but then shows them with quantity 0 and unselected.
    """
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())
    merged = {}
    for row in rows:
        key = row["LCSC Part #"] or ("no-lcsc", row["Designator"])
        if key not in merged:
            merged[key] = {**row, "Designator": [], "Quantity": 0, "Value": []}
        m = merged[key]
        m["Designator"] += [d.strip() for d in row["Designator"].split(",")]
        m["Quantity"] += int(row["Quantity"])
        if row["Value"] not in m["Value"]:
            m["Value"].append(row["Value"])
    natural = lambda d: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", d)]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for m in merged.values():
            w.writerow({**m, "Designator": ", ".join(sorted(m["Designator"], key=natural)),
                        "Value": " / ".join(m["Value"])})


if __name__ == "__main__":
    main()
