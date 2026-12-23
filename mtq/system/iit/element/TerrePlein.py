# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ....geomapping.RTSS import RTSS
from ..geometry.ElementPolygoneIIT import ElementPolygoneIIT
from ..Global import EnumTypeIIT, TypeCodeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction, TypeMateriaux,
    TypeEmplacement, TypeSensReleves)

class TypeTerrePlein(EnumTypeIIT):
    """ Types de terre-plein possible à IIT """
    CENTRAL = TypeCodeIIT("01", "Central")
    LATERAL = TypeCodeIIT("02", "Latéral")

    def name(): return "Type de terre-plein"


class TypeAmenagementTerrePlein(EnumTypeIIT):
    """ Types d'aménagement de terre-plein possible à IIT """

    BORDURE = TypeCodeIIT("01", "2 côtés avec bordure")
    NIVEAU = TypeCodeIIT("02", "2 côtés à niveau")
    STRUCTURE = TypeCodeIIT("03", "2 côtés avec structure surélevée")
    NEW_JERSEY = TypeCodeIIT("04", "2 côtés avec New-Jersey")
    BORDURE_NIVEAU = TypeCodeIIT("05", "1 côté avec bordure, 1 côté à niveau")
    BORDURE_STRUCTURE = TypeCodeIIT("06", "1 côté avec bordure, 1 côté avec structure surélevée")
    BORDURE_NEW_JERSEY = TypeCodeIIT("07", "1 côté avec bordure, 1 côté avec New Jersey")
    NIVEAU_STRUCTURE = TypeCodeIIT("08", "1 côté à niveau, 1 côté avec structure surélevée")
    NIVEAU_NEW_JERSEY = TypeCodeIIT("09", "1 côté à niveau, 1 côté avec New Jersey")
    STRUCTURE_NEW_JERSEY = TypeCodeIIT("10", "1 côté avec structure surélevée, 1 côté avec New-Jersey")
    BANQUETTE = TypeCodeIIT("11", "Banquette (1 coté avec bordure, 1 coté délimité par un élément de nature différente)")
    BORDURE_FRANCHISSABLE = TypeCodeIIT("12", "2 cotés avec bordure, 1 coté avec bordure et bande franchissable")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")

    @staticmethod
    def name(): return "Types d'aménagement de terre-plein"

