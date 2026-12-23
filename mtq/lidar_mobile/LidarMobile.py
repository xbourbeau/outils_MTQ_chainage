# Importer les objects du module core de QGIS 
import os
import numpy as np
from osgeo import gdal
from qgis.core import (QgsVectorLayer, QgsRectangle, QgsSpatialIndex,
                       QgsCoordinateReferenceSystem, QgsGeometry, Qgis)
from typing import Union, Dict

from ..functions.reprojections import reprojectPoints, reprojectExtent, reprojectGeometry
from .IndexLidar import IndexLidar
from .Lidar import Lidar
from .utils_lidar import utils_lidar

try: 
    import laspy
    LASPY_LIB = True
except: LASPY_LIB = False

class LidarMobile:
    """
    Module qui permet de faire la gestion des index et nuages de point du lidar mobile.
    Le module contient les références vers les indexes de téléchargement et les nuage de points.
    """

    def __init__(self, layer_index:QgsVectorLayer, **kwargs):
        """
        Mettre à jour les indexs lidar à partir d'un couche.

        Args:
            layer_index (QgsVectorLayer): La couche qui contient les index lidar à utiliser

        kwargs:
            champ_lidar_id (str): Le nom du champs qui contient l'indentifiant de la run lidar
            champ_lidar_date (str): Le nom du champs qui contient la date de la run lidar
            champ_lidar_telechargement (str): Le nom du champs qui contient le lien de téléchargement de la run lidar
        """
        # Set les valeurs des indexs vides
        self.reset()
        # Mettre à jour l'index à partir de la couche
        self.updateIndex(layer_index, **kwargs)

    def __repr__ (self): return f"LidarMobile ({len(self)} indexs)"

    def __len__(self): return len(self.dict_index)

    def __iter__ (self): return self.dict_index.__iter__()

    def __getitem__(self, key): 
        try: return self.dict_index[key]
        except: raise KeyError(f"L'index lidar ({key}) n'existe pas")

    def __contains__(self, key): return key in self.dict_index

    def reset(self):
        """ Permet de reset toutes les indexs vides """
        self.dict_index:Dict[str, IndexLidar] = {}
        self.dict_index_id: Dict[int, str] = {}
        self.dict_lidar:Dict[str, Lidar] = {}
        self.crs = QgsCoordinateReferenceSystem()

    def isEmpty(self): 
        """
        Permet de vérifier si le module est vide

        Returns (bool): True si le module est vide, False sinon
        """
        return len(self.dict_index) == 0

    def addLidar(self, index:IndexLidar):
        """
        Perment d'ajoute une référence d'index au dictionnaire

        Args:
            index (IndexLidar): L'index à ajouter
        """
        self.dict_lidar[index.id()] = Lidar.fromIndex(index)

    def download(self, id_index, file_path="") -> Lidar:
        """
        Permet de télécharger un nuage de points à partir de index spécifier 

        Args:
            id_index (str): L'indentifiant de l'index à télécharger
            file_path (str, optional): Spécifier un chemin ou enregistrer le fichier. Defaults to "".

        Returns (Lidar): L'objet Lidar associé au nuage de point 
        """
        # Définir la référence de l'index du nuage de point
        index = self.get(id_index)
        if not index: return False
        # Télécharger le nuage de points associé à l'index
        if not index.download(file_path): return False
        # Ajouter le nuage de points à la référence du module
        self.addLidar(index)
        # Retourner la référence du nuage de point
        return self.getLidar(id_index)

    def get(self, index:str):
        return self.dict_index.get(index, None)
    
    def getIndexById(self, id):
        return self.get(self.dict_index_id.get(id))

    def getLidar(self, index:str):
        return self.dict_lidar.get(index, None)

    def getCrs(self):
        """ Retourne le CRS courrant de l'object """
        return self.crs
    
    def getIndexFromYear(self, year:int):
        """ Permet de retourner les indexs par année du relevée """
        return [index for index in self.listIndex() if index.year() == year]

    def getIndexInExtent(self, extent:QgsRectangle, crs:QgsCoordinateReferenceSystem=None) -> list[IndexLidar]:
        """
        Permet de retourner une liste d'IndexLidar dont la géometrie intersecte
        l'étendu spécifiée.

        Args:
            extent (QgsRectangle): L'étendu à utiliser
            crs (QgsCoordinateReferenceSystem, optional): Le système de coordonnée de l'étendu, si différent du CRS de l'objet de géocodage. Defaults to None.

        Returns (list of IndexLidar): La liste des index lidar qui se trouve dans l'étendu
        """
        indexs = []
        # Reprojeté l'étendue si le CRS de l'étendue est différent du CRS de l'objet de géocodage
        if crs and crs != self.crs: extent = reprojectExtent(extent, crs, self.crs)
        # Parcourir les id des index qui intersect l'étendu
        for id in self.spatial_index.intersects(extent):
            # Définir l'index à partir de l'id du QgsFeature
            index = self.getIndexById(id)
            # Vérifier la vrai intersection et ajouter l'index à la liste
            if index.geometry().intersects(extent): indexs.append(index)
        return indexs

    def getAnneesInGeom(self, geom:QgsGeometry, crs:QgsCoordinateReferenceSystem=None) -> dict[int, float]:
        """
        Permet de retourner un dictionnaire contenant les années et leurs longueurs totale
        pour les indexs lidar qui se trouvent dans la géométrie spécifiée.

        Args:
            geom (QgsGeometry): La géométrie polygonale à utiliser
            crs (QgsCoordinateReferenceSystem, optional): Le système de coordonnée de la géométrie, si différent du CRS de l'objet de géocodage. Defaults to None.

        Returns (dict[int, float]): Le dictionnaire contenant les années et leur longueur totale
        """
        dict_annee = {}
        # Reprojeté l'étendue si le CRS de l'étendue est différent du CRS de l'objet de géocodage
        if crs and crs != self.crs: geom = reprojectGeometry(geom, crs, self.crs)
        # Parcourir les id des index qui intersect l'étendu
        for id in self.spatial_index.intersects(geom.boundingBox()):
            # Définir l'index à partir de l'id du QgsFeature
            index = self.getIndexById(id)
            # Vérifier la vrai intersection et ajouter l'année et la longueur à la liste
            if index.geometry().intersects(geom):
                annee = index.year()
                # Calculer la longueur de l'intersection entre la géométrie et l'index
                longueur = geom.intersection(index.geometry()).length()
                # Ajouter la longueur à l'année dans le dictionnaire
                if annee in dict_annee: dict_annee[annee] += longueur
                else: dict_annee[annee] = longueur
        return dict_annee

    def anneeLaPlusRecente(self, geometry:QgsGeometry, crs:QgsCoordinateReferenceSystem=None, facteur=0.15):
        """
        Permet de retourner l'année la plus récente d'une géometrie en fonction des indexs lidar qui intersecte la géometrie

        Args:
            geometry (QgsGeometry): La géometrie à utiliser pour trouver l'année la plus récente
            crs (QgsCoordinateReferenceSystem, optional): Le système de coordonnée de la géometrie, si différent du CRS de l'objet de géocodage. Defaults to None.
            facteur (float, optional): Le facteur de pondération pour déterminer l'année la plus récente. Defaults to 0.15.

        Returns (int): L'année la plus récente
        """
        # Reprojeté la géométrie si le CRS de la géométrie est différent du CRS de l'objet de géocodage
        geometry = reprojectGeometry(geometry, crs, self.crs) if crs and crs != self.crs else geometry
        # Obtenir le dictionnaire des années et leurs longueurs totale pour les indexs lidar qui se trouvent dans la géométrie spécifiée
        dict_annee = self.getAnneesInGeom(geometry.buffer(20, 5, endCapStyle=Qgis.EndCapStyle.Flat, joinStyle=Qgis.JoinStyle.Round, miterLimit=2), self.crs)
        annee_recente = 0
        # Parcourir le dictionnaire pour trouver l'année la plus récente en fonction du facteur de pondération
        for annee, longueur in dict_annee.items():
            # Ajouter l'année la plus récente si la longueur de l'année est supérieur ou égal à la longueur de la géométrie multiplié par le facteur de pondération
            if longueur >= geometry.length() - (geometry.length() * facteur) and annee > annee_recente: annee_recente = annee
        # Retourner l'année la plus récente ou la liste des années si aucune année ne respecte le facteur de pondération
        if annee_recente == 0: return list(dict_annee.keys())
        return annee_recente

    def set_output_folder(self, folder:str):
        """
        Permet de définir le dossier de sortie pour les fichiers lidar

        Args:
            folder (str): Le chemin vers le dossier de sortie
        """
        for index in self.listIndex(): index.set_folder(folder)
        self.updateLidar(folder)

    def listIndex(self): return list(self.dict_index.values())

    def updateIndex(self, layer_index:QgsVectorLayer, **kwargs):
        """
        Mettre à jour les indexs lidar à partir d'un couche.

        Args:
            layer_index (QgsVectorLayer): La couche qui contient les index lidar à utiliser

        kwargs:
            champ_lidar_id (str): Le nom du champs qui contient l'indentifiant de la run lidar
            champ_lidar_date (str): Le nom du champs qui contient la date de la run lidar
            champ_lidar_telechargement (str): Le nom du champs qui contient le lien de téléchargement de la run lidar
        """
        if not layer_index: return False
        self.crs = layer_index.crs()
        # Index spatial des géometries des index
        self.spatial_index = QgsSpatialIndex(layer_index.getFeatures())
        # Parcourir toutes les entités de la couche d'index
        for feat_index in layer_index.getFeatures():
            # Créer l'objet IndexLidar pour la trajectoire
            index = IndexLidar.fromFeat(feat_index, self.crs, **kwargs)
            # Ajouter l'objet IndexLidar au dictionnaire
            self.dict_index[index.id()] = index
            self.dict_index_id[feat_index.id()] = index.id()
        return True

    def updateLidar(self, folder):
        for index in self.listIndex():
            if os.path.samefile(index.folder(), folder):
                self.addLidar(index)
    
    def clip(self, id_index:str, layer_poly:QgsVectorLayer, output="", sufix="_clip"):
        """
        Permet de découper un nuage de point selon une couche de polygone

        Args:
            id_index (str): Le numéro de l'index du lidar à découper
            layer_poly (QgsVectorLayer): La couche de polygone à utiliser pour le découpage
            output (str, optional): Le nom du fichier en sortie. Defaults to génération automatique.

        Returns (Lidar): L'objet Lidar du nuage de point généré
        """
        # Définir la référence de l'index du lidar a découper
        index = self.get(id_index)
        if not index: return False
        # Vérifier si le lidar est téléchargé
        lidar = self.getLidar(index)
        # Sinon télécharger le fichier
        if not lidar: lidar = self.download(id_index)
        # Créer un nom si aucun est défini
        if output == "": output = index.createFile(sufix)
        # Découper le fichier
        return lidar.clip(output, layer_poly)
    
    def merge(self, list_index:list[str], output:str, **kwargs):
        """
        Permet de fusionner plusieurs nuages de points en un seul

        Args:
            list_index (list[str]): La liste des index à fusionner
            output (str, optional): Le nom du fichier en sortie. Defaults to génération automatique.

        Returns (Lidar): L'objet Lidar du nuage de point généré
        """
        # Vérifier si la liste d'index est vide
        if not list_index: return False
        list_lidar = []
        for id_index in list_index:
            # Définir la référence de l'index du lidar a découper
            if not self.get(id_index): return False
            # Vérifier si le lidar est téléchargé
            lidar = self.getLidar(id_index)
            # Sinon télécharger le fichier
            if not lidar: lidar = self.download(id_index)
            list_lidar.append(lidar.file())
        
        return Lidar.merge_lidar(list_lidar, output, **kwargs)

    def applatir(self, id_index:str, output="", sufix="_applatit"):
        """
        Permet de découper un nuage de point selon une couche de polygone

        Args:
            id_index (str): Le numéro de l'index du lidar à applatir
            output (str, optional): Le nom du fichier en sortie. Defaults to génération automatique.

        Returns (Lidar): L'objet Lidar du nuage de point généré
        """
        # Définir la référence de l'index du lidar a découper
        index = self.get(id_index)
        if not index: return False
        # Vérifier si le lidar est téléchargé
        lidar = self.getLidar(index)
        # Sinon télécharger le fichier
        if not lidar: lidar = self.download(id_index)
        # Définir la liste des points qui constitue la trajectoire du lidar
        points = index.getTrajectoryCoords()
        # Reprojecter les points dans le même CRS que le lidar
        points = reprojectPoints(points, self.getCrs(), lidar.crs())
        # Ajouter les Z au coordonnée de la ligne
        points_z = lidar.fitLine(points, 0,5, classifications=[2])
        # Créer un nom si aucun est défini
        if output == "": output = index.createFile(sufix)
        return lidar.applatir(output, points_z)
        
    @staticmethod
    def generate_image_rgb(
        point_clouds:list[Lidar],
        output_file,
        pixel_size=0.1,
        nodata=0,
        max_interpolation_dist=1):

        """
        Génère une image RGB à partir d'un ou plusieurs nuages LAS/LAZ.

        Args:
            point_clouds (list[Lidar]): Liste des LAS/LAZ à fusionner.
            output_file (str): Chemin du tif de sortie.
            pixel_size (float): Taille des pixels.
            nodata (int): Valeur nodata.
            max_interpolation_dist (int): Distance max d'interpolation.
        """
        # ----------------------------------------------------------
        # Calcul de l'emprise globale
        # ----------------------------------------------------------

        xmin = np.inf
        ymin = np.inf
        xmax = -np.inf
        ymax = -np.inf
        crs = None

        if len(point_clouds) == 0: return None

        for lidar in point_clouds:
            las = laspy.read(lidar.file())

            if not hasattr(las, "red"): raise Exception(f"Le nuage '{lidar}' ne contient pas d'information RGB.")

            xmin = min(xmin, las.x.min())
            ymin = min(ymin, las.y.min())
            xmax = max(xmax, las.x.max())
            ymax = max(ymax, las.y.max())

        cols = int(np.ceil((xmax - xmin) / pixel_size))
        rows = int(np.ceil((ymax - ymin) / pixel_size))

        # ----------------------------------------------------------
        # Matrices cumulatives
        # ----------------------------------------------------------

        count = np.zeros((rows, cols), dtype=np.uint32)

        r_sum = np.zeros((rows, cols), dtype=np.float64)
        g_sum = np.zeros((rows, cols), dtype=np.float64)
        b_sum = np.zeros((rows, cols), dtype=np.float64)

        # ----------------------------------------------------------
        # Traitement des nuages
        # ----------------------------------------------------------

        for lidar in point_clouds:
            las = laspy.read(lidar.file())

            x = las.x
            y = las.y

            r = las.red.astype(np.float32)
            g = las.green.astype(np.float32)
            b = las.blue.astype(np.float32)

            # Conversion éventuelle 16 bits -> 8 bits
            if r.max() > 255:
                r = np.right_shift(r.astype(np.uint16), 8)
                g = np.right_shift(g.astype(np.uint16), 8)
                b = np.right_shift(b.astype(np.uint16), 8)

            col_all = np.floor((x - xmin) / pixel_size).astype(np.int32)
            row_all = np.floor((ymax - y) / pixel_size).astype(np.int32)

            valid = (
                (row_all >= 0) & (row_all < rows) &
                (col_all >= 0) & (col_all < cols)
            )

            row = row_all[valid]
            col = col_all[valid]

            r = r[valid]
            g = g[valid]
            b = b[valid]

            np.add.at(r_sum, (row, col), r)
            np.add.at(g_sum, (row, col), g)
            np.add.at(b_sum, (row, col), b)
            np.add.at(count, (row, col), 1)

        # ----------------------------------------------------------
        # Moyenne RGB
        # ----------------------------------------------------------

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

        # ----------------------------------------------------------
        # Export GeoTIFF
        # ----------------------------------------------------------
        ds = gdal.GetDriverByName("GTiff").Create(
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

        ds.SetGeoTransform((xmin, pixel_size, 0, ymax, 0, -pixel_size))

        try:
            crs = point_clouds[0].crs()
            if crs: ds.SetProjection(crs.toWkt())
        except Exception:
            pass

        ds.GetRasterBand(1).WriteArray(red)
        ds.GetRasterBand(2).WriteArray(green)
        ds.GetRasterBand(3).WriteArray(blue)

        for i in range(1, 4): ds.GetRasterBand(i).SetNoDataValue(nodata)

        ds.FlushCache()
        ds = None

        return output_file