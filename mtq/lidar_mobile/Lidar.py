import os
import numpy as np
from shapely.geometry import box
from osgeo import gdal, osr
import pyproj

try: 
    import processing
    PROCESSSING_LIB = True
except: PROCESSSING_LIB = False

try: 
    from scipy.spatial import cKDTree
    from scipy.ndimage import distance_transform_edt
    from scipy.ndimage import median_filter
    SCIPY_LIB = True
except: SCIPY_LIB = False

from qgis.core import QgsGeometry, QgsCoordinateReferenceSystem, QgsVectorLayer
from .IndexLidar import IndexLidar
from .utils_lidar import utils_lidar 

try: 
    import laspy
    LASPY_LIB = True
except: LASPY_LIB = False

# DEV: Ajouter la possibilité de générer des Devers

class Lidar:
    """ Un objet Lidar qui représente un fichier .las ou .laz qui contient un nuage de point """

    crs_defs = {
        "NAD83(CSRS) / MTM zone 2": "EPSG:2944",
        "NAD83(CSRS) / MTM zone 3": "EPSG:2945",
        "NAD83(CSRS) / MTM zone 4": "EPSG:2946",
        "NAD83(CSRS) / MTM zone 5": "EPSG:2947",
        "NAD83(CSRS) / MTM zone 6": "EPSG:2948",
        "NAD83(CSRS) / MTM zone 7": "EPSG:2949",
        "NAD83(CSRS) / MTM zone 8": "EPSG:2950",
        "NAD83(CSRS) / MTM zone 9": "EPSG:2951",
        "NAD83(CSRS) / MTM zone 10": "EPSG:2952"
    }

    def __init__(self, file_path:str):
        self.setPath(file_path)

    @classmethod
    def fromIndex(cls, index:IndexLidar):
        return cls(index.file())

    def __str__ (self): return f"Lidar: {self.file()}"
    
    def __repr__ (self): return f"Lidar: {self.file()}"

    def isValid(self, update=False):
        if update: self.checkIsValide()
        return self.is_valide

    def checkIsValide(self):
        try:
            laspy.read(self.file_path)
            self.is_valide = os.path.exists(self.file_path)
        except: self.is_valide = False

    def setPath(self, file_path:str):
        self.file_path = file_path
        self.checkIsValide()
        return self.is_valide
    
    def file(self): return self.file_path

    def crs(self):
        # Assurer que l'objet Lidar ai un laz/las valide
        if not self.isValid(): return None
        # Lire le fichier lidar
        with laspy.open(self.file()) as las_file:
            # Lire l'entête du fichier
            header = las_file.header
            # Définir un CRS vide
            crs = QgsCoordinateReferenceSystem()
            # Associer le CRS à partir de l'entête
            crs.createFromWkt(header.parse_crs().to_wkt())
            # Retrourner les CRS s'il est valide
            if crs.authid() != "": return crs
            # Sinon essayer à partir de la description pour les lidar 2024 et plus dont le CRS n'est pas reconue
            else: return Lidar.get_crs_from_description(header.parse_crs().to_json_dict()["name"])

    def clip(self, output, clipping_layer:QgsVectorLayer, expression=None):
        params = {
            'INPUT': self.file(),
            'OVERLAY': clipping_layer,
            'FILTER_EXPRESSION': expression,
            'FILTER_EXTENT': None,
            'OUTPUT': output}
        res = processing.run("pdal:clip", params)
        return Lidar(res["OUTPUT"])
    
    def generateMNT(self, output, pixel_size=0.1):
        params = {
            'INPUT':self.file(),
            'RESOLUTION':pixel_size,
            'TILE_SIZE':1000,
            'FILTER_EXPRESSION':'Classification = 2',
            'FILTER_EXTENT':None,
            'ORIGIN_X':None,
            'ORIGIN_Y':None,
            'OUTPUT': output}
        processing.run("pdal:exportrastertin", params)

    def generate_mnt(self, output_file, pixel_size=0.1, nodata=-9999, max_interpolation_dist=1):
        """
        Génère un MNT raster à partir des points sol (classification 2).

        Args:
            output_file (str): Fichier TIFF de sortie.
            pixel_size (float): Taille du pixel.
            nodata (float): Valeur nodata.
            max_interpolation_dist (float): Distance max d'interpolation.
        """

        las = laspy.read(self.file())

        x = np.asarray(las.x)
        y = np.asarray(las.y)
        z = np.asarray(las.z, dtype=np.float32)

        if hasattr(las, "classification"):
            valid_class = (las.classification == 2)
        else:
            raise Exception("Le nuage ne contient pas de classifications.")

        x = x[valid_class]
        y = y[valid_class]
        z = z[valid_class]

        xmin = x.min()
        xmax = x.max()
        ymin = y.min()
        ymax = y.max()

        cols = int(np.ceil((xmax - xmin) / pixel_size))
        rows = int(np.ceil((ymax - ymin) / pixel_size))

        col = np.floor((x - xmin) / pixel_size).astype(np.int32)
        row = np.floor((ymax - y) / pixel_size).astype(np.int32)

        valid = (
            (row >= 0) & (row < rows) &
            (col >= 0) & (col < cols)
        )

        row = row[valid]
        col = col[valid]
        z = z[valid]

        count = np.zeros((rows, cols), dtype=np.uint32)
        z_sum = np.zeros((rows, cols), dtype=np.float64)

        np.add.at(z_sum, (row, col), z)
        np.add.at(count, (row, col), 1)

        mnt = np.full((rows, cols), nodata, dtype=np.float32)

        mask = count > 0
        mnt[mask] = z_sum[mask] / count[mask]

        mnt = self._fill_nearest(
            mnt,
            mask,
            max_distance=max_interpolation_dist
        )

        driver = gdal.GetDriverByName("GTiff")

        ds = driver.Create(
            output_file,
            cols,
            rows,
            1,
            gdal.GDT_Float32,
            options=["COMPRESS=LZW"]
        )

        gt = (xmin, pixel_size, 0, ymax, 0, -pixel_size)
        ds.SetGeoTransform(gt)

        try:
            crs = self.crs()
            if crs:
                ds.SetProjection(crs.toWkt())
        except Exception:
            pass

        band = ds.GetRasterBand(1)
        band.SetDescription("Elevation")
        band.WriteArray(mnt)
        band.SetNoDataValue(nodata)

        ds.FlushCache()
        ds = None

        return output_file
    
    def generate_image_rgb(self, output_file, pixel_size=0.1, nodata=0, max_interpolation_dist=1):
        """
        Permet de générer une image tif avec les valeurs RGB du nuage de point        

        Args:
            output_file (str): Le chemin vers le fichier en sorti
            pixel_size (float, optional): La taile des pixels de l'image. Defaults to 0.1.
            nodata: La valeur à utiliser pour le nodata
            max_interpolation_dist: La distance max en pixel pour l'interpolation des couleurs
        """
        las = laspy.read(self.file())

        if not hasattr(las, "red"): raise Exception("Le nuage de points ne contient pas d'information RGB.")

        x = las.x
        y = las.y
        
        r = las.red.astype(np.float32)
        g = las.green.astype(np.float32)
        b = las.blue.astype(np.float32)
        classification = las.classification

        # Conversion éventuelle 16 bits -> 8 bits
        if r.max() > 255:
            r = np.right_shift(r.astype(np.uint16), 8)
            g = np.right_shift(g.astype(np.uint16), 8)
            b = np.right_shift(b.astype(np.uint16), 8)

        xmin = x.min()
        xmax = x.max()
        ymin = y.min()
        ymax = y.max()

        cols = int(np.ceil((xmax - xmin) / pixel_size))
        rows = int(np.ceil((ymax - ymin) / pixel_size))

        # Indices grille
        col_all = np.floor((x - xmin) / pixel_size).astype(np.int32)
        row_all = np.floor((ymax - y) / pixel_size).astype(np.int32)

        valid = (
            (row_all >= 0) & (row_all < rows) &
            (col_all >= 0) & (col_all < cols)
        )
        ground_valid = valid & (classification == 2)

        row = row_all[valid]
        col = col_all[valid]

        r = r[valid]
        g = g[valid]
        b = b[valid]

        count = np.zeros((rows, cols), dtype=np.uint32)

        r_sum = np.zeros((rows, cols), dtype=np.float64)
        g_sum = np.zeros((rows, cols), dtype=np.float64)
        b_sum = np.zeros((rows, cols), dtype=np.float64)

        np.add.at(r_sum, (row, col), r)
        np.add.at(g_sum, (row, col), g)
        np.add.at(b_sum, (row, col), b)
        np.add.at(count, (row, col), 1)

        red = np.full((rows, cols), nodata, dtype=np.uint8)
        green = np.full((rows, cols), nodata, dtype=np.uint8)
        blue = np.full((rows, cols), nodata, dtype=np.uint8)

        mask = count > 0

        red[mask] = (r_sum[mask] / count[mask]).astype(np.uint8)
        green[mask] = (g_sum[mask] / count[mask]).astype(np.uint8)
        blue[mask] = (b_sum[mask] / count[mask]).astype(np.uint8)

        red = utils_lidar.fill_nearest_pixel(red, mask, max_distance=max_interpolation_dist)
        green = utils_lidar.fill_nearest_pixel(green, mask, max_distance=max_interpolation_dist)
        blue = utils_lidar.fill_nearest_pixel(blue, mask, max_distance=max_interpolation_dist)

        driver = gdal.GetDriverByName("GTiff")

        ds = driver.Create(
            output_file,
            cols,
            rows,
            3,
            gdal.GDT_Byte,
            options=["COMPRESS=LZW"]
        )

        ds.GetRasterBand(1).SetDescription("Red")
        ds.GetRasterBand(2).SetDescription("Green")
        ds.GetRasterBand(3).SetDescription("Blue")

        gt = (xmin, pixel_size, 0, ymax, 0, -pixel_size)
        ds.SetGeoTransform(gt)
        try: 
            crs = self.crs()
            if crs: ds.SetProjection(crs.toWkt())
        except Exception: pass
        
        ds.GetRasterBand(1).WriteArray(red.astype(np.uint8))
        ds.GetRasterBand(2).WriteArray(green.astype(np.uint8))
        ds.GetRasterBand(3).WriteArray(blue.astype(np.uint8))

        for i in range(1, 4): ds.GetRasterBand(i).SetNoDataValue(nodata)

        ds.FlushCache()
        ds = None

        return output_file

    def extent(self):
        if not self.isValid(): return None
        with laspy.open(self.file()) as las_file:
            header = las_file.header
            return  QgsGeometry().fromWkt(box(header.mins[0], header.mins[1], header.maxs[0], header.maxs[1]).wkt)

    def getPoints(self, **kwargs):
        """
        Filtre les points LiDAR en fonction de plusieurs paramètres et écrit les points filtrés dans un nouveau fichier.
    
        Args: 
            z_min (float) = Valeur minimale de z pour filtrer les points.
            z_max (float) = Valeur maximale de z pour filtrer les points.
            classifications (int/list) = Valeur de classification des points de sol à éliminer.
            intensity_min (float) = Valeur minimale de l'intensité pour filtrer les points.
            intensity_max (float) = Valeur maximale de l'intensité pour filtrer les points.
            x_min (float) = Valeur minimale de X pour filtrer les points.
            x_max (float) = Valeur maximale de X pour filtrer les points.
            y_min (float) = Valeur minimale de Y pour filtrer les points.
            y_max (float) = Valeur maximale de Y pour filtrer les points.
        
        Return: Numpy array of the points 
        """
        # Lecture du fichier LiDAR d'entrée
        las = laspy.read(self.file())
        mask = np.ones(len(las.x), dtype=bool)

        for arg_name, val in kwargs.items():
            if arg_name == "z_min": mask &= (las.z >= val)
            elif arg_name == "z_max": mask &= (las.z <= val)

            elif arg_name == "x_min": mask &= (las.x >= val)
            elif arg_name == "x_max": mask &= (las.x <= val)

            elif arg_name == "y_min": mask &= (las.y >= val)
            elif arg_name == "y_max": mask &= (las.y <= val)

            elif arg_name == "intensity_min": mask &= (las.intensity >= val)
            elif arg_name == "intensity_max": mask &= (las.intensity <= val)

            elif arg_name == "classifications": 
                if not isinstance(val, list): val = [val]
                mask &= np.isin(las.classification, val)
        
        return las.points[mask]

    def fitLine(self, points, search_distance:float=1, **kwargs):
        # Samples les valeurs d'élévation au sol des points de trajectoire
        z = self.sampleElevations(points, search_distance, **kwargs)
        # Ajouter les Z au coordonnées de trajectoire 
        points_z = np.hstack((points, np.array([[i] for i in z])))
        # Retirer les points avec une élévation Null (extrémitée) 
        return points_z[~np.isnan(points_z).any(axis=1)]

    def exagerationVertical(self, output, exageration=5):
        # Load the .laz file
        point_cloud = laspy.read(self.file())
        
        z = point_cloud.z

        new_z = z*exageration

        # Create a new point cloud with the modified Z values
        new_point_cloud = point_cloud
        # Update the Z values for the filtered points
        new_point_cloud.z = new_z
        # Save the modified point cloud to a new .laz file
        new_point_cloud.write(output)

        return Lidar(output)
    
    def interpolatePoints(self, points, points_per_m):
        """
        Interpolate points along a 3D polyline defined by multiple points.
        
        Parameters:
        points: array-like, shape (N, 3) - List of points defining the polyline [(x1,y1,z1), (x2,y2,z2), ...]
        points_per_m: int - Number of points to generate per meters (including endpoints)
        
        Returns:
        numpy.ndarray: Array containing the interpolated points for the entire polyline
        """
        # Convert input points to numpy array
        points = np.array(points)
        # Check if we have at least 2 points
        if len(points) < 2: raise ValueError("At least 2 points are required to define a polyline")
        # Initialize list to store interpolated points
        interpolated_segments = []
        # Process each segment
        for i in range(len(points) - 1):
            start, end = points[i], points[i + 1]
            distance = np.sqrt(np.sum((start - end) ** 2))
            # Create parameter t from 0 to 1
            t = np.linspace(0, 1, int(points_per_m*distance))
            # Interpolate each dimension
            x = start[0] + (end[0] - start[0]) * t
            y = start[1] + (end[1] - start[1]) * t
            z = start[2] + (end[2] - start[2]) * t
            # Stack coordinates into a single array
            segment_points = np.column_stack((x, y, z))
            # For all segments except the last one, exclude the last point
            # to avoid duplicates at segment joints
            if i < len(points) - 2: segment_points = segment_points[:-1]
            interpolated_segments.append(segment_points)
        
        # Combine all segments
        return np.vstack(interpolated_segments)

    def applatir(self, output, line_coords):
        # Load the .laz file
        point_cloud = laspy.read(self.file())
        
        x = point_cloud.x
        y = point_cloud.y
        z = point_cloud.z
        
        # Sample points along the line
        sampled_points = np.asarray(line_coords)
        # Create a KD-Tree for efficient nearest neighbor search
        kdtree = cKDTree(sampled_points)
        
        # For each filtered point in the point cloud, find the closest sampled point on the line
        distances, indices = kdtree.query(np.column_stack((x, y, z)))
        # Subtract the interpolated Z values from the filtered point cloud Z values
        new_z = z - sampled_points[indices, 2]
        
        # Create a new point cloud with the modified Z values
        new_point_cloud = point_cloud
        # Update the Z values for the filtered points
        new_point_cloud.z = new_z
        # Save the modified point cloud to a new .laz file
        new_point_cloud.write(output)

        return Lidar(output)

    def save(self, output, **kwargs):
        # Load the .laz file
        point_cloud = laspy.read(self.file())

        point_cloud.points = self.getPoints(**kwargs)
        # Save the modified point cloud to a new .laz file
        point_cloud.write(output)

        return Lidar(output)

    def sampleElevation(self, coord, search_distance:float=1, **kwargs):
        """
        Permet de trouver la valeur moyenne des élévations du nuage autour d'un point

        Args:
            coord (tuple): Les coordonnées X et Y du point à utiliser pour l'échantillonage
            search_distance (float): Distance de recherche autour du point
        
        kwargs (pour filtrer):
            z_min (float) = Valeur minimale de z pour filtrer les points.
            z_max (float) = Valeur maximale de z pour filtrer les points.
            classifications (int/list) = Valeur de classification des points de sol à éliminer.
            intensity_min (float) = Valeur minimale de l'intensité pour filtrer les points.
            intensity_max (float) = Valeur maximale de l'intensité pour filtrer les points.
            x_min (float) = Valeur minimale de X pour filtrer les points.
            x_max (float) = Valeur maximale de X pour filtrer les points.
            y_min (float) = Valeur minimale de Y pour filtrer les points.
            y_max (float) = Valeur maximale de Y pour filtrer les points.

        Returns: L'élévation (Z) moyenne du nuage autour du point
        """
        # Load the .laz file
        point_cloud = self.getPoints(**kwargs)
        # Extract X, Y, Z coordinates from the point cloud
        x = point_cloud.x
        y = point_cloud.y
        z = point_cloud.z
        # Combine the X, Y (and optionally Z) coordinates into an array for the KD-Tree
        points = np.column_stack((x, y))
        # Build the cKDTree
        tree = cKDTree(points)
        # Query the tree to find all points within the search distance of the input point
        indices = tree.query_ball_point(coord, search_distance)
        
        # Use the indices to filter the points
        return np.mean(z[indices])
    
    def sampleElevations(self, coords:list, search_distance:float=1, **kwargs):
        """
        Permet de trouver la valeur moyenne des élévations du nuage autour
        de chaque point d'une liste

        Args:
            coord (list): List des coordonnées X et Y du point à utiliser pour l'échantillonage
            search_distance (float): Distance de recherche autour du point
        
        kwargs (pour filtrer):
            z_min (float) = Valeur minimale de z pour filtrer les points.
            z_max (float) = Valeur maximale de z pour filtrer les points.
            classifications (int/list) = Valeur de classification des points de sol à éliminer.
            intensity_min (float) = Valeur minimale de l'intensité pour filtrer les points.
            intensity_max (float) = Valeur maximale de l'intensité pour filtrer les points.
            x_min (float) = Valeur minimale de X pour filtrer les points.
            x_max (float) = Valeur maximale de X pour filtrer les points.
            y_min (float) = Valeur minimale de Y pour filtrer les points.
            y_max (float) = Valeur maximale de Y pour filtrer les points.

        Returns: La liste des élévation (Z) moyenne du nuage autour de chaque point
        """
        # Load the .laz file
        point_cloud = self.getPoints(**kwargs)
        # Extract X, Y, Z coordinates from the point cloud
        x = point_cloud.x
        y = point_cloud.y
        z = point_cloud.z
        # Combine the X, Y (and optionally Z) coordinates into an array for the KD-Tree
        points = np.column_stack((x, y))
        # Build the cKDTree
        tree = cKDTree(points)
        elevations = []
        for coord in coords:
            # Query the tree to find all points within the search distance of the input point
            indices = tree.query_ball_point(coord, search_distance)
            elevations.append(np.mean(z[indices]))
        # Use the indices to filter the points
        return elevations

    @staticmethod
    def merge_lidar(input_files:list[str], output_file:str, **kwargs):
        """
        Permet de fusionner plusieurs nuages de points en un seul

        Args:
            list_lidar (list[srt]): La liste des nuages de points à fusionner
            output_file (str): Le nom du fichier en sortie
        kwargs (pour filtrer):
            z_min (float) = Valeur minimale de z pour filtrer les points.
            z_max (float) = Valeur maximale de z pour filtrer les points.
            classifications (int/list) = Valeur de classification des points de sol à éliminer.
            intensity_min (float) = Valeur minimale de l'intensité pour filtrer les points.
            intensity_max (float) = Valeur maximale de l'intensité pour filtrer les points.
            x_min (float) = Valeur minimale de X pour filtrer les points.
            x_max (float) = Valeur maximale de X pour filtrer les points.
            y_min (float) = Valeur minimale de Y pour filtrer les points.
            y_max (float) = Valeur maximale de Y pour filtrer les points.

        Returns (Lidar): L'objet Lidar du nuage de point généré
        """
        # List des valeurs des point à conserver dans le merge
        all_pts, all_classification, all_intesity = [], [], []
        # Parcourir les fichier lidar à combiner 
        for file in input_files:
            # Lire le fichier
            las = laspy.read(file)
            # Créer un mask de 0 et 1 de la même taile
            mask = np.ones(len(las.x), dtype=bool)
            # Parcourir les paramètres suplémentaire et appliquer les filtres
            for arg_name, val in kwargs.items():
                # Filtrer sur les Z
                if arg_name == "z_min": mask &= (las.z >= val)
                elif arg_name == "z_max": mask &= (las.z <= val)
                # Filtrer sur les X
                elif arg_name == "x_min": mask &= (las.x >= val)
                elif arg_name == "x_max": mask &= (las.x <= val)
                # Filtrer sur les Y
                elif arg_name == "y_min": mask &= (las.y >= val)
                elif arg_name == "y_max": mask &= (las.y <= val)
                # Filtrer sur les intensité
                elif arg_name == "intensity_min": mask &= (las.intensity >= val)
                elif arg_name == "intensity_max": mask &= (las.intensity <= val)
                # Filtrer sur les classification
                elif arg_name == "classifications": 
                    if not isinstance(val, list): val = [val]
                    mask &= np.isin(las.classification, val)
            # Ajouters les valeurs des points du fichiers au liste
            all_pts.append(las.xyz[mask])
            all_classification.append(las.classification[mask])
            all_intesity.append(las.intensity[mask])
        # Combiner les liste des coordonnées des points
        all_pts = np.concatenate(all_pts)
        # Créer un entête pour le fichier laz
        header = laspy.LasHeader(point_format=3, version="1.2")
        # Ajouter un CRS selon le dernier fichier de la list
        header.add_crs(pyproj.CRS.from_epsg(Lidar(file).crs().authid().split(":")[-1]))
        # Create a LasData object
        las = laspy.LasData(header)
        # Définir les valueurs combiner des lidar en entrée
        las.x = np.array([pt[0] for pt in all_pts])
        las.y = np.array([pt[1] for pt in all_pts])
        las.z = np.array([pt[2] for pt in all_pts])
        las.classification = np.array(np.concatenate(all_classification))
        las.intensity = np.array(np.concatenate(all_intesity))
        # Enregistirer le fichier 
        las.write(output_file)
        # Retourner le fichier enregistrer
        return output_file

    @staticmethod
    def get_crs_from_description(crs_descr:str):
        """
        Permet de retourner un CRS probalbe à partir d'un description.
        Pratique pour les laz de 2024 et plus dont le CRS n'est pas reconnue

        Args:
            crs_descr (str): La descritpion du CRS ex: NAD83(CSRS) / MTM zone 8 + CGVD2013a(2010) height

        Returns:
            QgsCoordinateReferenceSystem: Le CRS propable à partir de la description
        """
        for desc, epsg in Lidar.crs_defs.items():
            if desc in crs_descr: return QgsCoordinateReferenceSystem(epsg)
        return None