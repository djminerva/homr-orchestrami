"""Lot L128 (Audiveris reads the small staves too), piece 2, homr past 16 parts: the cure of homr's MusicXML writer
after lot L108's, applied in the image's build to the same file, homr/music_xml_generator.py of /opt/homr/venv.

homr 0.7.0 gives part k (from 0) the MIDI channel k + 1, and the library `musicxml` takes only 1 to 16: on a page
where homr sees more than 16 parts it loses the whole page («XMLMidiChannel.value '17' must be less than or equal to
'16'», L131 on the test server). Now part k has the channel k % 16 + 1. Up to 16 parts the file homr writes is the same
byte for byte (the controller's P2.2, measured on 28/11: a part on channel 10 reads the same as on channel 11, with the
service's music21 and lettura/'s homr22); past them the channels start again from 1. Nobody plays homr's MIDI: the
service reads its parts with music21 (P2.3).

Run by homr's own Python after cura_l108.py (it finds the file of the installed package without importing it):

    /opt/homr/venv/bin/python cura_l128.py <the diff of the repository> <where the diff goes, next to homr's source>

It stops the build (exit code not 0) when the installed file is not L108's cured one, the anchor is not there exactly
once, the cured file is not the one declared before the code, or the diff is not the repository's. The cured file is
compiled again, so that no stale bytecode stays beside it."""
from __future__ import annotations

import difflib
import hashlib
import importlib.util
import py_compile
import sys
from pathlib import Path
from typing import NoReturn

CURATO_L108 = "ea5a7fe64b7c395a0ea4ad9527c41c3e647778fc8d3dc5f402eaac46e81198fb"  # lot L108's cured file
CURATO = "ba135e22497a0b27b161093591d59468a7b40952b8bfb7b4e9057999287adce7"  # declared in the lot's notes (pezzo3.md)

# the channel of part k: k % 16 + 1, the same as today up to the sixteenth part
PRIMA = "        midi_instrument.add_child(mxl.XMLMidiChannel(value_=part + 1))\n"
DOPO = "        midi_instrument.add_child(mxl.XMLMidiChannel(value_=part % 16 + 1))\n"


def ferma(motivo: str) -> NoReturn:
    sys.exit(f"cura_l128: {motivo}")


def diff_di(testo: str, nuovo: str) -> str:
    """The diff the build keeps next to homr's source, from L108's file to this one."""
    return "".join(difflib.unified_diff(testo.splitlines(keepends=True), nuovo.splitlines(keepends=True),
                                        "homr/music_xml_generator.py (L108)", "homr/music_xml_generator.py (L128)"))


def main(diff_del_deposito: Path, diff_accanto: Path) -> None:
    spec = importlib.util.find_spec("homr")
    luoghi = list(spec.submodule_search_locations or []) if spec is not None else []
    if not luoghi:
        ferma("homr is not installed in this Python")
    file = Path(luoghi[0]) / "music_xml_generator.py"
    dati = file.read_bytes()
    if hashlib.sha256(dati).hexdigest() != CURATO_L108:
        ferma(f"{file} is not the file cured by lot L108")
    testo = dati.decode("utf-8")
    if testo.count(PRIMA) != 1:
        ferma(f"the anchor of the channel is there {testo.count(PRIMA)} times, not once")
    nuovo = testo.replace(PRIMA, DOPO)
    curato = nuovo.encode("utf-8")
    if hashlib.sha256(curato).hexdigest() != CURATO:
        ferma("the cured file is not the one declared")
    diff = diff_di(testo, nuovo)
    # the repository's diff with the line ends of a Linux tree, whatever the checkout that built the context
    if diff.encode("utf-8") != diff_del_deposito.read_bytes().replace(b"\r\n", b"\n"):
        ferma("the diff is not the repository's")
    file.write_bytes(curato)
    py_compile.compile(str(file), doraise=True)
    diff_accanto.write_bytes(diff.encode("utf-8"))
    print(f"cura_l128: {file} cured, {CURATO}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        ferma("usage: cura_l128.py <the diff of the repository> <where the diff goes>")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
