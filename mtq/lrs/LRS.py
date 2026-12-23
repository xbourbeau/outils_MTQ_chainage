# -*- coding: utf-8 -*-
import copy
from typing import Any, Union, Dict, overload

from qgis.PyQt.QtCore import QMetaType

# Importer les objects du module core de QGIS 
from qgis.core import (QgsCoordinateReferenceSystem, QgsSpatialIndex, QgsFeatureIterator, QgsGeometry,
                       QgsVectorLayer, QgsFeatureRequest, QgsField, QgsWkbTypes, QgsPointXY)

from ..geomapping.Chainage import Chainage
from ..geomapping.RTSS import RTSS
from ..geomapping.Geocodage import Geocodage
from ..geomapping.PointRTSS import PointRTSS
from ..geomapping.LineRTSS import LineRTSS

from .LRSElement import LRSElement
from .LRSRoute import LRSRoute
from .LRSDivision import LRSDivision

from ..param import (DEFAULT_NOM_COUCHE_RTSS, DEFAULT_NOM_CHAMP_RTSS,
                     DEFAULT_NOM_CHAMP_DEBUT_CHAINAGE, DEFAULT_NOM_CHAMP_FIN_CHAINAGE)


class LRS(Geocodage):
    """ Méthode qui permet de gérer un groupe de RTSS segmentés. """

    def __init__(self, 
                geocode:Geocodage,
                reseau:Dict[RTSS, LRSRoute]=None):
        """ 
        Initialisation de la class de LRS avec un réseau de Géocodage. 

        Args:
            - geocode (geocodage): L'objet geocodage sur lequel baser le réseau 
            - reseau (dict): Dictionnaire des objet de LRSRoute
        """
        Geocodage.__init__(
            self,
            rtss_features=None,
            crs=geocode.getCrs(),
            nom_champ_rtss=geocode.nom_champ_rtss,
            nom_champ_long=geocode.nom_champ_long,
            nom_champ_chainage_d=geocode.nom_champ_chainage_d,
            precision=geocode.precision)
        
        self.dict_ids = geocode.dict_ids
        self.dict_rtss = geocode.dict_rtss
        self.spatial_index = geocode.spatial_index

        # Définir le réseau de segmentation
        if reseau is None: self.set_reseau({})
        else: self.set_reseau(reseau)

    @classmethod
    def fromProject(
        cls,
        layer_name=DEFAULT_NOM_COUCHE_RTSS,
        nom_champ_rtss=DEFAULT_NOM_CHAMP_RTSS,
        nom_champ_long=DEFAULT_NOM_CHAMP_FIN_CHAINAGE,
        nom_champ_chainage_d=DEFAULT_NOM_CHAMP_DEBUT_CHAINAGE,
        precision=0,
        **kwargs):

        geocode = Geocodage.fromProject(
            layer_name=layer_name,
            nom_champ_rtss=nom_champ_rtss,
            nom_champ_long=nom_champ_long,
            nom_champ_chainage_d=nom_champ_chainage_d,
            precision=precision,
            **kwargs)

        return cls(geocode)

    @classmethod
    def from_layer_fields(
        cls,
        geocode:Geocodage,
        layer:QgsVectorLayer,
        fields_value:list[str],
        field_rtss:str,
        field_chainage_debut:str,
        field_chainage_fin:str,
        field_rtss_fin:str=None,
        filter_request=QgsFeatureRequest()):
        """
        Constructeur qui permet de créer l'objet LRS avec toute les RTSS.
        d'un module de geocodage. Le réseau est segmenter selon le RTSS et chainage début et fin
        d'une couche en entrée. La valeur d'élément est l'identifiant de l'entité de la couche.

        Args:
            - geocode: Module de géocodage
            - layer: Le QgsVectorLayer de la couche
            - fields_value: La liste des noms du champ des valeur de la couche
            - field_rtss: Le nom du champ du RTSS des entitées
            - field_chainage_debut: Le nom du champ du chainage de début des entitées
            - field_chainage_fin: Le nom du champ du chainage de fin des entitées
            - field_rtss_fin: Le nom du champ du RTSS de fin des entitées
            - filter_request (QgsFeatureRequest): Requête pour filtrer la couche en entrée
        """
        reseau = cls(geocode)
        reseau.add_values_from_fields(
            layer.getFeatures(filter_request),
            fields_value,
            field_rtss,
            field_chainage_debut,
            field_chainage_fin,
            field_rtss_fin=field_rtss_fin)
        return reseau

    @classmethod
    def from_interpolation(
        cls, 
        geocode:Geocodage,
        layer:QgsVectorLayer,
        field_value=[],
        fields_route=[],
        step=10, 
        max_dist=20):
        """
        Constructeur qui permet de créer l'objet ReseauSegmenter avec toute les RTSS.
        d'un module de geocodage et ensuite d'ajouter des éléments au réseau à partir d'une couche.

        L'interpolation est fait en fonction du plus proche voisin. Une distance max peux être spécifier pour 
        limiter l'interpolation. De plus, le paramètre step permet de définir le pas de chainage pour calculer le voisin
        le plus proche.

        Args:
            - geocode (geocodage): L'objet geocodage sur lequel baser le réseau
            - layer: Le QgsVectorLayer de la couche à interpoler
            - field_value: La liste des noms des champs de valeur de la couche
            - fields_route: Une liste de nom de champ dont le 5 première lettre sont le numéro de route à filtrer
            - step: La distance entre chaque point utilisé pour l'interpolation
            - max_dist: La distance maximal pour qu'un objet soit considéré sur la route 
        """
        reseau = cls(geocode)
        reseau.add_from_interpolation(layer, field_value, fields_route, step, max_dist)
        return reseau

    def __str__(self): return f"LRS ({self.nbr_rtss()} RTSS avec divisions)"

    def __repr__ (self): return f"LRS ({self.nbr_rtss()} RTSS avec divisions)"

    def __getitem__(self, key): 
        try: return self._reseau[RTSS(key)]
        except: raise KeyError(f"Le RTSS ({key}) n'est pas dans le module de geocodage")

    def __len__(self): return len(self._reseau)

    def __iter__ (self): return self._reseau.values().__iter__()

    def __contains__(self, key): return RTSS(key) in self.reseau

    def __deepcopy__(self, memo):
        new_obj = self.__class__.__new__(self.__class__)

        # Add the new object to the memo dictionary to avoid infinite recursion
        memo[id(self)] = new_obj
        # Deep copy all the attributes
        for k, v in self.__dict__.items():
            # Use the copy method for QgsGeometry objects
            if isinstance(v, QgsCoordinateReferenceSystem): setattr(new_obj, k, QgsCoordinateReferenceSystem(v))
            elif isinstance(v, QgsSpatialIndex): setattr(new_obj, k, QgsSpatialIndex(v))
            else: setattr(new_obj, k, copy.deepcopy(v, memo))

        return new_obj

    def add_element(self, rtss:RTSS, element:LRSElement, chainage_debut:Chainage, chainage_fin:Chainage, copy_elements=True):
        """
        Permet d'ajouter un élément au réseau

        Args:
            rtss (RTSS): Le rtss de l'élément
            element (LineSegmentationElement): L'élément à ajouter au réseau 
            chainage_debut (Chainage): Chainage de début de l'élément
            chainage_fin (Chainage): Chainage de fin de l'élément
            copy_elements (bool, optional): Conserver les éléments de la segmentation intersectée
        """
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return None
        # Ajouter l'élément au réseau
        lrs_rtss.add_element(element, chainage_debut, chainage_fin, copy_elements=copy_elements)

    def add_values_from_fields(self,
            features:QgsFeatureIterator,
            fields_name:list[str],
            field_rtss:str,
            field_chainage_debut:str,
            field_chainage_fin:str,
            field_rtss_fin:str=None,
            field_offset_debut:str=None,
            field_offset_fin:str=None):
        """
        Permet d'ajouter des éléments à partir d'un itérateur d'entité

        Args:
            features (QgsFeatureIterator): itérateur d'entité à ajouter au réseau 
            fields_name (list of str): La liste des noms des champs qui contient les valeur à ajouter
            field_rtss (str) Le champs des entitées contenant le RTSS 
            field_chainage_debut (str): Le champs des entitées contenant le chainage de début 
            field_chainage_fin (str): Le champs des entitées contenant le chainage de fin
            field_rtss_fin (str) Le champs des entitées contenant le RTSS de fin
            field_offset_debut (str) Le champs des entitées contenant l'offset de début
            field_offset_fin (str) Le champs des entitées contenant l'offset de fin
            copy_elements (bool, optional): Conserver les éléments de la segmentation intersectée.
        """
        # Parourir toutes les entitées de la couche
        for feat in features:
            # Ajouter l'id du projet au module de référence linéraire du RTSS
            atts = {field_value:feat[field_value] for field_value in fields_name}
            # Definir l'objet LRSRoute
            lrs_rtss = self.get(feat[field_rtss])
            offset_debut = feat[field_offset_debut] if field_offset_debut else 0
            offset_fin = feat[field_offset_fin] if field_offset_fin else 0
            # Vérifier si l'objet LRSRoute est valide
            if lrs_rtss is None: continue
            if field_rtss_fin is None: field_rtss_fin = field_rtss
            # Ajouter les valeurs sur un RTSS si les 2 RTSS sont le même 
            if feat[field_rtss] == feat[field_rtss_fin]: lrs_rtss.add_values(feat[field_chainage_debut], feat[field_chainage_fin], offset_d=offset_debut, offset_f=offset_fin, **atts)
            else:
                # Ajouter les valeurs sur le premier RTSS avec son chainage intermédiaire
                chainage_intermediaire = self.calculer_chainage_intermediaire(feat[field_rtss], feat[field_rtss_fin])
                lrs_rtss.add_values(feat[field_chainage_debut], chainage_intermediaire, offset_d=offset_debut, offset_f=offset_fin, **atts)
                # Ajouter les valeurs sur le deuxième RTSS avec son chainage intermédiaire
                chainage_intermediaire = self.calculer_chainage_intermediaire(feat[field_rtss_fin], feat[field_rtss])
                self.get(feat[field_rtss_fin]).add_values(chainage_intermediaire, feat[field_chainage_fin], offset_d=offset_debut, offset_f=offset_fin, **atts)

    def addFromFeats(self,
            feature_iter:QgsFeatureIterator,
            fields_value,
            field_rtss,
            field_chainage_d,
            field_chainage_f,
            **kwargs):
        """
        Permet d'ajouter des éléments à partir d'un itérateur d'entité

        Args:
            feature_iter (QgsFeatureIterator): itérateur d'entité à ajouter au réseau 
            fields_value (list of str): La liste des noms des champs qui contient les valeur à ajouter
            field_rtss (str) Le champs des entitées contenant le RTSS 
            field_chainage_d (str): Le champs des entitées contenant le chainage de début 
            field_chainage_f (str): Le champs des entitées contenant le chainage de fin
            copy_elements (bool, optional): Conserver les éléments de la segmentation intersectée.
        """
        # Parourir toutes les entitées de la couche
        for feat in feature_iter:
            # Definir l'objet LRSRoute
            rtss_seg = self.get(feat[field_rtss])
            # Vérifier si l'objet LRSRoute est valide
            if rtss_seg is None: continue
            # Ajouter l'id du projet au module de référence linéraire du RTSS
            rtss_seg.add_values_from_feat(
                feat,
                fields=fields_value,
                field_chainage_d=field_chainage_d,
                field_chainage_f=field_chainage_f,
                **kwargs)

    def add_from_interpolation(
        self,
        layer:QgsVectorLayer,
        field_value=[],
        fields_route=[],
        step=10, 
        max_dist=20):
        """
        Permet d'ajouter des éléments au réseau à partir d'une couche.
        L'interpolation est fait en fonction du plus proche voisin. Une distance max peux être spécifier pour 
        limiter l'interpolation. De plus, le paramètre step permet de définir le pas de chainage pour calculer le voisin
        le plus proche.

        Args:
            - layer: Le QgsVectorLayer de la couche à interpoler
            - field_value: La liste des noms des champs de valeur de la couche
            - fields_route: Une liste de nom de champ dont le 5 première lettre sont le numéro de route à filtrer
            - step: La distance entre chaque point utilisé pour l'interpolation
            - max_dist: La distance maximal pour qu'un objet soit considéré sur la route 
        """
        # Localisation des vitesses
        spatial_index = QgsSpatialIndex()
        # Créer l'index des champs de valeur dans la couche
        field_value = [field_value] if not isinstance(field_value, list) and field_value is not None else field_value
        # Check if a route filter is neaded
        has_route_filter = len(fields_route) > 0
        # Index des QgsGeometry
        geom_index:dict[int, QgsGeometry] = {}
        # Index des attributs à ajouter
        feats_att:dict[int, dict] = {}
        # Index de valeurs de route à considérer
        route_lookup:dict[int, list] = {}
        route_possible = []
        # Parcourir les features de la couche
        for feat in layer.getFeatures():
            # Définir le ID pour la clé
            id = feat.id()
            # Remplir l'index des QgsGeometry
            geom_index[id] = feat.geometry()
            # Remplir l'index des attributs
            feats_att[id] = {field: feat[field] for field in field_value}
            # Remplir l'index des routes
            if has_route_filter:  
                routes = [feat[f][:5] for f in fields_route]
                route_lookup[id] = routes
                route_possible.extend(routes)
            # Ajouter le features
            spatial_index.addFeature(feat)

        # Pourcourir toutes les modules de référence linéraire des RTSS
        for lrs_rtss in self._reseau.values():
            new_lrs_rtss = LRSRoute(lrs_rtss.getRTSS(), lrs_rtss.chainageFin(), lrs_rtss.geometry())
            # Définir le numéro de la route 
            num_route = lrs_rtss.getRoute()
            if has_route_filter:
                # Vérifier si la route est dans la couche
                if not num_route in route_possible: continue
            last_atts = {}
            last_feat_id = None
            # Parcourir les chainages des RTSS
            for c in range(int(lrs_rtss.chainageDebut()), int(lrs_rtss.chainageFin()), step):
                # Géometrie du point le long du RTSS
                point_geom = lrs_rtss.geocoderPointFromChainage(c)
                # Valeurs d'ID et de distance par défault
                feat_id, min_dist = None, max_dist+1
                # Parcourir les ID des entitées à proximité
                for id in spatial_index.nearestNeighbor(point_geom.asPoint(), 5, maxDistance=max_dist):
                    # Check route numbers using cached lookup
                    if has_route_filter:
                        # Vérifier si le feature est pour la bonne route
                        if not num_route in route_lookup[id]: continue
                    # Calculer la vrai distances entre les deux geometry
                    distance = geom_index[id].distance(point_geom)
                    # Conserver la distances la plus petite 
                    if distance < min_dist: feat_id, min_dist = id, distance
                    # Arrêter la recherche si la distance est minimal 
                    if distance == 0: break
                # Arrêter si le features est le même que le précédant
                if last_feat_id == feat_id: continue
                last_feat_id = feat_id
                # Définir la valeur d'attribut
                atts = feats_att[feat_id] if feat_id else {}
                # Vérifier si la valeur de la segmentation au chainage courant est la même que la valeur la plus proche
                if last_atts == atts: continue
                # Sinon ajouter les valeurs 
                new_lrs_rtss.add_values(chainage_debut=c, copy_elements=False, **atts)
                last_atts = atts 
            lrs_rtss.merge(new_lrs_rtss)

    def add_values(self, rtss:RTSS, chainage_debut:Chainage=None, chainage_fin:Chainage=None, copy_elements=True, **kwargs):
        """
        Méthode qui permet d'ajouter des valeurs entre 2 chainage

        Args:
            rtss (RTSS): Le RTSS sur lequel ajouter les valeurs
            chainage_debut (Chainage): Le chainage de début qui corespond aux valeur. None => le chainage sera celui du RTSS
            chainage_fin (Chainage): Le chainage de fin qui corespond aux valeur. None => le chainage sera celui du RTSS
            copy_elements (bool): Conserver les éléments de la segmentation intersectée

            **kwargs:
            offset_d (float, optional): Le offset de début de l'élément. Defaults to 0.
            offset_f (float, optional): Le offset de fin de l'élément ou None représente une ligne parralèle. Defaults to None.
            intepolate_on_rtss (bool, optional): Indiquateur que le géocodage devrait se faire en suivant le RTSS. Defaults to True.
            Toutes les autres valeurs de l'élément à ajouter

        Returns (bool): True: L'élément avec les valeurs est ajouter False: L'élément n'a pas pu être ajouter
        """
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return False
        return lrs_rtss.add_values(chainage_debut=chainage_debut, chainage_fin=chainage_fin, copy_elements=copy_elements, **kwargs)

    def clear(self):
        """ Permet de supprimer l'index du réseau """
        self._reseau = {}

    def get(self, rtss:RTSS)->LRSRoute: 
        """
        Méthode qui permet de retourner le RTSS segmenter

        Args:
            - rtss (RTSS): Le numéro du RTSS 
        """
        return self._reseau.get(RTSS(rtss), None)

    def reseau(self): return self._reseau

    @overload
    def get_values(self, elem_attribut_name:str, rtss:RTSS, chainage:Chainage, chainage_f:Chainage=None) -> list:
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un RTSS et chainage donnée.

        Un chainage de fin peux aussi être spécifier pour retourner les valeurs entre 2 chainages

        Args:
            rtss (RTSS): Le RTSS pour lequel retourner les valeurs
            chainage (Chainage): Le chainage à vérifier 
            elem_attribut_name (str): Le nom de l'attribut
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        return ...

    @overload
    def get_values(self, elem_attribut_name:str, point_rtss:PointRTSS) -> list:
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un PointRTSS.

        Args:
            point_rtss (PointRTSS): La localisation sur le RTSS à utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return ...

    @overload
    def get_values(self, elem_attribut_name:str, line_rtss:LineRTSS) -> list:
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un LineRTSS.

        Args:
            line_rtss (LineRTSS): La localisation sur le RTSS à utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return ...

    @overload
    def get_values(self, elem_attribut_name:str, geom:QgsGeometry) -> list:
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un localisation avec une geometry.

        Args:
            geom (QgsGeometry): La geometry a utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return ...

    def get_values(self, elem_attribut_name:str, *args) -> list:
        """
        Méthode qui perment de retourner les valeurs d'un attibut pour les l'éléments à une localisation donnée.
        La localisation peut être un RTSS et chainage, un PointRTSS, un LineRTSS ou une QgsGeometry.
        """
        match args:
            case (PointRTSS() as point_rtss,): return self._get_values_from_point(elem_attribut_name, point_rtss)
            case (LineRTSS() as line_rtss,): return self._get_values_from_line(elem_attribut_name, line_rtss)
            case (QgsPointXY() as point_geom,): return self._get_values_from_point_geometry(elem_attribut_name, point_geom)
            case (QgsGeometry() as geom,):
                if geom.isMultipart(): raise TypeError("La géometrie ne peux pas être multipart")
                if geom.type() == QgsWkbTypes.PointGeometry: return self._get_values_from_point_geometry(elem_attribut_name, geom)
                elif geom.type() == QgsWkbTypes.LineGeometry: return self._get_values_from_line_geometry(elem_attribut_name, geom)
                else: raise TypeError("La géometrie doit être de type Point ou Line")
            case (RTSS() as rtss, Chainage() as chainage, *rest):
                chainage_f = rest[0] if len(rest) > 0 and isinstance(rest[0], Chainage) else None
                return self._get_values_from_chainage(elem_attribut_name, rtss, chainage, chainage_f=chainage_f)
            case _:
                try: 
                    chainage_f = Chainage(args[2]) if len(args) > 2 else None
                    return self._get_values_from_chainage(elem_attribut_name, RTSS(args[0]), Chainage(args[1]), chainage_f=chainage_f)
                except: raise TypeError(f"Unsupported signature: {tuple(type(a).__name__ for a in args)}")

    @overload
    def get_elements(self, rtss:RTSS, chainage:Chainage, chainage_f:Chainage=None) -> list:
        """
        Méthode qui perment de retourner la liste des éléments pour un RTSS et chainage donnée.

        Un chainage de fin peux aussi être spécifier pour retourner les valeurs entre 2 chainages

        Args:
            rtss (RTSS): Le RTSS pour lequel retourner les valeurs
            chainage (Chainage): Le chainage à vérifier
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        return ...

    @overload
    def get_elements(self, point_rtss:PointRTSS) -> list:
        """
        Méthode qui perment de retourner la liste des éléments pour un PointRTSS.

        Args:
            point_rtss (PointRTSS): La localisation sur le RTSS à utiliser
        """
        return ...

    @overload
    def get_elements(self, line_rtss:LineRTSS) -> list:
        """
        Méthode qui perment de retourner la liste des éléments pour un LineRTSS.

        Args:
            line_rtss (LineRTSS): La localisation sur le RTSS à utiliser
        """
        return ...

    @overload
    def get_elements(self, geom:QgsGeometry) -> list:
        """
        Méthode qui perment de retourner la liste des éléments pour une geometry.

        Args:
            geom (QgsGeometry): La geometry a utiliser
        """
        return ...

    def get_elements(self, *args) -> list:
        """
        Méthode qui perment de retourner la liste des éléments à une localisation donnée.
        La localisation peut être un RTSS et chainage, un PointRTSS, un LineRTSS ou une QgsGeometry.
        """
        match args:
            case (PointRTSS() as point_rtss,): return self._get_elements_from_point(point_rtss)
            case (LineRTSS() as line_rtss,): return self._get_elements_from_line(line_rtss)
            case (QgsPointXY() as point_geom,): return self._get_elements_from_point_geometry(point_geom)
            case (QgsGeometry() as geom,):
                if geom.isMultipart(): raise TypeError("La géometrie ne peux pas être multipart")
                if geom.type() == QgsWkbTypes.PointGeometry: return self._get_elements_from_point_geometry(geom)
                elif geom.type() == QgsWkbTypes.LineGeometry: return self._get_elements_from_line_geometry(geom)
                else: raise TypeError("La géometrie doit être de type Point ou Line")
            case (RTSS() as rtss, Chainage() as chainage, *rest):
                chainage_f = rest[0] if len(rest) > 0 and isinstance(rest[0], Chainage) else None
                return self._get_elements_from_chainage(rtss, chainage, chainage_f=chainage_f)
            case _:
                try: 
                    chainage_f = Chainage(args[2]) if len(args) > 2 else None
                    return self._get_elements_from_chainage(RTSS(args[0]), Chainage(args[1]), chainage_f=chainage_f)
                except: raise TypeError(f"Unsupported signature: {tuple(type(a).__name__ for a in args)}")

    @overload
    def get_divisions(self, rtss:RTSS, chainage:Chainage, chainage_f:Chainage=None) -> list[LRSDivision]:
        """
        Méthode qui perment de retourner les divisions pour un RTSS et chainage donnée.

        Un chainage de fin peux aussi être spécifier pour retourner les valeurs entre 2 chainages

        Args:
            rtss (RTSS): Le RTSS pour lequel retourner les valeurs
            chainage (Chainage): Le chainage à vérifier
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        return ...

    @overload
    def get_divisions(self, point_rtss:PointRTSS) -> list[LRSDivision]:
        """
        Méthode qui perment de retourner les divisions pour un PointRTSS.

        Args:
            point_rtss (PointRTSS): La localisation sur le RTSS à utiliser
        """
        return ...

    @overload
    def get_divisions(self, line_rtss:LineRTSS) -> list[LRSDivision]:
        """
        Méthode qui perment de retourner les divisions pour un LineRTSS.

        Args:
            line_rtss (LineRTSS): La localisation sur le RTSS à utiliser
        """
        return ...

    @overload
    def get_divisions(self, geom:QgsGeometry) -> list[LRSDivision]:
        """
        Méthode qui perment de retourner les divisions pour une geometry.

        Args:
            geom (QgsGeometry): La geometry a utiliser
        """
        return ...

    def get_divisions(self, *args) -> list[LRSDivision]:
        """
        Méthode qui perment de retourner la liste des divisions à une localisation donnée.
        La localisation peut être un RTSS et chainage, un PointRTSS, un LineRTSS ou une QgsGeometry.
        """
        match args:
            case (PointRTSS() as point_rtss,): return self._get_divisions_from_point(point_rtss)
            case (LineRTSS() as line_rtss,): return self._get_divisions_from_line(line_rtss)
            case (QgsPointXY() as point_geom,): return self._get_divisions_from_point_geometry(point_geom)
            case (QgsGeometry() as geom,):
                if geom.isMultipart(): raise TypeError("La géometrie ne peux pas être multipart")
                if geom.type() == QgsWkbTypes.PointGeometry: return self._get_divisions_from_point_geometry(geom)
                elif geom.type() == QgsWkbTypes.LineGeometry: return self._get_divisions_from_line_geometry(geom)
                else: raise TypeError("La géometrie doit être de type Point ou Line")
            case (RTSS() as rtss, Chainage() as chainage, *rest):
                chainage_f = rest[0] if len(rest) > 0 and isinstance(rest[0], Chainage) else None
                return self._get_divisions_from_chainage(rtss, chainage, chainage_f=chainage_f)
            case _:
                try: 
                    chainage_f = Chainage(args[2]) if len(args) > 2 else None
                    rtss, chainage = RTSS(args[0]), Chainage(args[1])
                except: raise TypeError(f"Unsupported signature: {tuple(type(a).__name__ for a in args)}")
                
                return self._get_divisions_from_chainage(RTSS(args[0]), Chainage(args[1]), chainage_f=chainage_f)

    def get_divisions_by_value(self, elem_attribut_name:str, value:Any, rtss:RTSS=None, chainage:Chainage=None, chainage_f:Chainage=None) -> list[LRSDivision]:
        """
        Méthode qui perment de retourner la liste des divisions qui correspondent à une valeur donnée.

        Args:
            elem_attribut_name (str): Le nom de l'attribut à vérifier
            value (Any): La valeur à rechercher
            rtss (RTSS, optional): Le RTSS pour restreindre la recherche. Defaults to None.
            chainage (Chainage, optional): Le chainage de début pour restreindre la recherche. Defaults to None.
            chainage_f (Chainage, optional): Le chainage de fin pour restreindre la recherche. Defaults to None.
        """
        if rtss is None: list_rtss = self._reseau.values()
        else: list_rtss = [self.get(rtss)]

        divisions = []
        for lrs_rtss in list_rtss:
            if lrs_rtss is None: continue
            c_min = chainage if chainage is not None else lrs_rtss.chainageDebut()
            c_max = chainage_f if chainage_f is not None else lrs_rtss.chainageFin()

            for division in lrs_rtss.get_divisions_by_value(elem_attribut_name, value):
                if division.getChainage() < c_min or division.getChainage() >= c_max: continue
                divisions.append(division)

        return divisions

    def divisions(self, rtss:RTSS):
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return None
        return lrs_rtss.get_divisions()

    def info(self, rtss:RTSS, chainage_d:Chainage=None, chainage_f:Chainage=None):
        """
        Méthode qui permet de renvoyer les informations d'un LRSRoute.

        Args:
            num_rtss (RTSS): Le RTSS du LRSRoute
            chainage_d (Chainage, optional): Spécifier un chainage de début pour restraindre l'information. Defaults to None.
            chainage_f (Chainage, optional): Spécifier un chainage de fin pour restraindre l'information. Defaults to None.
        """
        lrs_rtss = self.get(rtss)
        lrs_rtss.info(chainage_d=chainage_d, chainage_f=chainage_f)

    def is_empty(self):
        """ Permet de vérifier si le dictionnaire du réseau est vide """
        return self.reseau == {}

    def is_rtss_empty(self, rtss:RTSS):
        """ Permet de vérifier si le réseau est vide pour le RTSS """
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return None
        return lrs_rtss.is_empty()

    def nbr_rtss(self, empty:bool=False):
        """
        Permet de retourner le nombre de RTSS dans le réseau avec des divisions ou sans divisions. 
        empty = True => retourne le nombre de RTSS sans divisions
        empty = False => retourne le nombre de RTSS avec des divisions

        Args:
            empty (bool, optional): Indique si on veut le nombre de RTSS vide ou avec des divisions. Defaults to False.
        """
        return len([rtss for rtss in self._reseau.values() if rtss.is_empty() == empty])

    def set_reseau(self, reseau:Dict[RTSS, LRSRoute]):
        """
        Méthode qui permet d'ajouter tout les FeatRTSS au dictionnaire du réseau 

        Args:
            reseau (Dict[RTSS, LRSRoute]): Le réseau à créer
        """
        # Définir le réseau par défault
        self._reseau = reseau
        # Parcourir tout les RTSS du module de géocodage
        for feat_rtss in self.getListFeatRTSS():
            # Skip les FeatRTSS déjà dans le réseau
            if feat_rtss.getRTSS() in self._reseau: continue
            # Ajouter le FeatRTSS au réseau si il n'était pas présent
            self._reseau[feat_rtss.getRTSS()] = LRSRoute.from_feat_rtss(feat_rtss)
        
    def update_lrs_rtss(self, lrs_rtss:LRSRoute):
        """
        Méthode qui permet de modifier la LRSRoute d'un RTSS du réseau.

        Args:
            - lrs_rtss (LRSRoute): L'objet qui contient les divisions sur le RTSS
        """
        if lrs_rtss.getRTSS() in self._reseau: self._reseau[lrs_rtss.getRTSS()] = lrs_rtss
        
    def create_layer(self, layer_name:str, attributs:dict[str:QMetaType]={}):
        """
        Méthode qui permet de créer une couche mémoire avec les attributs du réseau segmenté.

        Args:
            layer_name (str): Le nom de la couche à créer 
            attributs (dict[str:QMetaType]): Un dictionnaire des attributs à ajouter. Defaults to {} (toute les attributs).

        Returns (QgsVectorLayer): La couche mémoire avec les attributs du réseau segmenté
        """
        # Create memory layer
        layer = QgsVectorLayer(f"LineString?crs={self.getCrs().authid()}", layer_name, "memory")
        
        # Identifier tous les attributs utilisés si aucun attribut n'est spécifié
        if attributs == {}:
            # Parcourir toutes les LRSRoute du réseau
            for lrs_rtss in self._reseau.values():
                # Parcourir toutes les Divisions du LRSRoute
                for division in lrs_rtss.get_divisions():
                    # Parcourir toutes les Elements du SegmentationPoint
                    for element in division.elements():
                        # Parcourir toutes les attributs de l'Element
                        for key, val in element.attributs().items():
                            if key not in attributs:
                                if isinstance(val, float): type_field = QMetaType.Type.Double
                                elif isinstance(val, int): type_field = QMetaType.Type.Int
                                else: type_field = QMetaType.Type.QString
                                attributs[key] = type_field
        
        # Définir les champs par défault de la couche
        fields = [
            QgsField("RTSS", QMetaType.Type.QString),
            QgsField("Chainage_debut", QMetaType.Type.Int),
            QgsField("Chainage_fin", QMetaType.Type.Int)]
        # Ajouter les champs des attributs 
        for name, type_ in attributs.items(): fields.append(QgsField(name, type_))
        # Ajouter les champs dans la couche 
        layer.dataProvider().addAttributes(fields)
        # Actualiser la couche avec les champs ajoutés
        layer.updateFields()

        # Définir la liste des features à ajouter dans la couche
        feats = []
        # Créer et ajouter toutes les features de chaque LRSRoute
        for lrs_rtss in self._reseau.values(): feats.extend(lrs_rtss.create_features(layer))
        
        # Ajouter les features dans la couche
        layer.dataProvider().addFeatures(feats)
        # Retourner la couche
        return layer

    # ================= Utilitaires =================
    def _get_values_from_chainage(self, elem_attribut_name:str, rtss:RTSS, chainage:Chainage, chainage_f:Chainage=None):
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un RTSS et chainage donnée.

        Un chainage de fin peux aussi être spécifier pour retourner les valeurs entre 2 chainages

        Args:
            rtss (RTSS): Le RTSS pour lequel retourner les valeurs
            chainage (Chainage): Le chainage à vérifier 
            elem_attribut_name (str): Le nom de l'attribut
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return None
        return lrs_rtss.get_values(chainage=chainage, elem_attribut_name=elem_attribut_name, chainage_f=chainage_f)

    def _get_values_from_point(self, elem_attribut_name:str, point_rtss:PointRTSS):
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un PointRTSS.

        Args:
            point_rtss (PointRTSS): La localisation sur le RTSS à utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return self._get_values_from_chainage(elem_attribut_name, point_rtss.getRTSS(), point_rtss.getChainage())

    def _get_values_from_line(self, elem_attribut_name:str, line_rtss:LineRTSS):
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un LineRTSS.

        Args:
            line_rtss (LineRTSS): La localisation sur le RTSS à utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return self._get_values_from_chainage(elem_attribut_name, line_rtss.getRTSS(), line_rtss.startChainage(), line_rtss.endChainage())
    
    def _get_values_from_point_geometry(self, elem_attribut_name:str, point_geom:QgsGeometry):
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un localisation ponctuel.

        Args:
            point_geom (QgsGeometry/QgsPointXY): La localisation ponctuelle à utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return self._get_values_from_point(elem_attribut_name, self.geocoderPointOnRTSS(point_geom))

    def _get_values_from_line_geometry(self, elem_attribut_name:str, line_geom:QgsGeometry):
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour un localisation linéaire.

        Args:
            line_geom (QgsGeometry): La localisation linéaire à utiliser
            elem_attribut_name (str): Le nom de l'attribut
        """
        return self._get_values_from_line(elem_attribut_name, self.geocoderInverseLineByExtremities(line_geom))

    def _get_elements_from_chainage(self, rtss:RTSS, chainage:Chainage, chainage_f:Chainage=None):
        """
        Méthode qui perment de retourner les éléments d'un RTSS pour un chainage donné.

        Un chainage de fin peux aussi être spécifier pour retourner les éléments entre 2 chainages

        Args:
            rtss (RTSS): Le RTSS pour lequel retourner les éléments
            chainage (Chainage): Le chainage à vérifier
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return None
        return lrs_rtss.elements(chainage=chainage, chainage_f=chainage_f)

    def _get_elements_from_point(self, point_rtss:PointRTSS):
        """
        Méthode qui perment de retourner les éléments pour un chainage donné.

        Args:
            point_rtss (PointRTSS): La localisation sur le RTSS à utiliser
        """
        return self._get_elements_from_chainage(point_rtss.getRTSS(), point_rtss.getChainage())

    def _get_elements_from_line(self, line_rtss:LineRTSS):
        """
        Méthode qui perment de retourner les éléments pour un chainage donné.

        Args:
            line_rtss (LineRTSS): La localisation sur le RTSS à utiliser
        """
        return self._get_elements_from_chainage(line_rtss.getRTSS(), line_rtss.startChainage(), line_rtss.endChainage())
    
    def _get_elements_from_point_geometry(self, point_geom:QgsGeometry):
        """
        Méthode qui perment de retourner les éléments pour un localisation ponctuel.

        Args:
            point_geom (QgsGeometry/QgsPointXY): La localisation ponctuelle à utiliser
        """
        return self._get_elements_from_point(self.geocoderPointOnRTSS(point_geom))

    def _get_elements_from_line_geometry(self, line_geom:QgsGeometry):
        """
        Méthode qui perment de retourner les éléments pour un localisation linéaire.

        Args:
            line_geom (QgsGeometry): La localisation linéaire à utiliser
        """
        return self._get_elements_from_line(self.geocoderInverseLineByExtremities(line_geom))

    def _get_divisions_from_chainage(self, rtss:RTSS, chainage:Chainage, chainage_f:Chainage=None):
        """
        Méthode qui perment de retourner les éléments d'un RTSS pour un chainage donné.

        Un chainage de fin peux aussi être spécifier pour retourner les éléments entre 2 chainages

        Args:
            rtss (RTSS): Le RTSS pour lequel retourner les éléments
            chainage (Chainage): Le chainage à vérifier
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        # Aller chercher le RTSS segmenter 
        lrs_rtss = self.get(rtss)
        # Vérifier que le RTSS est bien dans le réseau
        if lrs_rtss is None: return None
        if chainage_f is None: return lrs_rtss.get(chainage)
        else: return lrs_rtss.get_divisions(chainage, chainage_f) 

    def _get_divisions_from_point(self, point_rtss:PointRTSS):
        """
        Méthode qui perment de retourner les éléments pour un chainage donné.

        Args:
            point_rtss (PointRTSS): La localisation sur le RTSS à utiliser
        """
        return self._get_divisions_from_chainage(point_rtss.getRTSS(), point_rtss.getChainage())

    def _get_divisions_from_line(self, line_rtss:LineRTSS):
        """
        Méthode qui perment de retourner les éléments pour un chainage donné.

        Args:
            line_rtss (LineRTSS): La localisation sur le RTSS à utiliser
        """
        return self._get_divisions_from_chainage(line_rtss.getRTSS(), line_rtss.startChainage(), line_rtss.endChainage())
    
    def _get_divisions_from_point_geometry(self, point_geom:QgsGeometry):
        """
        Méthode qui perment de retourner les éléments pour un localisation ponctuel.

        Args:
            point_geom (QgsGeometry/QgsPointXY): La localisation ponctuelle à utiliser
        """
        return self._get_divisions_from_point(self.geocoderPointOnRTSS(point_geom))

    def _get_divisions_from_line_geometry(self, line_geom:QgsGeometry):
        """
        Méthode qui perment de retourner les éléments pour un localisation linéaire.

        Args:
            line_geom (QgsGeometry): La localisation linéaire à utiliser
        """
        return self._get_divisions_from_line(self.geocoderInverseLineByExtremities(line_geom))