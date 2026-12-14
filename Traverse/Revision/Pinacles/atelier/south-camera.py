"""Calibrate the south telephoto view on 16 approximate 2D–3D tip correspondences.

Usage: python south-camera.py > south-fit.json
The fixed input file lives next to this script. Dependencies: NumPy and SciPy.
These are in-sample residuals. Neither the pose nor the tip locations are
independent survey measurements. Focal length and distance are correlated.
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


def camera(parameters):
    """Right, down, forward axes in the local reference frame."""
    x, y, z, yaw, pitch, roll, _ = parameters
    forward = np.array([np.sin(yaw)*np.cos(pitch), np.cos(yaw)*np.cos(pitch), np.sin(pitch)])
    side = np.array([np.cos(yaw), -np.sin(yaw), 0.])
    up = np.cross(side, forward)
    axes = np.asarray([side*np.cos(roll) + up*np.sin(roll),
                       side*np.sin(roll) - up*np.cos(roll), forward])
    return axes, np.array([x, y, z])


def fit(data):
    width, height = data['size']
    centre = np.array([width, height]) * .5
    xyz = np.array([point['xyz'] for point in data['points']])
    uv = np.array([point['uv'] for point in data['points']])

    def project(parameters):
        axes, eye = camera(parameters)
        local = (xyz-eye) @ axes.T
        return centre + parameters[-1]*local[:, :2]/local[:, 2, None]

    def residual(parameters):
        return (project(parameters) - uv).ravel()

    initial = [16., -250., 47., 0., .23, 0., 6900.]
    solution = least_squares(residual, initial, loss='soft_l1', f_scale=3., max_nfev=5000)
    if not solution.success:
        raise RuntimeError(solution.message)

    # Patine's plan in project world coordinates, then Blender's local -Z camera.
    world = Rotation.from_euler('z', .256).as_matrix()
    axes, eye = camera(solution.x)
    centre_world = world @ eye + [.29, .46, 0.]
    rotation = Rotation.from_matrix(world @ axes.T @ np.diag([1, -1, -1]))
    pixels = project(solution.x)
    distances = np.linalg.norm(pixels-uv, axis=1)

    return {
        'photo_sha256': data['sha256'],
        'size': data['size'],
        'world_position': centre_world.tolist(),
        'rotation_wxyz': np.roll(rotation.as_quat(), 1).tolist(),
        'sensor_width_mm': 36.,
        'sensor_fit': 'HORIZONTAL',
        'focal_length_mm': solution.x[-1]*36./width,
        'clip_end_m': 1000.,
        'fitted_points': len(uv),
        'median_px': float(np.median(distances)),
        'rms_px': float(np.mean(distances**2)**.5),
        'max_px': float(np.max(distances)),
        'control': [
            dict(point=point['point'], measured=point['uv'], projected=pred.tolist(), error_px=float(err))
            for point, pred, err in zip(data['points'], pixels, distances)
        ],
    }


if __name__ == '__main__':
    path = Path(__file__).with_name('south-input.json')
    print(json.dumps(fit(json.loads(path.read_text(encoding='utf-8'))), indent=2))
