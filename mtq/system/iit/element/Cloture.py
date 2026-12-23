# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ....geomapping.RTSS import RTSS
from ..geometry.ElementLineaireIIT import ElementLineaireIIT
from ..Global import EnumTypeIIT, TypeCodeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction,
    TypeLiaisonTerrePlein, TypeEmplacement, TypeSensReleves)

class TypeCloture(EnumTypeIIT):
    """ Types de clôture """
    GRILLAGE_BOIS = TypeCodeIIT("01", "Clôture grillagée sur poteaux de bois")
    GRILLAGE_ACIER = TypeCodeIIT("02", "Clôture grillagée sur poteaux d'acier")
    GRILLAGE_ACIER_GALVANISE = TypeCodeIIT("03", "Clôture grillagée sur poteaux d'acier galvanisé (non-accès)")
    MAILLES_BARRE = TypeCodeIIT("04", "Clôture à mailles avec barre de support")
    MAILLES_FIL = TypeCodeIIT("05", "Clôture à mailles avec fils de support")
    ECRAN_METAL = TypeCodeIIT("06", "Écran anti-éblouissement en métal déployé")
    ECRAN_AILERONS = TypeCodeIIT("07", "Écran anti-éblouissement à ailerons verticaux")
    REPERE_EMPRISE = TypeCodeIIT("08", "Repère d'emprise")
    FIL_BARBELE_BOIS = TypeCodeIIT("09", "Clôture à fils barbelé sur poteaux de bois")
    FIL_BARBELE_ACIER = TypeCodeIIT("10", "Clôture à fils barbelé sur poteaux d'acier")
    FIL_BARBELE_GALVANISE = TypeCodeIIT("11", "Clôture à fils barbelé sur poteaux d'acier galvanisé")
    ELECTRIQUE_FAUNE = TypeCodeIIT("12", "Clôture électrique pour la grande faune")
    METALLIQUE_FAUNE = TypeCodeIIT("13", "Clôture métallique pour la grande faune")
    GARDE_CORPS = TypeCodeIIT("14", "Garde-corps")
    BARRIERE_VEHICULE = TypeCodeIIT("15", "Barrière pour véhicules")
    BARRIERE_PIETON = TypeCodeIIT("16", "Barrière pour piétons")
    PASSAGE_CERVIDE = TypeCodeIIT("17", "Passage anti-cervidés")
    SORTIE_FAUNE = TypeCodeIIT("18", "Sortie d'urgence pour grande faune")
    MAILLES_BARBELE = TypeCodeIIT("19", "Clôture à mailles serrées et fils barbelés au sommet")
    RETENTION_DEBRIS = TypeCodeIIT("20", "Clôture pour rétention de débris")
    PARE_NEIGE = TypeCodeIIT("21", "Clôture pare-neige - Permanent")
    ACCES_MOTONEIGE = TypeCodeIIT("23", "Barrière d'accès pour motoneiges")
    SORTIE_FAUNE_RAMPE = TypeCodeIIT("24", "Sortie d'urgence faunique - Rampe de fuite (sautoir)")
    SORTIE_FAUNE_BARRIERE = TypeCodeIIT("25", "Sortie d'urgence faunique - Barrière à sens unique")
    PETITE_FAUNE_METALLIQUE = TypeCodeIIT("26","Clôture d'exclusion petite / moyenne faune - Métallique")
    PETITE_FAUNE = TypeCodeIIT("27", "Clôture d'exclusion petite / moyenne faune - Autres types")
    HERPETOFAUNE = TypeCodeIIT("28", "Clôture d'exclusion pour herpétofaune")
    RAMPE_HERPETOFAUNE = TypeCodeIIT("29","Rampe de fuite - Herpétofaune")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")

    @staticmethod
    def name(): return "Types de clôture"

