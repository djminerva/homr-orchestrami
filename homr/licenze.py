"""The licences of homr's environment as the metadata of its packages declare them (lot L37, E4-6b): one line per
package, name, version and licence (License-Expression, else the first line of License, else the classifiers). Run in
the build by homr's Python, its output is /opt/homr/licenze-dipendenze.txt."""
import importlib.metadata as metadati

for d in sorted(metadati.distributions(), key=lambda d: d.metadata["Name"].lower()):
    m = d.metadata
    licenza = (m.get("License-Expression") or "").strip()
    if not licenza:
        licenza = ((m.get("License") or "").strip().splitlines() or [""])[0][:120]
    if not licenza or len(licenza) > 100:
        classi = [c.split(" :: ")[-1] for c in m.get_all("Classifier") or [] if c.startswith("License ::")]
        licenza = ", ".join(classi) or licenza or "non dichiarata"
    print(f"{m['Name']} {d.version}: {licenza}")
