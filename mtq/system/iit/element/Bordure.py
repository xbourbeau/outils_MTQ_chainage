# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ....geomapping.RTSS import RTSS
from ..geometry.ElementLineaireIIT import ElementLineaireIIT
from ..Global import EnumTypeIIT, TypeCodeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction, TypeMateriaux,
    TypeLiaisonTerrePlein, TypeEmplacement, TypeSensReleves)

class TypeBordure(EnumTypeIIT):
    """ Types de bordure possible à IIT """
    SURELEVEE = TypeCodeIIT("01", "Surélevée")
    ABAISSEE = TypeCodeIIT("02", "Abaissée")
    ARASEE = TypeCodeIIT("03", "Arasée")
    CANIVEAU = TypeCodeIIT("04", "Caniveau")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")

    @staticmethod
    def name(): return "Types de bordures"

class Bordure(ElementLineaireIIT):

    # Liste des matériaux pour un bordure
    MATERIAUX = {
        TypeMateriaux.ENROBE_BITUMINEUX,
        TypeMateriaux.BETON_2,
        TypeMateriaux.BOIS_TRAITE,
        TypeMateriaux.GRANITE,
        TypeMateriaux.PIERRE_TAILLE,
        TypeMateriaux.NON_RELEVE
    }

    __slots__ = ElementLineaireIIT.__slots__ + ("_type", "_materiau", "_liaison_terre_plein", "_emplacement")

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeBordure=TypeBordure.NON_RELEVE,
            materiau:TypeMateriaux=TypeMateriaux.NON_RELEVE,
            liaison_terre_plein:TypeLiaisonTerrePlein=TypeLiaisonTerrePlein.NON_RELEVE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None):

        super().__init__(
            element=TypeElement.BORD,
            id=id,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            sens_releve=sens_releve,
            geom=geom
        )

        self.type = type
        self.materiau = materiau
        self.liaison_terre_plein = liaison_terre_plein
        self.rtss_debut = rtss_debut
        self.rtss_fin = rtss_fin
        self.emplacement = emplacement

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484206009&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        return {
                "RTSS de debut": "rtss_debut",
                "RTSS de fin": "rtss_fin",
                "Sens de releve": "sens_releve",
                "Emplacement": "emplacement",
                "Organisme responsable de la gestion": "gestion",
                "Organisme responsable de l'entretien": "entretien",
                "Type de bordure": "type",
                "Materiaux": "materiau",
                "Code de liaison terre-plein": "liaison_terre_plein"
        }

    def attributs_optionnel(self):
        return {}

    def description(self):
        """ Retourner la liste des attributs de description de la bordure """
        description = [
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            self.sens_releve.code,
            self.emplacement.code,
            self.liaison_terre_plein.code,
            self.type.code,
            self.materiau.code,
            self.rtss_fin.getRoute(),
            self.rtss_fin.getTroncon(),
            self.rtss_fin.getSection(),
            self.rtss_fin.getSousSection(),
            self.gestion.code,
            self.entretien.code
        ]
    
        return ["" if value is None else str(value) for value in description]

    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type de bordure """
        return self._type

    @property
    def materiau(self):
        """ Permet de retourner le type de matériau de la bordure """
        return self._materiau

    @property
    def liaison_terre_plein(self):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour la bordure """
        return self._liaison_terre_plein

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement de la bordure par rapport à son RTSS. """
        return self._emplacement

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeBordure):
        """
        Permet de définir le type de la bordure

        Args:
            type (TypeBordure): Le type de la bordure
        """
        self._type = TypeBordure.from_value(type)

    @materiau.setter
    def materiau(self, materiau:TypeMateriaux):
        """
        Permet de définir le type de materiau de la bordure

        Args:
            materiau (TypeMateriaux): Le type de materiau de la bordure
        """
        materiau = TypeMateriaux.from_value(materiau)
        if materiau in self.MATERIAUX: self._materiau = materiau
        else: raise ValueError(f"Le matériau {materiau} est pas un matériau possible pour une bordure.")

    @emplacement.setter
    def emplacement(self, emplacement):
        """
        Définir l'emplacement de la bordure par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de de la bordure par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)

    @liaison_terre_plein.setter
    def liaison_terre_plein(self, liaison:TypeLiaisonTerrePlein):
        """
        Permet de définir le type de liaison avec terre plein ou ilot pour la bordure

        Args:
            liaison (TypeLiaisonTerrePlein): Le type de liaison avec terre plein ou ilot pour la bordure
        """
        self._liaison_terre_plein = TypeLiaisonTerrePlein.from_value(liaison)