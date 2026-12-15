"""Lecture seule. Extrait du lecteur GLB de FacadesAbbaye, sans atlas."""
from pathlib import Path
import json
import struct

import numpy as np


class Releve:
    """Lecture des primitives triangulaires du GLB d'origine.

    Le calage fourni par recaler_drones.py s'applique aux positions brutes,
    avant toute transformation des nœuds de la scène Sketchfab.
    """
    def __init__(self, chemin, calage):
        self.chemin = chemin
        self.t = np.asarray(json.loads(calage.read_text(encoding="utf-8"))["raw_to_local"])
        with chemin.open("rb") as fichier:
            magic, version, _, n, nature = struct.unpack("<4sIII4s", fichier.read(20))
            if (magic, version, nature) != (b"glTF", 2, b"JSON"):
                raise ValueError("Le fichier attendu est le GLB Drones-Center d'origine.")
            self.meta = json.loads(fichier.read(n))
            if struct.unpack("<I4s", fichier.read(8))[1] != b"BIN\x00":
                raise ValueError("Le tampon binaire incorporé est absent.")
            self.debut = fichier.tell()

    def tableau(self, indice):
        a = self.meta["accessors"][indice]
        b = self.meta["bufferViews"][a["bufferView"]]
        adresse = self.debut + b.get("byteOffset", 0) + a.get("byteOffset", 0)
        dtype = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]])
        dim = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        pas = b.get("byteStride", dim*dtype.itemsize)
        taille = (a["count"]-1)*pas + dim*dtype.itemsize
        bloc = np.memmap(self.chemin, mode="r", dtype="u1", offset=adresse, shape=(taille,))
        return np.ndarray((a["count"], dim), dtype=dtype, buffer=bloc,
                          strides=(pas, dtype.itemsize))
