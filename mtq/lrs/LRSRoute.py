# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Any, Dict, Union
import bisect
import copy
from typing import Union, Dict

# Importer les objects du module core de QGIS 
from qgis.core import QgsGeometry, QgsFeature, QgsVectorLayer, QgsVectorLayerUtils

from ..geomapping.FeatRTSS import FeatRTSS
from ..geomapping.Chainage import Chainage
from ..geomapping.RTSS import RTSS

from .LRSDivision import LRSDivision
from .LRSElement import LRSElement

class LRSRoute(FeatRTSS):
    """ Représente un objet FeatRTSS sur lequel il y a une segmentation linéaire. """

    __slots__ = FeatRTSS.__slots__ + ("_divisions", "_keep_offset")
    
    def __init__(self,
                 num_rtss:RTSS,
                 chainage_f:Chainage,
                 geometry:QgsGeometry=QgsGeometry(),
                 divisions:list[LRSDivision]=[], 
                 keep_offset=False,
                 **kwargs):
        # Dictionnaire des segmentations sur le RTSS. La clé est la valeur du chainage et la 
        self._divisions:Dict[Chainage, LRSDivision] = {}

        super().__init__(num_rtss, chainage_f, geometry, **kwargs)

        # Ajouter les segmentations existantes
        self.add_divisions(divisions)
        self.keep_offset = keep_offset

    @classmethod
    def from_feat_rtss(cls, feat_rtss:FeatRTSS, list_segmentation_points:list[LRSDivision]=[]):
        """ Construire un objet LRSRoute à partir d'un objet FeatRTSS """
        return cls(feat_rtss.getRTSS(), feat_rtss.chainageFin(), feat_rtss.geometry(), list_segmentation_points)
    
    @classmethod
    def from_geometry(cls, id, geometry:QgsGeometry, list_segmentation_points:list[LRSDivision]=[]):
        """
        Construire un objet LRSRoute à partir d'une geometry linéaire.

        Args:
            - id (str/int): Un identifiant qui prendra la place du RTSS (pas nécéssairement un RTSS) Ex: 1 => 00000000000001
            - geometry (QgsGeometry): La géométrie linéaire à utiliser 
            - list_segmentation_points (list): Liste des points de segmentation à ajouter
        """
        return cls(str(id).zfill(14), 0, geometry.length(), list_segmentation_points=list_segmentation_points)

    def __str__(self): return f"{super().__str__()}: {len(self)} divisions"

    def __repr__(self): return f"LRSRoute {self.__str__()}"
    
    def __iter__ (self): return sorted(list(self._divisions.values()), key=lambda p: p.getChainage()).__iter__()

    def __getitem__(self, index): return self._divisions[Chainage(index)]

    def __contains__(self, key): return Chainage(key) in self._divisions

    def __len__(self): return len(self._divisions)

    def __deepcopy__(self, memo):
        new_obj = self.__class__.__new__(self.__class__)

        # Add the new object to the memo dictionary to avoid infinite recursion
        memo[id(self)] = new_obj

        # Deep copy all the attributes
        for slot in self.__slots__:
            v = getattr(self, slot)
            # Use the copy method for QgsGeometry objects
            if isinstance(v, QgsGeometry): setattr(new_obj, slot, QgsGeometry(v))
            else: setattr(new_obj, slot, copy.deepcopy(v, memo))

        return new_obj

    def add_element(self, element:LRSElement, chainage_debut:Chainage=None, chainage_fin:Chainage=None, copy_elements=True):
        """
        Méthode qui permet d'ajouter un élément sur le RTSS
        
        Args:
            - element (LRSElement): Élement à ajouter
            - chainage_debut (Chainage): Chainage de début de l'élément. None => le chainage sera celui du RTSS
            - chainage_fin (Chainage): Chainage de fin de l'élément. None => le chainage sera celui du RTSS
            - copy_elements (bool): Conserver les éléments de la segmentation intersectée
        """
        # Ajouter un point de segmentation au chainage de début s'il y en a pas déjà une
        try: 
            if chainage_debut is None: chainage_debut = self.chainageDebut()
            chainage_debut = self.getChainageOnRTSS(chainage_debut)
            if not self.chainage_exists(chainage_debut): self.add_division_from_chainage(chainage_debut, copy_elements=copy_elements)
        except Exception as e: raise Exception(
            f"Impossible d'ajouter l'élément {element} au chainage {chainage_debut} sur le RTSS {self.getRTSS()}: {e}")
        # Ajouter un point de segmentation au chainage de fin s'il y en a pas déjà une
        try: 
            if chainage_fin is None: chainage_fin = self.chainageFin()
            chainage_fin = self.getChainageOnRTSS(chainage_fin)
            if not self.chainage_exists(chainage_fin): self.add_division_from_chainage(chainage_fin, copy_elements=copy_elements)
        except Exception as e: raise Exception(
            f"Impossible d'ajouter l'élément {element} au chainage {chainage_fin} sur le RTSS {self.getRTSS()}: {e}")
        # Ajouter l'élément pour toutes les points de segmentations sur le RTSS
        for chainage in self.chainages(start=chainage_debut, end=chainage_fin): 
            self._divisions[chainage].add_element(element)

    def add_end(self, chainage:Chainage):
        """ Méthode qui permet d'ajouter une point de segmentation qui représente une fin d'information. """
        self.add_division_from_chainage(chainage, elements=[], copy_elements=False)

    def add_division(self, division:LRSDivision, copy_elements=False):
        """
        Méthode qui permet d'ajouter un point de segmentation sur le RTSS
        
        Args:
            - division (LRSDivision): La division à ajouter
            - copy_elements (bool): Conserver les éléments de la segmentation intersectée
        """
        # Vérifier que l'objet est bien un LRSDivision
        if not isinstance(division, LRSDivision):
            raise TypeError(f"Le point de segmentation doit être un objet LRSDivision, pas {type(division)}")
        # Vérifier que le point de segmentation est sur le même RTSS que le LRSRoute
        if self.getRTSS() != division.getRTSS(): 
            raise Exception(f"La {division.__repr__()} n'est pas sur le RTSS {self.value()}")
        # Vérifier que le chainage du point est sur le RTSS 
        if not self.isChainageOnRTSS(division.getChainage()):
            raise Exception(f"Le chainage de la {division.__repr__()} n'est pas sur le RTSS {self.value()}")
        # Vérifier que le chainage est unique
        if self.chainage_exists(division.getChainage()):
            raise Exception(f"La {division.__repr__()} est déjà sur le RTSS {self.value()}")
        
        # Ajouter la segmentation au RTSS
        self._divisions[division.getChainage()] = division
        next_division_chainage = self.next_chainage(division, check_end=False)
        # Définir la segmentation précédant 
        previous_division = self.previous(division)

        if copy_elements:
            # Copier les éléments de la segmentation précédante
            if previous_division: division.set_elements(copy.deepcopy(previous_division.elements()))
            self.update_offset(division, division.getChainage(), previous_division.getChainage(), next_division_chainage)

        self.update_offset(previous_division, division.getChainage(), previous_division.getChainage(), next_division_chainage)

        #self.update_offsets(division, update_current=copy_elements)

        return division
    
    def add_division_from_chainage(self, chainage:Chainage, elements:list[LRSElement]=[], copy_elements=False, **kwargs):
        """ Méthode qui permet d'ajouter un point de segmentation sur le RTSS à partir d'un chainage. """
        new_division = self.create_division(chainage, elements=elements, **kwargs)
        return self.add_division(new_division, copy_elements=copy_elements)

    def add_divisions(self, list_divisions):
        """
        Méthode qui permet d'ajouter plusieurs divisions sur le RTSS
        
        Args:
            - list_divisions (list): Liste de LRSDivision
        """
        for point in list_divisions: self.add_division(point)

    def add_divisions_from_chainage(self, list_chainage:list[Chainage]):
        """
        Méthode qui permet d'ajouter plusieurs points de segmentation sur le RTSS à partir
        d'une list de chainage.
        
        Args:
            - list_chainage (list): Liste de chainages
        """
        for chainage in list_chainage: self.add_division_from_chainage(chainage)

    def add_values(self, chainage_debut:Chainage=None, chainage_fin:Chainage=None, copy_elements=True, **kwargs):
        """
        Méthode qui permet d'ajouter des valeurs entre 2 chainage

        Args:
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
        elem = LRSElement(**kwargs)
        self.add_element(elem, chainage_debut, chainage_fin, copy_elements=copy_elements)
        return True
    
    def add_values_from_feat(
            self,
            feat:QgsFeature,
            fields:list[str],
            field_chainage_d:str=None,
            field_chainage_f:str=None,
            field_offset_d:str=None,
            field_offset_f:str=None,
            copy_elements=True,
            **kwargs):
        """
        Méthode qui permet d'ajouter des valeurs à partir d'un entité

        Args:
            feat (QgsFeature): L'entitée à ajouter
            fields (list[str]): Liste des champs des valeurs de l'entité
            field_chainage_d (str, optional): Nom du champs qui contients le chainage de début. Defaults to None.
            field_chainage_f (str, optional): Nom du champs qui contients le chainage de fin. Defaults to None.
            field_offset_d (str, optional): Nom du champs qui contients le offset de début. Defaults to None.
            field_offset_f (str, optional): Nom du champs qui contients le offset de fin. Defaults to None.
            copy_elements (bool, optional): Conserver les éléments des segmentations intersectées. Defaults to True.

            **kwargs:
            offset_d (float, optional): Le offset de début de l'élément. Defaults to 0.
            offset_f (float, optional): Le offset de fin de l'élément ou None représente une ligne parralèle. Defaults to None.
            intepolate_on_rtss (bool, optional): Indiquateur que le géocodage devrait se faire en suivant le RTSS. Defaults to True.
            Toutes les autres valeurs de l'élément à ajouter

        Returns (bool): True: L'élément avec les valeurs est ajouter False: L'élément n'a pas pu être ajouter
        """
        
        has_chainage_d = "chainage_debut" in kwargs or field_chainage_d is not None
        has_chainage_f = "chainage_fin" in kwargs or field_chainage_f is not None
        has_offset_d = "offset_d" in kwargs or field_offset_d is not None
        has_offset_f = "offset_f" in kwargs or field_offset_f is not None
        
        if not all([has_chainage_d, has_chainage_f, has_offset_d, has_offset_f]):
            line_rtss = self.geocoderInverseLine(feat.geometry())
            if not has_chainage_d: cd = line_rtss.startChainage()
            if not has_chainage_f: cf = line_rtss.endChainage()
            if not has_offset_d: od = line_rtss.startOffset()
            if not has_offset_f: of = line_rtss.endOffset()

        def getValue(arg, field):
            # Vérifier si l'argument est dans le dictionnaire
            if arg in kwargs: 
                # Garder la valeur de l'argument
                val = kwargs[arg]
                # Retirer la valeur du dictionnaire
                kwargs.pop(arg)
                # Retourner la valeur
                return val
            # Sinon retourner la valeur à partir du feature.
            else: return feat[field]
        
        if has_chainage_d: cd = getValue("chainage_debut", field_chainage_d)
        if has_chainage_f: cf = getValue("chainage_fin", field_chainage_f)
        if has_offset_d: od = getValue("offset_d", field_offset_d)
        if has_offset_f: of = getValue("offset_f", field_offset_f)

        return self.add_values(
            chainage_debut=cd,
            chainage_fin=cf,
            copy_elements=copy_elements,
            offset_d=od,
            offset_f=of,
            **{field:feat[field] for field in fields},
            **kwargs)            

    def chainage_exists(self, chainage): 
        """ Méthode qui permet de vérifier si le chainage est unique dans le RTSS """
        return Chainage(chainage) in self.divisions()
    
    def create_features(self, layer:QgsVectorLayer) -> list[QgsFeature]:
        """
        Crée une liste d'entités linéaires (QgsFeature) correspondant aux segments du RTSS.
 
        Pour chaque point de segmentation (sauf le dernier) possédant des éléments,
        la géométrie de la ligne est générée à l'aide de la méthode geocoderElement.
        Les attributs sont automatiquement ajoutés sans avoir à être explicitement listés,
        et les attributs à None sont ignorés.
 
        Args:
            layer (QgsVectorLayer): La couche vectorielle dans laquelle les entités seront créées.

        Returns:
            list[QgsFeature]: Liste des entités linéaires créées.
        """
        # Définir la liste des features à créer 
        features = []
        # Définir le dictionnaire des attributs de la couche
        dict_attrs = {i:field.name() for i, field in enumerate(layer.fields())}
        # Créer les entités avec uniquement les champs utilisés
        for division in self.get_divisions():
            # Skip si la division est une fin
            if division.is_end(): continue

            # Définir le chainage suivant pour la ligne 
            next_chainage = self.next_chainage(division)
            if next_chainage is None: continue

            # Parcourir toutes les LRSElement du SementationPoint
            for element in division.elements():
                # Géocoder la géométrie de l'élément
                geom = self.geocoder_element(division, element, interpolate_on_rtss=True)
                # Dictinaires de attributs du features à créer
                atts = {}
                # Parcourir les champs de la couche 
                for idx, name in dict_attrs.items():
                    # Vérifier si l'élément possède une valeur pour le champ
                    value = element.get(name)
                    # Ajouter la valeur de l'élément seulement si elle est non-nulles
                    if value is not None: atts[idx] = value
                # Définir l'attribut du RTSS
                atts[0] = self.getRTSS().valueFormater()
                # Définir l'attribut du Chainage de début
                atts[1] = division.getChainage().value(precision=0)
                # Définir l'attribut du Chainage de fin
                atts[2] = next_chainage.value(precision=0)
                # Créer et ajouter le feature à la liste
                features.append(QgsVectorLayerUtils.createFeature(layer, geom, atts))
        # Retourner la liste des feautures
        return features

    def create_division(self, chainage, elements:list[LRSElement]=[], **kwargs):
        """
        Méthode qui permet de créer un objet LRSDivision associer au RTSS.
        Le chainage est assuré d'être sur le RTSS
        """
        return LRSDivision(
            rtss=self.getRTSS(),
            chainage=self.getChainageOnRTSS(chainage),
            elements=elements,
            **kwargs)

    def divisions(self): return self._divisions

    def info(self, chainage_d:Chainage=None, chainage_f:Chainage=None):
        """ Méthode qui permet de print dans la consoles les informations du LRSRoute """
        print(self.__str__())
        for division in self.get_divisions(chainage_d=chainage_d, chainage_f=chainage_f):
            if division.is_end(): continue
            print(f"{division.getChainage().formaterChainage()} -> {self.next_chainage(division).formaterChainage()} ({self.division_length(division)} m)")
            division.info_attributs()
            division.info_elements()
            print()

    def geocoder_element(self, division:LRSDivision, elem:LRSElement, interpolate_on_rtss=True):
        """
        Permet de géocoder une element linéaire d'une segmentation
        
        Args:
            - division (LRSDivision): La division contenant l'élément à géocoder
            - elem (LRSElement): L'élément à géocoder
            - interpolate_on_rtss (bool): Interpoler la trace du RTSS entre les points
        """
        return self.geocoderLineFromChainage(
            chainages=[division.getChainage(), self.next_chainage(division)],
            offsets=[elem.offset_debut, elem.offset_fin],
            interpolate_on_rtss=interpolate_on_rtss)

    def geocoder_division(self, division:LRSDivision):
        """ Permet de géocoder le point de segmentation sur le RTSS """
        division = self.get(division)
        if division is None: raise Exception(f"La division n'existe pas sur le RTSS {self.getRTSS()}")
        return self.geocoderPoint(division)

    def getClosestSegmentation(self, chainage, dist_max=-1):
        """
        Méthode qui permet de retourner le point de segmentation le plus proche du chainage.
        Le point de segmentation n'est pas nécéssairement la segmentation au chainage, mais 
        seulement le point le plus proche.
        
        Args:
            - chainage (str/real): Chainage à vérifier
            - dist_max (int): Distance maximun de la segmentation la plus proche
        """
        # Retourner None pour des segmentations vide
        if self.isEmpty(): return None
        # Dernière segmentation la plus proche et sa distance
        last_point, last_dist = None, 100000000
        # Définir s'il faut parcourir les points de segmentation dans le sense inverse
        nbr_point = len(self)
        if nbr_point > 10: reverse = chainage > list(self.__iter__())[int(nbr_point/2)].getChainage()
        else: reverse = False
        # Parcourir les points de segmentation
        for point_segmentation in self.getSegmentations(reverse=reverse):
            # Calculer la distance du point avec le chainage chercher
            dist = abs(point_segmentation.getChainage() - chainage)
            # Arrêter la boucle quand la distance entre les deux devient plus grande
            if dist > last_dist: break
            # Conserver la dernière segmentation la plus proche et sa distance
            last_point, last_dist = point_segmentation, dist
        # Retourner rien si une distance max est défini et le point le plus proche est plus loin que la distance
        if last_dist > dist_max and dist_max != -1: return None
        return last_point

    def elements(self, chainage:Chainage, chainage_f:Chainage=None)->list[LRSElement]:
        """ Permet de retourner la liste des éléments présent au chainage. """
        if chainage_f is None:
            division = self.get(chainage)
            if division is None: return []
            return division.elements()
        else:
            elements = []
            for division in self.get_divisions(chainage_d=chainage, chainage_f=chainage_f):
                elements.extend(division.elements())
            return elements

    def chainages(self, start=None, end=None):
        """
        Méthode qui permet de retourner une liste de toutes les chainages des segmentations 
        entre un chainage de début et fin. Le début est inclus et le fin n'est pas inclus.
        
        Args:
            - start (str/real): Le chainage de début de la recherche
            - end (str/real): Le chainage de fin de la recherche qui n'est pas inclus
        """
        # Retourner la liste de toutes les chainages des segmentations du RTSS si aucun début ou fin n'est défini
        if start is None and end is None: return sorted(list(self.divisions().keys()))
        # Définir le chainage de début comme le début du RTSS s'il n'était pas défini
        if start is None: start, end = self.chainageDebut(), Chainage(end)
        # Définir le chainage de fin comme la fin du RTSS s'il n'était pas défini
        elif end is None: start, end = Chainage(start), self.chainageFin()
        else: start, end = Chainage(start), Chainage(end)
        # Retourner toutes les chainages entres le début et la fin des chainage
        return sorted([chainage for chainage in self.divisions().keys() if chainage >= start and chainage < end])
    
    def next(self, division:LRSDivision, check_end=False):
        """
        Méthode qui permet de retourner le prochain Segmentation d'un autre LRSDivision sur le RTSS.
        
        Args:
            - division(LRSDivision): La segmentation à analyser
            - check_end (bool): Considérer les points de segmentation vide
        """ 
        # Retourner le point de segmentation si il n'a aucun éléments (il est un fin)
        if division.is_empty() and check_end: return division
        # Définir la liste des chainages
        list_chainages = self.chainages()
        # Définir la position du chainage suivant sur la liste des chainages
        pos = list_chainages.index(division.getChainage()) + 1
        # Retourner None si la segmentation est la dernier de la liste
        if pos == len(list_chainages): return division
        # Retrouner la segmentation suivant
        return self.divisions().get(list_chainages[pos], division)
        
    def next_chainage(self, division:LRSDivision, check_end=False):
        """
        Méthode qui permet de retourner le prochain chainage d'un LRSDivision sur le RTSS.
        
        Args:
            - division(LRSDivision): La segmentation à analyser
            - check_end (bool): Considérer les points de segmentation vide
        """ 
        next_division = self.next(division, check_end=check_end)
        if next_division == division: return None
        return next_division.getChainage() 
    
    def previous(self, division:LRSDivision, check_end=False):
        """
        Méthode qui permet de retourner la segmentation précédant sur le RTSS 
        d'un LRSDivision.
        
        Args:
            - division(LRSDivision): La segmentation à analyser
            - check_end (bool): Considérer les points de segmentation vide
        """ 
        # Définir la liste des chainages
        list_chainages = self.chainages()
        # Définir la position du chainage précédant sur la liste des chainages
        pos = list_chainages.index(division.getChainage()) - 1
        # Retourner None si la segmentation est la dernier de la liste
        if pos == -1: return division
        # Définir la segmentation précédant
        previous_division = self.divisions().get(list_chainages[pos], division)
        # Retourner le point de segmentation en entré si le précédant n'a pas d'éléments
        if previous_division.is_empty() and check_end: return division
        # Sinon retourner le point de segmentation précédant
        else: return previous_division
    
    def previous_chainage(self, division:LRSDivision, check_end=False):
        """
         Méthode qui permet de retourner le chainage d'un LRSDivision précédant d'un 
         autre LRSDivision sur le RTSS.
        
        Args:
            - segmentation_point(LRSDivision): La segmentation à analyser
            - check_end (bool): Considérer les points de segmentation vide
        """ 
        previous_segmentation = self.previous(division, check_end=check_end)
        if previous_segmentation == division: return None
        return previous_segmentation.getChainage()
    
    def get(self, value:Union[LRSDivision, Chainage]):
        """
        Méthode qui permet de retourner la division du RTSS a partir d'un chainage
        
        Args:
            - value (LRSDivision, Chainage): La valeur à rechercher
        """
        if isinstance(value, LRSDivision): 
            try: return self._divisions[value.getChainage()]
            except Exception: raise Exception(f"La division ({value}) n'exite pas sur le RTSS {self.getRTSS()}")
        chainage = self.getChainageOnRTSS(value)
        # Retourner le point de segmentation exact seulement
        if chainage in self.divisions(): division = self._divisions[chainage]
        # Retourner le point de segmentation d'un element
        else:
            # Définir la listes des chainages sur le RTSS
            chainages = self.chainages()
            # Trouver l'index du point de segmentation au chainage avant ou égale 
            index = bisect.bisect_right(chainages, chainage)
            # Vérifier si l'index est valide
            if index <= 0 or index == len(chainages): return None
            # Retourner le point de segmentation à l'index
            division = self._divisions[chainages[index - 1]]
            # Retourner None si le point de segmentation avant est une fin
            if division.is_end(): return None
        
        return division
    
    def get_divisions(self, chainage_d:Chainage=None, chainage_f:Chainage=None, reverse=False):
        """ Permet de retourner un iterateur sur les points de segmentations """
        # Liste completes des points de segmentation si aucun chainage n'est spécifié
        if chainage_d is None and chainage_f is None: list_points = list(self.__iter__())
        else:
            # Liste des points de segmentation à retourner 
            list_points = []
            # Aller chercher un point de segmentation au chainage de début
            first_pt = self.get(chainage_d)
            # Vérifier si on point de segmentation à été trouvé
            if not first_pt is None: 
                # Ajouter le point de segmentation s'il n'est pas une fin
                if not first_pt.is_end(): list_points.append(first_pt)
            # Parcourir les chainages des points de segmentation présent entre les 2 chainage
            for chainage in self.chainages(start=chainage_d, end=chainage_f):
                # Aller chercher un point de segmentation au chainage
                pt = self.get(chainage)
                # Ajouter le point de segmentation s'il n'est pas une fin et qu'il n'est pas déjà dans la liste
                if pt not in list_points and not pt.is_end(): list_points.append(pt)
        
        # Inverser la ligne si indiqué en paramêtre
        if reverse: list_points.reverse()
        # Retourner l'itérateur des points de segmentation
        return list_points.__iter__()

    def get_divisions_by_attribute(self, attribut:str, value:Any):
        """ Méthode qui permet de retourner la liste des points de segmentation avec une valeur d'attribut """
        return [div for div in self.get_divisions() if div.get(attribut, None) == value]

    def get_divisions_by_value(self, attribut:str, value:Any):
        """ Méthode qui permet de retourner la liste des points de segmentation avec une valeur d'attribut """
        return [div for div in self.get_divisions() if value in div.values(attribut)]

    def get_all_values(self, elem_attribut_name):
        """ Permet de retourner toutes les valeurs d'une element sur le RTSS """
        return self.get_values(self.chainageDebut(), elem_attribut_name, self.chainageFin())

    def get_values(self, chainage:Chainage, elem_attribut_name:str, chainage_f:Chainage=None):
        """
        Méthode qui perment de retourner la valeur d'un attibut des l'éléments
        pour le chainage donnée.
        
        Un chainage de fin peux aussi être spécifier pour retourner les valeurs entre 2 chainages.

        Args:
            chainage (Chainage): Le chainage à vérifier 
            elem_attribut_name (str): Le nom de l'attribut
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        # Définir le point de segmentation
        if chainage_f is None: points = [self.get(chainage)]
        else: points = self.get_divisions(chainage_d=chainage, chainage_f=chainage_f)
        values = []
        # Étendre la liste des valeurs avec les valeurs des éléments du point de segmentation
        for pt in points: 
            if pt is None: continue
            values.extend(pt.values(elem_attribut_name))

        # Retourner la valeur de l'élément
        return values

    def get_unique_values(self, chainage:Chainage, elem_attribut_name:str, chainage_f:Chainage=None):
        """
        Méthode qui perment de retourner la valeur d'un attibut unique de l'élément
        pour le chainage donnée.

        Args:
            chainage (Chainage): Le chainage à vérifier 
            elem_attribut_name (str): Le nom de l'attribut unique 
            chainage_f (Chainage): Spécifier un chainage de fin
        """
        # Retourner la valeur de l'élément
        return list(set(self.get_values(chainage, elem_attribut_name, chainage_f)))
    
    def get_first_value(self, chainage:Chainage, elem_attribut_name:str):
        """
        Méthode qui perment de retourner la première valeur d'un attibut de l'élément
        pour le chainage donnée.

        Args:
            chainage (Chainage): Le chainage à vérifier 
            elem_attribut_name (str): Le nom de l'attribut 
        """
        values = self.get_values(chainage, elem_attribut_name)
        return values[0] if values else None

    def has_next_division(self, division:LRSDivision, check_end=True):
        """ Méthode qui permet de verifier si une segmentation à une segmentation suivant sur le RTSS """ 
        return division != self.next(division, check_end=check_end)
     
    def has_previous_division(self, division:LRSDivision, check_end=True):
        """ Méthode qui permet de verifier si une segmentation à une segmentation précédant sur le RTSS """
        return division != self.previous(division, check_end=check_end)
    
    def is_empty(self):
        """ Méthode qui permet de vérifier si la segmentation du RTSS est vide """
        return self._divisions == {}

    def isolate_value(self, elem_attribut_name:str):
        """
        Permet de créer un nouveau LRSRoute qui considère seulment une seule valeur valeurs

        Args:
            elem_attribut_name (str): La valeurs à isoler dans le nouveau LRSRoute

        Return (LRSRoute): Un objet LRSRoute segmenter uniquement selon la valeur
        """
        new_lrs_rtss = LRSRoute.from_feat_rtss(self)
        last_value = None
        for division in self.get_divisions():
            value = division.values(elem_attribut_name)
            if last_value != value:
                new_lrs_rtss.add_values(division.getChainage(), elem_attribut_name=value, copy_elements=False)
                last_value = value

        return new_lrs_rtss

    def merge(self, lrs_route:LRSRoute):
        """
        Méthode qui permet d'ajouter les elements d'un autre LRSRoute au 
        LRSRoute courant.

        Args:
            - lrs_route(LRSRoute) = Le LRSRoute qui contient les éléments à ajouter
        """
        if lrs_route.getRTSS() != self.getRTSS(): return None
        # Parcourir les points de segmentation du LRSRoute à combiner
        for division in lrs_route.get_divisions() :
            # Parcourir les éléments du point de segmentation
            for elem in division.elements():
                self.add_element(elem, chainage_debut=division.getChainage(), chainage_fin=lrs_route.next_chainage(division))

    def division_bounds(self, division:LRSDivision):
        """
        Méthode qui permet de retourner les chainages de début et fin d'une segmentation
        
        Args:
            - division(LRSDivision): La segmentation à analyser
        """
        # Aller chercher la division si l'argument est un chainage
        division = self.get(division)
        # Définir le chainage de début et de fin de la segmentation
        c_min, c_max = self.previous_chainage(division), self.next_chainage(division)
        if c_min is None: c_min = self.chainageDebut()
        if c_max is None: c_max = self.chainageFin()
        return c_min, c_max

    def division_length(self, division:LRSDivision, min_start:Chainage=None, max_end:Chainage=None):
        """
        Méthode qui permet de retourner la longueur d'une segmentation
        
        Args:
            - division(LRSDivision): La segmentation à analyser
        """
        # Aller chercher la division si l'argument est un chainage
        division = self.get(division)
        if division is None: raise Exception(f"La division n'existe pas sur le RTSS {self.getRTSS()}")
        c_min, c_max = division.getChainage(), self.next_chainage(division)
        if min_start is not None:
            try: c_min = max(c_min, Chainage(min_start))
            except Exception: raise Exception(f"Le paramètre min_start ({min_start}) n'est pas un chainage valide")
        if max_end is not None:
            try: c_max = min(c_max, Chainage(max_end))
            except Exception: raise Exception(f"Le paramètre max_end ({max_end}) n'est pas un chainage valide")
        return c_max.value() - c_min.value()

    def move_division(self, division:LRSDivision, new_chainage:Chainage):
        """ 
        Méthode qui permet de déplacer une segmentation à un chainage différent
        
        Args:
            - segmentation_point(LRSDivision): Le point de segmentation à déplacer
            - new_chainage(real/str): Le nouveau chainage de la segmentation
        """
        # Aller chercher la division si l'argument est un chainage
        division = self.get(division)
        if division is None: raise Exception(f"La division n'existe pas sur le RTSS {self.getRTSS()}")
        if division.getChainage() == new_chainage: return division
        # Assurer que le nouveau chainage est sur le RTSS
        new_chainage = self.getChainageOnRTSS(new_chainage)
        # Vérifier que le nouveau chainage n'existe pas et qu'il est sur le RTSS 
        if self.chainage_exists(new_chainage): raise Exception(f"Le chainage {new_chainage} est déjà sur le RTSS {self.getRTSS()}")

        c_min, c_max = self.division_bounds(division)
        if new_chainage <= c_min or new_chainage >= c_max: raise Exception(f"Le nouveau chainage {new_chainage} n'est pas entre le chainage de début {c_min} et de fin {c_max} de la division {division.__repr__()}")

        new_division = division.copy()
        # Modifier le chainage de la segmentation pour le nouveau chainage
        new_division.setChainage(new_chainage)
        # Retirer la segmentation
        self._divisions.pop(division.getChainage(), False)

        # Ajouter la nouvelle segmentation
        self._divisions[new_chainage] = new_division
        if self.has_previous_division(new_division): self.update_offset(self.previous(new_division), new_chainage, self.previous_chainage(new_division), division.getChainage())
        if self.has_next_division(new_division): self.update_offset(new_division, new_chainage, division.getChainage(), self.next_chainage(new_division))

        return self._divisions[new_chainage]

    def update_offset(self, division:LRSDivision, new_chainage:Chainage, chainage_d:Chainage, chainage_f:Chainage):
        """
        Permet de mettre à jour les offsets des éléments d'une division en fonction d'un nouveau chainage.

        Args:
            division (LRSDivision): La division dont les offsets doivent être mis à jour.
            new_chainage (Chainage): Le nouveau chainage pour lequel les offsets doivent être interpolés.
            chainage_d (Chainage): Le chainage de début pour l'interpolation des offsets.
            chainage_f (Chainage): Le chainage de fin pour l'interpolation des offsets.
        """
        # Update offsets
        if self.keep_offset: return None
        for elem in division.elements():
            if not elem.is_parallel(): elem.offset_fin = self.interpolate_point_offset(
                chainage=new_chainage,
                chainage_d=chainage_d,
                chainage_f=chainage_f,
                offset_d=elem.offset_debut,
                offset_f=elem.offset_fin)

    def updateValues(self, chainage_debut=None, chainage_fin=None, **kwargs):
        """ 
        Méthode qui permet de mettre à jour les valeurs d'un attribut des éléments
        contenues entre les 2 chainages.
        """
        if chainage_debut is None: chainage_debut = self.chainageDebut()
        if chainage_fin is None: chainage_fin = self.chainageFin()
        # Ajouter l'élément pour toutes les points de segmentations sur le RTSS
        for pt_seg in self.getSegmentations(chainage_d=chainage_debut, chainage_f=chainage_fin):
            attribute_exists=False
            for elem in pt_seg.getElements():
                for att_name in elem.getAttributsName():
                    if att_name in kwargs:
                        elem.setAttribut(att_name, kwargs[att_name])
                        attribute_exists=True
            if not attribute_exists:
                pt_seg.addElement(LRSElement(**kwargs))

    def remove_division(self, division:LRSDivision, check_end=True):
        """
        Méthode qui permet de supprimer une segmentation du RTSS
        
        Args:
            - division(LRSDivision): Le point de segmentation à supprimer
            - check_end (bool): Considérer les points de segmentation vide
        """
        # Aller chercher la division si l'argument est un chainage
        division = self.get(division)
        if division is None: raise Exception(f"La division n'existe pas sur le RTSS {self.getRTSS()}")
        skip_offset_update = False
        if (self.has_previous_division(division) and division.is_end() and not self.has_next_division(division, check_end=False)):
            if check_end: raise Exception(f"Impossible de supprimer la {division.__repr__()} car elle est une fin et qu'il n'y a pas d'autres divisions suivantes.")
            else: skip_offset_update = True

        previous_division = self.previous(division, check_end=True)
        self._divisions.pop(division.getChainage(), False)

        if not skip_offset_update: self.update_offset(previous_division, self.next_chainage(previous_division), previous_division.getChainage(), division.getChainage())
        return True
        
    # ======================= Property =======================
    @property
    def keep_offset(self):
        """ Permet de retourner si les offsets sont conservés. """
        return self._keep_offset

    # ======================= Setter =======================
    @keep_offset.setter
    def keep_offset(self, keep_offset:bool):
        """ Permet de définir si les offsets doivent être conservés. """
        try: self._keep_offset = bool(keep_offset)
        except: raise ValueError(f"La valeur pour 'keep_offset' doit être un booléen. Valeur donnée: {keep_offset}")