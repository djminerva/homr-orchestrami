# homr 0.7.0, modified for Orchestrami

This repository holds the source of the modified version of **homr** that runs in Orchestrami's reading of PDF scores,
published under the GNU Affero General Public License, version 3, as that license asks. Its address is
<https://github.com/djminerva/homr-orchestrami>.

## Upstream

- **homr 0.7.0**, by Christian Liebhardt, <https://github.com/liebharc/homr>.
- The package's metadata says `License: AGPL-3.0`, with the classifier «GNU Affero General Public License v3»; the
  license text is the package's own, in `LICENSE`.
- The package we install is the wheel `homr-0.7.0-py3-none-any.whl` from PyPI, sha256
  `84c6028df06e60b1aff158c9049d1876b22137144e319b61bacc41518842c4a9`. homr is written in Python, so the wheel is its
  source. `originale/` is that wheel unpacked as it is; its `RECORD` gives every file's hash.

## What we changed

One file of homr changes, `homr/music_xml_generator.py`, the writer of the MusicXML. A launcher of ours is added; it
changes no file of homr.

1. **24 November 2026.** Four changes to `homr/music_xml_generator.py`. Before them, one element the writer did not
   know lost homr the whole page:
   - an ending it does not know is left out, with a warning, instead of raising an exception;
   - «spiccato» is written as MusicXML has it; another articulation it does not know is left out, with a warning;
   - a slur it does not know is left out, with a warning;
   - a grace note with the value of an irregular group takes the type of the power of two below.
   Every changed line is on a path that used to end in an exception: a page homr wrote before, it writes the same.
   The diff is `homr/music_xml_generator-l108.diff`; `homr/cura_l108.py` applies it in the build and checks the
   file's hashes before and after.
2. **28 November 2026.** In the same file, the MIDI channel of part k (from 0) is `k % 16 + 1` instead of `k + 1`.
   The library `musicxml` accepts channels 1 to 16 only, so on a page with more than 16 parts homr lost the page. Up
   to 16 parts the file homr writes is the same byte for byte. The diff is `homr/music_xml_generator-l128.diff`;
   `homr/cura_l128.py` applies it after the first change.
3. **29 November 2026.** The launcher `homr/avvia_homr.py`, installed as `/opt/homr/venv/bin/homr-orchestrami`; in
   the service's image the command `homr` points to it. With the variable `HOMR_FILI` (the CPUs the reading process
   may use, from 1 to 64) every onnxruntime session, homr's and RapidOCR's, gets that many threads within its operators
   and one between them; then homr's own console script runs. Without the variable, or with another value, homr runs
   as installed.

`modificato/homr/music_xml_generator.py` is the file after both changes, whole.

## License

homr is licensed under the GNU Affero General Public License, version 3 (`LICENSE`). The modified version
(`modificato/`) and our files in this repository (`homr/`, the `Dockerfile` and this README) are released under the
same license. Copyright of our files: Orchestrami di Giuseppe Maria Cambria.

`homr/LICENZE.md` is our note, in Italian, on the licenses of homr in the service.

## How to rebuild it

The modified file, from the wheel:

```sh
pip download homr==0.7.0 --no-deps --only-binary=:all: -d .
sha256sum homr-0.7.0-py3-none-any.whl                  # 84c6028d…
python -m zipfile -e homr-0.7.0-py3-none-any.whl originale/
sha256sum originale/homr/music_xml_generator.py        # e518ca08…
cp originale/homr/music_xml_generator.py music_xml_generator.py
patch music_xml_generator.py < homr/music_xml_generator-l108.diff
sha256sum music_xml_generator.py                       # ea5a7fe6…
patch music_xml_generator.py < homr/music_xml_generator-l128.diff
sha256sum music_xml_generator.py                       # ba135e22…
```

The whole environment, as it runs in the service: the `Dockerfile` here is the homr stage of the service's
`Dockerfile`, with the line that names the Python image. It installs homr and its dependencies with the hashes of
`homr/requisiti.lock` and keeps the original wheel in `/opt/homr/sorgente`; lets `homr --init` download the three
models and checks them with `homr/modelli.sha256`; copies `homr/LICENZE.md` and writes the licenses of the
dependencies with `homr/licenze.py`; applies the two changes with their scripts, which check the file's hashes before
and after and leave each diff beside the wheel; and installs the launcher. Every file it copies is in `homr/`. In the
service's image, `/opt/homr` is then copied into the final stage, and `/usr/local/bin/homr` points to the launcher.

## Hashes (sha256)

The whole list is in `homr/pubblicato.sha256` (see below).

| What | sha256 |
|---|---|
| the wheel `homr==0.7.0` | `84c6028df06e60b1aff158c9049d1876b22137144e319b61bacc41518842c4a9` |
| `homr/music_xml_generator.py`, original | `e518ca08605c09a866f028dc26c0e27968bfcea52b1c437ac557ee8972082d26` |
| after the change of 24 November 2026 | `ea5a7fe64b7c395a0ea4ad9527c41c3e647778fc8d3dc5f402eaac46e81198fb` |
| after the change of 28 November 2026, the file that runs | `ba135e22497a0b27b161093591d59468a7b40952b8bfb7b4e9057999287adce7` |
| the launcher | `2871323c14a15ab14ad8ccca45c874c4bd63d89cb993d9c7cbff6e51fe78005e` |
| the segmentation model | `6ed36640db4ef5d223098b6d5efe4eda97c66b24a2c72faab8a018c749003a8d` |
| the decoder model | `3e10fd5ae52d0b86792721922fcd954c283a7ed365de7446425bdabe38f3e57d` |
| the encoder model | `4c16df852b3789f2676b0d49f0545dab0740e4005f7b472c5252add642f5d5eb` |
| `LICENSE` | `a6de0dc64ada3b5141517c0167b109dfc2adb3d1d8b27ff1745f337331b2a5f4` |

## The manifest

`homr/pubblicato.sha256` lists the sha256 of what this repository publishes. A line with an absolute path is a file in
the service's image; a `*` in it stands for the Python version and must match one file, so the list is not for
`sha256sum -c`: the service's own check reads it, on every new image, before the image runs. A line with a relative path
is a file of this repository only.

The line `# pubblicato:` names the commit of this repository that was published, and the fingerprint of the list: the
sha256 of its lines of hashes as written, each with its newline, comments and empty lines left out.

```sh
grep -v -e '^#' -e '^$' homr/pubblicato.sha256 | sha256sum
```

Every publication has a tag in this repository.

## What is not here

- The three models: they are homr's releases; `homr --init` downloads them, and `homr/modelli.sha256` checks them.
- homr's dependencies: they are on PyPI, at the versions and hashes of `homr/requisiti.lock`.
- The rest of the service: it runs homr as a separate process and does not link to it.
