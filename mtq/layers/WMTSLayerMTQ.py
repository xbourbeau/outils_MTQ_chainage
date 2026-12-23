# -*- coding: utf-8 -*-
import pandas as pd
from qgis.core import QgsDataSourceUri, QgsRectangle, QgsCoordinateReferenceSystem
from ast import literal_eval
from typing import Union, Dict

from ..param import C_ALIAS, C_PROV, C_SOURCE, C_TAG, C_DESCRIPTION, C_GEOCATALOGUE

from .LayerMTQ import LayerMTQ

class WMTSLayerMTQ(LayerMTQ):
    """ Définition d'un objet WMTSLayerMTQ qui permet de représenter une couche QGIS """
    is_vectoriel = False

    __slots__ = LayerMTQ.__slots__ + ("layer_version", "layer_typename", "layer_srsname",
                                      "layer_url", "layer_tile_matrix_set", "layer_format", "style")

    def __init__(self,
                 id,
                 name:str,
                 source:str,
                 provider:str="wmts",
                 description:str="",
                 tags:list[str]=[],
                 lien_geocatalogue:str=""):

        LayerMTQ.__init__(
            self,
            id=id,
            name=name,
            source=source,
            provider=provider,
            description=description,
            tags=tags,
            lien_geocatalogue=lien_geocatalogue)

        self._need_authentification = True

    @classmethod
    def fromPDSerie(cls, layer_name, layer_info:pd.Series):
        """ Constructeur à partir d'une Serie Pandas """
        # Définir la liste des Tags
        if C_TAG in layer_info.index:
            tags = LayerMTQ.formatField(layer_info[C_TAG], ";")
        else: tags = []

        return cls(
            id=layer_name,
            name=layer_info[C_ALIAS] if C_ALIAS in layer_info.index else layer_name,
            source=layer_info[C_SOURCE],
            provider=layer_info[C_PROV],
            description=layer_info[C_DESCRIPTION] if C_DESCRIPTION in layer_info.index else "",
            tags=tags,
            lien_geocatalogue=layer_info[C_GEOCATALOGUE] if C_GEOCATALOGUE in layer_info.index else ""
        )

    def __str__ (self): return self.name()
    
    def __repr__ (self): return f"WMTSLayerMTQ: ({self.name()})"

    def dataSource(self, **kwargs):
        # Retourner le DataSource de la couche
        return self.source(**kwargs)

    def dataProvider(self):
        """ Permet de retourner le provider de la couche """
        return "wms"

    def fileExtention(self):
        """
        Permet de retourner l'extention du fichier.
        Toujours None pour le wmts
        """
        return None

    def getFile(self):
        """ Permet de retourner le chemin vers le fichier de la couche """
        return None

    def hasSameSource(self, source:QgsDataSourceUri):
        """ Permet de vérifier si la couche à la même source de fichier qu'une source en entrée """
        return source.uri().strip().replace("'", "") == self.dataSource()

    def setSource(self, source:str):
        """ Permet de définir la source de la couche """
        source = literal_eval(source)
        self.layer_url = source["url"]
        self.layer_srsname = source["srsname"]
        self.layer_typename = source["typename"]
        self.layer_tile_matrix_set = source["tileMatrixSet"]
        
        if "format" in source: self.layer_format = source["format"]
        else: self.layer_format = "image/jpeg"

        if "styles" in source: self.style = source["styles"]
        else: self.style = ""

    def source(self, **kwargs):
        """
        Permet de définir la date source de la couche à partir du module QgsDataSourceUri
        de QGIS. 

        Args:
            - authid (str): L'identifiant d'authentification du service web
            - use_request (str): Définir une requete SQL à utiliser
            - epsg (str): Modifier l'epsg par défault de la couche
        """
        source = QgsDataSourceUri()
        # Définir le paramètre de l'url
        source.setParam('url', self.url())
        # Définir L'identifiant d'authentification du service web
        if self._need_authentification:
            if not kwargs.get("authid", None) is None: source.setAuthConfigId(kwargs["authid"])
        # Définir le paramètre format
        source.setParam('format', self.layer_format)
        source.setParam('tilePixelRatio', kwargs.get("tilePixelRatio", "0"))
        source.setParam('featureCount', kwargs.get("featureCount", "10"))
        source.setParam('dpiMode', kwargs.get("dpiMode", "7"))
        source.setParam('styles', self.style)
        #source.setParam('contextualWMSLegend', kwargs.get("contextualWMSLegend", "0"))
        source.setParam('tileMatrixSet', self.tileMatrixSet())

        # Définir le paramètre de l'epsg
        epsg = kwargs.get("epsg", None)
        if epsg is None: epsg = self.srsname()
        source.setParam('crs', QgsCoordinateReferenceSystem(epsg).authid())
        # Définir le paramètre du nom de la table dans le service web
        source.setParam('layers', self.typename())
        # Retoruner le datasource
        return source.encodedUri().data().decode("utf-8")
    
    def srsname(self):
        return self.layer_srsname
    
    def typename(self):
        return self.layer_typename

    def url(self):
        return self.layer_url

    def tileMatrixSet(self):
        return self.layer_tile_matrix_set