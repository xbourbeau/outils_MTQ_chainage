# -- coding: utf-8 --
from ..ElementIIT import ElementIIT
from abc import ABC, abstractmethod
from ....geomapping.RTSS import RTSS
from ....geomapping.PolygonRTSS import PolygonRTSS 
from ..Types import TypeSensReleves, TypeEmplacement

from qgis.core import QgsGeometry, QgsWkbTypes

class ElementPolygoneIIT(ElementIIT, ABC):

    __slots__ = ElementIIT.__slots__ + ("_rtss_debut", "_rtss_fin")

    def set_localisation(
            self,
            geom_rtss:PolygonRTSS,
            sens_releve:TypeSensReleves=None,
            emplacement:TypeEmplacement=None,
            emplacement_auto=False):
        """
        Définir les propriétés de localisation du terre-plein.
        Soit le RTSS de début et de fin, le sens de relevé et l'emplacement.

        Args:
            geom_rtss (PolygonRTSS): Le PolygonRTSS du terre-plein
        """
        # Définir le RTSS de début et de fin du terre-plein
        self.rtss_debut = geom_rtss.getRTSS()
        self.rtss_fin = geom_rtss.getRTSS()
        # Définir le sens de relevé du terre-plein
        if not sens_releve is None: self.sens_releve = sens_releve

        # Définir l'emplacement
        if not emplacement is None: self.emplacement = emplacement
        elif emplacement_auto:
            # Définir l'emplacement du terre-plein selon le polygone RTSS
            if geom_rtss.side() == 1: self.emplacement = TypeEmplacement.DROITE
            elif geom_rtss.side() == -1: self.emplacement = TypeEmplacement.GAUCHE
            else: self.emplacement = TypeEmplacement.CENTRE

    # ======================= Property =======================
    @property
    def rtss_debut(self):
        """ Permet de retourner le RTSS de début de l'élément d'inventaire """
        return self._rtss_debut

    @property
    def rtss_fin(self):
        """ Permet de retourner le RTSS de fin de l'élément d'inventaire """
        return self._rtss_fin

    @property
    def geometry(self):
        """ Permet de retourner la géométrie de l'élément d'inventaire """
        return self.geom

    # ======================= Setter =======================
    @geometry.setter
    def geometry(self, geometry:QgsGeometry):
        """
        Permet de définir la géométrie de l'élément d'inventaire

        Args:
            geom (any): Géométrie polygonale de l'élément d'inventaire
        """
        if isinstance(geometry, QgsGeometry): 
            if geometry.isEmpty(): self.geom = QgsGeometry()
            elif QgsWkbTypes.geometryType(geometry.wkbType()) == QgsWkbTypes.PolygonGeometry:
                if geometry.isGeosValid(): self.geom = geometry
                else: raise ValueError(f"La geometrie n'est pas valide: {geometry}")
            else: raise ValueError("La geometrie de élément doit être un polygone.")
        else: raise TypeError(f"La geometrie {geometry} doit être un objet QgsGeometry")

    @rtss_debut.setter
    def rtss_debut(self, rtss:RTSS):
        """
        Permet de définir le RTSS de début de l'élément d'inventaire

        Args:
            rtss (RTSS): Un RTSS valide.
        """
        if rtss is None: self._rtss_debut = None
        else:
            try: self._rtss_debut = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @rtss_fin.setter
    def rtss_fin(self, rtss:RTSS):
        """
        Permet de définir le RTSS de fin de l'élément d'inventaire

        Args:
            rtss (RTSS): Un RTSS valide.
        """
        if rtss is None: self._rtss_fin = None
        else:
            try: self._rtss_fin = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")