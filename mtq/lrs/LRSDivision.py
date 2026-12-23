# -*- coding: utf-8 -*-
from typing import Any, Dict, Union
import copy
from qgis.core import QgsGeometry

# Librairie MTQ
from ..geomapping.RTSS import RTSS
from ..geomapping.Chainage import Chainage
from .LRSElement import LRSElement
from ..geomapping.PointRTSS import PointRTSS

class LRSDivision(PointRTSS):
    """
    Objet représentant une segmentation des éléments réseau sur un RTSS.
    Une segmentation possède un chainage unique sur le RTSS et contient une liste des éléments
    contenue au chainage. 
    Une segmentation peut également contenir des attributs.
    """
    __slots__ = PointRTSS.__slots__ + ("_elements", "_attributs")
    
    def __init__(self,
                 rtss:Union[str, RTSS],
                 chainage:Union[str, Chainage, float, int],
                 elements:list[LRSElement]=[],
                 **kwargs):
        """
        Initialisation d'un objet LRSDivision

        Args:
            - rtss (RTSS): Le RTSS du point de segmentation
            - chainage (Chainage): Le chainage du point de segmentation
            - elements (dict): Liste des éléments contenu dans le point
            - **kwargs: Attributs pouvant caractériser le point de segmentation
        """
        # Créer la sous-classe du PointRTSS
        super().__init__(rtss, chainage, offset=0)
        self._attributs = {}
        # Initialiser les éléments de la segmentation
        self.set_elements(elements)
        # Ajouter les attributs du point de segmentation
        self.set_attributs(kwargs)
    
    @classmethod
    def from_point(cls, point_rtss:PointRTSS, elements:list[LRSElement]=[], **kwargs):
        """
        Initialisation d'un objet LRSDivision à partir d'un PointRTSS.

        Args:
            - point_rtss (PointRTSS): Le point de segmentation
            - elements (list): Liste des éléments contenu dans le point
            - kwargs: Attributs pouvant caractériser le point de segmentation
        """
        return cls(point_rtss.getRTSS(), point_rtss.getChainage(), elements, **kwargs)
    
    def __str__(self):  
        if self.is_end(): elements = " End"
        else: elements = f" Elements: {[str(elem) for elem in self.elements()]}"

        atts = self.attributs()
        if atts == {}: atts = ""

        return f"{self.getRTSS()}, {self.getChainage()} {atts}{elements}"
        
    def __repr__(self): return f"LRSDivision {str(self)}"

    def __getitem__(self, key): return self._attributs[key]
    
    def __contains__(self, key): return self.has_element(key)

    def __iter__ (self): return self._elements.__iter__()

    def __setitem__(self, key, value): self.set_attribut(key, value)

    def __getattr__(self, name):
        try: return self._attributs[name]
        except KeyError: raise AttributeError(name)

    def __contains__(self, key): return key in self._elements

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

    def copy(self): 
        return LRSDivision(
            rtss=self.getRTSS(),
            chainage=self.getChainage(),
            elements=self.elements(),
            attributs=self.attributs())

    def get(self, name, default=None):
        """ Permet de retrourner une valeurs d'attribut de l'élément """
        return self._attributs.get(name, default)

    def attributs(self)->Dict:
        """ Permet de retrourner le dictionnaire des attributs de la division """
        return self._attributs
        
    def attributs_names(self)->list:
        """ Permet de retrourner une liste des noms des attributs de la division """
        return list(self.attributs().keys())
    
    def attributs_values(self)->list:
        """ Permet de retrourner une liste des valeurs des attributs de la division """
        return list(self.attributs().values())
      
    def add_element(self, new_element:LRSElement): 
        """ Méthode qui permet d'ajouter un élément a la segmentation """
        if self.has_element(new_element): 
            raise KeyError(f"L'élément ({new_element}) existe déjà dans la division ({self.getChainage()})")
        self._elements.append(new_element)

    def add_elements(self, new_elements:list[LRSElement]):
        """ Méthode qui permet d'ajouter plusieurs éléments a la segmentation """
        for elem in new_elements: self.add_element(elem)
    
    def create_element(self, offset_d=0, offset_f=None, intepolate_on_rtss=True, **kwargs):
        """ Méthode qui permet de créer un élément de segmentation """
        return LRSElement(
            offset_d=offset_d,
            offset_f=offset_f,
            intepolate_on_rtss=intepolate_on_rtss,
            **kwargs)

    def create_and_add_element(self, offset_d=0, offset_f=None, intepolate_on_rtss=True, **kwargs):
        """ Méthode qui permet de créer et ajouter un élément de segmentation """
        elem = self.create_element(
            offset_d=offset_d,
            offset_f=offset_f,
            intepolate_on_rtss=intepolate_on_rtss,
            **kwargs)
        self.add_element(elem)
        return elem

    def getOffset(self): return 0

    def setOffset(self, offset):
        """ Méthode qui permet de définir la valeur de offset du point """
        if offset != 0: raise ValueError(f"Le point de segmentation ne peut pas avoir d'offset. Valeur donnée: {offset}")
        self.offset = 0

    def elements(self): 
        """ Méthode qui permet de retourner les éléments associé à une division """
        return self._elements

    def values(self, elem_attribut_name:str):
        """ Permet de retourner les valeurs d'un attribut de tous les éléments """
        # Liste des valeurs de l'attribut de tous les éléments
        values = [elem[elem_attribut_name] for elem in self.elements() if elem_attribut_name in elem]
        # Retourner les elements
        return values
    
    def unique_values(self, elem_attribut_name:str):
        """ Permet de retourner les valeurs unique d'un attribut de tous les éléments """
        return list(set(self.values(elem_attribut_name)))
        
    def has_element(self, element:LRSElement):
        return element in self.elements()

    def is_empty(self):
        """ Méthode qui permet de savoir si le point à des éléments associé """
        return self.elements() == []

    def is_end(self):
        """
        Méthode qui permet de savoir si le point de segmentation est une fin.
        Donc que celui-ci n'a pas d'élément associé.
        """
        return self.is_empty()
    
    def info(self):
        """ Méthode qui permet de print dans la console les infos du point """
        print(f"PointSegmentation ({self.getChainage()})")
        self.info_attributs()
        self.info_elements()

    def info_attributs(self):
        if self.attributs() == {}: return None
        print("Attributs:")
        # Print les info des attributs
        for att, val in self.attributs().items(): print(f"   - {att}: {val}")

    def info_elements(self):
        if self.is_end(): print("End")
        else:
            print("Elements:")
            for elem in self.elements(): print(f"   - {str(elem)}")

    def remove(self, element:LRSElement):
        """ Méthode qui permet de retirer un élément de la liste """
        # Parcourir les éléments du point de segmentation et retirer l'élément s'il est dans la liste
        for elem in self.elements():
            if elem == element: return self._elements.remove(elem) is None
        return False

    def set_attribut(self, name:str, value:Any):
        """
        Permet de définir un attribut de la division.

        Args:
            - name (str): Le nom de l'attribut à définir
            - value (any): La valeur de l'attribut
        """
        self._attributs[name] = value

    def set_attributs(self, dict_atts:dict):
        """
        Permet de définir les attributs de la division.

        Args:
            dict_atts (dict): dictionnaire des attributs
        """
        for i, j in dict_atts.items(): self.set_attribut(i, j)

    def set_elements(self, elements:list[LRSElement]):
        """ Méthode pour initialiser les éléments asocier au point """
        self._elements:list[LRSElement] = elements
    
    def update_attribut(self, name, new_val):
        """ Méthode qui permet de modifier ou ajouter un attributs à la division """
        self.attributs()[name] = new_val