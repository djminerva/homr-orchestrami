#!/opt/homr/venv/bin/python
"""Lot L128, the reserve L128/orchestratore/1 (the Orchestrator, 28/11): the service's command «homr» in the image
(/usr/local/bin/homr points here, /opt/homr/venv/bin/homr-orchestrami). homr opens its onnxruntime sessions without
options, its three and RapidOCR's, and onnxruntime then counts the cores of the machine, not the CPUs the process may
use: under the quota of one CPU on the PC homr reached 78 threads (28/11). With HOMR_FILI, the CPUs the reading's process
may use (pdf_foto._cpu_concesse, given by pdf_foto._homr), every session gets that many threads in its operators and one
between them. On the test server homr's MusicXML was the same to the byte with 1 thread, with 4 and of serie, on three
development pages, and with 1 thread 40 to 44 % faster at one CPU (L131-autore, 28/11, raw 208da17c…). Without the
variable, or with a value that is not a number from 1 to 64, homr runs as installed. Then homr's own console script runs
as the program; no file of homr is changed. Its source goes to homr's public repository with the other changes of homr
(the Orchestrator, 28/11; row C4, item 11)."""
import os
import runpy
import sys


def _fili() -> int | None:
    valore = os.environ.get("HOMR_FILI", "")
    return int(valore) if valore.isdigit() and 1 <= int(valore) <= 64 else None


def _con_i_fili(n: int) -> None:
    import onnxruntime as ort

    originale = ort.InferenceSession

    class Sessione(originale):
        def __init__(self, *argomenti, **nominati):
            # the arguments after the model by their names (homr and RapidOCR may pass them by position)
            for nome, valore in zip(("sess_options", "providers", "provider_options"), argomenti[1:]):
                nominati[nome] = valore
            opzioni = nominati.pop("sess_options", None) or ort.SessionOptions()
            opzioni.intra_op_num_threads = n
            opzioni.inter_op_num_threads = 1
            super().__init__(*argomenti[:1], sess_options=opzioni, **nominati)

    ort.InferenceSession = Sessione


if (n := _fili()) is not None:
    _con_i_fili(n)
# homr's console script beside this file, found from its real path (the command «homr» is a link to this file)
script = os.path.join(os.path.dirname(os.path.realpath(__file__)), "homr")
sys.argv[0] = script
runpy.run_path(script, run_name="__main__")
