"""Inventaire critique des images du dossier de référence et des trois figures utilisées."""
import csv,sys
from pathlib import Path
from hashlib import sha256
ref=Path(sys.argv[1]);p=Path(__file__).resolve().parent.parent
with (ref/'manifest.csv').open() as source,(p/'References.csv').open('w',newline='') as dest:
    w=csv.DictWriter(dest,['emploi','libpath','title','author','license','license_url','page_url','sha256'],extrasaction='ignore')
    w.writeheader()
    for a in csv.DictReader(source):
        nom=Path(a['libpath']).name
        avis='Saint-Martin, corpus photographique'
        if 'tienne' in a['sub']:avis='Écarté, autre chapelle'
        if 'wce078' in nom:avis='Écarté, travée gothique à ogives'
        if '/plans/' in a['libpath']:
            avis='Architecture, élévation' if 'gout' in nom else 'Plan et barre d’échelle'
            if 'fig270' in nom:avis='Écarté, Notre-Dame-sous-Terre'
        a['sha256']=sha256((ref/Path(a['libpath']).parent.name/nom).read_bytes()).hexdigest()
        a['emploi']=avis
        w.writerow(a)
