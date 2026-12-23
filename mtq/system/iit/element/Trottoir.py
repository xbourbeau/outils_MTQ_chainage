# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ..geometry.ElementLineaireIIT import ElementLineaireIIT
from ....geomapping.RTSS import RTSS

from ..Global import EnumTypeIIT, TypeCodeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction, TypeMateriaux,
    TypeLiaisonTerrePlein, TypeEmplacement, TypeSensReleves)

class TypeTrottoir(EnumTypeIIT):
    """ Types de trotoir possible à IIT """
    TROTTOIR_BORDURE = TypeCodeIIT("01", "Trottoir et bordure contigus")
    TROTTOIR = TypeCodeIIT("02", "Trottoir sans bordure")
    TROTTOIR_BORDURE_MONO = TypeCodeIIT("03", "Trottoir et bordure monolithiques")
    TRAVERSE = TypeCodeIIT("04", "Traverse piétonnière")
    AVANCE_TROTTOIR_BORDURE = TypeCodeIIT("05", "Avancé de trottoir et bordure contigus")
    AVANCE_TROTTOIR = TypeCodeIIT("06", "Avancé de trottoir sans bordure")
    AVANCE_TROTTOIR_BORDURE_MONO = TypeCodeIIT("07", "Avancé de trottoir et bordure monolithiques")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")

    @staticmethod
    def name(): return "Types de trottoire"