class TerrePlein(ElementPolygoneIIT):

    # Liste des matériaux pour un terre plein
    MATERIAUX = {
        TypeMateriaux.ENROBE_BITUMINEUX,
        TypeMateriaux.BETON_1,
        TypeMateriaux.ESPACE_VERT,
        TypeMateriaux.GRANULAIRE,
        TypeMateriaux.PAVE,
        TypeMateriaux.PAVE_BLOC,
        TypeMateriaux.PAVE_CIMENT,
        TypeMateriaux.PAVE_PIERRE,
        TypeMateriaux.PIERRE_CIMENT,
        TypeMateriaux.PIERRE_CONCASSE,
        TypeMateriaux.NON_RELEVE
    }

    __slots__ = ElementPolygoneIIT.__slots__ + ("_type", "_type_amenagement", "_materiau", "_emplacement",
                                                "_emplacement_desservi", "_rtss_desservi_debut", "_rtss_desservi_fin")

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeTerrePlein=TypeTerrePlein.CENTRAL,
            type_amenagement:TypeAmenagementTerrePlein=TypeAmenagementTerrePlein.NON_RELEVE,
            materiau:TypeMateriaux=TypeMateriaux.NON_RELEVE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            rtss_desservi_debut:RTSS=None,
            rtss_desservi_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            emplacement_desservi:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None):

        super().__init__(
            element=TypeElement.TERR,
            id=id,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            sens_releve=sens_releve,
            geom=geom
        )
        self.type = type
        self.type_amenagement = type_amenagement
        self.materiau = materiau
        self.rtss_debut = rtss_debut
        self.rtss_fin = rtss_fin
        self.emplacement = emplacement
        self.rtss_desservi_debut = rtss_desservi_debut
        self.rtss_desservi_fin = rtss_desservi_fin
        self.emplacement_desservi = emplacement_desservi

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484189656&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        return {
            "RTSS de debut": "rtss_debut",
            "RTSS de fin": "rtss_fin",
            "Sens de releve": "sens_releve",
            "Emplacement": "emplacement",
            "Organisme responsable de la gestion": "gestion",
            "Organisme responsable de l'entretien": "entretien",
            "Type de terre-plein": "type",
            "Materiaux": "materiau",
            "Type d'aménagement": "type_amenagement"
        }

    def attributs_optionnel(self):
        return {
            "RTSS desservi de début": "rtss_desservi_debut",
            "RTSS desservi de fin": "rtss_desservi_fin",
            "Emplacement du RTSS desservi": "emplacement_desservi"
        }

    def description(self):
        """ Retourner la liste des attributs de description du terre-plein """
        description =  [
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getRoute(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getTroncon(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getSection(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getSousSection(),
            self.sens_releve.code,
            self.emplacement.code,
            None if self.emplacement_desservi is None else self.emplacement_desservi.code,
            self.type.code,
            self.type_amenagement.code,
            self.materiau.code,
            self.rtss_fin.getRoute(),
            self.rtss_fin.getTroncon(),
            self.rtss_fin.getSection(),
            self.rtss_fin.getSousSection(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getRoute(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getTroncon(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getSection(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getSousSection(),
            self.gestion.code,
            self.entretien.code
        ]

        return ["" if value is None else str(value) for value in description]


    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type du terre-plein """
        return self._type

    @property
    def materiau(self):
        """ Permet de retourner le type de matériau du terre-plein """
        return self._materiau

    @property
    def type_amenagement(self):
        """ Permet de retourner le type d'amenagement du terre-plein """
        return self._type_amenagement

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement du terre-plein par rapport à son RTSS. """
        return self._emplacement

    @property
    def emplacement_desservi(self):
        """ Permet de retourner l'emplacement du terre-plein par rapport à son RTSS. """
        return self._emplacement_desservi

    @property
    def rtss_desservi_debut(self):
        """ Permet de retourner le rtss desservi du début du terre-plein """
        return self._rtss_desservi_debut

    @property
    def rtss_desservi_fin(self):
        """ Permet de retourner le rtss desservi de la fin du terre-plein """
        return self._rtss_desservi_fin
    

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeTerrePlein):
        """
        Permet de définir le type du terre-plein

        Args:
            type (TypeTerrePlein): Le type du terre-plein
        """
        self._type = TypeTerrePlein.from_value(type)

    @type_amenagement.setter
    def type_amenagement(self, type_amenagement:TypeAmenagementTerrePlein):
        """
        Permet de définir le type d'aménagement du terre-plein

        Args:
            type (TypeAmenagementTerrePlein): Le type d'aménagement du terre-plein
        """
        self._type_amenagement = TypeAmenagementTerrePlein.from_value(type_amenagement)

    @materiau.setter
    def materiau(self, materiau:TypeMateriaux):
        """
        Permet de définir le type de materiau du terre-plein

        Args:
            materiau (TypeMateriaux): Le type de materiau du terre-plein
        """
        materiau = TypeMateriaux.from_value(materiau)
        if materiau in self.MATERIAUX: self._materiau = materiau
        else: raise ValueError(f"Le matériau {materiau} est pas un matériau possible pour un terre-plein.")

    @emplacement.setter
    def emplacement(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement du terre-plein rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement du terre-plein par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)

    @emplacement_desservi.setter
    def emplacement_desservi(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement du terre-plein rapport à son RTSS desservi.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement du terre-plein par rapport à son RTSS desservi
        """
        if emplacement is None: self._emplacement_desservi = None
        else: self._emplacement_desservi = TypeEmplacement.from_value(emplacement)

    @rtss_desservi_debut.setter
    def rtss_desservi_debut(self, rtss:RTSS):
        """
        Définir le RTSS desservie au début du terre-plein.

        Args:
            rtss (RTSS): le RTSS desservie au début du terre-plein
        """
        if rtss is None: self._rtss_desservi_debut = None
        else:
            try: self._rtss_desservi_debut = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @rtss_desservi_fin.setter
    def rtss_desservi_fin(self, rtss:RTSS):
        """
        Définir le RTSS desservie à la fin du terre-plein.

        Args:
            rtss (RTSS): le RTSS desservie à la fin du terre-plein
        """
        if rtss is None: self._rtss_desservi_fin = None
        else:
            try: self._rtss_desservi_fin = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")
