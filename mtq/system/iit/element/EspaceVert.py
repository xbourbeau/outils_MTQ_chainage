# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ..geometry.ElementPolygoneIIT import ElementPolygoneIIT
from ..Global import EnumTypeIIT, TypeCodeIIT
from ....geomapping.RTSS import RTSS
from ..Types import (
    TypeEmplacement, TypeTransaction, TypeOrganisme,
    TypeSensReleves, TypeElement
    )

class TypeEspaceVert(EnumTypeIIT):
    """ Types d'espace vert possible à IIT """
    GAZONNE = TypeCodeIIT("01", "Surface gazonnée")
    FAUCHAGE = TypeCodeIIT("02", "Fauchage")
    AMENAGEMENT_PAYSAGER = TypeCodeIIT("03", "Aménagement paysager")
    OUVRAGE_GENIE_VEGETAL = TypeCodeIIT("04", "Ouvrage de génie végétal")
    FRICHE = TypeCodeIIT("05", "Friche")
    HAIE_BRISSE_VENT = TypeCodeIIT("06", "Haie brise-vent")
    PLANTATION = TypeCodeIIT("07", "Plantation")
    MILIEU_HUMIDE = TypeCodeIIT("08", "Milieu humide")
    BOSQUET = TypeCodeIIT("09", "Bosquet")
    BOISE = TypeCodeIIT("10", "Boisé")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")
    
    def name(): return "Type d'espace vert"

class TypeEntretienEspaceVert(EnumTypeIIT):
    """ Type d'entretien d'espace vert possible à IIT """
    MINISTERE = TypeCodeIIT("01", "Ministère")
    CONTRACT = TypeCodeIIT("02", "Contract")
    PROPRIETAIRE_PRIVE = TypeCodeIIT("03", "Propriétaire privé")
    AUTRE = TypeCodeIIT("04", "Autre")
    
    def name(): return "Type d'entretien d'espace vert"

class EspaceVert(ElementPolygoneIIT):

    __slots__ = ElementPolygoneIIT.__slots__ + ("_type", "_type_entretien")

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeEspaceVert=TypeEspaceVert.NON_RELEVE,
            type_entretien:TypeEntretienEspaceVert=None,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None):
        
        super().__init__(
            element=TypeElement.VERT,
            id=id,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            sens_releve=sens_releve,
            geom=geom
        )

        self.type = type
        self.type_entretien = type_entretien
        self.emplacement = emplacement
        self.rtss_debut = rtss_debut
        self.rtss_fin = rtss_fin

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484206036&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        return {
                "RTSS de debut": "rtss_debut",
                "RTSS de fin": "rtss_fin",
                "Sens de releve": "sens_releve",
                "Emplacement": "emplacement",
                "Organisme responsable de la gestion": "gestion",
                "Organisme responsable de l'entretien": "entretien",
                "Type espace vert": "type"} 

    def attributs_optionnel(self):
            return {
                "Type d'entretien": "type_entretien"
            }

    def description(self):
        """ Retourner la liste des attributs de description de l'espace vert """
        description = [
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            self.sens_releve.code,
            self.emplacement.code,
            self.type.code,
            self.rtss_fin.getRoute(),
            self.rtss_fin.getTroncon(),
            self.rtss_fin.getSection(),
            self.rtss_fin.getSousSection(),
            None if self.type_entretien is None else self.type_entretien.code,
            self.gestion.code,
            self.entretien.code
        ]
        
        return ["" if value is None else str(value) for value in description]

    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type de l'espace vert """
        return self._type

    @property
    def type_entretien(self):
        """ Permet de retourner le type d'entretien de l'espace vert """
        return self._type_entretien

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement de l'espace vert par rapport à son RTSS. """
        return self._emplacement

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeEspaceVert):
        """
        Permet de définir le type de l'espace vert

        Args:
            type (TypeEspaceVert): Le type de l'espace vert
        """
        self._type = TypeEspaceVert.from_value(type)

    @type_entretien.setter
    def type_entretien(self, type_entretien:TypeEntretienEspaceVert):
        """
        Permet de définir le type d'entretien de l'espace vert

        Args:
            type_entretien (TypeEntretienEspaceVert): Le type d'entretien de l'espace vert
        """
        if type_entretien is None: self._type_entretien = None
        else: self._type_entretien = TypeEntretienEspaceVert.from_value(type_entretien)

    @emplacement.setter
    def emplacement(self, emplacement):
        """
        Définir l'emplacement de l'espace vert par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de l'espace vert par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)