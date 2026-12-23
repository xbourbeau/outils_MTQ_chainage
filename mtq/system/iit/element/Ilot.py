# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ....geomapping.RTSS import RTSS
from ..geometry.ElementPolygoneIIT import ElementPolygoneIIT
from ..Global import EnumTypeIIT, TypeCodeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction, TypeMateriaux,
    TypeEmplacement, TypeSensReleves)

class TypeIlot(EnumTypeIIT):
    """ Types de terre-plein possible à IIT """
    SEPARATEUR = TypeCodeIIT("01", "Séparateur")
    DEVIATEUR = TypeCodeIIT("02", "Déviateur")

    def name(): return "Type de d'îlots"

class TypeAmenagementIlot(EnumTypeIIT):
    """ Types d'aménagement possible à IIT """
    BORDURE = TypeCodeIIT("01", "3 côtés avec bordure")
    STRUCTURE = TypeCodeIIT("02", "3 côtés avec structure surélevée")
    TROTTOIR = TypeCodeIIT("03", "3 côtés avec trottoir")
    NIVEAU = TypeCodeIIT("04", "3 côtés à niveau")
    BORDURE_STRUCTURE = TypeCodeIIT("05", "2 côtés avec bordure, 1 côté avec structure surélevée")
    STRUCTURE_BORDURE = TypeCodeIIT("06", "1 côté avec bordure, 2 côtés avec structure surélevée")
    BORDURE_TROTTOIR = TypeCodeIIT("07", "2 côtés avec bordure, 1 côté avec trottoir")
    TROTTOIR_BORDURE = TypeCodeIIT("08", "1 côté avec bordure, 2 côtés avec trottoir")
    BORDURE_NIVEAU = TypeCodeIIT("09", "2 côtés avec bordure, 1 côté à niveau")
    NIVEAU_BORDURE = TypeCodeIIT("10", "1 côté avec bordure, 2 côtés à niveau")
    STRUCTURE_TROTTOIR = TypeCodeIIT("11", "2 côtés avec structure surélevée, 1 côté avec trottoir")
    TROTTOIR_STRUCTURE = TypeCodeIIT("12", "1 côté avec structure surélevée, 2 côtés avec trottoir")
    STRUCTURE_NIVEAU = TypeCodeIIT("13", "2 côtés avec structure surélevée, 1 côté à niveau")
    NIVEAU_STRUCTURE = TypeCodeIIT("14", "1 côté avec structure surélevée, 2 côtés à niveau")
    TROTTOIR_NIVEAU = TypeCodeIIT("15", "2 côtés avec trottoir, 1 côté à niveau")
    NIVEAU_TROTTOIR = TypeCodeIIT("16", "1 côté avec trottoir, 2 côtés à niveau")
    NEW_JERSEY = TypeCodeIIT("17", "3 côtés avec New-Jersey")
    DEUX_BORDURES = TypeCodeIIT("18", "2 côtés avec bordure")
    DEUX_STRUCTURES = TypeCodeIIT("19", "2 côtés avec structure surélevée")
    DEUX_NIVEAUX = TypeCodeIIT("20", "2 côtés à niveau")
    BORDURE_FRANCHISSABLE = TypeCodeIIT("21", "2 côtés avec bordure, 1 côté avec bordure et bande franchissable")
    CIRCULAIRE = TypeCodeIIT("22", "Circulaire sans bande franchissable")
    CIRCULAIRE_FRANCHISSABLE = TypeCodeIIT("23", "Circulaire avec bande franchissable")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")

    @staticmethod
    def name(): return "Types d'aménagement d'îlot"

