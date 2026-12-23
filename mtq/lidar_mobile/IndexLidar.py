# Import général
import os
from datetime import datetime
# Import QGIS
from qgis.core import (QgsGeometry, QgsFeature, QgsPointXY, QgsVectorLayer,
    QgsCoordinateReferenceSystem, QgsPoint, QgsSpatialIndex)


# Import du module
from ..param import (
    DEFAULT_NOM_CHAMP_LIDAR_ID,
    DEFAULT_NOM_CHAMP_LIDAR_DATE,
    DEFAULT_NOM_CHAMP_LIDAR_TELECHARGEMENT)
from ..functions.downloadFile import downloadFile

class IndexLidar:
    """
    Un objet qui représent l'emplacement d'une ligne de téléchargement du LIDAR mobile
    sur le réseau du MTQ.
    """

    __slots__ = ("index_id", "index_date", "index_geometry", "index_crs", "lien_telechargement", "index_file")

    def __init__(
            self,
            id,
            date:datetime,
            geometry:QgsGeometry=None,
            crs:QgsCoordinateReferenceSystem=None,
            lien_telechargement:str=None,
            file:str=None):
        """
        Créer un objet IndexLidar pour la localisation d'un index lidar.

        Args:
            id (str): L'identifiant de l'index ex: (000375-011-0001)
            date (datetime): La date de relevée du LIDAR
            geometry (QgsGeometry, optional): La geometry de la ligne d'index. Defaults to None.
            lien_telechargement (str, optional): Le lien pour le téléchargement du fichier lidar. Defaults to None.
            file (str, optional): Le lien vers le fichier du lidar sur le poste. Defaults to None.
        """
        # Définir l'identifiant de l'index
        self.index_id = id
        # Définir la date du relevée
        self.index_date = date
        # Définir la géometry de la trajectoire de l'index
        self.index_geometry = geometry
        # Définir la projection de la géometry
        self.index_crs = crs
        # Défini le lien de téléchargement
        self.lien_telechargement = lien_telechargement
        # Définir le chemin vers le fichier (laz, las)
        self.index_file = self.getDefaultFile() if file is None else file
        
    @classmethod
    def fromFeat(
        cls,
        feat:QgsFeature,
        crs:QgsCoordinateReferenceSystem=None,
        champ_lidar_id=DEFAULT_NOM_CHAMP_LIDAR_ID,
        champ_lidar_date=DEFAULT_NOM_CHAMP_LIDAR_DATE,
        champ_lidar_telechargement=DEFAULT_NOM_CHAMP_LIDAR_TELECHARGEMENT):
        """
        Permet de créer l'objet IndexLidar à partir du feature de la couche (wfs) de la trajectoir du lidar mobile 

        Args:
            feat (QgsFeature): Le feature de la couche de la trajectoir du lidar mobile
            crs (QgsCoordinateReferenceSystem): Le système de coordonée de la géometry
            champ_lidar_id (str): Le nom du champs qui contient l'indentifiant de la run lidar
            champ_lidar_date (str): Le nom du champs qui contient l'année de la run lidar
            champ_lidar_telechargement (str): Le nom du champs qui contient le lien de téléchargement de la run lidar

        Returns: L'objet IndexLidar 
        """
        id = feat[champ_lidar_id]
        index_id = id.split(".")[0]
        if str(feat[champ_lidar_date]) in ('2021', '2022'): date = datetime.strptime(str(feat[champ_lidar_date]), f"%Y")
        else: date = datetime.strptime(index_id.split("_")[1], f"%Y%m%d")
        
        return cls(
            id=index_id,
            date=date,
            geometry=feat.geometry(),
            crs=crs,
            lien_telechargement=feat[champ_lidar_telechargement])

    def __str__ (self): return self.id()
    
    def __repr__ (self): return f"IndexLidar: {self.id()}"

    def id(self): return self.index_id

    def name(self, ext="laz"):
        """
        Permet de retourner le nom de fichier lidar
        
        Args:
            ext (str) = L'extention du fichier
        """
        return f"{self.id()}.{ext}"
    
    def create_name(self, sufix="", prefix="", ext="laz"):
        """
        Permet de créer un nom de fichier lidar avec un préfixe et un suffixe

        Args:
            sufix (str) = Le suffixe à ajouter au nom du fichier
            prefix (str) = Le préfixe à ajouter au nom du fichier
            ext (str) = L'extention du fichier
        """
        return f"{prefix}{self.id()}{sufix}.{ext}"

    def run(self):
        """ Permet de retourner le nom de la run pour l'index """
        return self.id().split("_f")[0]

    def file(self):
        """ Permet de retourner le chemin vers le fichier las ou laz du lidar """
        return self.index_file

    def folder(self):
        """ Permet de retourner le chemin vers le dossier qui contient le las ou laz du lidar """
        return os.path.dirname(self.file())

    def set_folder(self, folder:str):
        # Définir le chemin vers le fichier (laz, las)
        self.index_file = self.getDefaultFile(folder)

    def createFile(self):
        """ Permet de créer le chemin du fichier"""
        return os.path.join(self.folder(), self.name())

    def crs(self) : return self.index_crs

    def geometry(self) -> QgsGeometry: 
        return self.index_geometry

    def download(self, file=""):
        """ Permet de télécharger le fichier du lidar correspndant à l'index """
        if os.path.exists(os.path.dirname(file)): self.index_file = file
        if downloadFile(self.lien_telechargement, self.index_file): return True
        else: return False

    def date(self, format=r"%Y-%m-%d"):
        """ Permet de retourner la date du passage du lidar """
        if format: return self.index_date.strftime(format)
        else: return self.index_date

    def getTrajectoryCoords(self):
        """ Peremet de retourner la liste des coordonnées de la ligne de trajectoire """
        return [QgsPointXY(pts) for pts in self.geometry().vertices()]

    def getDefaultFile(self, folder=""):
        """ Permet de retourner le chemin de téléchargment du fichier laz par défault """
        if os.path.exists(folder): return os.path.join(folder, self.name())
        else: return os.path.expanduser("~") + f"\\Downloads\\{self.name()}"

    def year(self):
        """ Permet de retourner l'année de la prise du lidar """
        return self.date(None).year


    
