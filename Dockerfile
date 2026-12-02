ARG PYTHON=python:3.12-slim-bookworm@sha256:935c3c5b12357a7e10caa9c1e6ca5692344d97cf229832ef584be2cec9fc03df
# --- homr (E4-6b, lotto L37): il lettore OMR che segnala i righi da rileggere, in un ambiente Python suo --------
# homr 0.7.0 (AGPL-3.0, la versione dei documenti 18-22) con le dipendenze alle versioni e alle impronte di
# homr/requisiti.lock, in /opt/homr/venv: le sue librerie non toccano quelle del servizio, né quelle del servizio le
# sue. I tre modelli (segmentazione, codificatore e decodificatore, 157 MB) li scarica qui homr --init, nella build,
# e homr/modelli.sha256 li controlla: un modello diverso ferma la build (quelli dell'OCR di RapidOCR, per il titolo,
# sono dentro il suo pacchetto); nel servizio homr non scarica nulla. Il servizio lo lancia come processo separato,
# senza rete (pdf_foto.py, filtro seccomp); dal lotto L108 homr è modificato in un solo file (in fondo a questo stadio).
# Nell'immagine restano il pacchetto originale (il sorgente: homr è Python), il diff della modifica accanto a lui, la
# licenza, homr/LICENZE.md e le licenze delle dipendenze dai loro metadati.
FROM ${PYTHON} AS homr
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_DEFAULT_TIMEOUT=300
COPY homr/requisiti.lock /opt/homr/requisiti.lock
RUN python -m venv /opt/homr/venv \
 && /opt/homr/venv/bin/pip install --require-hashes --no-deps -r /opt/homr/requisiti.lock \
 && /opt/homr/venv/bin/pip check \
 && grep -A1 '^homr==' /opt/homr/requisiti.lock > /tmp/homr.txt \
 && /opt/homr/venv/bin/pip download --require-hashes --no-deps -r /tmp/homr.txt -d /opt/homr/sorgente \
 && rm /tmp/homr.txt
RUN mkdir /tmp/homr-init \
 && HOME=/tmp/homr-init /opt/homr/venv/bin/homr --init \
 && rm -rf /tmp/homr-init /tmp/.ses
COPY homr/modelli.sha256 homr/LICENZE.md homr/licenze.py /opt/homr/
RUN sha256sum -c /opt/homr/modelli.sha256 \
 && /opt/homr/venv/bin/python /opt/homr/licenze.py > /opt/homr/licenze-dipendenze.txt
# Lotto L108 (i lettori locali dove mancano, pezzo 4.1): la cura di chi scrive il MusicXML in homr, un file solo,
# homr/music_xml_generator.py. Senza la cura una sola nota che chi scrive non conosce fa perdere a homr la pagina
# intera: una fine di ritornello, un'articolazione o una legatura fuori dal suo elenco ora si lascia fuori con un
# avviso, lo «spiccato» si scrive come MusicXML lo prevede, un abbellimento con il valore di un gruppo irregolare prende
# il tipo della potenza di due sotto. homr/cura_l108.py controlla l'impronta del file originale, lo cambia, controlla
# l'impronta del file curato e che il diff sia homr/music_xml_generator-l108.diff: una differenza ferma la build. Il
# diff resta in /opt/homr/sorgente, accanto al pacchetto originale (AGPL: il sorgente di ciò che gira).
COPY homr/cura_l108.py homr/music_xml_generator-l108.diff /tmp/cura-l108/
RUN /opt/homr/venv/bin/python /tmp/cura-l108/cura_l108.py /tmp/cura-l108/music_xml_generator-l108.diff \
        /opt/homr/sorgente/music_xml_generator-l108.diff \
 && rm -rf /tmp/cura-l108
# Lotto L128 (pezzo 2, homr oltre 16 parti): nello stesso file, dopo la cura di L108, il canale MIDI della parte k
# (da 0) è k % 16 + 1. Prima homr dava il canale k + 1, e la libreria musicxml accetta solo da 1 a 16: su una pagina
# di più di 16 parti homr perdeva la pagina intera. Fino a 16 parti il file di homr resta uguale al byte.
# homr/cura_l128.py controlla l'impronta del file di L108, lo cambia, controlla l'impronta nuova e che il diff sia
# homr/music_xml_generator-l128.diff; il diff resta in /opt/homr/sorgente accanto a quello di L108.
COPY homr/cura_l128.py homr/music_xml_generator-l128.diff /tmp/cura-l128/
RUN /opt/homr/venv/bin/python /tmp/cura-l128/cura_l128.py /tmp/cura-l128/music_xml_generator-l128.diff \
        /opt/homr/sorgente/music_xml_generator-l128.diff \
 && rm -rf /tmp/cura-l128
# Lotto L128 (la riserva L128/orchestratore/1, l'Orchestratore, 28/11): il comando «homr» del servizio è il nostro
# lanciatore, homr/avvia_homr.py, nell'ambiente di homr (il dominio del processo isolato apre la stessa cartella). Con
# HOMR_FILI, le CPU che il processo della lettura può usare (pdf_foto._homr), dà quel numero di thread a ogni sessione di
# onnxruntime, quelle di homr e di RapidOCR; senza, homr è quello di sempre. Nessun file di homr cambia. L'impronta è
# quella dichiarata nelle note del lotto; le righe di Windows si tolgono, perché la prima riga dice il Python.
COPY homr/avvia_homr.py /opt/homr/venv/bin/homr-orchestrami
RUN sed -i 's/\r$//' /opt/homr/venv/bin/homr-orchestrami \
 && echo "2871323c14a15ab14ad8ccca45c874c4bd63d89cb993d9c7cbff6e51fe78005e  /opt/homr/venv/bin/homr-orchestrami" | sha256sum -c - \
 && chmod 0755 /opt/homr/venv/bin/homr-orchestrami
