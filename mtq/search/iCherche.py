import os
import requests
import json
import logging
import sys

from qgis.core import QgsJsonUtils, QgsFields, QgsField
from qgis.PyQt.QtCore import QMetaType

class iCherche:

    def __init__(self):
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

        self._search_list = []
        self.default_search_list = ["municipalites","mrc","regadmin","lieux", "bornes-km","routes","adresses","sorties-autoroute", "anciennes-municipalites", "cadastre"]
    
    def documentation(self):
        os.startfile("https://igo.mtq.min.intra/apis/icherche/docs")

    def api_base_url(self):
        return "https://igo.mtq.min.intra/apis/icherche/geocode"
    
    def search_list(self):
        """Retourne la liste des types de recherche à utiliser, soit la liste personnalisée définie par l'utilisateur, soit la liste par défaut."""
        return self._search_list if self._search_list else self.default_search_list

    def search(self, text:str, types:list=None, geometry:bool=False):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne les coordonnées associées à l'adresse.
        """
        try:
            if types is None: types = self.search_list()
            url = f"{self.api_base_url()}?type={requests.utils.quote(','.join(types))}&q={requests.utils.quote(text)}&geometry={geometry}"
            response = requests.get(url, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()
            data = response.json()
            return [{"index":feat.get("index"), "properties": feat.get("properties", {})} for feat in data.get("features", [])]
        
        except requests.RequestException as e: raise Exception(f"Erreur lors de l'appel HTTP : {e}")
        except ValueError as e: raise Exception(f"Erreur lors du décodage JSON : {e}")

    def get_search(self, text:str, types:list=None, geometry:bool=True):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne les coordonnées associées à l'adresse.
        """
        try:
            if types is None: types = self.search_list()
            url = f"{self.api_base_url()}?type={requests.utils.quote(','.join(types))}&q={requests.utils.quote(text)}&geometry={geometry}"
            response = requests.get(url, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()
            
            fields = QgsFields()
            fields.append(QgsField("nom", QMetaType.Type.QString))
            return QgsJsonUtils.stringToFeatureList(json.dumps(response.json()), fields)
        
        except requests.RequestException as e: raise Exception(f"Erreur lors de l'appel HTTP : {e}")
        except ValueError as e: raise Exception(f"Erreur lors du décodage JSON : {e}")

    def get_adresse(self, adresse: str, geometry: bool = True):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne les coordonnées associées à l'adresse.
        """
        try:
            url = f"{self.api_base_url()}?type=adresses&q={requests.utils.quote(adresse)}&geometry={geometry}"
            response = requests.get(url, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()
            data = response.json()
            
            fields = QgsFields()
            fields.append(QgsField("code", QMetaType.Type.QString))
            fields.append(QgsField("nom", QMetaType.Type.QString))
            fields.append(QgsField("nbUnite", QMetaType.Type.QString))

            return QgsJsonUtils.stringToFeatureList(json.dumps(data), fields)
        
        except requests.RequestException as e: raise Exception(f"Erreur lors de l'appel HTTP : {e}")
        except ValueError as e: raise Exception(f"Erreur lors du décodage JSON : {e}")
        
    def get_municipalite(self, municipalite: str, geometry: bool = True):
        """
        Exécute une requête HTTP GET sur l'URL fournie, 
        et retourne les coordonnées associées à l'adresse.
        """
        try:
            url = f"{self.api_base_url()}?type=municipalites&q={requests.utils.quote(municipalite)}&geometry={geometry}"
            response = requests.get(url, verify=False)
            # Erreur si status code != 200
            response.raise_for_status()
            data = response.json()
            
            fields = QgsFields()
            fields.append(QgsField("code", QMetaType.Type.QString))
            fields.append(QgsField("nom", QMetaType.Type.QString))
            fields.append(QgsField("mrc", QMetaType.Type.QString))
            fields.append(QgsField("regAdmin", QMetaType.Type.QString))

            return QgsJsonUtils.stringToFeatureList(json.dumps(data), fields)
        
        except requests.RequestException as e: raise Exception(f"Erreur lors de l'appel HTTP : {e}")
        except ValueError as e: raise Exception(f"Erreur lors du décodage JSON : {e}")

    def set_search_list(self, search_list:list):
        """
        Permet de définir une liste de types de recherche personnalisée.
        Si la liste est vide ou None, la liste par défaut sera utilisée.
        
        Args:
            search_list (list): Une liste de types de recherche à utiliser pour les requêtes.
        """
        self._search_list = search_list