# Contrôle du master ProRes · Sous-le-choeur

Tous les contrôles du master sont conformes.

- 1920 × 1080, prores HQ, yuv422p10le, 24/1 images/s.
- 2016 images décodées sur 84 s. Écart maximal entre horodatage et position théorique : 0.0000003 s.
- 4032000 échantillons stéréo décodés. Le contrôle compare le flux PCM 24 bits à chaque échantillon du WAV de mixage et vérifie les horodatages de chaque paquet.
- SHA-256 du flux audio décodé : 7ae3343a46cb448ad449196b6110a31b9ade931a4023a35661f219fd7e508aad. SHA-256 du PCM du mixage : 7ae3343a46cb448ad449196b6110a31b9ade931a4023a35661f219fd7e508aad.
- Niveau du PCM de référence : -22.0 LUFS, crête -4.04 dBTP.
- 18 lots, 90 images de référence comparées au master. Les contrôles incluent les deux côtés de chaque coupe, les raccords de lots et leurs milieux.
- Écart moyen RVB maximal entre master et source ProRes : 0.0656/255. Plus grand 99e centile : 2/255.

Les comparaisons photographiques portent sur les 54 % supérieurs du cadre, au-dessus des titres composés. Voir les comparaisons horodatées et les résultats individuels dans le fichier JSON.
