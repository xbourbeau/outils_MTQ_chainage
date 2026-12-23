# -*- coding: utf-8 -*-
import pandas as pd
import os
from typing import List, Union, Dict
from qgis.core import QgsProject, QgsApplication, QgsRasterLayer, QgsVectorLayer, QgsVectorLayerUtils
from qgis.gui import QgisInterface

# Module MTQ imports
from ..region.Province import Province
from ..param import DEFAULT_LAYER_REFERENCE, DEFAULT_AUTHID, C_PROV, C_SOURCE, C_GROUPS, C_HAS_WMS, C_SKIP_AUTH
from ..utils import Utilitaire
from ..search.SearchEngine import SearchEngine
from ..search.sigo_layers import sigo_layers
from ..system.SIGO import SIGO

# Layers imports
from .LoadLayers import LoadLayers
from .LayerMTQ import LayerMTQ
from .GeopackageLayerMTQ import GeopackageLayerMTQ
from .WFSLayerMTQ import WFSLayerMTQ
from .WMSLayerMTQ import WMSLayerMTQ
from .WMTSLayerMTQ import WMTSLayerMTQ

class LayerManager:
    """ Objet qui permet de gérer des couches qui sont souvent utilisées. """
    
    def __init__(self, iface:QgisInterface=None, layer_reference=None, authid=None, code_dt=None, code_cs=None):
        """
        Args:
            - iface: iface de QGIS
            - code_dt (list, int): Une list de code de DT par défaut pour les filtres de couche
            - code_cs (list, int): Une list de code de CS par défaut pour les filtres de couche
        """
        self.iface:QgisInterface = iface
        # Définir l'engin de recherche de couche
        self.search_engine = SearchEngine()
        # Définir l'objet de recherche des couches de SIGO
        self.search_sigo = sigo_layers()
        # DataFrame (vide) contenant tous les informations des couches
        self.layers:Dict[str, Union[LayerMTQ, WFSLayerMTQ, WMSLayerMTQ, GeopackageLayerMTQ, WMTSLayerMTQ]] = {}
        # Définir le dictionnaire des groupes de couches
        self.groups:Dict[str, List[str]] = {"Aucun": []}
        # Définir la liste des couches qui ne sont pas recherchables
        self.unseachable_layers:List[str] = []

        # Définir un dictionnaire pour faire le lien entre les couches WFS et leur équivalent WMS
        self.wms_layers_equivalent:Dict[str, WMSLayerMTQ] = {}

        if not layer_reference is None: self.loadData(layer_reference)
        # Authentifiaction ID à utiliser pour les connextions aux services web
        self.setAuthId(authid)
        # Class de gestion des limites administrative
        self.quebec = Province.fromMemory()
        # Définir un paramètre de DT
        self.setDT(code_dt)
        # Définir un paramètre de CS
        self.setCS(code_cs)
    
    @classmethod
    def fromProject(cls, iface=None, code_dt=90, code_cs=None):
        """
        Constructeur avec le nom de la couche des RTSS dans le projet courrant
        
        Args:
            - iface: iface de QGIS
            - excel_file (str): Le chemin du Excel des couches à importer
            - code_dt (int): Le code de la DT par défaut pour les filtres de couche
            - code_cs (int): Le code du CS par défaut pour les filtres de couche
        """
        return cls(
            iface=iface,
            layer_reference=DEFAULT_LAYER_REFERENCE,
            authid=DEFAULT_AUTHID,
            code_dt=code_dt,
            code_cs=code_cs)

    def __str__(self): return f"LayerManager ({len(self)} layers)"
    
    def __repr__(self): return f"LayerManager ({len(self)} layers)"

    def __len__(self): return len(self.layers)

    def __iter__ (self): return self.layers.__iter__()

    def __contains__(self, key:str): return key in self.layers

    def __getitem__(self, key): 
        try: return self.layers[key]
        except: raise KeyError(f"La couche ({key}) n'est pas une couche dans le LayerManager")

    def addLayer(self, layer_name, layer_info:pd.Series):
        """ 
        Méthode qui permet d'ajouter une couche à l'index
        
        Args:
            - layer_name (str): Le nom unique de la couche
            - layer_info (Pandas Series): Une series Pandas contenant les informations de la couche
        """
        try:
            # Vérifier que la couche est unique
            if layer_name in self: raise ValueError(f"Le nom {layer_name} est déjà dans l'index des couches")
            # Vérifier si le provider est OGR
            if layer_info[C_PROV] == "ogr": 
                if os.path.splitext(layer_info[C_SOURCE].split("|")[0])[1] == ".gpkg":
                    layer = GeopackageLayerMTQ.fromPDSerie(layer_name, layer_info)
                else: layer = LayerMTQ.fromPDSerie(layer_name, layer_info)
            # Vérifier si le provider est WFS
            elif layer_info[C_PROV] == "wfs": layer = WFSLayerMTQ.fromPDSerie(layer_name, layer_info)
            # Vérifier si le provider est WMS
            elif layer_info[C_PROV] == "wms": layer = WMSLayerMTQ.fromPDSerie(layer_name, layer_info)
            # Vérifier si le provider est WMTS
            elif layer_info[C_PROV] == "wmts": layer = WMTSLayerMTQ.fromPDSerie(layer_name, layer_info)
            # Sinon ne pas ajouter la couche
            else: return None

            # Vérifier s'il y a un indicateur pour skip l'authentification de la couche
            update_skip_auth = bool(layer_info.get(C_SKIP_AUTH, False)) is True

            if bool(layer_info.get(C_HAS_WMS, False)) is True and layer_info[C_PROV] == "wfs":
                # Créer une couche WMS équivalente à la couche WFS
                layer_wms = WMSLayerMTQ.fromWFSLayer(layer)
                if update_skip_auth: layer_wms._need_authentification = False
                # Ajouter la couche WMS au dictionnaire des couches WMS équivalentes
                self.wms_layers_equivalent[layer_name] = layer_wms

            if update_skip_auth: layer._need_authentification = False
            # Ajouter la couche au dictionnaire des couches
            self.layers[layer_name] = layer

            # Ajouter la couche au groupe de couche si spécifié
            if layer_info.get(C_GROUPS, "") != "":
                for group in layer_info[C_GROUPS].split(";"):
                    group = group.strip()
                    if self.groups.get(group, None) is None: self.groups[group] = []
                    self.groups[group].append(layer_name)
            else: self.groups["Aucun"].append(layer_name)

            # Ajouter la couche au groupe non recherchable
            if not layer.isRecherchable(): self.unseachable_layers.append(layer_name)

        # Informer l'utilisateur de l'erreur
        except Exception as e:
            if self.iface: Utilitaire.criticalMessage(self.iface, str(e), subject=f"Erreur sur la couche ({layer_name})")

    def addLayerToMap(self, layer_name, use_dt=True, use_cs=False, use_style=True, load_in_background=False, as_wms=False, online=False, **kwargs):
        """
        Méthode qui permet d'ajouter une couche au projet à partir d'un QgsTask.

        Args: 
            - task_load_layer (QgsTask): La tache avec la couche charger 
            - layer_info (dict): Les infos de la couche
            - use_style (bool/str): Le style de la couche a ajouter 
            - as_wms (bool): Ajouter la couche en utilisant la couche WMS équivalente si elle existe
            - online (bool): Rechercher la couche en ligne si elle existe
        """
        # Définir la couche à ajouter
        if online: layer = self.get_layer_online(layer_name)
        elif as_wms and self.layerHasWMS(layer_name): layer = self.get_as_wms(layer_name)
        else: layer = self.get(layer_name)
        # Assurer que la couche est valide
        if layer is None: return None
        # Définir les paramètres de filtre de territoire
        dt, cs = self.use_filter_territoire(use_dt, use_cs)
        # Ajouter la couche au projet
        layer.show(self.iface, use_style=use_style, authid=self.authid, dt=dt, cs=cs, load_in_background=load_in_background, **kwargs)

    def addLayersToMap(self, layer_names:list[str], use_dt=True, use_cs=False, use_style=True, as_wms=False, **kwargs):
        """
        Méthode qui permet d'ajouter une couche au projet à partir d'un QgsTask.

        Args: 
            - task_load_layer (QgsTask): La tache avec la couche charger 
            - layer_info (dict): Les infos de la couche
            - use_style (bool/str): Le style de la couche a ajouter
            - as_wms (bool): Ajouter la couche en utilisant la couche WMS équivalente si elle existe
        """
        styles = {}
        for layer_name in layer_names:
            if as_wms and self.layerHasWMS(layer_name): layer = self.get_as_wms(layer_name)
            else: layer = self.get(layer_name)
            if layer is None: continue
            if use_style is True: styles[layer_name] = layer.getStyle(use_style)
        
        def addLayersToMapFromTask(task:LoadLayers, styles={}, iface=None):
            for name, layer, in task.getLayers().items():
                # Ajouter la couche au projet
                map_layer = QgsProject.instance().addMapLayer(layer)
                # Définir un style si spécifié
                if styles.get(name, None) is not None:
                    map_layer.loadNamedStyle(styles[name])
                    if iface: iface.layerTreeView().refreshLayerSymbology(map_layer.id())
        
        task_load_layer = self.getLayersTask(layer_names, use_dt=use_dt, use_cs=use_cs, as_wms=as_wms, **kwargs)
        # Ajouter la tâche
        task_load_layer.taskCompleted.connect(lambda: addLayersToMapFromTask(task_load_layer, styles, self.iface))
        QgsApplication.taskManager().addTask(task_load_layer)

    def clear(self):
        """ Permet de retirer toutes les références des couches du LayerManager """
        self.layers.clear()
        # Mettre à l'index de recherche
        self.updateSearchEngine()

    def exportToCSV(self, csv):
        """ Methode to export all layers info to a CSV """
        self.layers.to_csv(csv, index=True)
    
    @staticmethod
    def format_list_territoire(list_territoire:list, as_list=False):
        """
        Permet de formater une liste de territoire.
        Si la liste contient un seul élément, retourner seulement cet élément.
        Si la liste est vide, retourner None.

        Args:
            list_territoire (list): Liste de territoire à formater
            as_list (bool, optional): Toujours retourner sous forme de liste. Defaults to False.

        Returns: List, un seul élément de la liste ou None selon le nombre d'élément dans la liste et l'indicateur "as_list"
        """
        if not as_list:
            if len(list_territoire) == 1: return list_territoire[0]
            elif list_territoire == []: return None
        return list_territoire

    def get(self, layer_name):
        """
        Permet de retourner l'objet LayerMTQ de la couche
        Retourne None si aucune couche n'est trouvé
        """
        return self.layers.get(layer_name, None)
    
    def get_layer_online(self, layer_name):
        """
        Permet de retourner l'objet LayerMTQ de la couche à partir de SIGO Applicatif

        Args:
            layer_name (str): Le nom de la couche à rechercher dans SIGO Applicatif
        """
        search_result = self.search_sigo.search(layer_name, limit=1)
        if search_result['items']: return WMSLayerMTQ.fromSIGO(search_result['items'][0])
        else: return None

    def get_as_wms(self, layer_name):
        """
        Permet de retourner l'objet WMSLayerMTQ de la couche
        Retourne None si aucune couche n'est trouvé ou si la couche n'a pas de WMS équivalent
        """
        return self.wms_layers_equivalent.get(layer_name, None)
    
    def getFromLayer(self, layer:Union[QgsVectorLayer, QgsRasterLayer], use_name=False, use_source=True):
        """
        Permet de retourner la couche MTQ à partir d'une couche QgsVectorLayer

        Args:
            layer (QgsVectorLayer): La couche à vérifier si elle est dans le manager
            use_name (bool, optional): Utiliser le nom de la couche. Defaults to False.
            use_source (bool, optional): Utiliser la source de la couche. Defaults to True.
        """
        # Parcourir les couches de l'instance du projet
        for layer_name, layer_mtq in self.layers.items():
            # Vérifier s'il faut vérifier par nom et si le nom des couches sont indentique
            if use_name and layer_name==layer.name(): return layer_mtq
            # Vérifier s'il faut vérifier par source et si le type de couche sont indentique
            elif use_source and layer_mtq.dataProvider() == layer.dataProvider().name().lower():
                if layer_mtq.dataProvider() == 'ogr':
                    # Retourner la couche si les sources OGR sont indentique
                    if layer_mtq.hasSameSource(layer.source()): return layer_mtq
                elif layer_mtq.dataProvider() in ('wfs', 'wms'):
                    # Vérifier si le nom de la source WFS ou WMS et le lien vers le service sont indentiques
                    if layer_mtq.hasSameSource(layer.dataProvider().uri()): return layer_mtq
        return None

    def get_default_cs(self, as_list=False):
        """
        Permet de retourner les CS par défaut du LayerManager.

        Args:
            as_list (bool, optional): Toujours retourner sous forme de liste. Defaults to False.
        """
        return self.format_list_territoire(self.cs, as_list=as_list)

    def getCS(self, value=None, use_dt=None, as_list=False):
        if use_dt is True: use_dt = self.getDT(value=True, as_list=True)
        elif not isinstance(use_dt, list): use_dt = [use_dt]
        if value is True: return self.get_default_cs(as_list=as_list)
        else: 
            if not isinstance(value, list): value = [value]
            cs = []
            for v in value:
                if v is None and use_dt == [None]: continue
                cs.extend([self.quebec.getCS(v, dt=dt) for dt in use_dt if self.quebec.getCS(v, dt=dt) is not None])
            
            return self.format_list_territoire(cs, as_list=as_list)

    def getDataProvider(self, layer_name:Union[str, LayerMTQ]):
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)

        if layer is None: return None
        return layer.dataProvider()

    def getDataSource(self, layer_name:Union[str, LayerMTQ], epsg=None, **kwargs):
        """ Permet de retourner le text du dataSource d'une couche """
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)
        if layer is None: return None
        return layer.dataSource(authid=self.authid, epsg=epsg, **kwargs)

    def getDefaultStyle(self, layer_name:Union[str, LayerMTQ]):
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)

        if layer is None: return None
        return layer.defaultStyle()

    def get_default_dt(self, as_list=False):
        """
        Permet de retourner les DT par défaut du LayerManager.

        Args:
            as_list (bool, optional): Toujours retourner sous forme de liste. Defaults to False.
        """
        return self.format_list_territoire(self.dt, as_list=as_list)

    def getDT(self, value=None, as_list=False):
        if value is True: return self.get_default_dt(as_list=as_list)
        else: 
            if not isinstance(value, list): value = [value]
            list_dt = [self.quebec.getDT(v) for v in value]
            return self.format_list_territoire(list_dt, as_list=as_list)

    def getExtention(self, layer_name:Union[str, LayerMTQ]):
        """ Permet de retourner l'extention d'une couche """
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)
        
        if layer is None: return None
        return layer.fileExtention()
    
    def getDescription(self, layer_name:Union[str, LayerMTQ]):
        """ Permet de retourner la description d'une couche """
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)
        if layer is None: return None
        return layer.getDescription()

    def getDisplayName(self, layer_name:Union[str, LayerMTQ]):
        """
        Permet de retourner l'alias d'une couche ou directement
        son nom si aucun alias est spécifié.
        """
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)

        if layer is None: return None
        if layer.name(): return layer.name()
        else: return str(layer_name)

    def getLayer(self, layer_name, use_dt=True, use_cs=False, **kwargs):
        """ 
        Méthode qui permet de charger une couche et de retourner le QgsVectorLayer de la couche.
        
        Args:
            - layer_name (str): Le nom de la couche dans l'index des couches
            - where_clause (str): Une clause WHERE en SQL pour filtrer la couche
            - extent (QgsRectangle): Une étendu pour filtrer la couche 
            - ids (list): Une liste d'indentifiant à afficher
            - use_dt (bool/int): La DT à filtrer True = la DT par défault
            - use_cs (bool/int): Le CS à filtrer True = le CS par défault
            - epsg (int): Code EPSG d'une projection utiliser si disponible
            - load_layer (bool): Conserver la couche en mémoire pour éviter de la recharger
        """
        layer = self.get(layer_name)
        if layer is None: return None
        # Définir les paramètres de filtre de territoire
        dt, cs = self.use_filter_territoire(use_dt, use_cs)
        # Définir la source de la couche
        return layer.asVectorLayer(authid=self.authid, dt=dt, cs=cs, **kwargs)

    def getLayersTask(self, layers_names, use_dt=True, use_cs=False, as_wms=False, **kwargs):
        """
        Méthode qui permet créer une QgsTask pour charger plusieurs couches
        
        Args:
            - layers_names (list): Les noms des couches
            - where_clause (str): Une clause WHERE en SQL pour filtrer la couche
            - extent (QgsRectangle): Une étendu pour filtrer la couche 
            - ids (list): Une liste d'indentifiant à afficher
            - use_dt (bool/int): La DT à filtrer True = la DT par défault
            - use_cs (bool/int): Le CS à filtrer True = le CS par défault
            - epsg (int): Code EPSG d'une projection utiliser si disponible
            - as_wms (bool): Utiliser la couche WMS équivalente si elle existe
        """
        layers = {}
        for name in layers_names:
            # Définir la couche à ajouter
            if as_wms and self.layerHasWMS(name): layer = self.get_as_wms(name)
            else: layer = self.get(name)
            # Skip si la couche n'a pas été trouvé dans le manager
            if layer is None: continue
            # Définir les paramètres de filtre de territoire
            dt, cs = self.use_filter_territoire(use_dt, use_cs)
            # Définir la source de la couche
            data_source = layer.dataSource(authid=self.authid, dt=dt, cs=cs, **kwargs)
            layers[name] = {"data_source": data_source, "provider": layer.dataProvider()}
        # Retourner la Task 
        return LoadLayers(layers)

    def getLayerIdField(self, layer_name:Union[str, LayerMTQ]):
        """ Méthode qui permet de retourner le nom du champs de l'identifiant de la couche"""
        try: 
            if isinstance(layer_name, LayerMTQ): return layer_name.key_field_name
            else: return self.get(layer_name).key_field_name
        except: return None
        
    def getLayerDTField(self, layer_name:Union[str, LayerMTQ]):
        """ Méthode qui permet de retourner le nom du champs contenant la DT dans la couche """
        try: 
            if isinstance(layer_name, LayerMTQ): return layer_name.dt_field_name
            else: return self.get(layer_name).dt_field_name
        except: return None

    def getLayerCSField(self, layer_name:Union[str, LayerMTQ]):
        """ Méthode qui permet de retourner le nom du champs contenant le CS dans la couche """
        try: 
            if isinstance(layer_name, LayerMTQ): return layer_name.cs_field_name
            else: return self.get(layer_name).cs_field_name
        except: return None

    def getLayerRequests(self, layer_name:Union[str, LayerMTQ]):
        """ Méthode qui retourn la liste des noms de requête """
        try: 
            if isinstance(layer_name, LayerMTQ): return list(layer_name.requests().keys())
            else: return list(self.get(layer_name).requests().keys())
        except: return None

    def getLayerStyles(self, layer_name:Union[str, LayerMTQ]):
        """ Méthode qui retourn la liste des noms de requête """
        try: 
            if isinstance(layer_name, LayerMTQ): return list(layer_name.styles().keys())
            else: return list(self.get(layer_name).styles().keys())
        except: return None
        
    def getLayerInProject(self, layer_name, use_name=True, use_source=True):
        """
        Méthode qui retourne une liste de QgsMapLayer qui sont dans le projet selon la source et/ou le nom de la couche
        
        Args:
            - layer_name (str): Le nom de la couche dans l'index
            - use_name (bool): Utiliser le nom de la couche comme recherche
            - use_source (bool): Utiliser la source de la couche comme recherche
        """ 
        map_layers_list = []
        layer = self.get(layer_name)
        if layer is None: return map_layers_list
        # Parcourir les couches de l'instance du projet
        for layer_id in QgsProject.instance().mapLayers():
            # La référence de la couche courant dans la boucle
            map_layer = QgsProject.instance().mapLayer(layer_id)
            # Sources de la couche courant dans la boucle
            data = map_layer.dataProvider()
            # Vérifier s'il faut vérifier par nom et si le nom des couches sont indentique
            if use_name and layer_name==map_layer.name(): map_layers_list.append(map_layer)
            # Vérifier s'il faut vérifier par source et si le type de couche sont indentique
            elif use_source and layer.dataProvider() == data.name().lower():
                if layer.dataProvider() == 'ogr':
                    # Vérifier si la source est identique 
                    if layer.hasSameSource(data.dataSourceUri()): map_layers_list.append(map_layer)
                elif layer.dataProvider() in ('wfs', 'wms', 'wmts'):
                    # Vérifier si le nom de la source WFS ou WMS et le lien vers le service sont indentiques
                    if layer.hasSameSource(data.uri()): map_layers_list.append(map_layer)
        return map_layers_list
    
    def getTags(self, layer_name:Union[str, LayerMTQ]):
        """ Méthodes qui permet de retourner la liste des tags de la couche """
        try: 
            if isinstance(layer_name, LayerMTQ): return list(layer_name.tags())
            else: return self.get(layer_name).tags()
        except: return []
    
    def getTerritoire(self, use_dt=True):
        """
        Méthode qui permet de retourner le module du territoire utilisé par le gestionnaire de couche 
        
        Args:
            - use_dt (bool): Retourner seulement la DT
        """
        if use_dt and self.hasDT(): return self.getDT(True)
        else: return self.quebec

    def getCapabilities(self, layer:Union[str, WMSLayerMTQ, WFSLayerMTQ]):
        try: 
            # Recherche le nom de la couche dans le LayerMananger
            if not isinstance(layer, LayerMTQ): layer = self.get(layer)
            # Retourner le url du getCapabilities si la couche est un WMS ou un WFS
            if isinstance(layer, WMSLayerMTQ) or isinstance(layer, WFSLayerMTQ): return layer.getCapabilities()
            else: return None
        except: return None

    def possible_crs(self, layer:Union[str, WMSLayerMTQ, WFSLayerMTQ]):
        try: 
            # Recherche le nom de la couche dans le LayerMananger
            if not isinstance(layer, LayerMTQ): layer = self.get(layer)
            # Retourner le url du getCapabilities si la couche est un WMS ou un WFS
            if isinstance(layer, WMSLayerMTQ) or isinstance(layer, WFSLayerMTQ):
                return self.search_sigo.possible_layer_crs(layer.getCapabilities(), layer.typename())
            else: return None
        except: return None
    
    def hasCS(self): return self.cs != []
    
    def hasDT(self): return self.dt != []

    def isLayerInProject(self, layer_name, use_name=True, use_source=False):
        """
        Méthode qui permet de vérifier si une couche est dans le projet.
        La recherche peut ce faire par nom de la couche et/ou la source de la cocuhe

        Args:
            - layer_name (str): Nom de la couche dans l'index
            - use_name (bool): Utiliser le nom de la couche comme recherche
            - use_source (bool): Utiliser la source de la couche comme recherche 
        """
        return len(self.getLayerInProject(layer_name, use_name=use_name, use_source=use_source)) > 0
    
    def isLayerInManager(self, layer:QgsVectorLayer, use_name=False, use_source=True):
        """
        Permet de vérifier si une couche est dans le LayerManager

        Args:
            layer (QgsVectorLayer): La couche à vérifier si elle est dans le manager
            use_name (bool, optional): Utiliser le nom de la couche. Defaults to False.
            use_source (bool, optional): Utiliser la source de la couche. Defaults to True.
        """
        # Parcourir les couches de l'instance du projet
        for layer_name, layer_mtq in self.layers.items():
            # Vérifier s'il faut vérifier par nom et si le nom des couches sont indentique
            if use_name and layer_name==layer.name(): return True
            # Vérifier s'il faut vérifier par source et si le type de couche sont indentique
            elif use_source and layer_mtq.dataProvider() == layer.dataProvider().name().lower():
                if layer_mtq.dataProvider() == 'ogr':
                    # Retourner la couche si les sources OGR sont indentique
                    if layer_mtq.hasSameSource(layer.source()): return True
                elif layer_mtq.dataProvider() == 'wfs':
                    # Vérifier si le nom de la source WFS et le lien vers le WFS sont indentique 
                    if layer_mtq.hasSameSource(layer.dataProvider().uri()): return True
        return False

    def is_wms_queryable(self, layer:Union[str, WMSLayerMTQ]):
        try: 
            # Recherche le nom de la couche dans le LayerMananger
            if not isinstance(layer, LayerMTQ): layer = self.get(layer)
            if isinstance(layer, WFSLayerMTQ): layer = self.get_as_wms(layer.id())
            if isinstance(layer, WMSLayerMTQ): 
                return self.search_sigo.is_layer_queryable(layer.getCapabilities(), layer.typename())
            return False
        except: return False

    def getLayers(self, group=None):
        # Retourner toutes les couches si aucun groupe n'est spécifié
        if group is None: return self.layers.values()
        # Retourner les couches qui sont dans le groupe spécifié
        return [layer for name, layer in self.layers.items() if name in self.groups.get(group, [])]

    def groupsNames(self):
        """ Permet de retourner la liste des noms de groupes de couches """
        return list(self.groups.keys())

    def layerHasWMS(self, layer_name):
        """ Permet de vérifier si une couche WFS a une couche WMS équivalente """
        return layer_name in self.wms_layers_equivalent

    def layerType(self, layer_name:Union[str, LayerMTQ]):
        """
        Permet de retourner le type de la couche.
        Ex: ogr, wfs, wms, gpkg

        Args:
            - layer_name (str): Nom de la couche dans l'index
        """
        if isinstance(layer_name, str): layer_name = self.get(layer_name)

        if isinstance(layer_name, GeopackageLayerMTQ): return "gpkg"
        if isinstance(layer_name, WFSLayerMTQ): return "wfs"
        if isinstance(layer_name, WMSLayerMTQ): return "wms"
        if isinstance(layer_name, WMTSLayerMTQ): return "wmts"
        if isinstance(layer_name, LayerMTQ): return "ogr"
        return None

    def loadData(self, file):
        """
        Méthode qui permet de charger des informations sur des couches à partir d'un
        Excel ou d'un CSV.

        Args:
            - file (str): Le chemin vers le fichier (*.csv ou *.xlsx) à charger
        """
        # Verifier si le chemin vers le fichier est valide
        if not os.path.exists(file): raise Exception(f"Le fichier ({file}) est introuvable")
        # Vérifier que le fichier a une extention
        if not "." in file: raise Exception(f"Le fichier ({file}) doit avoir une extention")
        # Définir l'extention du fichier 
        root, extension = os.path.splitext(file)
        if extension == ".csv": layers_table = pd.read_csv(file, index_col=0)
        elif extension == ".xlsx": layers_table = pd.read_excel(file, index_col=0)
        else: raise Exception(f"Le fichier ({file}) doit être un Document .csv ou .xlsx")
        
        # ---------- Convertir les champs ----------
        layers_table = layers_table.fillna("")
        # Parcourir chaque couche du tableau
        for layer_name in layers_table.index:
            # Vérifier que la couche n'est pas déjà dans le dictionnaire
            if layer_name in self.layers: continue
            # Ajouter la couche au module
            self.addLayer(layer_name, layers_table.loc[layer_name])
        # Mettre à l'index de recherche
        self.updateSearchEngine()
    
    def loadFromCSV(self, csv):
        """ Methode to load all layers info in a Pandas DataFrame from CSV"""
        self.loadData(csv)
        
    def loadFromExcel(self, excel_file):
        """ Methode to load all layers info in a Pandas DataFrame from Excel"""
        self.loadData(excel_file)
    
    def openGeocatalogue(self, layer_name:Union[str, LayerMTQ]):
        """
        Permet d'ouvrir la fiche vers le géocatalogue.

        Args:
            - layer_name (str): Nom de la couche dans l'index
        """
        if isinstance(layer_name, LayerMTQ): layer = layer_name
        else: layer = self.get(layer_name)
        if layer is None: return None
        # Ouvrir le lien vers le géocatalogue si disponible
        if layer.lienGeocatalogue() != "": os.startfile(layer.lienGeocatalogue())

    def openLayersInSIGO(self, layers_name:list[str], use_map=False):
        """
        Permet d'ouvrir des couches WFS dans SIGO

        Args:
            layers_name (list[str]): Liste des noms de couches à voir dans SIGO
            use_map (bool): utiliser la carte pour la vue
        """
        # Liste des couches à ajouter à SIGO
        layers_web = []
        # Parcourir les noms de couches
        for layer_name in layers_name:
            layer = self.get(layer_name)
            if layer is None: continue
            if layer.dataProvider().lower() not in ["wfs", "wms"]: continue
            # Ajouter la couche à SIGO
            layers_web.append(layer)
        # Ouvrir SIGO
        if use_map: SIGO().openFromLayers(layers=layers_web, iface=self.iface)
        else: SIGO().openFromLayers(layers=layers_web)

    def removeLayerFromProject(self, layer_name, use_name=True, use_source=False):
        """ Méthode qui permet de retirer une couche, qui se trouve dans un QgsProject """
        for layer in self.getLayerInProject(layer_name, use_name=use_name, use_source=use_source):
            QgsProject.instance().removeMapLayer(layer.id())
    
    def searcheLayers(self, recherche="", use_tags=True, limit=1_000):
        """ 
        Méthode qui permet de retourner les couches dans la gestionnaire de couche 
        selon un text de recherche.
        
        Args:
            - recherche (str): Texte qui permet de rechercher du text dans la liste des couches
            - use_tags (bool): ** INUTILE **
            - limit (int): Le nombre maximum de retour dans la liste
        """
        # Retrouner toutes les couches si aucune recherche est spécifié 
        if recherche == "": return list(self.layers.keys())
        # Retourner le résultat de la recherche
        return self.search_engine.search(recherche, limit=limit)

    def searchLayersOnline(self, recherche, limit=5):
        """
        Méthode qui permet de chercher les couches dans Sigo Applicatif selon un text de recherche.

        Args:
            recherche (str, optional): Texte de recherche. Defaults to "".
            limit (int, optional): Nombre maximum de résultats. Defaults to 5.
        """
        search_result = self.search_sigo.search(recherche, limit=limit)
        return [WMSLayerMTQ.fromSIGO(layer) for layer in search_result['items']]

    def setAuthId(self, authid):
        """ Méthode qui permet de définir le authentification id à utiliser """
        self.authid = authid
    
    def setCS(self, code_cs:Union[list[int], int]):
        """ Méthode qui permet de définir un CS par défault """
        if code_cs is None: self.cs = []
        if not isinstance(code_cs, list): code_cs = [code_cs]
        if self.hasDT():
            self.cs = []
            for dt in self.getDT(True, as_list=True):
                cs = [self.quebec.getCS(code, dt=dt) for code in code_cs if self.quebec.getCS(code, dt=dt) is not None]
                self.cs.extend(cs)
        else: self.cs = [self.quebec.getCS(code) for code in code_cs if self.quebec.getCS(code) is not None]

    def setDT(self, code_dt:Union[list[int], int]):
        """ Méthode qui permet de définir une DT par défault """
        if code_dt is None: self.dt = []
        if not isinstance(code_dt, list): code_dt = [code_dt]
        # Définir la liste des DT à utiliser
        self.dt = [self.quebec.getDT(code_dt) for code_dt in code_dt]

    def use_filter_territoire(self, use_dt=True, use_cs=False):
        """
        Permet de définir les paramètres de territoire à utiliser pour
        les filtres de couche selon les paramètres de DT et de CS du gestionnaire de couche.

        Args:
            use_dt (bool, optional): La valeur pour utiliser les DT. Defaults to True.
            use_cs (bool, optional): La valeur pour utiliser les CS. Defaults to False.

        Returns: Les paramètres "use_dt", "use_cs" pour les filtres de couche
        """
        dt = self.getDT(use_dt, as_list=True) if use_dt else None
        cs = self.getCS(use_cs, dt, as_list=True) if use_cs else None
        if cs is not None:
            d1 = [self.quebec.getDTFromCS(c) for c in cs]
            if isinstance(use_cs, list): 
                d2 = []
                for c in use_cs: d2.extend(self.quebec.getDTFromCS(c, as_list=True))
            else: d2 = self.quebec.getDTFromCS(use_cs, as_list=True)
            if d1 == d2: dt = list(set(d1))
        return dt, cs

    def updateSearchEngine(self):
        """ Permet de mettre à jour l'index de recherche selon l'index des couches """
        # Définir un dictionnaire de recherche
        index = {layer.id(): [layer.name()] + layer.tags() for layer in self.getLayers()}
        # Mettre à jour l'engin de recherche avec l'index créer
        self.search_engine.updateSearchingIndex(index, split_word=True)

    def updateLayerFromLayer(self, source_layer:str, destination_layer:str):
        """
        Permet de mettre à jour une couche vectoriel de format fichier à partir de la couche
        WFS équivalente.

        Les noms des champs doivent être les mêmes, mais la couche vectoriel peux avoir moins de 
        champs que la couche source.

        Args:
            source_layer (str): Le nom de la couche WFS à utiliser pour la mise à jour dans le manager
            destination_layer (str): Le nom de la couche à mettre à jour dans le manager

        Returns (bool): Retourne True si des nouvelles entitée on été ajouté, sinon False 
        """
        # Déterminer la couche WFS à utiliser pour la mise à jour dans le manager
        source_layer = self.getLayer(source_layer)
        # Déterminer la couche à mettre à jour dans le manager
        destination_layer = self.getLayer(destination_layer)
        # Vérifier que les couches existe dans le manager
        if source_layer is None or destination_layer is None: return False

        try:
            # Définir les références des champs de la couche destination à mettre à jour
            dest_f = {field.name():i for i, field in enumerate(destination_layer.fields())}
            # Associer les champs de la couche destination au champs de la couche source
            ref_field = {i:dest_f[f.name()] for i, f in enumerate(source_layer.fields()) if f.name() in dest_f}
            # Créer une liste des entitée à ajouter
            list_of_feats = []
            # Parcourir toute les entitée de la couche sources
            for feat in source_layer.getFeatures():
                # Définir les attributes de l'entité à créer pour l'entité source
                new_atts = {ref_field[i]: att for i, att in enumerate(feat.attributes()) if i in ref_field}
                # Créer une nouvelle entité et l'ajouter à liste des entitées de destination
                list_of_feats.append(QgsVectorLayerUtils.createFeature(destination_layer, feat.geometry(), new_atts))
            # Assurer que la liste des entitées n'est pas vide
            if list_of_feats == []: return False
            
            # Supprimer toutes les entités de la couche de destination
            destination_layer.dataProvider().truncate()
            # Ajouter les nouvelles entitées dans la couche destination
            destination_layer.dataProvider().addFeatures(list_of_feats)
        except: return False
        return True