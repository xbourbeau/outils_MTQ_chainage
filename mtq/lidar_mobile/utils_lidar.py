import numpy as np

try: 
    from scipy.spatial import cKDTree
    from scipy.ndimage import distance_transform_edt
    from scipy.ndimage import median_filter
    SCIPY_LIB = True
except: SCIPY_LIB = False


class utils_lidar:

    def __int__(self): pass

    @staticmethod
    def fill_nearest_pixel(img, mask, max_distance=None):
        if not SCIPY_LIB: raise(Exception("La librairy python scipy doit être installer."))
        empty = ~mask
        
        if not np.any(empty): return img

        distances, indices = distance_transform_edt(
            empty,
            return_distances=True,
            return_indices=True
        )

        result = img.copy()
        if max_distance is None: result[empty] = img[tuple(indices[:, empty])]
        else:
            fill_mask = empty & (distances <= max_distance)
            result[fill_mask] = img[tuple(indices[:, fill_mask])]

        return result