class Ilot(ElementPolygoneIIT):

    # Liste des matériaux pour un ilot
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

    __slots__ = ElementPolygoneIIT.__slots__ + (
        "_type", "_type_amenagement", "_materiau", "_emplacement", "_emplacement_desservi_debut", 
        "_rtss_desservi_debut", "_rtss_desservi_fin", "_emplacement_desservi_fin")

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeIlot=TypeIlot.SEPARATEUR,
            type_amenagement:TypeAmenagementIlot=TypeAmenagementIlot.NON_RELEVE,
            materiau:TypeMateriaux=TypeMateriaux.NON_RELEVE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            rtss_desservi_debut:RTSS=None,
            rtss_desservi_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            emplacement_desservi_debut:TypeEmplacement=None,
            emplacement_desservi_fin:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None):
        
        super().__init__(
            element=TypeElement.ILOT,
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
        self.emplacement_desservi_debut = emplacement_desservi_debut
        self.emplacement_desservi_fin = emplacement_desservi_fin

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484206048&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        return {
            "RTSS de debut": "rtss_debut",
            "RTSS de fin": "rtss_fin",
            "Sens de releve": "sens_releve",
            "Emplacement": "emplacement",
            "Organisme responsable de la gestion": "gestion",
            "Organisme responsable de l'entretien": "entretien",
            "Type d'ilot": "type",
            "Materiaux": "materiau",
            "Type d'aménagement": "type_amenagement"}

    def attributs_optionnel(self):
        if self.type == TypeIlot.SEPARATEUR:
            return {}
        else:
            return {
                "RTSS desservi de début": "rtss_desservi_debut",
                "RTSS desservi de fin": "rtss_desservi_fin",
                "Emplacement du RTSS desservi début": "emplacement_desservi_debut",
                "Emplacement du RTSS desservi fin": "emplacement_desservi_fin"
            }   

    def description(self):
        """ Retourner la liste des attributs de description de l'îlot """
        description =  [
            None, # Numéro du musoire
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getRoute(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getTroncon(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getSection(),
            None if self.rtss_desservi_debut is None else RTSS(self.rtss_desservi_debut).getSousSection(),
            self.emplacement.code,
            None if self.emplacement_desservi_debut is None else self.emplacement_desservi_debut.code,
            None if self.emplacement_desservi_fin is None else self.emplacement_desservi_fin.code,
            self.type.code,
            self.gestion.code,
            self.entretien.code,
            self.type_amenagement.code,
            self.materiau.code,
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getRoute(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getTroncon(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getSection(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getSousSection(),
        ]
        
        return ["" if value is None else str(value) for value in description]


    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type de l'îlot """
        return self._type

    @property
    def materiau(self):
        """ Permet de retourner le type de matériau de l'îlot """
        return self._materiau

    @property
    def type_amenagement(self):
        """ Permet de retourner le type d'amenagement de l'îlot """
        return self._type_amenagement

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement de l'îlot par rapport à son RTSS. """
        return self._emplacement

    @property
    def emplacement_desservi_debut(self):
        """ Permet de retourner l'emplacement de l'îlot par rapport à son RTSS de début. """
        return self._emplacement_desservi_debut

    @property
    def emplacement_desservi_fin(self):
        """ Permet de retourner l'emplacement de l'îlot par rapport à son RTSS de fin. """
        return self._emplacement_desservi_fin

    @property
    def rtss_desservi_debut(self):
        """ Permet de retourner le rtss desservi du début de l'îlot """
        return self._rtss_desservi_debut

    @property
    def rtss_desservi_fin(self):
        """ Permet de retourner le rtss desservi de la fin de l'îlot """
        return self._rtss_desservi_fin
    

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeIlot):
        """
        Permet de définir le type de l'îlot

        Args:
            type (TypeTerrePlein): Le type de l'îlot
        """
        self._type = TypeIlot.from_value(type)

    @type_amenagement.setter
    def type_amenagement(self, type_amenagement:TypeAmenagementIlot):
        """
        Permet de définir le type d'aménagement de l'îlot

        Args:
            type (TypeAmenagementIlot): Le type d'aménagement de l'îlot
        """
        self._type_amenagement = TypeAmenagementIlot.from_value(type_amenagement)

    @materiau.setter
    def materiau(self, materiau:TypeMateriaux):
        """
        Permet de définir le type de materiau de l'îlot

        Args:
            materiau (TypeMateriaux): Le type de materiau de l'îlot
        """
        materiau = TypeMateriaux.from_value(materiau)
        if materiau in self.MATERIAUX: self._materiau = materiau
        else: raise ValueError(f"Le matériau {materiau} est pas un matériau possible pour de l'îlot.")

    @emplacement.setter
    def emplacement(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement de l'îlot rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de l'îlot par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)

    @emplacement_desservi_debut.setter
    def emplacement_desservi_debut(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement de l'îlot rapport à son RTSS desservi de début.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de l'îlot par rapport à son RTSS desservi de début
        """
        if emplacement is None: self._emplacement_desservi_debut = None
        else: self._emplacement_desservi_debut = TypeEmplacement.from_value(emplacement)

    @emplacement_desservi_fin.setter
    def emplacement_desservi_fin(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement de l'îlot rapport à son RTSS desservi de fin.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de l'îlot par rapport à son RTSS desservi de fin
        """
        if emplacement is None: self._emplacement_desservi_fin = None
        else: self._emplacement_desservi_fin = TypeEmplacement.from_value(emplacement)

    @rtss_desservi_debut.setter
    def rtss_desservi_debut(self, rtss:RTSS):
        """
        Définir le RTSS desservie au début de l'îlot.

        Args:
            rtss (RTSS): le RTSS desservie au début de l'îlot
        """
        if rtss is None: self._rtss_desservi_debut = None
        else:
            try: self._rtss_desservi_debut = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @rtss_desservi_fin.setter
    def rtss_desservi_fin(self, rtss:RTSS):
        """
        Définir le RTSS desservie à la fin de l'îlot.

        Args:
            rtss (RTSS): le RTSS desservie à la fin de l'îlot
        """
        if rtss is None: self._rtss_desservi_fin = None
        else:
            try: self._rtss_desservi_fin = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")
