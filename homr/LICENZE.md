# homr nell'immagine del servizio: licenze (lotto L37, E4-6b)

- **homr 0.7.0**, di Christian Liebhardt (<https://github.com/liebharc/homr>), con licenza GNU Affero General Public
  License v3 (AGPL-3.0). Il testo è in `venv/lib/python3.12/site-packages/homr-0.7.0.dist-info/licenses/LICENSE`; il
  pacchetto originale, con l'impronta di `requisiti.lock`, è in `sorgente/` (homr è scritto in Python: il pacchetto è il
  suo sorgente).
- **Come lo usa il servizio.** È un programma separato, lanciato come processo (`consegne/pdf_foto.py`, `_homr`); il
  servizio non lo importa e non vi si collega: gli dà una pagina e ne legge il MusicXML. Gira nel server del servizio e
  non si distribuisce a nessuno. Valgono gli obblighi dell'AGPL per una versione modificata (offrire il sorgente
  corrispondente, sezioni 6 e 13).
- **Modificato dal lotto L108 (24/11/2026), in un solo file**: `homr/music_xml_generator.py`, chi scrive il MusicXML.
  - Che cosa cambia: una fine di ritornello, un'articolazione o una legatura che chi scrive non conosce si lascia fuori
    con un avviso, invece di fermare homr e perdere la pagina; lo «spiccato» si scrive come MusicXML lo prevede; un
    abbellimento con il valore di un gruppo irregolare prende il tipo della potenza di due sotto.
  - Il diff è in `sorgente/music_xml_generator-l108.diff`, accanto al pacchetto originale: i due insieme sono il
    sorgente di ciò che gira. La build lo applica con `cura_l108.py` e controlla le impronte del file prima e dopo.
  - Il sorgente modificato si pubblica, in un repository pubblico della sola versione modificata aperto dal titolare
    del servizio, prima che la versione modificata serva gli utenti del sito (decisione del 13/11/2026; Cose da fare
    §2, riga D12). È un passo dell'Orchestratore.
- **Modificato anche dal lotto L128 (28/11/2026), nello stesso file**: il canale MIDI di ogni parte del MusicXML.
  - Che cosa cambia: la parte k (da 0) ha il canale k % 16 + 1, invece di k + 1. Su una pagina di più di 16 parti homr
    non perde più la pagina; fino a 16 parti il file resta uguale.
  - Il diff è in `sorgente/music_xml_generator-l128.diff`, accanto a quello di L108. La build lo applica dopo la cura
    di L108 con `cura_l128.py` e controlla le impronte del file prima e dopo.
- **Il lanciatore del lotto L128 (29/11/2026)**: `venv/bin/homr-orchestrami`, da `homr/avvia_homr.py` del servizio,
  è il comando `homr` dell'immagine. Non cambia nessun file di homr: dà a ogni sessione di onnxruntime il numero di
  thread di `HOMR_FILI`, le CPU che il processo della lettura può usare, e poi fa partire lo script di homr. Senza la
  variabile homr è quello di sempre. Va nel repository pubblico insieme alle altre modifiche (l'Orchestratore, 28/11).
- **I modelli** (`homr/segmentation/segnet_….onnx`, `homr/transformer/encoder_….onnx` e `decoder_….onnx`) sono
  pubblicati dal progetto homr fra le sue release (`onnx_checkpoints`); `homr --init` li scarica nella build e
  `modelli.sha256` li controlla. I modelli dell'OCR (RapidOCR, per il titolo) sono dentro il pacchetto `rapidocr`.
- **Le dipendenze**: le licenze che dichiarano i loro metadati sono scritte nella build in `licenze-dipendenze.txt`.
