import re
from osgeo import ogr
from typing import List
import xml.etree.ElementTree as ET

from qgis.core import QgsGeometry, QgsCoordinateReferenceSystem
import requests
from urllib.parse import urlencode
from ..packages.requests_negotiate_sspi import HttpNegotiateAuth

class SearchWFS:

    def __init__(self,
                 server_url:str,
                 typeName:str=None,
                 propertyNames:List[str]=[],
                 geom_type:int=0,
                 crs:QgsCoordinateReferenceSystem=None):
        """
        Args:
            server_url (str): L'URL du serveur WFS
            typeName (str, optional): Le nom de la couche à rechercher. Defaults to None.
            propertyNames (List[str], optional): La liste des champs à récupérer. Defaults to [].
            geom_type (int, optional): Le type de géométrie (0 pour point, 1 pour ligne, 2 pour polygone). Defaults to 0.
            crs (QgsCoordinateReferenceSystem, optional): Le système de coordonnées. Defaults to None.
        """
        self.server_url = server_url

        self._typeName = typeName
        self._propertyNames = propertyNames
        self._geom_type = geom_type
        self._crs = crs

        self.namespaces = {
            "wfs": "http://www.opengis.net/wfs/2.0",
            "gml": "http://www.opengis.net/gml/3.2",
            "ms": "http://mapserver.gis.umn.edu/mapserver"}

    def request(self, search_filter:str, **kwargs):
        params = {
            "service": kwargs.get("service", "WFS"),
            "version": kwargs.get("version", "2.0.0"),
            "request": kwargs.get("request", "GetFeature"),
            "typeName": self._typeName,
            "propertyName": ",".join(self._propertyNames),
            "count": kwargs.get("count", 1) ,
            "srsName":self._crs.authid(),
            "startIndex": kwargs.get("startIndex", 0),
            "filter":search_filter}

        url = f"""{self.server_url}?{urlencode(params, safe="=><,' ")}"""
        return requests.get(url, params=params, auth=HttpNegotiateAuth(), verify=False)

    def search(self, search_value:str, search_field:str, **kwargs):
        search_filter = self.create_filter(search_value, search_field)
        response = self.request(search_filter, **kwargs)
        return self.create_geom_from_gml(response.text)

    def create_filter(self, search_value:str, search_field:str):
        return f"""
        <ogc:Filter xmlns:ogc="http://www.opengis.net/ogc">
            <ogc:PropertyIsEqualTo>
                <ogc:PropertyName>{search_field}</ogc:PropertyName>
                <ogc:Literal>{search_value}</ogc:Literal>
            </ogc:PropertyIsEqualTo>
        </ogc:Filter>"""

    def get_features(self, search_value:str, search_field:str, **kwargs):
        response = self.request(search_value, search_field, **kwargs)
        root = ET.fromstring(response.content)

        feats = {}
        for member in root.iterfind(".//wfs:member", self.namespaces):
            feature = next(iter(member))
            attributes = {}
            geometry = None

            for elem in feature:
                tag = elem.tag.split("}")[-1]
                if "geometry" in elem.tag:
                    ET.register_namespace("gml", "http://www.opengis.net/gml/3.2")
                    gml = ET.tostring(feature.find(".//gml:LineString", self.namespaces), encoding="unicode")
                    geometry = QgsGeometry.fromWkt(ogr.CreateGeometryFromGML(gml).ExportToWkt())
                
                else: attributes[tag] = elem.text

            feats[attributes["ide_locls_routr_projt"]] = [attributes, geometry]

        return feats

    def crs(self) -> QgsCoordinateReferenceSystem:
        return self._crs

    def create_geom_from_gml(self, gml:str) -> QgsGeometry:
        """_summary_

        Args:
            gml (str): La réponse en GML de la géométrie

        Returns (QgsGeometry): La géométrie QGIS créée à partir du GML.
        """
        pattern = re.compile(r"<ms:geometry>(.*?)</ms:geometry>", re.DOTALL)
        geometry_blocks = pattern.findall(gml)
        if not geometry_blocks: return QgsGeometry()

        if self._geom_type == 0: multi = ogr.Geometry(ogr.wkbMultiPoint)
        elif self._geom_type == 1: multi = ogr.Geometry(ogr.wkbMultiLineString)
        else: multi = ogr.Geometry(ogr.wkbMultiPolygon)

        for geom_gml in geometry_blocks:
            ogr_geom = ogr.CreateGeometryFromGML(geom_gml)
            if ogr_geom is None: continue
            multi.AddGeometry(ogr_geom)

        return QgsGeometry.fromWkt(multi.ExportToWkt())