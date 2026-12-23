# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ...geometry.ElementLineaireIIT import ElementLineaireIIT
from ...Global import TypeIIT, EnumTypeIIT, TypeCodeIIT
from ...Types import (TypeElement, TypeTransaction, TypeOrganisme,
                     TypeSensReleves, TypeEmplacement, TypeLiaisonTerrePlein)
from .....geomapping.RTSS import RTSS

class TypeElementDivers(EnumTypeIIT):
    """ Type d'éléments divers possible à IIT """
    GELMETRE = TypeCodeIIT("01", "Gelmètre")
    ABRIBUS = TypeCodeIIT("02", "Abribus")
    ACCES = TypeCodeIIT("03", "Accès")
    BOITE_POSTAL = TypeCodeIIT("04", "Boîte postale")
    ARBRE = TypeCodeIIT("05", "Arbre")
    POTEAU = TypeCodeIIT("06", "Poteau")
    VANNE = TypeCodeIIT("08", "Boîte de vanne")
    BORNE_FONTAINE = TypeCodeIIT("09", "Borne-fontaine")
    BATIMENT = TypeCodeIIT("10", "Bâtiment")
    MUR_SOUTENEMENT = TypeCodeIIT("11", "Mur de soutènement")
    PILIER = TypeCodeIIT("12", "Pilier")
    PUIT_ACCES = TypeCodeIIT("13", "Puits d'accès")
    REPERE_GEODESIQUE = TypeCodeIIT("14", "Repère géodésique")
    ROCHER = TypeCodeIIT("15", "Rocher")
    KM_ETALON = TypeCodeIIT("16", "Kilomètre d'étalonnage")
    TALUS = TypeCodeIIT("17", "Talus abrupt")
    TALUS_EAU = TypeCodeIIT("18", "Talus abrupt avec fond d'eau")
    TELEPHONE_URGENCE = TypeCodeIIT("19", "Téléphone d'urgence")
    BARRAGE = TypeCodeIIT("21", "Barrage")
    PYLONE = TypeCodeIIT("22", "Pylône")
    COURS_EAU = TypeCodeIIT("23", "Cours d'eau et décharge")
    HAUBAN = TypeCodeIIT("24", "Hauban et jambe de force")
    PASSAGE = TypeCodeIIT("26", "Passage pour piéton et animaux")
    MEMBRANE = TypeCodeIIT("27", "Membrane imperméabilisante")
    CABLE_SOUTERRAIN = TypeCodeIIT("28", "Conduite et câble souterrain")
    BARRIERE = TypeCodeIIT("29", "Barrière d'accès")
    PONCEAU_ABONDONNE = TypeCodeIIT("30", "Ponceau abandonné")
    MUR_PROTECTION = TypeCodeIIT("31", "Mur de protection")
    ANTENNE  = TypeCodeIIT("33", "Antenne de télécommunication")
    BGRS_L = TypeCodeIIT("32", "BGRS_L")
    SEPARATEUR_VOIE = TypeCodeIIT("35", "Séparateur de voie")

    @staticmethod
    def name(): return "Types d'éléments divers"

class SousTypePassage(EnumTypeIIT):
    PASSAGE_GRANDE_FAUNE = TypeCodeIIT("27", "Passage grande faune")
    PASSAGE_FAUNE = TypeCodeIIT("28", "Passage petite et moyenne faune")
    PASSAGE_HERPETOFAUNE = TypeCodeIIT("29", "Passage pour herpétofaune")
    PASSAGE_POISSON = TypeCodeIIT("30", "Passage pour poissons")
    PASSAGE_PIETON = TypeCodeIIT("58", "Passage pour piéton")


