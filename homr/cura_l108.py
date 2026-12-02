"""Lot L108 (the local readers where they are missing), piece 4.1: the cure of homr 0.7.0's MusicXML writer, applied in
the image's build to the one file it changes, homr/music_xml_generator.py of /opt/homr/venv.

Without it one element the writer does not know loses homr the whole page (the L90 review, lettori-locali-esiti.md
§11-§12): an ending, an articulation or a slur outside its list now is left out with a warning on homr's standard
error; «spiccato» is written as MusicXML has it; a grace note with the value of an irregular group takes the type of
the power of two below, as homr already does for the other notes. Every line it touches is on a road that ends today
in an exception, so a page homr writes today is written the same.

Run by homr's own Python (it finds the file of the installed package without importing it):

    /opt/homr/venv/bin/python cura_l108.py <the diff of the repository> <where the diff goes, next to homr's source>

It stops the build (exit code not 0) when the installed file is not 0.7.0's, an anchor is not there exactly once, the
cured file is not the one declared before the code, or the diff is not the repository's. The cured file is compiled
again, so that no stale bytecode of the original stays beside it."""
from __future__ import annotations

import difflib
import hashlib
import importlib.util
import py_compile
import sys
from pathlib import Path
from typing import NoReturn

ORIGINALE = "e518ca08605c09a866f028dc26c0e27968bfcea52b1c437ac557ee8972082d26"  # homr 0.7.0's file
CURATO = "ea5a7fe64b7c395a0ea4ad9527c41c3e647778fc8d3dc5f402eaac46e81198fb"  # declared in the lot's project (H4)

PUNTI = [
    # an ending the writer does not know: left out, with a warning
    ('    else:\n        raise ValueError("Unknown ending " + str(volta))\n    xml.add_child(ending)\n',
     '    else:\n        eprint("WARNING unknown ending left out:", volta)\n        return\n    xml.add_child(ending)\n'),
    # «spiccato» written as MusicXML has it; any other articulation it does not know left out, with a warning
    ('            notation.add_child(mxl.XMLTied(type="stop"))\n        else:\n'
     '            raise ValueError("Unsupported articulation " + articulation)\n',
     '            notation.add_child(mxl.XMLTied(type="stop"))\n        elif articulation == "spiccato":\n'
     '            xml_articulations.append(mxl.XMLSpiccato())\n        else:\n'
     '            eprint("WARNING unsupported articulation left out:", articulation)\n'),
    # a slur it does not know: left out, with a warning
    ('    else:\n        raise ValueError("Unsupported slur " + slurs)\n',
     '    else:\n        eprint("WARNING unsupported slur left out:", slurs)\n'),
    # a grace note with the value of an irregular group: the type of the power of two below
    ('        base_duration = model_duration.kern\n        duration_name = DURATION_NAMES[base_duration]\n',
     '        base_duration = model_duration.kern\n        if base_duration not in DURATION_NAMES:\n'
     '            base_duration = 1 << (max(int(base_duration), 1).bit_length() - 1)\n'
     '        duration_name = DURATION_NAMES[base_duration]\n'),
]


def ferma(motivo: str) -> NoReturn:
    sys.exit(f"cura_l108: {motivo}")


def main(diff_del_deposito: Path, diff_accanto: Path) -> None:
    spec = importlib.util.find_spec("homr")
    luoghi = list(spec.submodule_search_locations or []) if spec is not None else []
    if not luoghi:
        ferma("homr is not installed in this Python")
    file = Path(luoghi[0]) / "music_xml_generator.py"
    dati = file.read_bytes()
    if hashlib.sha256(dati).hexdigest() != ORIGINALE:
        ferma(f"{file} is not homr 0.7.0's file")
    testo = dati.decode("utf-8")
    nuovo = testo
    for k, (prima, dopo) in enumerate(PUNTI, 1):
        if nuovo.count(prima) != 1:
            ferma(f"point {k}: its anchor is there {nuovo.count(prima)} times, not once")
        nuovo = nuovo.replace(prima, dopo)
    curato = nuovo.encode("utf-8")
    if hashlib.sha256(curato).hexdigest() != CURATO:
        ferma("the cured file is not the one declared")
    diff = "".join(difflib.unified_diff(testo.splitlines(keepends=True), nuovo.splitlines(keepends=True),
                                        "homr/music_xml_generator.py (0.7.0)", "homr/music_xml_generator.py (L108)"))
    # the repository's diff with the line ends of a Linux tree, whatever the checkout that built the context
    if diff.encode("utf-8") != diff_del_deposito.read_bytes().replace(b"\r\n", b"\n"):
        ferma("the diff is not the repository's")
    file.write_bytes(curato)
    py_compile.compile(str(file), doraise=True)
    diff_accanto.write_bytes(diff.encode("utf-8"))
    print(f"cura_l108: {file} cured, {CURATO}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        ferma("usage: cura_l108.py <the diff of the repository> <where the diff goes>")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
