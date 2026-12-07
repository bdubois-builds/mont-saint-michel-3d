import pathlib,base64,json
P=pathlib.Path("Panoramas")
for f in sorted(P.glob('[0-9][0-9].jpg')):
 q=f.with_suffix(".json")
 if not q.is_file():continue
 line=json.loads(q.read_text())
 head="document.currentScript.azimut=%.3f; document.currentScript.inclinaison=%.3f; "%(line['azimut'],line['inclinaison'])
 source=head.encode()+b'document.currentScript.pano="data:image/jpeg;base64,'+base64.b64encode(f.read_bytes())+b'";\n'
 file=f.with_suffix('.js')
 if not file.exists() or file.read_bytes()!=source:file.write_bytes(source)
