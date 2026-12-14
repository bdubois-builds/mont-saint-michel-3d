"""Contrôles analytiques indépendants du maillage de l'abbaye."""
import numpy as np
from profils import bilan, coupe, rayons


def carre(r):
    bas = np.array([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)])
    haut = bas + (0, 0, 2)
    return np.array([f for g in range(4) for f in
                     ((bas[g-1], bas[g], haut[g]), (haut[g], haut[g-1], bas[g-1]))])


def verifier():
    tours = np.concatenate([carre(2), carre(1)])
    theta = np.arange(360) * np.pi/180
    directions = np.stack([np.cos(theta), np.sin(theta)], axis=1)
    # Le dernier impact doit être la tour externe. Les rayons sont étudiés
    # sur les axes, les arêtes diagonales et les joints entre les triangles.
    etalon = 2/np.max(np.abs(directions), axis=1)
    for z in (0., .35, 1., 1.99999):
        for base in (tours, tours[:, ::-1]):
            plan = coupe(base, z)
            assert np.allclose(rayons(plan, directions, 3), etalon)
            assert np.allclose(rayons(plan, directions, 1.5), etalon/2)
            assert np.isnan(rayons(plan, directions, .4)).all()
    assert np.isnan(rayons(coupe(tours[:0], 0.), directions, 3)).all()
    a = np.array([[1., 1.10, 1.02], [1., 1.3, .98], [1., np.nan, 1.0],
                  [np.nan, 1., np.nan]])
    stat = bilan(a)
    assert stat["communs"] == 2 and stat["total"] == 4
    assert stat["avant_mediane_m"] == .20 and stat["apres_mediane_m"] == .02
    assert stat["diminutions"] == 2 and stat["augmentations"] == 0


if __name__ == "__main__":
    verifier()
