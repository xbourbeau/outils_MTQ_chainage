import requests
import os
import logging
import sys
import numpy as np
import webbrowser

try: from ...packages.requests_negotiate_sspi import HttpNegotiateAuth
except: pass
try: from qgis.PyQt.QtGui import QImage
except: pass

from qgis.core import QgsCoordinateReferenceSystem, QgsPointXY

from ...geomapping.Chainage import Chainage
from ...geomapping.RTSS import RTSS
from ...geomapping.PointRTSS import PointRTSS
from .LocalisationSVN import LocalisationSVN
from ...functions.downloadFile import downloadFile

# DEV: Requete plus robuste utilisé: https://arcgis.mtq.min.intra/arcgishost/rest/services/SVN360/SVN360/MapServer
# DEV: Informer Jean-Philippe des utilisations (Jean-Philippe.Pouliot@transports.gouv.qc.ca)

class SVN360:

    def __init__(self):
        # Initialiser la session avec les informations d'authentification
        self.session = None
        self.images = "file://mtq.min.intra/fic/QC/Depot/Systeme/LidarMobile/Produits/Reseau/ImagesPanoramiques/2023/90/"

        # L'url par défault pour SVN360
        self.default_url = "https://svn360.mtq.min.intra"
        self.default_dev_url = "https://svn360.unit.mtq.min.intra"

        # Définir la liste des epsg géréer par SVN360
        self.list_epsg_possible = ["4326", "3799", "4617"]
        # Définir le rayon de recherche par défaut en mètres
        self.default_rayon = 10

    def start_session(self):
        """
        Permet de démarrer la session avec les informations d'authentification windows pour
        ce connecter à SVN360.
        """
        try:
            self.session = requests.Session()
            self.session.auth = HttpNegotiateAuth()
            self.session.verify = False
            
            # --- 1. Stop logging from crashing on broken QGIS console ---
            logging.raiseExceptions = False

            # --- 2. Remove all existing handlers that QGIS messed up ---
            root = logging.getLogger()
            for handler in root.handlers[:]:
                root.removeHandler(handler)

            # --- 3. Add a safe silent handler ---
            root.addHandler(logging.NullHandler())
            root.setLevel(logging.CRITICAL)

            # --- 4. Extra safety for QGIS broken stderr ---
            if sys.stderr is None: sys.stderr = sys.__stderr__
        
        except Exception as e:
            print(f"Error starting SVN360 session: {e}")
            self.session = None
        return not self.session is None
    
    def is_session_active(self):
        """
        Vérifie si la session est active.
        
        Returns:
            bool: True si la session est active, False sinon.
        """
        return self.session is not None

    def create_loc_from_coords(self, x, y, epsg):
        """
        Crée une instance de LocalisationSVN à partir des coordonnées fournies.
        
        Args:
            x (float): Coordonnée X
            y (float): Coordonnée Y
            epsg (int): Code EPSG
        """
        return LocalisationSVN.from_coords(x, y, epsg)
    
    def create_loc_from_point(self, point:QgsPointXY, epsg):
        """
        Crée une instance de LocalisationSVN à partir des coordonnées fournies.
        
        Args:
            point (QgsPointXY): La point contenant les coordonnées X et Y
            epsg (int): Code EPSG
        """
        return LocalisationSVN.from_coords(point.x(), point.y(), epsg)
    
    def create_loc_from_rtss(self, rtss:RTSS, chainage:Chainage):
        """
        Crée une instance de LocalisationSVN à partir du RTSS et du chainage fournis.
        
        Args:
            rtss (RTSS): Code RTSS
            chainage (Chainage): Chainage
        """
        return LocalisationSVN.from_rtss(rtss, chainage)

    def create_loc_from_point_rtss(self, point_rtss:PointRTSS):
        """
        Crée une instance de LocalisationSVN à partir du RTSS et du chainage fournis.
        
        Args:
            point_rtss (PointRTSS):  La point contenant le RTSS et le Chainage
        """
        return LocalisationSVN.from_rtss(point_rtss.getRTSS(), point_rtss.getChainage())

    def open(self, loc:LocalisationSVN=None, rayon=None, ahoriz=None, achamv=None, avert=None):
        """
        Ouvre la localisation dans SVN360 via l'URL.
        
        Args:
            loc (LocalisationSVN): La localisation à ouvrir.
            rayon (float, optional): Le rayon de recherche en mètres. Defaults to None.
            ahoriz (float, optional): Angle horizontal. Defaults to None.
            achamv (float, optional): FOV (zoom). Defaults to None.
            avert (float, optional): Angle de vertical. Defaults to None.
        """
        webbrowser.open(self.get_url(loc, rayon=rayon, ahoriz=ahoriz, achamv=achamv, avert=avert))

    def download_image(self, loc:LocalisationSVN=None, rayon=None, output_file=None):
        trace_id = self.get_trace_id(loc, rayon=rayon)
        return self.download_image_from_trace(trace_id, loc, rayon=rayon, output_file=output_file)

    def download_image_from_trace(self, trace_id, loc:LocalisationSVN, rayon=None, output_file=None):
        info = self.get_info_from_trace(trace_id, loc=loc, rayon=rayon)
        if info:
            url = info.get("imageUrl")
            if output_file is None: output_file = os.path.join(os.path.join(os.path.expanduser("~"),"Downloads"), os.path.basename(url))
            downloadFile(info.get("imageUrl"), output_file)
            return output_file

    def get_trace(self, loc:LocalisationSVN, rayon=None):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne le ideTrace correspondant au plus grand valAnnee.
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SVN360.")

        # Assurer que le ryon soit valide
        rayon = self.verify_rayon(rayon if rayon is not None else self.default_rayon)
        try:
            if loc.mode() == "rtss":
                url = f"https://svn360.mtq.min.intra/api/Trace/Rtss/{loc.rtss()}/Chainage/{loc.chainage()}/Rayon/{rayon}"
            else:
                url = f"https://svn360.mtq.min.intra/api/Trace/CoordonneeX/{loc.x()}/CoordonneeY/{loc.y()}/Epsg/{loc.epsg()}/Rayon/{rayon}"
            response = self.session.get(url, timeout=200, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()
            
            data = response.json()
            traces = data.get("traces", [])
            if not traces: return None
            return traces

        except requests.RequestException as e:
            print(f"Erreur lors de l'appel HTTP : {e}")
            return None
        except ValueError as e:
            print(f"Erreur lors du décodage JSON : {e}")
            return None

    def get_trace_id(self, loc:LocalisationSVN, rayon=None):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne le ideTrace correspondant au plus grand valAnnee.
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SVN360.")

        # Assurer que le ryon soit valide
        rayon = self.verify_rayon(rayon if rayon is not None else self.default_rayon)
        try:
            if loc.mode() == "rtss":
                url = f"https://svn360.mtq.min.intra/api/Trace/Rtss/{loc.rtss()}/Chainage/{loc.chainage()}/Rayon/{rayon}"
            else:
                url = f"https://svn360.mtq.min.intra/api/Trace/CoordonneeX/{loc.x()}/CoordonneeY/{loc.y()}/Epsg/{loc.epsg()}/Rayon/{rayon}"
            response = self.session.get(url, timeout=200, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()
            
            data = response.json()
            traces = data.get("traces", [])
            if not traces: return None
            # Trouver l'élément avec le valAnnee maximum
            latest_trace = max(traces, key=lambda t: t.get("valAnnee", 0))
            return latest_trace.get("ideTrace")

        except requests.RequestException as e:
            print(f"Erreur lors de l'appel HTTP : {e}")
            return None
        except ValueError as e:
            print(f"Erreur lors du décodage JSON : {e}")
            return None

    def get_info_from_trace(self, trace_id, loc:LocalisationSVN, rayon=None) -> dict:
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne le ideTrace correspondant au plus grand valAnnee.
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SVN360.")

        rayon = self.verify_rayon(rayon if rayon is not None else self.default_rayon)
        try:
            if loc.mode() == "rtss":
                url = f"https://svn360.mtq.min.intra/api/PositionGps/Trace/{trace_id}/Rtss/{loc.rtss()}/Chainage/{loc.chainage()}/Rayon/{rayon}"
            else:
                url = f"https://svn360.mtq.min.intra/api/PositionGps/Trace/{trace_id}/CoordonneeX/{loc.x()}/CoordonneeY/{loc.y()}/Epsg/{loc.epsg()}/Rayon/{rayon}"
            response = self.session.get(url, timeout=200, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()  
            
            data = response.json()
            traces = data.get("positionGps", [])
            if not traces: return None
            # Trouver l'élément avec le valAnnee maximum
            return traces

        except requests.RequestException as e:
            print(f"Erreur lors de l'appel HTTP : {e}")
            return None
        except ValueError as e:
            print(f"Erreur lors du décodage JSON : {e}")
            return None
        
    def get_azimuth_from_trace(self, trace_id, loc:LocalisationSVN, rayon=None):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne le ideTrace correspondant au plus grand valAnnee.
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SVN360.")

        rayon = self.verify_rayon(rayon if rayon is not None else self.default_rayon)
        try:
            if loc.mode() == "rtss":
                url = f"https://svn360.mtq.min.intra/api/PositionGps/Trace/{trace_id}/Rtss/{loc.rtss()}/Chainage/{loc.chainage()}/Rayon/{rayon}"
            else:
                url = f"https://svn360.mtq.min.intra/api/PositionGps/Trace/{trace_id}/CoordonneeX/{loc.x()}/CoordonneeY/{loc.y()}/Epsg/{loc.epsg()}/Rayon/{rayon}"
            response = self.session.get(url, timeout=200, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()  
            
            data = response.json()
            traces = data.get("positionGps", [])
            if not traces: return None
            # Trouver l'élément avec le valAnnee maximum
            return traces.get("valHeadn", 0)

        except requests.RequestException as e:
            print(f"Erreur lors de l'appel HTTP : {e}")
            return None
        except ValueError as e:
            print(f"Erreur lors du décodage JSON : {e}")
            return None
        
    def get_azimuth(self, loc:LocalisationSVN, rayon=None):
        """
        Permet d'obtenir l'azimut à une localisation donnée.
        
        Args:
            loc (LocalisationSVN): La localisation pour laquelle obtenir l'azimut.
            rayon (float, optional): Le rayon de recherche en mètres. Defaults to None.
        
        Returns:
            float: L'azimut en degrés, ou None si non trouvé.
        """
        trace_id = self.get_trace_id(loc, rayon)
        if trace_id is None: return None

        azimuth = self.get_azimuth_from_trace(trace_id, loc, rayon)
        if azimuth is None: return None
        
        return azimuth

    def get_url(self, loc:LocalisationSVN=None, rayon=None, ahoriz=None, achamv=None, avert=None):
        """
        Perment de retourner l'url pour ouvrir la localisation dans SVN360.
        
        Args:
            loc (LocalisationSVN): La localisation à ouvrir.
            rayon (float, optional): Le rayon de recherche en mètres. Defaults to None.
            ahoriz (float, optional): Angle horizontal. Defaults to None.
            achamv (float, optional): FOV (zoom). Defaults to None.
            avert (float, optional): Angle de vertical. Defaults to None.
        """
        if loc:
            url = f"{self.default_url}?{loc.url_params()}"
            url += f"&rayon={rayon if rayon is not None else self.default_rayon}"
            if ahoriz is not None: url += f"&ahoriz={ahoriz}"
            if achamv is not None: url += f"&achamv={achamv}"
            if avert is not None: url += f"&avert={avert}"
        else: url = self.default_url
        return url

    @staticmethod
    def verify_rayon(rayon):
        if rayon >= 10 and rayon <= 100: return rayon
        raise ValueError("Rayon de recherche invalide. Le rayon doit être entre 10 et 100")

    @staticmethod
    def panorama_to_image(
        input_path,
        output_path,
        yaw=0,
        pitch=0,
        fov=90,
        width=1920,
        height=1080,
        vertical_flip=False):
        """
        Convert a 360° equirectangular panorama to a normal
        perspective image.

        Parameters
        ----------
        input_path : str
            Path to panorama image.

        output_path : str
            Path where the perspective image will be saved.

        yaw : float
            Horizontal direction in degrees.
            0   = center
            90  = right
            -90 = left

        pitch : float
            Vertical direction in degrees.
            0   = horizon
            Positive = up
            Negative = down

        fov : float
            Horizontal field of view in degrees.

        width : int
            Output image width.

        height : int
            Output image height.
        """

        # ---------------------------------------------------------
        # Load panorama
        # ---------------------------------------------------------

        image = QImage(input_path)

        if image.isNull():
            raise ValueError(f"Could not load image: {input_path}")

        image = image.convertToFormat(QImage.Format_RGBA8888)

        pano_width = image.width()
        pano_height = image.height()

        # ---------------------------------------------------------
        # Convert QImage -> NumPy
        # ---------------------------------------------------------

        ptr = image.bits()
        ptr.setsize(image.sizeInBytes())

        pano = np.frombuffer(
            ptr,
            dtype=np.uint8
        ).reshape(
            pano_height,
            image.bytesPerLine()
        )

        # Remove potential row padding
        pano = pano[:, :pano_width * 4]

        pano = pano.reshape(
            pano_height,
            pano_width,
            4
        )

        # ---------------------------------------------------------
        # Create output camera rays
        # ---------------------------------------------------------

        x, y = np.meshgrid(
            np.arange(width),
            np.arange(height)
        )

        # Focal length calculated from horizontal FOV
        f = width / (
            2 * np.tan(np.radians(fov) / 2)
        )

        if vertical_flip: X =  (width - 1) / 2 - x
        else: X = x - (width - 1) / 2 
        Y =  (height - 1) / 2 - y
        Z = np.full_like(X, f, dtype=np.float64)

        # Normalize rays
        length = np.sqrt(
            X**2 +
            Y**2 +
            Z**2
        )

        X /= length
        Y /= length
        Z /= length

        # ---------------------------------------------------------
        # Yaw rotation
        # ---------------------------------------------------------

        yaw_rad = np.radians(yaw)

        X2 = (
            np.cos(yaw_rad) * X +
            np.sin(yaw_rad) * Z
        )

        Z2 = (
            -np.sin(yaw_rad) * X +
            np.cos(yaw_rad) * Z
        )

        X = X2
        Z = Z2

        # ---------------------------------------------------------
        # Pitch rotation
        # ---------------------------------------------------------

        pitch_rad = np.radians(pitch)

        Y2 = (
            np.cos(pitch_rad) * Y -
            np.sin(pitch_rad) * Z
        )

        Z2 = (
            np.sin(pitch_rad) * Y +
            np.cos(pitch_rad) * Z
        )

        Y = Y2
        Z = Z2

        # ---------------------------------------------------------
        # Convert 3D direction -> spherical coordinates
        # ---------------------------------------------------------

        longitude = np.arctan2(X, Z)

        latitude = np.arcsin(
            np.clip(-Y, -1, 1)
        )

        # ---------------------------------------------------------
        # Spherical coordinates -> panorama pixels
        # ---------------------------------------------------------

        map_x = (
            longitude / (2 * np.pi) + 0.5
        ) * pano_width

        map_y = (
            latitude / np.pi + 0.5
        ) * pano_height

        # Handle panorama wrapping
        map_x %= pano_width

        map_y = np.clip(
            map_y,
            0,
            pano_height - 1
        )

        # ---------------------------------------------------------
        # Bilinear interpolation
        # ---------------------------------------------------------

        x0 = np.floor(map_x).astype(np.int32)
        y0 = np.floor(map_y).astype(np.int32)

        x1 = (x0 + 1) % pano_width

        y1 = np.minimum(
            y0 + 1,
            pano_height - 1
        )

        dx = map_x - x0
        dy = map_y - y0

        dx = dx[..., None]
        dy = dy[..., None]

        p00 = pano[y0, x0].astype(np.float32)
        p10 = pano[y0, x1].astype(np.float32)
        p01 = pano[y1, x0].astype(np.float32)
        p11 = pano[y1, x1].astype(np.float32)

        result = (
            p00 * (1 - dx) * (1 - dy) +
            p10 * dx * (1 - dy) +
            p01 * (1 - dx) * dy +
            p11 * dx * dy
        )

        result = np.clip(
            result,
            0,
            255
        ).astype(np.uint8)

        # ---------------------------------------------------------
        # NumPy -> QImage
        # ---------------------------------------------------------

        result = np.ascontiguousarray(result)

        output_image = QImage(
            result.data,
            width,
            height,
            result.strides[0],
            QImage.Format_RGBA8888
        ).copy()

        # .copy() is important because QImage would otherwise
        # reference the NumPy memory.

        if not output_image.save(output_path):
            raise ValueError(
                f"Could not save image: {output_path}"
            )

        return output_image