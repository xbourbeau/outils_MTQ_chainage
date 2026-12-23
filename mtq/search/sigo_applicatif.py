import requests
import logging
import sys
from lxml import etree
from osgeo import ogr
from typing import Union

try: from ..packages.requests_negotiate_sspi import HttpNegotiateAuth
except: pass

from ..layers.WMSLayerMTQ import WMSLayerMTQ
from ..layers.WFSLayerMTQ import WFSLayerMTQ

from ..region.DT import DT, CS

from qgis.core import QgsRectangle, QgsGeometry

class sigo_applicatif:

    def __init__(self):
        self.session = None
        #https://ws.mapserver.mtq.min.intra/applicatif?q=154001067&service=wfs&request=getfeature&version=2.0.0&typenames=ds&outputformat=json_items&sys=AQR,bgr,cir,dhyd,GEC-SYGEC,gse,gsq,gss,m012,pac,pps,SDE,sem,tre,vhr&limit=5&origin=https://igo.mtq.min.intra

    def is_session_active(self):
        """
        Vérifie si la session est active.
        
        Returns:
            bool: True si la session est active, False sinon.
        """
        return self.session is not None

    def start_session(self):
        """
        Permet de démarrer la session avec les informations d'authentification windows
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
            print(f"Error starting session: {e}")
            self.session = None
        return not self.session is None

    def api_base_url(self):
        return "https://ws.mapserver.mtq.min.intra/applicatif?"
    
    def locate(self, long:float, lat:float):
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SIGO Applicatif.")
        
        # Créer l'url de la requête avec les paramètres nécessaires
        url = (f"{self.api_base_url()}"
            "service=WFS&version=1.1.0&request=GetFeature&"
            f"srsname=EPSG:4326&storedquery_id=longlat&"
            f"outputformat=text/xml;%20subtype=gml/3.1.1&"
            f"long={long}&lat={lat}&"
            f"origin=https://igo.mtq.min.intra")

        response = self.session.get(url, timeout=200, verify=False)
        response.raise_for_status()

        ns = {
            "wfs": "http://www.opengis.net/wfs",
            "gml": "http://www.opengis.net/gml",
            "ms":  "http://mapserver.gis.umn.edu/mapserver" 
        }
        root = etree.fromstring(response.content)
        # Loop over all features
        atts = {}
        for fm in root.findall(".//gml:featureMember", namespaces=ns):
            feature = list(fm)[0]

            # Définir la géometrie
            geom_wrapper = feature.find("ms:geometry", namespaces=ns)
            if geom_wrapper is None or len(geom_wrapper) == 0: continue

            full_tag = feature.tag
            layer_name = full_tag.split("}")[-1]

            nom_region = feature.findtext("ms:nom_unite_admns_court", namespaces=ns)
            if layer_name == "dirct_gen_terrt":
                code = feature.findtext("ms:cod_niv_hierc_2", namespaces=ns)
                atts["DT"] = DT(code, nom_region, self.geometry_from_gml(geom_wrapper), crs=4326)
            elif layer_name == "centr_servc":
                code = feature.findtext("ms:cod_niv_hierc_3", namespaces=ns)
                atts["CS"] = CS(code, nom_region, self.geometry_from_gml(geom_wrapper), crs=4326)

        # Recupérer les données GeoJSON de la réponse
        return atts

    def get_feature_info(self, layer_mtq:Union[WMSLayerMTQ, WFSLayerMTQ], bounding_box:QgsRectangle):
        """
        Permet de récupérer les informations des entités d'une couche WMS ou WFS dans une zone délimitée par un bounding box.

        Args:
            layer_mtq (Union[WMSLayerMTQ, WFSLayerMTQ]): La définition de la couche WMS ou WFS du MTQ.
            bounding_box (QgsRectangle): La zone délimitée par un bounding box.

        Returns: list[dict] = Une liste de dictionnaires contenant les informations des entités trouvées dans la zone spécifiée.
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SIGO Applicatif.")
        
        typename = layer_mtq.typename().replace("ms:", "")
        # Construire les paramètres de la requête GetFeatureInfo
        params = {
            "SERVICE": "WMS",
            "VERSION": "1.3.0",
            "REQUEST": "GetFeatureInfo",
            "FORMAT": "image/png",
            "TRANSPARENT": "true",
            "QUERY_LAYERS": typename,
            "LAYERS": typename,
            "FEATURE_COUNT": 30,
            "INFO_FORMAT": "application/vnd.ogc.gml",
            "I": 50,
            "J": 50,
            "CRS": "EPSG:3857",
            "WIDTH": 101,
            "HEIGHT": 101,
            "BBOX": f"{bounding_box.xMinimum()},{bounding_box.yMinimum()},{bounding_box.xMaximum()},{bounding_box.yMaximum()}",
        }
        # Envoyer la requête GetFeatureInfo à la couche WMS ou WFS
        response = self.session.get(layer_mtq.url().replace("?", ""), params=params, timeout=200, verify=False)
        response.raise_for_status()
        root = etree.fromstring(response.content)

        features = []
        # Parcourir les entités dans la réponse GML et extraire les informations
        for feature in root.xpath(f'//*[local-name()="{typename}_feature"]'):
            data = {}
            # Parcourir les enfants de l'entité pour extraire les informations
            for child in feature:
                tag = child.tag.split("}")[-1]
                # Convertir la géométrie GML en QgsGeometry et l'ajouter aux données de l'entité
                if tag == "geometry": data["geometry"] = self.geometry_from_gml(child)
                # Ajouter les autres attributs de l'entité aux données
                elif tag != "boundedBy": data[tag] = child.text
            features.append(data)
        # Retourner la liste des entités trouvées dans la zone spécifiée
        return features
    
    def geometry_from_gml(self, geom_wrapper):
        # Get inner GML geometry (<gml:Point>, <gml:Polygon>, etc.)
        gml_geom = etree.tostring(geom_wrapper[0]).decode("utf-8")
        return QgsGeometry.fromWkt(ogr.CreateGeometryFromGML(gml_geom).ExportToWkt())

    def search(self, query:str, system:str, limit:int=5):
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SIGO Applicatif.")
        
        url = (f"{self.api_base_url()}"
            f"q={query}&"
            "service=wfs&"
            "request=getfeature&"
            "version=2.0.0&"
            "typenames=ds&"
            f"sys={system}&"
            "outputformat=json_items&"
            f"limit={limit}&"
            "type=&"
            "origin=https://igo.mtq.min.intra")
        
        response = self.session.get(url, timeout=200, verify=False)
        response.raise_for_status()
        return response.json()