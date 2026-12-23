from typing import Union, Dict
from osgeo import ogr

import xml.etree.ElementTree as ET

from qgis.PyQt.QtCore import QVariant

from qgis.core import (QgsCoordinateReferenceSystem, QgsGeometry,
                       QgsVectorLayer, QgsField, QgsVectorLayerUtils,
                       QgsSpatialIndex, QgsFeature, QgsRectangle)

from ..functions.reprojections import reprojectGeometry

from ..region.Province import Province
from ..search.SearchWFS import SearchWFS
from .IdProjet import IdProjet
from .LocalisationProjet import LocalisationProjet
from .Projet import Projet
from .PPS_ACCESS import PPS_ACCESS

class Projets (PPS_ACCESS):

    def __init__(self, database="Suivre", **kwargs):
        """
        Créer le module de suivi de projet PPS.

        Args:
            database (str, optional): La base de donnée à utiliser par défault (Planifier|Suivre). Defaults to Suivre.

        kwargs:
            LOAD_LOCALISATION (bool): Charger les localisations. Defaults to True.
            LOAD_MONTANT (bool): Charger les tables de montants. Defaults to True.
            LOAD_PC (bool): Charger les points de controles. Defaults to True.
            LOAD_ANNEE_TR (bool): Charger le suivi des années en travaux. Defaults to True.
        """
        super().__init__(database=database)

        # Charger les regions
        self._territoire = Province.fromMemory()
        
        # Couche qui contient la géometrie de tous les projets
        self.layer_projet:QgsVectorLayer = None
        # Dictionaire des objets Projet par IdProjet
        self.dict_projets:Dict[IdProjet, Projet] = {}
        # Dictionaire des id de la couche par id de localisation du projet
        self.dict_id_layer:Dict[int, int] = {}
        # Index spatial des projets 
        self.spatial_index:QgsSpatialIndex = None

        # Définir les FLAGS
        self.LOAD_LOCALISATION = True
        self.LOAD_MONTANT = True
        self.LOAD_PC = True
        self.LOAD_ANNEE_TR = True
        self.set_flags(**kwargs)

    @classmethod
    def create_and_load(cls, database="Suivre", **kwargs):
        """ 
        Permet de créer le module de suivi PPS et charger les projets
        
        Args:
            database (str, optional): La base de donnée à utiliser par défault (Planifier|Suivre). Defaults to Suivre.

        kwargs:
            LOAD_LOCALISATION (bool): Charger les localisations. Defaults to True.
            LOAD_MONTANT (bool): Charger les tables de montants. Defaults to True.
            LOAD_PC (bool): Charger les points de controles. Defaults to True.
            LOAD_ANNEE_TR (bool): Charger le suivi des années en travaux. Defaults to True.
        """
        # Creer l'objet de la BD des projets
        projets = cls(database=database, **kwargs)
        # Charger toutes les projets
        projets.load(**kwargs)
        # Retourner l'objet
        return projets

    def __repr__ (self): return f"Projets ({len(self)})"
    
    def __getitem__(self, key): 
        try: return self.dict_projets[IdProjet(key)]
        except: raise KeyError(f"Le IdProjet ({key}) n'est pas dans la BD de PPS-ACCESS")

    def __len__(self): return len(self.dict_projets)

    def __iter__ (self): return self.dict_projets.values().__iter__()

    def __contains__(self, key): return IdProjet(key) in self.dict_projets

    def crs(self):
        """ Permet de retourner le CRS da la couche de PPS. """
        if self.has_layer(): return self.layer_projet.crs()
        else: raise Exception("La couche des localisations de projet n'est pas chargé.")

    def get(self, num_projet:Union[IdProjet, str, int]) -> Projet:
        """
        Permet de retourner un objet Projet à partir de son numéro 

        Args:
            num_projet (Union[IdProjet, str, int]): Le numéro du projet

        Returns: L'objet Projet corresspondant au numéro
        """
        try: num_projet = IdProjet(num_projet)
        except: pass
        return self.dict_projets.get(num_projet, None)

    def get_from_feat(self, feat_localisation:QgsFeature)-> Projet:
        """
        Permet de retourner un objet Projet à partir d'un feature de la couche des localisations PPS.

        Args:
            feat_localisation (QgsFeature): Feature de la couche des localisations PPS
        """
        return self.get(feat_localisation["num_projt"])

    def get_from_extent(self, extent:QgsRectangle, crs:QgsCoordinateReferenceSystem=None) -> list[Projet]:
        """
        Permet de retourner la liste des objets Projet dans l'étendu.

        Args:
            extent (QgsRectangle): _description_
            crs (QgsCoordinateReferenceSystem, optional): _description_. Defaults to None.
        """
        # Vérifier dabord que la couche est charger
        if not self.has_layer(): raise Exception("La couche des localisations de projet n'est pas chargé.")
        # Retourner la liste des projets dans l'étendu
        return self.intersects(QgsGeometry.fromRect(extent), crs=crs)

    def get_from_loc(self, localisation:Union[LocalisationProjet, int]):
        """
        Permet de retrourner un projet selon un identifiant de localisation

        Args:
            localisation (LocalisationProjet): L'identifiant unique de localisation ou l'objet localisation
        """
        # Créer un objet de localisation avec l'id si seulement l'id est donnée
        if not isinstance(localisation, LocalisationProjet): localisation = LocalisationProjet(localisation)
        # Parcourir toutes les projets
        for projet in self.__iter__():
            # Retourner le projet si la localisation est dans le projet
            if localisation in projet.localisations(): return projet
        return None

    def get_from_element(self, id):
        """
        Permet de retourner la liste des projets qui concerne une structure ou un ponceau.

        Args:
            id (Union[str, int]): L'identifiant de strucutre ou de drainage (ponceau)
        """
        # Parcourir toutes les projets et retourner ceux avec l'identifiant de l'élément
        return [projet for projet in self.__iter__() if id in projet.list_elements()]

    def get_projet_mun(self, num_projet:Union[IdProjet, str, int], as_code=False, as_name=False):
        """
        Permet de retourner la liste des objets Municipalite d'un projet.

        Args:
            num_projet (Union[IdProjet, str, int]): L'identifiant unique du projet
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retounrer la liste sous forme des noms. Defaults to False
        """
        # Récupérer le projet
        projet = self.get(num_projet)
        # Vérifier si un projet à bien été récupéré
        if projet is None: return None
        # Définir la listes des municipalités
        return projet.municipalite(province=self.territoire(), as_code=as_code, as_name=as_name)

    def get_projet_mrc(self, num_projet:Union[IdProjet, str, int], as_code=False, as_name=False):
        """
        Permet de retourner la liste des objets MRC d'un projet.

        Args:
            num_projet (Union[IdProjet, str, int]): L'identifiant unique du projet
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retounrer la liste sous forme des noms. Defaults to False
        """
        # Récupérer le projet
        projet = self.get(num_projet)
        # Vérifier si un projet à bien été récupéré
        if projet is None: return None
        # Retourner la listes des MRC
        return projet.mrc(province=self.territoire(), as_code=as_code, as_name=as_name)
    
    def get_projet_cs(self, num_projet:Union[IdProjet, str, int], as_code=False, as_name=False):
        """
        Permet de retourner la liste des objets CS d'un projet.

        Args:
            num_projet (Union[IdProjet, str, int]): L'identifiant unique du projet
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retounrer la liste sous forme des noms. Defaults to False
        """
        # Récupérer le projet
        projet = self.get(num_projet)
        # Vérifier si un projet à bien été récupéré
        if projet is None: return None
        # Définir la listes des CS
        return projet.cs(province=self.territoire(), as_code=as_code, as_name=as_name)

    def get_projet_cep(self, num_projet:Union[IdProjet, str, int], as_code=False, as_name=False):
        """
        Permet de retourner la liste des objets CEP d'un projet.

        Args:
            num_projet (Union[IdProjet, str, int]): L'identifiant unique du projet
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retounrer la liste sous forme des noms. Defaults to False
        """
        # Récupérer le projet
        projet = self.get(num_projet)
        # Vérifier si un projet à bien été récupéré
        if projet is None: return None
        # Retourner la listes des CEP
        return projet.cep(province=self.territoire(), as_code=as_code, as_name=as_name)

    def has_layer(self):
        """ Permet de savoir si la couche PPS des localisations a été charger ou pas. """
        return not self.layer_projet is None

    def intersects(self, geom:QgsGeometry, crs:QgsCoordinateReferenceSystem=None):
        """
        Permet de retourner une liste des projets qui intersect une geometry.

        Args:
            geom (QgsGeometry): La geometrie à utiliser pour l'intersection
            crs (QgsCoordinateReferenceSystem): Le CRS de la geometry. Default same as Layer PPS.
            only_extent (bool): Seulement faire l'intesection avec l'étendu
        """
        # Vérifier dabord que la couche est charger
        if not self.has_layer(): raise Exception("La couche des localisations de projet n'est pas chargé.")
        # Reprojeter la geometrie si un CRS est spécifé
        if crs is not None: geom = reprojectGeometry(geom, crs, self.crs())

        list_projets = []
        # Parcourir les projets qui intersects l'étendu de la géometrie en entrée
        for id in self.spatial_index.intersects(geom.boundingBox()):
            # Get le feature dans la couche avec l'id 
            feat = self.layer_projet.getFeature(id)
            # Ajouter le projet à la list s'il intersect la géometrie 
            if feat.geometry().intersects(geom): list_projets.append(self.get_from_feat(feat))
        # Retourner la liste projets
        return list(set(list_projets))

    def layer(self): return self.layer_projet

    def list_id_projet(self):
        """ Permet de retourner la list de toutes les numéros de projets """
        return list(self.dict_projets.keys())

    def load(self, **kwargs):
        """
        Permet de charger toutes les projets de la DGT.
        
        kwargs:
            LOAD_LOCALISATION (bool): Charger les localisations. Defaults to True.
            LOAD_MONTANT (bool): Charger les tables de montants. Defaults to True.
            LOAD_PC (bool): Charger les points de controles. Defaults to True.
            LOAD_ANNEE_TR (bool): Charger le suivi des années en travaux. Defaults to True.
        """
        self.dict_projets = super().get_all_projects(
            localisation=kwargs.get("LOAD_LOCALISATION", self.LOAD_LOCALISATION),
            annee_tr=kwargs.get("LOAD_ANNEE_TR", self.LOAD_ANNEE_TR),
            pc=kwargs.get("LOAD_PC", self.LOAD_PC),
            montant=kwargs.get("LOAD_MONTANT", self.LOAD_MONTANT),
            montant_programmer=kwargs.get("LOAD_MONTANT", self.LOAD_MONTANT))
        # Charger les géometries à partir de la couche WFS
        if kwargs.get("LOAD_LOCALISATION", self.LOAD_LOCALISATION): self.load_geometries()

    def load_geometries(self):
        """ Perment de charger les geometries des projets à partir de la couche WFS """

        search_pps = SearchWFS(
            server_url="https://ws.mapserver.mtq.min.intra/actif_routier",
            typeName="prog_v_infrm_locls_en_cours_v2",
            propertyNames=["ide_locls_routr_projt", "num_projt", "cod_niv_hierc_2", "categorie", "geometry"],
            geom_type=1,
            crs=QgsCoordinateReferenceSystem("EPSG:3798"))
        
        filter = f"""
        <ogc:Filter xmlns:ogc="http://www.opengis.net/ogc">
            <ogc:And>
                <ogc:PropertyIsEqualTo>
                    <ogc:PropertyName>{"cod_niv_hierc_2"}</ogc:PropertyName>
                    <ogc:Literal>{"90"}</ogc:Literal>
                </ogc:PropertyIsEqualTo>
                <ogc:PropertyIsEqualTo>
                    <ogc:PropertyName>{"categorie"}</ogc:PropertyName>
                    <ogc:Literal>{"TR"}</ogc:Literal>
                </ogc:PropertyIsEqualTo>
            </ogc:And>
        </ogc:Filter>"""

        response = search_pps.request(filter, count=50000)
        root = ET.fromstring(response.content)

        self.layer_projet = QgsVectorLayer("LineString", "PPS - Projets", "memory")
        self.layer_projet.setCrs(QgsCoordinateReferenceSystem("EPSG:3798"))
        fields = [QgsField("ide_locls_routr_projt", QVariant.Int), QgsField("num_projt", QVariant.String)]
        # Définir les attributs de la couche
        self.layer_projet.dataProvider().addAttributes(fields)
        self.layer_projet.updateFields()

        ET.register_namespace("gml", "http://www.opengis.net/gml/3.2")
        feats = []
        for member in root.iterfind(".//wfs:member", search_pps.namespaces):
            feature = next(iter(member))
            geometry, att = QgsGeometry(), {}
            # Parcourir la description de l'entitée
            for elem in feature:
                tag = elem.tag.split("}")[-1]
                if tag == "geometry":
                    gml = ET.tostring(feature.find(".//gml:LineString", search_pps.namespaces), encoding="unicode")
                    geometry = QgsGeometry.fromWkt(ogr.CreateGeometryFromGML(gml).ExportToWkt())
                elif tag == "ide_locls_routr_projt": att[0] = int(elem.text)
                elif tag == "num_projt": att[1] = elem.text
            try: self.get(att[1]).localisation(att[0]).setGeometry(geometry)
            except: pass
            feats.append(QgsVectorLayerUtils.createFeature(self.layer_projet, geometry, att))

        self.layer_projet.dataProvider().addFeatures(feats)
        self.layer_projet.dataProvider().updateExtents()
        self.dict_id_layer = {feat["ide_locls_routr_projt"]: feat.id() for feat in self.layer_projet.getFeatures()}
        self.spatial_index = QgsSpatialIndex(self.layer_projet.getFeatures())

        return True

    def reset(self):
        """ Permet de vider toute les paramètres qui contiennent des projets """
        # Couche qui contient la géometrie de tous les projets
        self.layer_projet:QgsVectorLayer = None
        # Dictionaire des objets Projet par IdProjet
        self.dict_projets:Dict[IdProjet, Projet] = {}
        # Dictionaire des id de la couche par id de localisation du projet
        self.dict_id_layer:Dict[int, int] = {}
        # Index spatial des projets 
        self.spatial_index:QgsSpatialIndex = None

    def reload(self, **kwargs):
        """
        Permet de vider toute les paramètres qui contiennent
        des projets et de les recharger à nouveau. 

        kwargs:
            LOAD_LOCALISATION (bool): Charger les localisations
            LOAD_MONTANT (bool): Charger les tables de montants
            LOAD_PC (bool): Charger les points de controles
            LOAD_ANNEE_TR (bool): Charger le suivi des années en travaux
        """
        self.reset()
        self.load(**kwargs)

    def set_flags(self, **kwargs):
        """
        Permet de définir les flags du module PPS. Seulement ceux défini sont modifier.

        kwargs:
            LOAD_LOCALISATION (bool): Charger les localisations
            LOAD_MONTANT (bool): Charger les tables de montants
            LOAD_PC (bool): Charger les points de controles
            LOAD_ANNEE_TR (bool): Charger le suivi des années en travaux
        """
        # FLAGS: Indicateurs pour savoir qu'elle tables charger pour les projets
        if "LOAD_LOCALISATION" in kwargs: self.LOAD_LOCALISATION = kwargs.get("LOAD_LOCALISATION")
        if "LOAD_MONTANT" in kwargs: self.LOAD_MONTANT = kwargs.get("LOAD_MONTANT")
        if "LOAD_PC" in kwargs: self.LOAD_PC = kwargs.get("LOAD_PC")
        if "LOAD_ANNEE_TR" in kwargs: self.LOAD_ANNEE_TR = kwargs.get("LOAD_ANNEE_TR")

    def territoire(self):
        """ Perment de retourner le module du territoire utilisée. """
        return self._territoire

    def travaux_autorise(self):
        """ Permet de retourner une liste de projet dont la composante TR est programmée """
        return [p for p in self.__iter__() if p.composante_tr(as_code=True) == "PR"]

    def update(self):
        # Vider les informations des projets 
        self.reset()
        # Mettre à jour la base de donnée utilisé 
        super().update(database=self.default_database())
        # Recharger les informations
        self.load()


