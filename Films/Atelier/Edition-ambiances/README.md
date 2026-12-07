# Refaire l’édition « Vol sacré — ambiances »

Le film dure 60 secondes. Les 15 rushes constituent sept plans à 24 images par seconde. Le son provient de `Passages-du-vol.wav`, une piste stéréo de vent, de mouvements d’air et de cloche synthétisés. Un gain constant de 8,9 dB préserve les écarts entre les passages rapprochés et les intérieurs.

Conserver les deux PNG et le fichier `.ffgraph` à côté des deux scripts. Le dossier source `Films` doit contenir `Montage/Vol-sacre.ffconcat`, les 15 `Plans/drone-*.mov`, leurs fiches `Atelier/lots/drone-*.json` et `Audio/Pistes/Passages-du-vol.wav`. Utiliser un dossier de sortie avec au moins 2 Go libres. Installer FFmpeg, ffprobe et Python 3 avec NumPy.

```sh
python3 edition_ambiances.py /chemin/vers/Films /chemin/vers/Distribution
python3 verifier_ambiances.py /chemin/vers/Films /chemin/vers/Distribution Controle.json
```

Le script compare les sommes SHA-256 des rushes avec leurs fiches avant l’assemblage. Il conserve le titre et les fondus du montage, ajoute le carton « Dans le souffle du Mont » et crée trois fichiers. Le master est en ProRes 422 HQ avec son PCM stéréo 24 bits à 48 kHz. Le MP4 de diffusion est en H.264 avec son AAC. Le WAV contient le même PCM que le master.

Le contrôle décode les deux films, vérifie les horloges et compare cinq images par rush au-dessus de la zone des cartons. Il compare le signal PCM, échantillon par échantillon via son empreinte, au seul fichier d’ambiances après gain. Il vérifie aussi l’identité du flux AAC avec le résultat d’un encodage du WAV.

Les PNG fournis conviennent à la reproduction sous Linux et macOS. Pour retoucher le carton de fin, éditer `end_card`, installer Pillow sur macOS et régénérer le PNG avec les familles Baskerville et Avenir Next installées sur la machine.

```sh
python3 edition_ambiances.py --carton
```