class ElementDiversLineaire(ElementLineaireIIT):
    """ Élément d'inventaire Divers"""

    __slots__ = ElementLineaireIIT.__slots__ + (
        "_direction_voie_debut", "_type_voie_debut", "_cote_voie_debut",
        "_sequence_voie_debut", "_id_voie_debut", "_direction_voie_fin",
        "_type_voie_fin", "_cote_voie_fin", "_sequence_voie_fin",
        "_id_voie_fin", "_emplacement_debut", "_emplacement_fin",
        "_liaison_terre_plein", "_type", "_sous_type",
        "_permission", "_largeur", "_hauteur",
        "_degagement_lateral_debut", "_degagement_lateral_fin", "_hauteur_remblais",
        "_type_remplissage")

    def __init__(
            self, 
            id_iit:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            sens_releve:TypeSensReleves=None
        ):

        super().__init__(
            element=TypeElement.ELEM,
            id_iit=id_iit,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            geom=geom,
            sens_releve=sens_releve
        )
        # Définir le RTSS de début
        self.set_rtss_debut = rtss_debut

    # ======================= Property =======================
    @property
    def direction_voie_debut(self):
        """ Permet de retourner la direction de la voie du début de l'élément divers. """
        return self._direction_voie_debut

    @property
    def type_voie_debut(self):
        """ Permet de retourner le type de la voie du début de l'élément divers. """
        return self._type_voie_debut

    @property
    def cote_voie_debut(self):
        """ Permet de retourner le côté de la voie du début de l'élément divers. """
        return self._cote_voie_debut

    @property
    def sequence_voie_debut(self):
        """ Permet de retourner la séquence de la voie du début de l'élément divers. """
        return self._sequence_voie_debut

    @property
    def id_voie_debut(self):
        """ Permet de retourner l'identifiant de la voie du début de l'élément divers. """
        return self._id_voie_debut

    @property
    def direction_voie_fin(self):
        """ Permet de retourner la direction de la voie de la fin de l'élément divers. """
        return self._direction_voie_fin

    @property
    def type_voie_fin(self):
        """ Permet de retourner le type de la voie de la fin de l'élément divers. """
        return self._type_voie_fin

    @property
    def cote_voie_fin(self):
        """ Permet de retourner le côté de la voie de la fin de l'élément divers. """
        return self._cote_voie_fin

    @property
    def sequence_voie_fin(self):
        """ Permet de retourner la séquence de la voie de la fin de l'élément divers. """
        return self._sequence_voie_fin

    @property
    def id_voie_fin(self):
        """ Permet de retourner l'identifiant de la voie de la fin de l'élément divers. """
        return self._id_voie_fin

    @property
    def emplacement_debut(self):
        """ Permet de retourner l'emplacement de début de l'élément divers par rapport à son RTSS. """
        return self._emplacement_debut

    @property
    def emplacement_fin(self):
        """ Permet de retourner l'emplacement de fin de l'élément divers par rapport à son RTSS. """
        return self._emplacement_fin

    @property
    def liaison_terre_plein(self):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour la bordure """
        return self._liaison_terre_plein

    @property
    def type(self):
        """ Permet de retourner le type d'élément divers """
        return self._type

    @property
    def sous_type(self):
        """ Permet de retourner le sous type d'élément divers """
        return self._sous_type

    @property
    def permission(self):
        """ Permet de retourner le numéro de référence de la permission pour l'élément divers """
        return self._permission

    @property
    def largeur(self):
        """ Permet de retourner la largueur ou diamètres de l'élément divers """
        return self._largeur

    @property
    def hauteur(self):
        """ Permet de retourner la hauteur de l'élément divers """
        return self._hauteur

    @property
    def degagement_lateral_debut(self):
        """ Permet de retourner le dégagement latéral du début de l'élément divers """
        return self._degagement_lateral_debut

    @property
    def degagement_lateral_fin(self):
        """ Permet de retourner le dégagement latéral de fin de l'élément divers """
        return self._degagement_lateral_fin

    @property
    def hauteur_remblais(self):
        """ Permet de retourner la hauteur de remblais de l'élément divers """
        return self._hauteur_remblais

    @property
    def type_remplissage(self):
        """ Permet de retourner le type de remplissage de l'élément divers """
        return self._type_remplissage

    # ======================= Setter =======================
    @direction_voie_debut.setter
    def set_direction_voie_debut(self, direction_voie_debut):
        """ Permet de retourner la direction de la voie du début de l'élément divers. """
        self._direction_voie_debut = direction_voie_debut

    @type_voie_debut.setter
    def set_type_voie_debut(self, type_voie_debut):
        """ Permet de retourner le type de la voie du début de l'élément divers. """
        self._type_voie_debut = type_voie_debut

    @cote_voie_debut.setter
    def set_cote_voie_debut(self, cote_voie_debut):
        """ Permet de retourner le côté de la voie du début de l'élément divers. """
        self._cote_voie_debut = cote_voie_debut

    @sequence_voie_debut.setter
    def set_sequence_voie_debut(self, sequence_voie_debut):
        """ Permet de retourner la séquence de la voie du début de l'élément divers. """
        self._sequence_voie_debut = sequence_voie_debut

    @id_voie_debut.setter
    def set_id_voie_debut(self, id_voie_debut):
        """ Permet de retourner l'identifiant de la voie du début de l'élément divers. """
        self._id_voie_debut = id_voie_debut

    @direction_voie_fin.setter
    def set_direction_voie_fin(self, direction_voie_fin):
        """ Permet de retourner la direction de la voie de la fin de l'élément divers. """
        self._direction_voie_fin = direction_voie_fin

    @type_voie_fin.setter
    def set_type_voie_fin(self, type_voie_fin):
        """ Permet de retourner le type de la voie de la fin de l'élément divers. """
        self._type_voie_fin = type_voie_fin

    @cote_voie_fin.setter
    def set_cote_voie_fin(self, cote_voie_fin):
        """ Permet de retourner le côté de la voie de la fin de l'élément divers. """
        self._cote_voie_fin = cote_voie_fin

    @sequence_voie_fin.setter
    def set_sequence_voie_fin(self, sequence_voie_fin):
        """ Permet de retourner la séquence de la voie de la fin de l'élément divers. """
        self._sequence_voie_fin = sequence_voie_fin

    @id_voie_fin.setter
    def set_id_voie_fin(self, id_voie_fin):
        """ Permet de retourner l'identifiant de la voie de la fin de l'élément divers. """
        self._id_voie_fin = id_voie_fin

    @emplacement_debut.setter
    def set_emplacement_debut(self, emplacement_debut:TypeEmplacement):
        """ Permet de retourner l'emplacement de début de l'élément divers par rapport à son RTSS. """
        if emplacement_debut is None: self._emplacement_debut = emplacement_debut
        else: self._emplacement_debut = TypeEmplacement.from_value(emplacement_debut)

    @emplacement_fin.setter
    def set_emplacement_fin(self, emplacement_fin:TypeEmplacement):
        """ Permet de retourner l'emplacement de fin de l'élément divers par rapport à son RTSS. """
        if emplacement_fin is None: self._emplacement_fin = emplacement_fin 
        else: self._emplacement_fin = TypeEmplacement.from_value(emplacement_fin)

    @liaison_terre_plein.setter
    def set_liaison_terre_plein(self, liaison_terre_plein:TypeLiaisonTerrePlein):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour la bordure """
        if liaison_terre_plein is None: self._liaison_terre_plein = liaison_terre_plein 
        else: self._liaison_terre_plein = TypeLiaisonTerrePlein.from_value(liaison_terre_plein)

    @type.setter
    def set_type(self, type):
        """ Permet de retourner le type d'élément divers """
        self._type = TypeElementDivers.from_value(type)

    @sous_type.setter
    def set_sous_type(self, sous_type):
        """ Permet de retourner le sous type d'élément divers """
        self._sous_type = sous_type

    @permission.setter
    def set_permission(self, permission):
        """ Permet de retourner le numéro de référence de la permission pour l'élément divers """
        self._permission = permission

    @largeur.setter
    def set_largeur(self, largeur):
        """ Permet de retourner la largueur ou diamètres de l'élément divers """
        self._largeur = largeur

    @hauteur.setter
    def set_hauteur(self, hauteur):
        """ Permet de retourner la hauteur de l'élément divers """
        self._hauteur = hauteur

    @degagement_lateral_debut.setter
    def set_degagement_lateral_debut(self, degagement_lateral_debut):
        """ Permet de retourner le dégagement latéral du début de l'élément divers """
        self._degagement_lateral_debut = degagement_lateral_debut

    @degagement_lateral_fin.setter
    def set_degagement_lateral_fin(self, degagement_lateral_fin):
        """ Permet de retourner le dégagement latéral de fin de l'élément divers """
        self._degagement_lateral_fin = degagement_lateral_fin

    @hauteur_remblais.setter
    def set_hauteur_remblais(self, hauteur_remblais):
        """ Permet de retourner la hauteur de remblais de l'élément divers """
        self._hauteur_remblais = hauteur_remblais

    @type_remplissage.setter
    def set_type_remplissage(self, type_remplissage):
        """ Permet de retourner le type de remplissage de l'élément divers """
        self._type_remplissage = type_remplissage