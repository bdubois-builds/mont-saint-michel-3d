"""Map selected points in the four-pinnacle user photo to baseline aperture axes.

Centres on oblique masonry and hidden floor edges are approximate. The input
photo is not redistributed. Height by vertical reprojection is an estimate on
the axis, not a physical measurement of the outward projecting sculpture.
"""
from pathlib import Path
import json
import runpy

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

source = Path(__file__).with_name('south-camera.py')
camera = runpy.run_path(str(source))['camera']
prior = json.loads(source.with_name('south-input.json').read_text())
axes = {point['point']: point['xyz'] for point in prior['points']}
axes['R07'] = [33.52122413, 2.12942205, 96.316]
points = {'R08': [110, 17], 'R07': [222, 58], 'R06': [337, 57], 'R05': [451, 16]}
for name, x, y in [('R08',109,255), ('R07',222,250), ('R06',337,248), ('R05',452,250)]:
    for code, delta, z in [('rail', 0, 91.82), ('base', 50, 90.57)]:
        points[name+code] = [x, y+delta]
        axes[name+code] = [*axes[name][:2], z]


def project(parameters, p):
    frame, eye = camera(parameters)
    x, y, z = frame @ (p-eye)
    return 282.+parameters[-1]*x/z, 177.+parameters[-1]*y/z


def residual(parameters):
    return np.array([np.asarray(project(parameters, axes[name])) - xy
                     for name, xy in points.items()]).ravel()


def calibrate():
    result = least_squares(residual, [26.5,.65,92.5,1.56,.2,0,300],
                           loss='soft_l1', f_scale=3., max_nfev=200)
    if not result.success:
        raise RuntimeError(result.message)
    frame, eye = camera(result.x)
    W = Rotation.from_euler('z', .256).as_matrix()
    rotation = Rotation.from_matrix(W@frame.T@np.diag([1,-1,-1]))
    distances = np.linalg.norm(residual(result.x).reshape(-1,2), axis=1)
    heights = {}
    for name, rows in [('R07',[59,68,116,145,166,187,208,224,249,299]),
                       ('R05',[16,30,87,126,159,179,211,237,250,300])]:
        heights[name] = {}
        for row in rows:
            def delta(z):
                p = np.r_[axes[name][:2], z[0]]
                return project(result.x, p)[1] - row
            heights[name][row] = round(least_squares(delta,95.).x[0],2)
    return {
        'source':'User photo of four pinnacles above the granitic balustrade.',
        'size':[564,354],
        'camera':dict(eye=(W@eye+[.29,.46,0]).tolist(),
                      target=(W@(eye+frame[2]*6.)+[.29,.46,0]).tolist(),
                      rotation_wxyz=np.roll(rotation.as_quat(),1).tolist(),
                      fov=float(np.rad2deg(2*np.arctan2(282,result.x[-1]))),
                      roll=float(np.rad2deg(result.x[5])),aspect=564./354.),
        'control':[dict(name=name, uv=xy, xyz_local=axes[name], error_px=float(err))
                   for (name, xy), err in zip(points.items(),distances)],
        'axis_z_by_pixel_row':heights
    }


if __name__ == '__main__':
    print(json.dumps(calibrate(), indent=2))
