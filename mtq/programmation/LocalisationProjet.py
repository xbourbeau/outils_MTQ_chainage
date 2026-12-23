# -*- coding: utf-8 -*-
import numpy as np
from pandas import Series

from ..region.Province import Province

from ..geomapping.LineRTSS import LineRTSS
from ..geomapping.RTSS import RTSS
from ..geomapping.Chainage import Chainage
from ..geomapping.PointRTSS import PointRTSS


class LocalisationProjet(LineRTSS):

    def __init__(
            self,
            id:int,
            rtss:RTSS=None,
            chainage_d:Chainage=None,
            chainage_f:Chainage=None,
            description:str=None,
            id_structure=None,
            id_drainage=None,
            num_ref=None,
            repartion_total=None,
            trat_ant=None,
            trat_1=None,
            trat_2=None,
            trat_3=None,
            trat_4=None,
            trat_5=None,
            trat_ultr=None,
            code_dt=None,
            code_cs=None,
            code_cep=None,
            code_mrc=None,
            code_mun=None
            ):
        
        self._id = int(id)
        self._desc = description
        self.id_structure = id_structure
        self.id_drainage = id_drainage
        self._num_ref_ponceau = num_ref
        self.repartion_total = repartion_total
        self.trat_ant = trat_ant
        self.trat_1 = trat_1
        self.trat_2 = trat_2
        self.trat_3 = trat_3
        self.trat_4 = trat_4
        self.trat_5 = trat_5
        self.trat_ultr = trat_ultr

        self._code_cs = code_cs
        self._code_dt = code_dt
        self._code_cep = code_cep
        self._code_mrc = code_mrc
        self._code_mun = code_mun

        if all([rtss, chainage_d, chainage_f]): points = [PointRTSS(rtss, chainage_d), PointRTSS(rtss, chainage_f)]
        else: points = []

        super().__init__(points, interpolate_on_rtss=True)

    @classmethod
    def from_pps_access(cls, t_loc_carto:Series):
        trat_ant = t_loc_carto.get("TAU_TRAT_AN_00")
        trat_1 = t_loc_carto.get("TAU_TRAT_AN_01")
        trat_2 = t_loc_carto.get("TAU_TRAT_AN_02")
        trat_3 = t_loc_carto.get("TAU_TRAT_AN_03")
        trat_4 = t_loc_carto.get("TAU_TRAT_AN_04")
        trat_5 = t_loc_carto.get("TAU_TRAT_AN_05")
        trat_ultr=t_loc_carto.get("TAU_TRAT_AN_ULTR")

        return cls(
            id=t_loc_carto.get("IDE_LOCLS_ROUTR_PROJT"),
            rtss=t_loc_carto.get("NUM_RTS_REFRN"),
            chainage_d=t_loc_carto.get("VAL_CHANG_PROJT_DEBUT"),
            chainage_f=t_loc_carto.get("VAL_CHANG_PROJT_FIN"),
            description=t_loc_carto.get("DES_LOCLS"),
            id_structure=t_loc_carto.get("NUM_DOSSR_STRCT"),
            id_drainage=t_loc_carto.get("IDE_DRANG_CONDU"),
            num_ref=t_loc_carto.get("NUM_REFRN_PONC"),
            repartion_total=t_loc_carto.get("TAU_REPRN_COUT"),
            trat_ant=None if isinstance(trat_ant, float) and np.isnan(trat_ant) else trat_ant,
            trat_1=None if isinstance(trat_1, float) and np.isnan(trat_1) else trat_1,
            trat_2=None if isinstance(trat_2, float) and np.isnan(trat_2) else trat_2,
            trat_3=None if isinstance(trat_3, float) and np.isnan(trat_3) else trat_3,
            trat_4=None if isinstance(trat_4, float) and np.isnan(trat_4) else trat_4,
            trat_5=None if isinstance(trat_5, float) and np.isnan(trat_5) else trat_5,
            trat_ultr=None if isinstance(trat_ultr, float) and np.isnan(trat_ultr) else trat_ultr,
            code_dt=t_loc_carto.get("DT"),
            code_cs=t_loc_carto.get("CS"),
            code_cep=LocalisationProjet.format_cep_from_pps(t_loc_carto.get("COD_CEP")),
            code_mrc=LocalisationProjet.format_mrc_from_pps(t_loc_carto.get("COD_MRC")),
            code_mun=LocalisationProjet.format_mun_from_pps(t_loc_carto.get("COD_MUNCP"))
            )

    def __str__(self): return str(self.id())

    def __repr__(self): return f"LocalisationProjet ({self.id()}): {self.points}"

    def __eq__(self, value): 
        if isinstance(value, LocalisationProjet): return self.id() == value.id()
        else: return self.id() == value.id()

    def __ne__(self, value): return not self.__eq__(value)

    def id(self): return self._id

    def element(self):
        """ Permet de retourner le numéro de la structure ou du ponceau de la localisation"""
        if self.id_structure: return self.id_structure
        elif self.id_drainage: return self.id_drainage

    def num_ref_ponceau(self):
        """ Permet de retourner le numéro référence du ponceau de la localisation """
        return self._num_ref_ponceau
    
    def taux_repartition(self, annee_ref=0):
        """
        Permet de retourner les taux de répartition par années pour la localition

        Args:
            annee_ref (int, optional): L'année de référence de la programmation. Defaults to 0.

        Returns: Dictionnaire des taux de répartition par année de la localisation
        """
        return {
            "ANT": self.trat_ant,
            annee_ref+0: self.trat_1,
            annee_ref+1: self.trat_2,
            annee_ref+2: self.trat_3,
            annee_ref+3: self.trat_4,
            annee_ref+4: self.trat_5,
            "ULTR": self.trat_ultr}
    
    def has_taux_repartition(self):
        """ Permet de vérifier si la localisation a des taux de répartition renseignés """
        return any([self.trat_ant, self.trat_1, self.trat_2, self.trat_3, self.trat_4, self.trat_5, self.trat_ultr])
    
    def annee_tr(self, annee_ref=0):
        """ Permet de retourner la liste des années de traitement pour la localition en fonction de l'année de référence de la programmation"""
        return [annee for annee, taux in self.taux_repartition(annee_ref).items() if not taux is None and taux > 0]
    
    def code_cs(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner le code de CS de la localisation.
        Si un objet Province est donnée, l'objet CS et plutot retourner.
        
        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        if isinstance(province, Province):
            region = province.getCS(self._code_cs, self._code_dt)
            if as_code: return region.code()
            elif as_name: return region.name()
            else: return region
        else: return self._code_cs

    def code_mun(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner le code de municipalité de la localisation.
        Si un objet Province est donnée, l'objet Municipalite et plutot retourner.
        
        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        if isinstance(province, Province):
            region = province.getMunicipalite(self._code_mun, self._code_mrc)
            if as_code: return region.code()
            elif as_name: return region.name()
            else: return region
        else: return self._code_mun

    def code_mrc(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner le code de MRC de la localisation.
        Si un objet Province est donnée, l'objet MRC et plutot retourner.

        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        if isinstance(province, Province):
            region = province.getMRC(self._code_mrc)
            if as_code: return region.code()
            elif as_name: return region.name()
            else: return region
        else: return self._code_mrc

    def code_cep(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner le code de CEP de la localisation.
        Si un objet Province est donnée, l'objet CEP et plutot retourner.

        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        if isinstance(province, Province): 
            region = province.getCEP(self._code_cep)
            if as_code: return region.code()
            elif as_name: return region.name()
            else: return region
        else: return self._code_cep

    @staticmethod
    def format_mun_from_pps(code):
        """ Permet de définir le code de la municipalité à partir de la valeur dans PPS """
        return code[:5]
    
    @staticmethod
    def format_mrc_from_pps(code):
        """ Permet de définir le code de la MRC à partir de la valeur dans PPS """
        return str(code) + '0'
    
    @staticmethod
    def format_cep_from_pps(code):
        """ Permet de définir le code du CEP à partir de la valeur dans PPS """
        return code