class Trottoir(ElementLineaireIIT):

    # Liste des matériaux l'élément
    MATERIAUX = {
        TypeMateriaux.ENROBE_BITUMINEUX,
        TypeMateriaux.BETON_1,
        TypeMateriaux.BOIS,
        TypeMateriaux.PAVE,
        TypeMateriaux.PAVE_BLOC,
        TypeMateriaux.PAVE_PIERRE,
        TypeMateriaux.PIERRE_CIMENT,
        TypeMateriaux.SAC_SABLE,
        TypeMateriaux.NON_RELEVE
    }

    __slots__ = ElementLineaireIIT.__slots__ + (
        "_type", "_materiau", "_liaison_terre_plein", "_emplacement", "_largeur",
        "_nbr_entre", "_nbr_entre_adapte")

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeTrottoir=TypeTrottoir.NON_RELEVE,
            materiau:TypeMateriaux=TypeMateriaux.NON_RELEVE,
            liaison_terre_plein:TypeLiaisonTerrePlein=TypeLiaisonTerrePlein.NON_RELEVE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None,
            largeur:int=None,
            nbr_entre:int=None,
            nbr_entre_adapte:int=None):
        
        super().__init__(
            element=TypeElement.TROT,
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
        self.largeur = largeur
        self.nbr_entre = nbr_entre
        self.nbr_entre_adapte = nbr_entre_adapte

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484189657&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        return {
            "RTSS de debut": "rtss_debut",
            "RTSS de fin": "rtss_fin",
            "Sens de releve": "sens_releve",
            "Emplacement": "emplacement",
            "Organisme responsable de la gestion": "gestion",
            "Organisme responsable de l'entretien": "entretien",
            "Type de trottoir": "type",
            "Materiaux": "materiau",
            "Code de liaison terre-plein": "liaison_terre_plein",
            "Largeur du trottoir": "largeur"
        }

    def attributs_optionnel(self):
        return {
            "Nombre d'entrée": "nbr_entre",
            "Nombre d'entrée pour personne à mobilité réduite": "nbr_entre_adapte",
        }

    def setLargeur(self, largeur:int):
        """
        Définir la largeur de la trottoir

        Args:
            largeur (float): La largeur de la trottoir en mètre
        """
        if largeur is None: self.largeur = None
        else:
            try:self.largeur = int(largeur)
            except ValueError:raise ValueError(f"La largeur {largeur} est invalide. Elle doit être un nombre.")

    def description(self):
        """ Retourner la liste des attributs de description de la trottoir """
        description = [
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            self.sens_releve.code,
            self.emplacement.code,
            self.liaison_terre_plein.code,
            self.type.code,
            self.gestion.code,
            self.entretien.code,
            self.materiau.code,
            self.largeur,
            self.nbr_entre,
            self.nbr_entre_adapte,
            self.rtss_fin.getRoute(),
            self.rtss_fin.getTroncon(),
            self.rtss_fin.getSection(),
            self.rtss_fin.getSousSection()
        ]
    
        return ["" if value is None else str(value) for value in description]


    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type du trottoir """
        return self._type

    @property
    def materiau(self):
        """ Permet de retourner le type de matériau du trottoir """
        return self._materiau

    @property
    def liaison_terre_plein(self):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour le trottoir """
        return self._liaison_terre_plein

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement de la trottoir par rapport à son RTSS. """
        return self._emplacement

    @property
    def largeur(self):
        """ Permet de retourner la largeur du trottoir. """
        return self._largeur

    @property
    def nbr_entre(self):
        """ Permet de retourner le nombre d'entrée du trottoir. """
        return self._nbr_entre

    @property
    def nbr_entre_adapte(self):
        """Permet de retourner le nombre d'entrée pour prersonne à mobilité réduite du trottoir. """
        return self._nbr_entre_adapte

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeTrottoir):
        """
        Permet de définir le type du trottoir

        Args:
            type (TypeTrottoir): Le type du trottoir
        """
        self._type = TypeTrottoir.from_value(type)

    @materiau.setter
    def materiau(self, materiau:TypeMateriaux):
        """
        Permet de définir le type de materiau du trottoir

        Args:
            materiau (TypeMateriaux): Le type de materiau du trottoir
        """
        materiau = TypeMateriaux.from_value(materiau)
        if materiau in self.MATERIAUX: self._materiau = materiau
        else: raise ValueError(f"Le matériau {materiau} est pas un matériau possible pour un trottoir.")

    @emplacement.setter
    def emplacement(self, emplacement):
        """
        Définir l'emplacement du trottoir par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement du trottoir par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)

    @liaison_terre_plein.setter
    def liaison_terre_plein(self, liaison:TypeLiaisonTerrePlein):
        """
        Permet de définir le type de liaison avec terre plein ou ilot pour le trottoir

        Args:
            liaison (TypeLiaisonTerrePlein): Le type de liaison avec terre plein ou ilot pour le trottoir
        """
        self._liaison_terre_plein = TypeLiaisonTerrePlein.from_value(liaison)

    @largeur.setter
    def largeur(self, largeur:int):
        """
        Définir la largeur de la trottoir

        Args:
            largeur (int): La largeur de la trottoir en milimètre
        """
        if largeur is None: self.largeur = None
        else:
            try: self._largeur = int(largeur)
            except Exception: raise TypeError(f"La largeur {largeur} est invalide. Elle doit être un nombre.")

    @nbr_entre.setter
    def nbr_entre(self, nbr_entre:int):
        """
        Définir le nombre d'entrée sur le trottoir.

        Args:
            nbr_entre (int): Le nombre d'entrée sur le trottoir.
        """
        if nbr_entre is None: self._nbr_entre = None
        else: 
            try: self._nbr_entre = int(nbr_entre)
            except Exception: raise TypeError(f"Le nombre d'entrée ({nbr_entre}) est invalide. Elle doit être un nombre.")

    @nbr_entre_adapte.setter
    def nbr_entre_adapte(self, nbr_entre_adapte:int):
        """
        Définir le nombre d'entrée sur le trottoir.

        Args:
            nbr_entre_adapte (int): Le nombre d'entrée sur le trottoir.
        """
        if nbr_entre_adapte is None: self._nbr_entre_adapte = None
        else: 
            try: self._nbr_entre_adapte = int(nbr_entre_adapte)
            except Exception: raise TypeError(f"Le nombre d'entrée pour personne à mobilité réduite ({nbr_entre_adapte}) est invalide. Elle doit être un nombre.")