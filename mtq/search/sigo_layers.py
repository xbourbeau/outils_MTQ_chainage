import requests
import logging
import sys
from lxml import etree
import re

try: from ..packages.requests_negotiate_sspi import HttpNegotiateAuth
except: pass


#https://igo.mtq.min.intra/apis/layers/search?q=R%C3%B4le%20&type=layer&limit=5

class sigo_layers:

    def __init__(self):
        self.session = None
        self.ns = {
            "wms": "http://www.opengis.net/wms", 
            "wfs": "http://www.opengis.net/wfs/2.0"}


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
        return "https://igo.mtq.min.intra/apis/igo/layers/search?"

    def is_layer_queryable(self, url_capabilities:str, type_name:str) -> bool:
        """
        Permet de savoir si une couche WMS est filtrable.

        Args:
            url_capabilities (str): Le URL pour accèder au getCapabilities d'un service web
            type_name (str): Le nom de la couche dans le service web
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SIGO Applicatif.")

        response = self.session.get(url_capabilities, timeout=200, verify=False)
        response.raise_for_status()
        tree = etree.fromstring(response.content)

        for layer in tree.iterfind(".//wms:Layer", self.ns):
            name = layer.findtext("wms:Name", namespaces=self.ns)
            if name == type_name:
                return layer.get("queryable", "0") == "1"
        return False
    
    def search(self, text:str, type:str="layer", limit:int=5):
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SIGO Applicatif.")
        
        url = (f"{self.api_base_url()}"
            f"q={text}&"
            f"type={type}&"
            f"limit={limit}&")
        
        response = self.session.get(url, timeout=200, verify=False)
        response.raise_for_status()
        return response.json()

    def possible_layer_crs(self, url_capabilities:str, type_name:str):
        """
        Permet de retourner la liste des WFS possible d'une couche WFS

        Args:
            wfs_server (str): Le lien vers le MapServer du WFS 
            layer_name (str): Nom de la couche dans le MapServer du WFS

        Returns: Liste des CRS possible ex: ['EPSG:3798', 'EPSG:3799']
        """
        return self.possible_layers_crs(url_capabilities, [type_name]).get(type_name, [])
        
    def possible_layers_crs(self, url_capabilities:str, type_names:list[str]):
        """
        Permet de retourner la liste des WFS possible d'une list de couche WFS

        Args:
            wfs_server (str): Le lien vers le MapServer du WFS 
            type_names (list[str]): Liste des noms des couche dans le MapServer du WFS

        Returns: Liste des CRS possible ex: ['EPSG:3798', 'EPSG:3799']
        """
        if self.is_session_active() == False:
            if not self.start_session(): raise Exception("Impossible de démarrer la session SIGO Applicatif.")

        # Fetch the WFS capabilities document with authentication and custom CA bundle
        response = self.session.get(url_capabilities, timeout=200, verify=False)
        # Vérifier que la réponse est valide
        response.raise_for_status()
        tree = etree.fromstring(response.content)

        def get_epsg_code(crs):
            match = re.search(r"(\d+)$", crs or "")
            return int(match.group(1)) if match else None

        # Dictionnaire des CRS par couches
        layers_crs = {}
        if "service=wfs" in url_capabilities.lower():
            for layer in tree.iterfind(".//wfs:FeatureType", self.ns):
                name = layer.findtext("wfs:Name", namespaces=self.ns)
                for type_name in type_names:
                    if type_name.replace("ms:", "") == name.replace("ms:", ""):
                        default_crs = get_epsg_code(layer.findtext("wfs:DefaultCRS", namespaces=self.ns))
                        other_crs = [get_epsg_code(i.text) for i in layer.iterfind("wfs:OtherCRS", namespaces=self.ns)]
                        layers_crs[type_name] =[crs for crs in [default_crs] + other_crs if not crs is None]

        elif "service=wms" in url_capabilities.lower():
            for layer in tree.iterfind(".//wms:Layer", self.ns):
                name = layer.findtext("wms:Name", namespaces=self.ns)
                if name in type_names:
                    list_crs = [get_epsg_code(i.text) for i in layer.iterfind("wms:CRS", namespaces=self.ns)]
                    layers_crs[name] = [crs for crs in list_crs if not crs is None]
        # Retourner le dictionnaire des CRS par couches
        return layers_crs
            