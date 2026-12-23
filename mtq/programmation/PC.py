# -*- coding: utf-8 -*-
from datetime import datetime
from pandas import Series

from .reference_pps_access import (
    C_DATE_PC1_P, C_DATE_PC1_R,
    C_DATE_PC3_P, C_DATE_PC3_R,
    C_DATE_PC5_P, C_DATE_PC5_R,
    C_DATE_PC6_P, C_DATE_PC6_R,
    C_DATE_PC7_P, C_DATE_PC7_R
)

class PC:

    def __init__(self, numero:int, date_prevu=None, date_reel=None):
        self.numero = numero
        self.set_date_prevu(date_prevu)
        self.set_date_reel(date_reel)

    def __str__(self): return f"PC{self.numero}"

    def __repr__(self): 
        if self.is_done(): return f"{str(self)}: Date réel ({self.date_reel(True)})"
        elif self.is_planifier(): return f"{str(self)}: Date prévu ({self.date_prevu(True)})"
        else: return f"{str(self)} (Aucun)"

    def __eq__(self, other):
        if isinstance(other, PC): return self.id() == other.id()
        else: return self.id() == int(other)

    def __ne__(self, other):
        if isinstance(other, PC): return self.id() != other.id()
        else: return self.id() != int(other)

    def __lt__(self, other): 
        if isinstance(other, PC): return self.id() < other.id()
        else: return self.id() < int(int(other))

    def __le__(self, other): 
        if isinstance(other, PC): return self.id() <= other.id()
        else: return self.id() <= int(int(other))

    def __gt__(self, other):
        if isinstance(other, PC): return self.id() > other.id()
        else: return self.id() > int(int(other))

    def __ge__(self, other):
        if isinstance(other, PC): return self.id() >= other.id()
        else: return self.id() >= int(int(other))

    def id(self): return int(self.numero)

    def is_done(self): return self.date_reel() is not None

    def is_planifier(self): return self.date_prevu() is not None

    def set_date_prevu(self, date_prevu, format="%Y-%m-%d"):
        try: self._date_prevu = datetime.strptime(date_prevu, format).date()
        except: self._date_prevu = None

    def set_date_reel(self, date_real, format="%Y-%m-%d"):
        try: self._date_reel = datetime.strptime(date_real, format).date()
        except: self._date_reel = None

    def date_prevu(self, as_string=False):
        if self._date_prevu is None: return self._date_prevu
        if as_string: return self._date_prevu.strftime("%Y-%m-%d")
        else: return self._date_prevu

    def date_reel(self, as_string=False):
        if self._date_reel is None: return self._date_reel
        if as_string: return self._date_reel.strftime("%Y-%m-%d")
        else: return self._date_reel


class PC1(PC):

    def __init__(self, date_prevu=None, date_reel=None):
        super().__init__(1, date_prevu, date_reel)

    @classmethod
    def from_pps_access(cls, t_date_pc:Series):
        """
        Permet de créer un PC1 à partir du la Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 

        Args:
            t_date_pc (Series): Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 
        """
        date_prevu = t_date_pc.get(C_DATE_PC1_P)
        date_reel = t_date_pc.get(C_DATE_PC1_R)
        return cls(date_prevu, date_reel)

class PC3(PC):

    def __init__(self, date_prevu=None, date_reel=None):
        super().__init__(3, date_prevu, date_reel)
    
    @classmethod
    def from_pps_access(cls, t_date_pc:Series):
        """
        Permet de créer un PC3 à partir du la Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 

        Args:
            t_date_pc (Series): Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 
        """
        date_prevu = t_date_pc.get(C_DATE_PC3_P)
        date_reel = t_date_pc.get(C_DATE_PC3_R)
        return cls(date_prevu, date_reel)

class PC5(PC):

    def __init__(self, date_prevu=None, date_reel=None):
        super().__init__(5, date_prevu, date_reel)

    @classmethod
    def from_pps_access(cls, t_date_pc:Series):
        """
        Permet de créer un PC5 à partir du la Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 

        Args:
            t_date_pc (Series): Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 
        """
        date_prevu = t_date_pc.get(C_DATE_PC5_P)
        date_reel = t_date_pc.get(C_DATE_PC5_R)
        return cls(date_prevu, date_reel)

class PC6(PC):

    def __init__(self, date_prevu=None, date_reel=None):
        super().__init__(6, date_prevu, date_reel)

    @classmethod
    def from_pps_access(cls, t_date_pc:Series):
        """
        Permet de créer un PC6 à partir du la Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 

        Args:
            t_date_pc (Series): Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 
        """
        date_prevu = t_date_pc.get(C_DATE_PC6_P)
        date_reel = t_date_pc.get(C_DATE_PC6_R)
        return cls(date_prevu, date_reel)

class PC7(PC):

    def __init__(self, date_prevu=None, date_reel=None):
        super().__init__(7, date_prevu, date_reel)

    @classmethod
    def from_pps_access(cls, t_date_pc:Series):
        """
        Permet de créer un PC7 à partir du la Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 

        Args:
            t_date_pc (Series): Series (pandas) de la ligne d'un projet dans la table PPS ACCESS 
        """
        date_prevu = t_date_pc.get(C_DATE_PC7_P)
        date_reel = t_date_pc.get(C_DATE_PC7_R)
        return cls(date_prevu, date_reel)