class Cloture(ElementLineaireIIT):

    __slots__ = ElementLineaireIIT.__slots__ + (
        "_type", "_espacement_poteau", "_liaison_terre_plein", "_emplacement", "_rtss_desservi_debut",
        "_rtss_desservi_fin", "_emplacement_desservi", "_hauteur")

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeCloture=TypeCloture.NON_RELEVE,
            liaison_terre_plein:TypeLiaisonTerrePlein=None,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None,
            rtss_desservi_debut:RTSS=None,
            rtss_desservi_fin:RTSS=None,
            emplacement_desservi:TypeEmplacement=None,
            espacement_poteau:int=None,
            hauteur:int=None):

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
        self.liaison_terre_plein = liaison_terre_plein
        self.rtss_debut = rtss_debut
        self.rtss_fin = rtss_fin
        self.emplacement = emplacement
        self.rtss_desservi_debut = rtss_desservi_debut
        self.rtss_desservi_fin = rtss_desservi_fin
        self.emplacement_desservi = emplacement_desservi
        self.espacement_poteau = espacement_poteau
        self.hauteur = hauteur

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484206012&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        attributs = {
                "RTSS de debut": self.rtss_debut,
                "Sens de releve": self.sens_releve,
                "Emplacement": self.emplacement,
                "Type de clôture": self.type,
        }
        if self.type in (TypeCloture.GRILLAGE_ACIER, TypeCloture.GRILLAGE_BOIS, TypeCloture.MAILLES_BARRE,
                         TypeCloture.PASSAGE_CERVIDE, TypeCloture.PETITE_FAUNE, TypeCloture.PETITE_FAUNE_METALLIQUE,
                         TypeCloture.HERPETOFAUNE):
            attributs["RTSS de fin"] = self.rtss_fin
            attributs["Organisme responsable de la gestion"] = self.gestion
            attributs["Organisme responsable de l'entretien"] = self.entretien
        else: raise Exception(f"Le type {self.type} n'est pas encore défini.")

        return attributs


    def attributs_optionnel(self):
        if self.type in (TypeCloture.GRILLAGE_ACIER, TypeCloture.GRILLAGE_BOIS, TypeCloture.MAILLES_BARRE,
                        TypeCloture.PASSAGE_CERVIDE, TypeCloture.PETITE_FAUNE, TypeCloture.PETITE_FAUNE_METALLIQUE,
                        TypeCloture.HERPETOFAUNE):
            return {
                "Liaison terre-plein": self.liaison_terre_plein,
                "Espacement des poteaux": self.espacement_poteau,
                "Hauteur": self.hauteur
            }
        else: raise Exception(f"Le type {self.type} n'est pas encore défini.")

    def description(self):
        """ Retourner la liste des attributs de description de la bordure """
        description = [

        ]
    
        return ["" if value is None else str(value) for value in description]

    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type de la cloture """
        return self._type

    @property
    def espacement_poteau(self):
        """ Permet de retourner l'espacement des poteaux de la cloture """
        return self._espacement_poteau

    @property
    def liaison_terre_plein(self):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour la cloture """
        return self._liaison_terre_plein

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement de la cloture par rapport à son RTSS. """
        return self._emplacement

    @property
    def rtss_desservi_debut(self):
        """ Permet de retourner le RTSS desservie au début de la cloture """
        return self._rtss_desservi_debut

    @property
    def rtss_desservi_fin(self):
        """ Permet de retourner le RTSS desservie à la fin de la cloture """
        return self._rtss_desservi_fin

    @property
    def emplacement_desservi(self):
        """ Permet de retourner l'emplacement de la cloture par rapport à son RTSS desservi. """
        return self._emplacement_desservi

    @property
    def hauteur(self):
        """ Permet de retourner la hauteur de la cloture. """
        return self._hauteur

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeCloture):
        """
        Permet de définir le type de la cloture

        Args:
            type (TypeCloture): Le type de la cloture
        """
        self._type = TypeCloture.from_value(type)

    @emplacement.setter
    def emplacement(self, emplacement):
        """
        Définir l'emplacement de la cloture par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de la cloture par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)

    @liaison_terre_plein.setter
    def liaison_terre_plein(self, liaison:TypeLiaisonTerrePlein):
        """
        Permet de définir le type de liaison avec terre plein ou ilot pour la cloture

        Args:
            liaison (TypeLiaisonTerrePlein): Le type de liaison avec terre plein ou ilot pour la cloture
        """
        self._liaison_terre_plein = TypeLiaisonTerrePlein.from_value(liaison)

    @rtss_desservi_debut.setter
    def rtss_desservi_debut(self, rtss:RTSS):
        """
        Définir le RTSS desservie au début de la cloture.

        Args:
            rtss (RTSS): le RTSS desservie au début de la cloture
        """
        if rtss is None: self._rtss_desservi_debut = None
        else:
            try: self._rtss_desservi_debut = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @rtss_desservi_fin.setter
    def rtss_desservi_fin(self, rtss:RTSS):
        """
        Définir le RTSS desservie à la fin de la cloture.

        Args:
            rtss (RTSS): le RTSS desservie à la fin de la cloture
        """
        if rtss is None: self._rtss_desservi_fin = None
        else:
            try: self._rtss_desservi_fin = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @emplacement_desservi.setter
    def emplacement_desservi(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement de la cloture par rapport à son RTSS desservi.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de la cloture par rapport à son RTSS desservi
        """
        if emplacement is None: self._emplacement_desservi = None
        else: self._emplacement_desservi = TypeEmplacement.from_value(emplacement)

    @espacement_poteau.setter
    def espacement_poteau(self, espacement_poteau:int):
        """
        Définir l'espacement des poteaux de la cloture

        Args:
            hauteur (int): L'espacement des poteaux de la cloture
        """
        if espacement_poteau is None: self._espacement_poteau = None
        else: 
            try: self._espacement_poteau = int(espacement_poteau)
            except Exception as e: raise TypeError(f"L'espacement des poteaux doit être un entier: {espacement_poteau}")

    @hauteur.setter
    def hauteur(self, hauteur:int):
        """
        Définir la hauteur de la cloture

        Args:
            hauteur (int): La hauteur de la cloture
        """
        if hauteur is None: self._hauteur = None
        else: 
            try: self._hauteur = int(hauteur)
            except Exception as e: raise TypeError(f"La hauteur doit être un entier: {hauteur}")