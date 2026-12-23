# -*- coding: utf-8 -*-
import pandas as pd
from qgis.core import QgsDataSourceUri, QgsRectangle, QgsCoordinateReferenceSystem
from ast import literal_eval
from typing import Union, Dict

from ..param import C_ALIAS, C_PROV, C_SOURCE, C_TAG, C_DESCRIPTION, C_GEOCATALOGUE

from .LayerMTQ import LayerMTQ
from .WFSLayerMTQ import WFSLayerMTQ

class WMSLayerMTQ(LayerMTQ):
    """ Définition d'un objet WMSLayerMTQ qui permet de représenter une couche QGIS """
    is_vectoriel = False

    __slots__ = LayerMTQ.__slots__ + ("layer_version", "layer_typename", "layer_srsname", "layer_url")

    def __init__(self,
                id,
                name:str,
                source:str,
                provider:str="wms",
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

    @classmethod
    def fromWFSLayer(cls, wfs_layer:WFSLayerMTQ):
        """ Constructeur à partir d'une couche WFSLayerMTQ """
        return cls(
            id=wfs_layer.id(),
            name=wfs_layer.name(),
            source=f"""{{"url": "{wfs_layer.url()}", "srsname": "{wfs_layer.srsname()}", "typename": "{WFSLayerMTQ.typenameFormat(wfs_layer.typename(), ms=False)}"}}""",
            provider="wms",
            description=wfs_layer.getDescription(),
            tags=wfs_layer.tags(),
            lien_geocatalogue=wfs_layer.lienGeocatalogue())

    @classmethod
    def fromSIGO(cls, sigo_layer:Dict):
        """ Constructeur à partir d'une couche SIGO """
        if "/ms_intranet/" in sigo_layer["properties"]["url"]:
            url = f"https://ws.mapserver.mtq.min.intra/{sigo_layer["properties"]["url"].replace("/ms_intranet/", "")}"
        elif "https://www.geomsp.qc/apis/ws/mffpecofor.fcgi" in sigo_layer["properties"]["url"]:
            url = "https://geoegl.msp.gouv.qc.ca/ws/mffpecofor.fcgi"
        else: url = sigo_layer["properties"]["url"]

        return cls(
            id=sigo_layer["properties"]["id"],
            name=sigo_layer["properties"]["title"],
            source=f"""{{"url": "{url}", "srsname": "EPSG:3857", "typename": "{sigo_layer["properties"]["name"]}"}}""",
            provider="wms",
            description=sigo_layer["properties"].get("abstract", ""),
            lien_geocatalogue=sigo_layer["properties"].get("metadataUrl", ""),
        )

    def __str__ (self): return self.name()
    
    def __repr__ (self): return f"WMSLayerMTQ: ({self.name()})"

    def dataSource(self, **kwargs):
        """_summary_

        Returns:
            - dt (DT): La DT à filtrer True = la DT par défault
            - cs (CS): Le CS à filtrer True = le CS par défault
        """
        # Retourner le DataSource de la couche
        return self.source(**kwargs)

    def fileExtention(self):
        """
        Permet de retourner l'extention du fichier.
        Toujours None pour le WMS
        """
        return None

    def getFile(self):
        """ Permet de retourner le chemin vers le fichier de la couche """
        return None

    def getCapabilities(self):
        """ Permet de retourner le url du getCapabilities du sevices de la couche. """
        return f"{self.url(False)}?service=WMS&request=GetCapabilities"

    def hasSameSource(self, source:QgsDataSourceUri):
        """ Permet de vérifier si la couche à la même source de fichier qu'une source en entrée """
        return source.uri().strip().replace("'", "") == self.dataSource()

    def setSource(self, source:str):
        """ Permet de définir la source de la couche """
        source = literal_eval(source)
        self.layer_url = source["url"]
        self.layer_srsname = source["srsname"]
        self.layer_typename = source["typename"]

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
        # Définir le paramètre format
        source.setParam('format', kwargs.get("format", 'image/png'))
        source.setParam('tilePixelRatio', kwargs.get("tilePixelRatio", "0"))
        source.setParam('featureCount', kwargs.get("featureCount", "10"))
        source.setParam('dpiMode', kwargs.get("dpiMode", "7"))
        source.setParam('styles', kwargs.get("styles", ""))

        # Définir le paramètre de l'epsg
        epsg = kwargs.get("epsg", None)
        if epsg is None: epsg = self.srsname()
        source.setParam('crs', QgsCoordinateReferenceSystem(epsg).authid())
        # Définir le paramètre du nom de la table dans le service web
        source.setParam('layers', self.typename())
        # Définir L'identifiant d'authentification du service web
        if self._need_authentification:
            if not kwargs.get("authid", None) is None: source.setAuthConfigId(kwargs["authid"])
        # Retoruner le datasource
        return source.encodedUri().data().decode("utf-8")

    def create_filter(self, search_value:str, search_field:str):
        """ Permet de retourner un filtre pouvant être appliqué sur le WMS. """
        return f"""
            <ogc:Filter xmlns:ogc="http://www.opengis.net/ogc">
                <ogc:PropertyIsEqualTo>
                    <ogc:PropertyName>{search_field}</ogc:PropertyName>
                    <ogc:Literal>{search_value}</ogc:Literal>
                </ogc:PropertyIsEqualTo>
            </ogc:Filter>"""
    
    def srsname(self):
        return self.layer_srsname
    
    def typename(self):
        return self.layer_typename

    def url(self, with_interogation_mark=True):
        return f"{self.layer_url.replace("?", "")}{"?" if with_interogation_mark else ""}"
    