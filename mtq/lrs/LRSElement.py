# -*- coding: utf-8 -*-
from typing import Any, Dict

import copy

class LRSElement:
    """ Représente un Élément linéaire d'une segmentation """
    
    __slots__ = ("_offset_debut", "_offset_fin", "_attributs", "intepolate_on_rtss")

    def __init__(
            self,
            offset_d:float=0,
            offset_f:float=None,
            intepolate_on_rtss=True,
            **kwargs):
        """
        Construcuteur par défault d'un objet LRSElement.

        Args:
            offset_d (float, optional): Le offset de début de l'élément. Defaults to 0.
            offset_f (float, optional): Le offset de fin de l'élément ou None représente une ligne parralèle. Defaults to None.
            intepolate_on_rtss (bool, optional): Indicateur que le géocodage devrait se faire en suivant le RTSS. Defaults to True.
            **kwargs: Les attributs de l'élément
        """
        self.offset_debut = offset_d
        self.offset_fin = offset_f
        self.interpolation = intepolate_on_rtss
        self._attributs = {}
        # Set les attributs de l'élément 
        self.set_attributs(kwargs)
    
    def __str__(self):
        # Définir la représentation des attributs
        attributs = f"Values: {self.attributs()}"
        # Retrourne les attributs seulement si les offset sont 0
        if self.is_on_rtss(): return attributs
        # Retourne un offset et les attributs si la ligne est parralèle
        elif self.is_parallel(): return f"Offset: {self.offset_debut} {attributs}"
        # Sinon retourne les 2 offsets et les attributs
        else: return f"Offsets: ({self.offset_debut}, {self.offset_fin}) {attributs}"
    
    def __repr__(self): return f"LRSElement {str(self)}"
    
    def __getitem__(self, key): return self._attributs[key]

    def __setitem__(self, key, value): self.set_attribut(key, value)

    def __contains__(self, key): return key in self._attributs

    def __getattr__(self, name):
        try: return self._attributs[name]
        except KeyError: raise AttributeError(name)

    def __deepcopy__(self, memo):
        new_obj = self.__class__.__new__(self.__class__)

        # Add the new object to the memo dictionary to avoid infinite recursion
        memo[id(self)] = new_obj

        # Deep copy all the attributes
        for slot in self.__slots__:
            v = getattr(self, slot)
            setattr(new_obj, slot, copy.deepcopy(v, memo))

        return new_obj

    def get(self, name, default=None):
        """ Permet de retrourner une valeurs d'attribut de l'élément """
        return self._attributs.get(name, default)
    
    def attributs(self)->Dict:
        """ Permet de retrourner le dictionnaire des attributs de l'élément """
        return self._attributs
    
    def attributs_names(self)->list:
        """ Permet de retrourner une liste des noms des attributs de l'élément """
        return list(self.attributs().keys())
    
    def attributs_values(self)->list:
        """ Permet de retrourner une liste des valeurs des attributs de l'élément """
        return list(self.attributs().values())

    def is_parallel(self):
        """ Permet de vérifier si l'élément est parallel au RTSS,
        donc que le offset de fin est None ou égale au offset de début """
        return self.offset_debut == self.offset_fin

    def is_on_rtss(self):
        """ Permet de vérifier si l'élément est sur le RTSS, donc que le offset de début est égale à 0 """
        return self.is_parallel() and self.offset_debut == 0

    def is_empty(self):
        """ Permet de vérifier si l'élément est vide """
        return self.attributs() == {}

    def nbr_attributs(self):
        """ Permet de retourner le nombre d'attributs de l'élément """
        return len(self.attributs())

    def set_attribut(self, name:str, value:Any):
        """
        Permet de définir un attribut du RTSS.

        Args:
            - name (str): Le nom de l'attribut à définir
            - value (any): La valeur de l'attribut
        """
        self._attributs[name] = value

    def set_attributs(self, dict_atts:dict):
        """
        Permet de définir les attributs du RTSS.

        Args:
            dict_atts (dict): dictionnaire des attributs
        """
        for i, j in dict_atts.items(): self.set_attribut(i, j)

    # ======================= Property =======================
    @property
    def offset_debut(self):
        """ Permet de retourner la valeur de offset de début. """
        return self._offset_debut

    @property
    def offset_fin(self):
        """ Permet de retourner la valeur de offset de fin. """
        if self._offset_fin is None: return self._offset_debut
        return self._offset_fin

    @property
    def interpolation(self):
        """ Permet de retourner si l'élément doit être interpolé sur la route. """
        return self.intepolate_on_rtss

    # ======================= Setter =======================
    @offset_debut.setter
    def offset_debut(self, offset):
        """ Permet de définir la valeur de offset de début """
        try: self._offset_debut = float(offset)
        except: raise ValueError(f"Le offset de début doit être un nombre. Valeur donnée: {offset}")

    @offset_fin.setter
    def offset_fin(self, offset):
        """ Permet de définir la valeur de offset de fin """
        if offset is None: self._offset_fin = None
        else:
            try: self._offset_fin = float(offset)
            except: raise ValueError(f"Le offset de fin doit être un nombre. Valeur donnée: {offset}")

    @interpolation.setter
    def interpolation(self, interpolation:bool):
        """ Permet de définir si l'élément doit être interpolé sur la route """
        try: self.intepolate_on_rtss = bool(interpolation)
        except: raise ValueError(f"L'interpolation doit être un booléen. Valeur donnée: {interpolation}")
