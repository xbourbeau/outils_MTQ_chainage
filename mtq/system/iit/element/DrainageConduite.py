# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ....geomapping.RTSS import RTSS
from ..geometry.ElementLineaireIIT import ElementLineaireIIT
from ..Global import EnumTypeIIT, TypeCodeIIT, TypeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction, TypeMateriaux,
    TypeLiaisonTerrePlein, TypeEmplacement, TypeSensReleves)

class TypeDrainageConduite(EnumTypeIIT):
    """ Types de drainage conduite possible à IIT """
    PONCEAU_TRANS = TypeCodeIIT("01", "Ponceau transversal")
    DALOT = TypeCodeIIT("07", "Dalot et rigole")
    EGOUT_PLUVIAL = TypeCodeIIT("08", "Conduite d'égout pluvial")
    DRAIN = TypeCodeIIT("09", "Drain")
    CANIVEAU = TypeCodeIIT("11", "Caniveau et puisard linéaire")
    PONCEAU_LONG = TypeCodeIIT("12", "Ponceau longitudinal")
    TUYAU_RACCORDEMENT = TypeCodeIIT("13", "Tuyau de raccordement")
    TUYAU_RACCORDEMENT_FOSSE = TypeCodeIIT("15", "Tuyau de raccordement fossé")
    FOSSE = TypeCodeIIT("18", "Fossé et noue")
    BANDE_VEGETATION = TypeCodeIIT("19", "Bande de végétation filtrante")

    @staticmethod
    def name(): return "Types de drainage conduite"

class SousTypeDrainageConduite(EnumTypeIIT):
    """ Sous-types de drainage conduite possible à IIT """
    # Ponceaux et conduites
    DALLE_BETON = TypeCodeIIT("35", "Dalle / Béton")
    DALLE_PIERRE = TypeCodeIIT("16", "Dalle / Pierre")
    DALLE_BOIS = TypeCodeIIT("36", "Dalle / Bois")

    PORTIQUE_BETON = TypeCodeIIT("37", "Portique / Béton")

    RECT_BETON_PREFAB_GOUSSET = TypeCodeIIT("38", "Rectangulaire / Béton préfabriqué avec gousset")
    RECT_BETON_PREFAB_SANS_GOUSSET = TypeCodeIIT("39", "Rectangulaire / Béton préfabriqué sans gousset")
    RECT_BETON_COULE_GOUSSET = TypeCodeIIT("40", "Rectangulaire / Béton coulé en place avec gousset")
    RECT_BETON_COULE_SANS_GOUSSET = TypeCodeIIT("41", "Rectangulaire / Béton coulé en place sans gousset")
    RECT_BOIS = TypeCodeIIT("42", "Rectangulaire / Bois")

    CIRC_TBA = TypeCodeIIT("02", "Circulaire / Béton (TBA)")
    CIRC_TTO = TypeCodeIIT("01", "Circulaire / Tôle ondulée en acier à joints agrafés (TTO)")
    CIRC_TTO_2 = TypeCodeIIT("50", "Circulaire / Tôle ondulée en acier à joints boulonnés ou rivetés")
    CIRC_ALUMINIUM = TypeCodeIIT("43", "Circulaire / Aluminium")
    CIRC_ACIER_RIGIDE = TypeCodeIIT("15", "Circulaire / Acier rigide")
    CIRC_PVC = TypeCodeIIT("06", "Circulaire / Polychlorure de vinyle (PVC)")
    CIRC_PEHD = TypeCodeIIT("07", "Circulaire / Polyéthylène haute densité (PEHD)")
    ELLIPT_BETON = TypeCodeIIT("44", "Elliptique / Béton")
    ELLIPT_TTO = TypeCodeIIT("45", "Elliptique / Tôle ondulée en acier à joints boulonnés ou rivetés")
    ARQUE_BETON = TypeCodeIIT("46", "Arqué / Béton")
    ARQUE_TATO = TypeCodeIIT("05", "Arqué / Tôle ondulée en acier à joints agrafés (TATO)")
    ARQUE_TTO = TypeCodeIIT("47", "Arqué / Tôle ondulée en acier à joints boulonnés")
    ARQUE_ALUMINIUM = TypeCodeIIT("48", "Arqué / Aluminium")

    VOUTE_BETON = TypeCodeIIT("08", "Voûté / Béton")
    VOUTE_MACONNERIE = TypeCodeIIT("14", "Voûté / Maçonnerie")
    VOUTE_ACIER = TypeCodeIIT("09", "Voûté / Acier")

    TRIANG_BETON = TypeCodeIIT("49", "Triangulaire / Béton")

    # Dalots et rigoles
    TOLE_ONDULEE = TypeCodeIIT("21", "Tôle ondulée")
    BETON_CIMENT = TypeCodeIIT("22", "Béton (ciment)")
    BETON_BITUMINEUX = TypeCodeIIT("23", "Béton bitumineux")
    PERRE = TypeCodeIIT("24", "Perré")

    # Drains
    DRAIN_FENTE = TypeCodeIIT("31", "Drain à fente")
    TRANCHEE_DRAINANTE = TypeCodeIIT("32", "Tranchée drainante")
    DRAIN_PERFORE = TypeCodeIIT("33", "Drain perforé")
    JOINT_DRAIN = TypeCodeIIT("34", "Joint-drain (fosse drainante)")

    # Fossés et noues
    FOSSE_VEGETALISE = TypeCodeIIT("51", "Fossé végétalisé ou enrochement (sans traitement)")
    FOSSE_ENGAZONNE = TypeCodeIIT("52", "Fossé engazonné (avec traitement)")
    NOUE_ENGAZONNEE = TypeCodeIIT("53", "Noue engazonnée ou aire de biorétention")
    FOSSE_BETON = TypeCodeIIT("54", "Fossé bétonné ou en enrobé bitumineux")

    @staticmethod
    def name(): return "Sous-types de drainage conduite"

    @staticmethod
    def from_type(type_drainage:TypeDrainageConduite):
        """ Retourne la liste des sous-types de drainage conduite selon le type de drainage conduite """
        if type_drainage is None: return []
        elif not isinstance(type_drainage, TypeDrainageConduite):
            raise TypeError(f"Le type de drainage conduite {type_drainage} doit être un objet TypeDrainageConduite")
        elif type_drainage in (
            TypeDrainageConduite.PONCEAU_TRANS,
            TypeDrainageConduite.EGOUT_PLUVIAL,
            TypeDrainageConduite.PONCEAU_LONG,
            TypeDrainageConduite.TUYAU_RACCORDEMENT,
            TypeDrainageConduite.TUYAU_RACCORDEMENT_FOSSE
        ):
            return [
                SousTypeDrainageConduite.DALLE_BETON,
                SousTypeDrainageConduite.DALLE_PIERRE,
                SousTypeDrainageConduite.DALLE_BOIS,
                SousTypeDrainageConduite.PORTIQUE_BETON,
                SousTypeDrainageConduite.RECT_BETON_PREFAB_GOUSSET,
                SousTypeDrainageConduite.RECT_BETON_PREFAB_SANS_GOUSSET,
                SousTypeDrainageConduite.RECT_BETON_COULE_GOUSSET,
                SousTypeDrainageConduite.RECT_BETON_COULE_SANS_GOUSSET,
                SousTypeDrainageConduite.RECT_BOIS,
                SousTypeDrainageConduite.CIRC_TBA,
                SousTypeDrainageConduite.CIRC_TTO,
                SousTypeDrainageConduite.CIRC_TTO_2,
                SousTypeDrainageConduite.CIRC_ALUMINIUM,
                SousTypeDrainageConduite.CIRC_ACIER_RIGIDE,
                SousTypeDrainageConduite.CIRC_PVC,
                SousTypeDrainageConduite.CIRC_PEHD,
                SousTypeDrainageConduite.ELLIPT_BETON,
                SousTypeDrainageConduite.ELLIPT_TTO,
                SousTypeDrainageConduite.ARQUE_BETON,
                SousTypeDrainageConduite.ARQUE_TATO,
                SousTypeDrainageConduite.ARQUE_TTO,
                SousTypeDrainageConduite.ARQUE_ALUMINIUM,
                SousTypeDrainageConduite.VOUTE_BETON,
                SousTypeDrainageConduite.VOUTE_MACONNERIE,
                SousTypeDrainageConduite.VOUTE_ACIER,
                SousTypeDrainageConduite.TRIANG_BETON,
            ]

        elif type_drainage == TypeDrainageConduite.DALOT:
            return [
                SousTypeDrainageConduite.CIRC_PEHD,
                SousTypeDrainageConduite.TOLE_ONDULEE,
                SousTypeDrainageConduite.BETON_CIMENT,
                SousTypeDrainageConduite.BETON_BITUMINEUX,
                SousTypeDrainageConduite.PERRE,
            ]

        elif type_drainage == TypeDrainageConduite.DRAIN:
            return [
                SousTypeDrainageConduite.DRAIN_FENTE,
                SousTypeDrainageConduite.TRANCHEE_DRAINANTE,
                SousTypeDrainageConduite.DRAIN_PERFORE,
                SousTypeDrainageConduite.JOINT_DRAIN,
            ]
        elif type_drainage == TypeDrainageConduite.CANIVEAU:
            return []
        elif type_drainage == TypeDrainageConduite.FOSSE:
            return [
                SousTypeDrainageConduite.FOSSE_VEGETALISE,
                SousTypeDrainageConduite.FOSSE_ENGAZONNE,
                SousTypeDrainageConduite.NOUE_ENGAZONNEE,
                SousTypeDrainageConduite.FOSSE_BETON,
            ]
        elif type_drainage == TypeDrainageConduite.BANDE_VEGETATION:
            return []

class TypeGrilleDrainage(EnumTypeIIT):
    """ Le type de grille pour certains éléments de drainage possible à IIT """
    RECTANGULAIRE = TypeCodeIIT("01", "Grille rectangulaire")
    RECTANGULAIRE_AUTO_AJUSTABLE = TypeCodeIIT("02", "Grille rectangulaire auto-ajustable")
    CIRCULAIRE = TypeCodeIIT("03", "Grille circulaire")
    CIRCULAIRE_AUTO_AJUSTABLE = TypeCodeIIT("04", "Grille circulaire auto-ajustable")
    TAMPON = TypeCodeIIT("05", "Grille tampon")
    TAMPON_AUTO_AJUSTABLE = TypeCodeIIT("06", "Grille tampon auto-ajustable")
    BARRES_RIVETEES = TypeCodeIIT("07", "Grille à barres rivetées")
    METAL_DEPLOYE = TypeCodeIIT("08", "Grille en métal déployé")
    OUVERTURE_BORDURE_AVEC_ACCES = TypeCodeIIT("09", "Ouverture dans bordure avec grille d’accès")
    OUVERTURE_BORDURE_SANS_ACCES = TypeCodeIIT("10", "Ouverture dans bordure (sans accès)")

    @staticmethod
    def name(): return "Type de grille pour certains éléments de drainage"

class TypeAmenagementExtremiteDrainage(EnumTypeIIT):
    """ Types d'aménagement d'extrémité de drainage possible à IIT """
    PROJETEE = TypeCodeIIT("01", "Projetée (saillante)")
    BISEAUTEE = TypeCodeIIT("02", "Biseautée")
    PIECE_EXTREMITE_BISEAUTEE = TypeCodeIIT("03", "Pièce d'extrémité biseautée")
    MUR_TETE = TypeCodeIIT("04", "Avec mur de tête")
    REGARD_PUISARD = TypeCodeIIT("05", "Regard-puisard")

    @staticmethod
    def name(): return "Types d'aménagement d'extrémité de drainage"

class TypeMurExtremiteDrainage(EnumTypeIIT):
    """ Types de mur d'extrémité de drainage possible à IIT """
    MUR_PARAFOUILLE = TypeCodeIIT("01", "Mur parafouille")
    MUR_TETE = TypeCodeIIT("02", "Mur de tête")
    MUR_AILE_1 = TypeCodeIIT("03", "Mur en aile 1")
    MUR_AILE_2 = TypeCodeIIT("04", "Mur en aile 2")

    @staticmethod
    def name(): return "Types de mur d'extrémité de drainage"

class TypeGrilleExtremiteDrainage(EnumTypeIIT):
    """ Type grille d'extrémité de drainage possible à IIT """
    GRILLE_DEBUT = TypeIIT("D", "Grille au début seulement")
    GRILLE_FIN = TypeIIT("F", "Grille à la fin seulement")
    GRILLE_DEBUT_FIN = TypeIIT("DF", "Grille aux deux extrémités")

    @staticmethod
    def name(): return "Types de grille d'extrémité"

class TypeAmenagementLibrePoisson(EnumTypeIIT):
    """ Types d'aménagement pour le libre passage du poisson possible à IIT """
    SIMULATION_COURS_EAU = TypeCodeIIT("01", "Mur")
    REFOULEMENT = TypeCodeIIT("02", "Ponceau à refoulement")
    DEVERSOIR = TypeCodeIIT("03", "Déversoir / déflecteurs")
    AUTRE = TypeCodeIIT("04", "Autre")
    NON_APPLICABLE = TypeCodeIIT("05", "Non applicable")

    @staticmethod
    def name(): return "Types d'aménagement pour le libre passage du poisson"

class DrainageConduite(ElementLineaireIIT):

    # Liste des matériaux pour un drainage conduite
    MATERIAUX_EXTREMITE = {
        TypeMateriaux.ENROBE_BITUMINEUX,
        TypeMateriaux.BETON_2,
        TypeMateriaux.GABION,
        TypeMateriaux.GAZON,
        TypeMateriaux.PAVE_BLOC,
        TypeMateriaux.PAVE_CIMENT,
        TypeMateriaux.PIERRE,
        TypeMateriaux.PIERRE_CIMENT,
        TypeMateriaux.SAC_SABLE
    }

    MATERIAUX_MUR = {
        TypeMateriaux.ENROBE_BITUMINEUX,
        TypeMateriaux.BETON_REMBLAI,
        TypeMateriaux.BETON_1,
        TypeMateriaux.BOIS,
        TypeMateriaux.BOIS_TRAITE,
        TypeMateriaux.CAISSON_ACIER,
        TypeMateriaux.GABION,
        TypeMateriaux.GRANITE,
        TypeMateriaux.METAL,
        TypeMateriaux.PIERRE,
        TypeMateriaux.PIERRE_CIMENT,
        TypeMateriaux.PIERRE_TAILLE,
        TypeMateriaux.SAC_SABLE
    }

    __slots__ = ElementLineaireIIT.__slots__ + (
        "_type", "_sous_type", "_code_voie_debut", "_code_voie_fin", "_id_voie_debut", 
        "_id_voie_fin", "_emplacement_debut", "_emplacement_fin", "_liaison_terre_plein", "_indicateur_acces",
        "_sens_ecoulement", "_num_ref", "_largeur", "_hauteur", "_hauteur_remblai_droite", "_hauteur_remblai_gauche",
        "_largeur_plateform", "_longueur", "_annee_construction", "_ponceau_mixte", "_echelle_acces", "_grille_extremite",
        "_transversal", "_barrage_controle",

        # Grille
        "_type_grille", "_largeur_grille", "_longueur_grille",

        # Extremité début
        "_type_amenagement_debut", "_hauteur_extremite_debut", "_type_revetement_debut",
        # Extremité fin
        "_type_amenagement_fin", "_hauteur_extremite_fin", "_type_revetement_fin",

        # Parafouille début
        "_parafouille_debut", "_hauteur_parafouille_debut", "_largeur_parafouille_debut",
        "_materiau_parafouille_debut",
        # Mur de tete début
        "_mur_tete_debut", "_hauteur_mur_tete_debut", "_largeur_mur_tete_debut",
        "_materiau_mur_tete_debut",
        # Mur en aile 1 début
        "_mur_aile1_debut", "_hauteur_mur_aile1_debut", "_largeur_mur_aile1_debut",
        "_materiau_mur_aile1_debut",
        # Mur en aile 2 début
        "_mur_aile2_debut", "_hauteur_mur_aile2_debut", "_largeur_mur_aile2_debut",
        "_materiau_mur_aile2_debut",
        
        # Parafouille fin
        "_parafouille_fin", "_hauteur_parafouille_fin", "_largeur_parafouille_fin",
        "_materiau_parafouille_fin",
        # Mur de tete fin
        "_mur_tete_fin", "_hauteur_mur_tete_fin", "_largeur_mur_tete_fin",
        "_materiau_mur_tete_fin",
        # Mur en aile 1 fin
        "_mur_aile1_fin", "_hauteur_mur_aile1_fin", "_largeur_mur_aile1_fin",
        "_materiau_mur_aile1_fin",
        # Mur en aile 2 fin
        "_mur_aile2_fin", "_hauteur_mur_aile2_fin", "_largeur_mur_aile2_fin",
        "_materiau_mur_aile2_fin",
        
        # Bail
        "_bail", "_nom_subdivision", "_date_debut_bail", "_date_fin_bail", 
        # Réhabilitation
        "_type_rehabilitation", "_rehabilitation_structurale", "_annee_rehabilitation",
        # Environement
        "_nom_cour_eau", "_cour_eau", "_degagement_verticale_max", "_habitat_poisson", 
        "_amenagement_poisson"
        )

    def __init__(
            self,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeDrainageConduite=TypeDrainageConduite.PONCEAU_TRANS,
            sous_type:SousTypeDrainageConduite=SousTypeDrainageConduite.CIRC_TTO,
            liaison_terre_plein:TypeLiaisonTerrePlein=TypeLiaisonTerrePlein.NON_RELEVE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            emplacement_debut:TypeEmplacement=None,
            emplacement_fin:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None,
            code_voie_debut:str=None,
            code_voie_fin:str=None,
            id_voie_debut:str=None,
            id_voie_fin:str=None,
            indicateur_acces:bool=None,
            sens_ecoulement:bool=None,
            num_ref:str=None,
            largeur:int=None,
            hauteur:int=None,
            hauteur_remblai_droite:float=None,
            hauteur_remblai_gauche:float=None,
            largeur_plateform:float=None,
            longueur:float=None,
            annee_construction:int=None,
            ponceau_mixte:bool=None,
            echelle_acces:bool=None,
            transversal:bool=None,
            barrage_controle:bool=None,
            grille_extremite:TypeGrilleExtremiteDrainage=None,
            type_amenagement_debut:TypeAmenagementExtremiteDrainage=None,
            type_revetement_debut:TypeMateriaux=None,
            hauteur_extremite_debut:int=None,
            type_amenagement_fin:TypeAmenagementExtremiteDrainage=None,
            type_revetement_fin:TypeMateriaux=None,
            hauteur_extremite_fin:int=None,
            type_grille:TypeGrilleDrainage=None,
            largeur_grille:int=None,
            longueur_grille:int=None
            ):

        super().__init__(
            element=TypeElement.COND,
            id=id,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            sens_releve=sens_releve,
            geom=geom
        )

        self.type = type
        self.sous_type = sous_type
        self.rtss_debut = rtss_debut
        self.rtss_fin = rtss_fin
        self.liaison_terre_plein = liaison_terre_plein
        self.emplacement_debut = emplacement_debut
        self.emplacement_fin = emplacement_fin
        self.indicateur_acces = indicateur_acces
        self.sens_releve = sens_releve
        self.sens_ecoulement = sens_ecoulement
        self.num_ref = num_ref
        self.largeur = largeur
        self.hauteur = hauteur
        self.hauteur_remblai_droite = hauteur_remblai_droite
        self.hauteur_remblai_gauche = hauteur_remblai_gauche
        self.largeur_plateform = largeur_plateform
        self.longueur = longueur
        self.annee_construction = annee_construction
        self.ponceau_mixte = ponceau_mixte
        self.echelle_acces = echelle_acces
        self.transversal = transversal
        self.barrage_controle = barrage_controle
        self.grille_extremite = grille_extremite
        
        self.type_amenagement_debut = type_amenagement_debut
        self.hauteur_extremite_debut = hauteur_extremite_debut
        self.type_revetement_debut = type_revetement_debut

        self.type_amenagement_fin = type_amenagement_fin
        self.hauteur_extremite_fin = hauteur_extremite_fin
        self.type_revetement_fin = type_revetement_fin

        self.type_grille = type_grille
        self.largeur_grille = largeur_grille
        self.longueur_grille = longueur_grille

        self._code_voie_debut = code_voie_debut
        self._code_voie_fin = code_voie_fin
        self._id_voie_debut = id_voie_debut
        self._id_voie_fin = id_voie_fin
        self._code_voie_debut = code_voie_debut
        self._code_voie_debut = code_voie_debut

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484206091&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        return {
                "RTSS de debut": self.rtss_debut,
                "RTSS de fin": self.rtss_fin,
                "Sens de releve": self.sens_releve,
                "Emplacement": self.emplacement,
                "Organisme responsable de la gestion": self.gestion,
                "Organisme responsable de l'entretien": self.entretien,
                "Type de drainage conduite": self.type,
                "Materiaux": self.materiau,
                "Code de liaison terre-plein": self.liaison_terre_plein
        }

    def attributs_optionnel(self):
        return {}

    def description(self):
        """ Retourner la liste des attributs de description de la drainage conduite """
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
        """ Permet de retourner le type de drainage conduite """
        return self._type

    @property
    def sous_type(self):
        """ Permet de retourner le sous-type de drainage conduite """
        return self._sous_type

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement de la drainage conduite par rapport à son RTSS. """
        return self._emplacement

    @property
    def liaison_terre_plein(self):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour le drainage conduite """
        return self._liaison_terre_plein

    @property
    def emplacement_debut(self):
        """ Permet de retourner l'emplacement du début de la drainage conduite par rapport à son RTSS. """
        return self._emplacement_debut

    @property
    def emplacement_fin(self):
        """ Permet de retourner l'emplacement de la fin de la drainage conduite par rapport à son RTSS. """
        return self._emplacement_fin

    @property
    def indicateur_acces(self):
        """ Permet de retourner l'indicateur d'accès pour le drainage conduite """
        return self._indicateur_acces

    @property
    def sens_ecoulement(self):
        """
        Permet de retourner le sens d'écoulement pour le drainage conduite.
            TRUE: L'écoulement se fait du début vers la fin de la drainage conduite
            FALSE: L'écoulement se fait de la fin vers le début de la drainage conduite
        """
        return self._sens_ecoulement

    @property
    def num_ref(self):
        """ Permet de retourner le numéro de référence pour le drainage conduite """
        return self._num_ref

    @property
    def largeur(self):
        """ Permet de retourner la largeur de la drainage conduite """
        return self._largeur

    @property
    def hauteur(self):
        """ Permet de retourner la hauteur de la drainage conduite """
        return self._hauteur

    @property
    def hauteur_remblai_droite(self):
        """ Permet de retourner la hauteur du remblai à droite de la drainage conduite """
        return self._hauteur_remblai_droite

    @property
    def hauteur_remblai_gauche(self):
        """ Permet de retourner la hauteur du remblai à gauche de la drainage conduite """
        return self._hauteur_remblai_gauche

    @property
    def largeur_plateform(self):
        """ Permet de retourner la largeur de la plate-forme de la drainage conduite """
        return self._largeur_plateform

    @property
    def longueur(self):
        """ Permet de retourner longueur mesurer du drainage conduite """
        return self._longueur

    @property
    def annee_construction(self):
        """ Permet de retourner l'année de construction du drainage conduite """
        return self._annee_construction

    @property
    def ponceau_mixte(self):
        """ Permet de retourner l'indicateur si le drainage conduite est composer de 2 matériaux """
        return self._ponceau_mixte

    @property
    def echelle_acces(self):
        """ Permet de retourner l'indicateur si le drainage conduite à un echelle d'accès"""
        return self._echelle_acces

    @property
    def transversal(self):
        """ Permet de retourner l'indicateur si le drainage conduite est transversal à la chaussé"""
        return self._transversal
    
    @property
    def barrage_controle(self):
        """ Permet de retourner l'indicateur si le drainage conduite est équipé d'un barrage de controle"""
        return self._barrage_controle

    @property
    def type_grille(self):
        """ Permet de retourner le type de grille pour l'élément de drainage"""
        return self._type_grille

    @property
    def largeur_grille(self):
        """ Permet de retourner le largeur de la grille pour l'élément de drainage"""
        return self._largeur_grille

    @property
    def longueur_grille(self):
        """ Permet de retourner la longueur de la grille pour l'élément de drainage"""
        return self._longueur_grille

    @property
    def grille_extremite(self):
        """ Permet de retourner la présence d'une grille au extremité pour l'élément de drainage"""
        return self._grille_extremite

    @property
    def type_amenagement_debut(self):
        """ Permet de retourner le type d'aménagement à l'extrémiter du début pour l'élément de drainage """
        return self._type_amenagement_debut

    @property
    def hauteur_extremite_debut(self):
        """ Permet de retourner la hauteur de l'aménagement à l'extrémiter du début pour l'élément de drainage """
        return self._hauteur_extremite_debut

    @property
    def type_revetement_debut(self):
        """ Permet de retourner le type de materiau de l'aménagement à l'extrémiter du début pour l'élément de drainage """
        return self._type_revetement_debut

    @property
    def type_amenagement_fin(self):
        """ Permet de retourner le type d'aménagement à l'extrémiter de fin pour l'élément de drainage """
        return self._type_amenagement_fin

    @property
    def hauteur_extremite_fin(self):
        """ Permet de retourner la hauteur de l'aménagement à l'extrémiter de fin pour l'élément de drainage """
        return self._hauteur_extremite_fin

    @property
    def type_revetement_fin(self):
        """ Permet de retourner le type de materiau de l'aménagement à l'extrémiter de fin pour l'élément de drainage """
        return self._type_revetement_fin
        

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeDrainageConduite):
        """
        Permet de définir le type de la drainage conduite

        Args:
            type (TypeDrainageConduite): Le type de la drainage conduite
        """
        self._type = TypeDrainageConduite.from_value(type)

    @sous_type.setter
    def sous_type(self, sous_type:SousTypeDrainageConduite):
        """
        Permet de définir le sous-type de la drainage conduite

        Args:
            type (SousTypeDrainageConduite): Le sous-type de la drainage conduite
        """
        if self.type in (TypeDrainageConduite.DRAIN, TypeDrainageConduite.BANDE_VEGETATION): self._sous_type = None
        # Créer le sous-type à partir de la valeur si c'est un string ou un TypeCodeIIT
        sous_type = SousTypeDrainageConduite.from_value(sous_type)
        # Vérifier si le sous-type est valide pour le type de drainage conduite
        if sous_type in SousTypeDrainageConduite.from_type(self.type): self._sous_type = sous_type
        else:
            raise ValueError(f"Le sous-type de drainage conduite {sous_type} n'est pas valide pour le type de drainage conduite {self.type}")

    @emplacement_debut.setter
    def emplacement_debut(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement du début de la drainage conduite par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement du début de la drainage conduite par rapport à son RTSS
        """
        if emplacement is None: self._emplacement_debut = None
        else: self._emplacement_debut = TypeEmplacement.from_value(emplacement)

    @emplacement_fin.setter
    def emplacement_fin(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement de la fin de la drainage conduite par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement de la fin de la drainage conduite par rapport à son RTSS
        """
        if emplacement is None: self._emplacement_fin = None
        else: self._emplacement_fin = TypeEmplacement.from_value(emplacement)

    @liaison_terre_plein.setter
    def liaison_terre_plein(self, liaison:TypeLiaisonTerrePlein):
        """
        Permet de définir le type de liaison avec terre plein ou ilot pour le drainage conduite

        Args:
            liaison (TypeLiaisonTerrePlein): Le type de liaison avec terre plein ou ilot pour le drainage conduite
        """
        self._liaison_terre_plein = TypeLiaisonTerrePlein.from_value(liaison)

    @indicateur_acces.setter
    def indicateur_acces(self, indicateur_acces:bool):
        """
        Permet de définir si l'accès est possible pour le drainage conduite

        Args:
            indicateur_acces (bool): L'indicateur si l'accès est possible
        """
        if indicateur_acces is None: self._indicateur_acces = None
        elif indicateur_acces is True: self._indicateur_acces = "oui"
        elif indicateur_acces is False: self._indicateur_acces = "non"
        else:
            raise ValueError(f"L'indicateur d'accès {indicateur_acces} doit être un booléen ou None")

    @sens_ecoulement.setter
    def sens_ecoulement(self, sens_ecoulement:bool):
        """
        Permet de définir le sens d'écoulement pour le drainage conduite

        Args:
            sens_ecoulement (bool): Le sens d'écoulement pour le drainage conduite
        """
        if sens_ecoulement is None: self._sens_ecoulement = None
        elif isinstance(sens_ecoulement, bool): self._sens_ecoulement = sens_ecoulement 
        else: raise ValueError(f"Le sens d'écoulement {sens_ecoulement} doit être un booléen ou None")

    @num_ref.setter
    def num_ref(self, num_ref:str):
        """
        Permet de définir le numéro de référence pour le drainage conduite

        Args:
            num_ref (str): Le numéro de référence pour le drainage conduite
        """
        if num_ref is None: self._num_ref = None
        else: self._num_ref = str(num_ref)

    @largeur.setter
    def largeur(self, largeur:int):
        """
        Permet de définir la largeur en mm pour le drainage conduite

        Args:
            largeur (int): La largeur en mm pour le drainage conduite
        """
        if largeur is None: self._largeur = None
        else:
            try: 
                if int(largeur) >= 0 and int(largeur) <= 9999: self._largeur = int(largeur)
                else: raise Exception
            except Exception:
                raise ValueError(f"La largeur {largeur} doit être un entier positif entre 0 et 9999 ou None")

    @hauteur.setter
    def hauteur(self, hauteur:int):
        """
        Permet de définir la hauteur en mm pour le drainage conduite

        Args:
            hauteur (int): La hauteur en mm pour le drainage conduite
        """
        if hauteur is None: self._hauteur = None
        else:
            try: 
                if int(hauteur) >= 0 and int(hauteur) <= 9999: self._hauteur = int(hauteur)
                else: raise Exception
            except Exception:
                raise ValueError(f"La hauteur {hauteur} doit être un entier positif entre 0 et 9999 ou None")

    @hauteur_remblai_droite.setter
    def hauteur_remblai_droite(self, hauteur_remblai_droite:float):
        """
        Permet de définir la hauteur du remblai à droite en mètre pour le drainage conduite

        Args:
            hauteur_remblai_droite (float): La hauteur du remblai à droite en mètre pour le drainage conduite
        """
        if hauteur_remblai_droite is None: self._hauteur_remblai_droite = None
        else:
            try: 
                if float(hauteur_remblai_droite) >= 0 and float(hauteur_remblai_droite) <= 999.999: self._hauteur_remblai_droite = float(hauteur_remblai_droite)
                else: raise Exception
            except Exception:
                raise ValueError(f"La hauteur du remblai à droite {hauteur_remblai_droite} doit être un entier positif entre 0 et 999.999 ou None")

    @hauteur_remblai_gauche.setter
    def hauteur_remblai_gauche(self, hauteur_remblai_gauche:float):
        """
        Permet de définir la hauteur du remblai à gauche en mètre pour le drainage conduite

        Args:
            hauteur_remblai_gauche (float): La hauteur du remblai à gauche en mètre pour le drainage conduite
        """
        if hauteur_remblai_gauche is None: self._hauteur_remblai_gauche = None
        else:
            try: 
                if float(hauteur_remblai_gauche) >= 0 and float(hauteur_remblai_gauche) <= 999.999: self._hauteur_remblai_gauche = float(hauteur_remblai_gauche)
                else: raise Exception
            except Exception:
                raise ValueError(f"La hauteur du remblai à gauche {hauteur_remblai_gauche} doit être un entier positif entre 0 et 999.999 ou None")

    @largeur_plateform.setter
    def largeur_plateform(self, largeur_plateform:float):
        """
        Permet de définir la largeur de la plate-forme en mètre pour le drainage conduite.
        Sois la largeur comprise entre les deux bords de talus.

        Args:
            largeur_plateform (float): La largeur de la plate-forme en mètre pour le drainage conduite
        """
        if largeur_plateform is None: self._largeur_plateform = None
        else:
            try: 
                if float(largeur_plateform) >= 0 and float(largeur_plateform) <= 999.999: self._largeur_plateform = float(largeur_plateform)
                else: raise Exception
            except Exception:
                raise ValueError(f"La largeur de la plate-forme {largeur_plateform} doit être un entier positif entre 0 et 999.999 ou None")

    @longueur.setter
    def longueur(self, longueur:float):
        """
        Permet de définir la largeur de la plate-forme en mètre pour le drainage conduite.
        Sois la largeur comprise entre les deux bords de talus.

        Args:
            longueur (float): La largeur de la plate-forme en mètre pour le drainage conduite
        """
        if longueur is None: self._longueur = None
        else:
            try: 
                if float(longueur) >= 0 and float(longueur) <= 9999.999: self._longueur = float(longueur)
                else: raise Exception
            except Exception:
                raise ValueError(f"La longueur mesurée {longueur} doit être un entier positif entre 0 et 9999.999 ou None")

    @annee_construction.setter
    def annee_construction(self, annee:int):
        """
        Permet de définir l'année de construction du drainage conduite.
        L'année 1900 est utiliser lorsque l'année est inconu. 

        Args:
            annee (int): L'année de construction du drainage conduite
        """
        if annee is None: self._annee_construction = 1900
        else: 
            try: 
                if int(annee) >= 1000 and int(annee) <= 9999: self._annee_construction = int(annee)
                else: raise Exception
            except:
                raise ValueError(f"L'année de construction {annee} doit être un entier positif entre 1000 et 9999 ou None")

    @ponceau_mixte.setter
    def ponceau_mixte(self, ponceau_mixte:bool):
        """
        Permet de définir si le drainage conduite est composer de 2 matériaux

        Args:
            ponceau_mixte (bool): Indicateur de si le drainage conduite est composer de 2 matériaux
        """
        if ponceau_mixte is None: self._ponceau_mixte = None
        elif ponceau_mixte is True: self._ponceau_mixte = "O"
        elif ponceau_mixte is False: self._ponceau_mixte = "N"
        else: raise ValueError(f"L'indicateur de ponceau mixte {ponceau_mixte} doit être un booléen ou None")

    @echelle_acces.setter
    def echelle_acces(self, echelle_acces:bool):
        """
        Permet de définir si le drainage conduite à un échelle d'accès

        Args:
            echelle_acces (bool): Indicateur si le drainage conduite à un échelle d'accès
        """
        if echelle_acces is None: self._echelle_acces = None
        elif echelle_acces is True: self._echelle_acces = "O"
        elif echelle_acces is False: self._echelle_acces = "N"
        else: raise ValueError(f"L'indicateur d'échelle d'accès {echelle_acces} doit être un booléen ou None")

    @transversal.setter
    def transversal(self, transversal:bool):
        """
        Permet de définir si le drainage conduite est transversal à la chaussée

        Args:
            transversal (bool): Indicateur si le drainage conduite est transversal à la chaussée
        """
        if transversal is None: self._transversal = None
        elif transversal is True: self._transversal = "O"
        elif transversal is False: self._transversal = "N"
        else: raise ValueError(f"L'indicateur transversant {transversal} doit être un booléen ou None")

    @barrage_controle.setter
    def barrage_controle(self, barrage_controle:bool):
        """
        Permet de définir si le drainage conduite est équipé d'un barrage de controle

        Args:
            barrage_controle (bool): Indicateur si le drainage conduite  est équipé d'un barrage de controle
        """
        if barrage_controle is None: self._barrage_controle = None
        elif barrage_controle is True: self._barrage_controle = "O"
        elif barrage_controle is False: self._barrage_controle = "N"
        else: raise ValueError(f"L'indicateur barrage de contrôle {barrage_controle} doit être un booléen ou None")

    @type_grille.setter
    def type_grille(self, type_grille:TypeGrilleDrainage):
        """
        Définir le type de grille pour l'élément de drainage.

        Args:
            type_grille (TypeGrilleDrainage, str): le type de grille pour l'élément de drainage.
        """
        if type_grille is None: self._type_grille = None
        else: self._type_grille = TypeGrilleDrainage.from_value(type_grille)

    @largeur_grille.setter
    def largeur_grille(self, largeur_grille:int):
        """
        Permet de définir la largeur de la grille en mm pour le drainage conduite

        Args:
            largeur_grille (int): La largeur de la grille en mm pour le drainage conduite
        """
        if largeur_grille is None: self._largeur_grille = None
        else:
            try: 
                if int(largeur_grille) >= 0 and int(largeur_grille) <= 9999: self._largeur_grille = int(largeur_grille)
                else: raise Exception
            except Exception:
                raise ValueError(f"La largeur de la grille {largeur_grille} doit être un entier positif entre 0 et 9999 ou None")

    @longueur_grille.setter
    def longueur_grille(self, longueur_grille:int):
        """
        Permet de définir la longueur de la grille en mm pour le drainage conduite

        Args:
            longueur_grille (int): La longueur de la grille en mm pour le drainage conduite
        """
        if longueur_grille is None: self._longueur_grille = None
        else:
            try: 
                if int(longueur_grille) >= 0 and int(longueur_grille) <= 9999: self._longueur_grille = int(longueur_grille)
                else: raise Exception
            except Exception:
                raise ValueError(f"La longueur de la grille {longueur_grille} doit être un entier positif entre 0 et 9999 ou None")

    @grille_extremite.setter
    def grille_extremite(self, grille_extremite:TypeGrilleExtremiteDrainage):
        """
        Définir la présence d'une grille au extremité pour l'élément de drainage

        Args:
            grille_extremite (TypeGrilleExtremiteDrainage, str): la présence d'une grille au extremité
        """
        if grille_extremite is None: self._grille_extremite = None
        else: self._grille_extremite = TypeGrilleExtremiteDrainage.from_value(grille_extremite)

    @type_amenagement_debut.setter
    def type_amenagement_debut(self, type_amenagement_debut:TypeAmenagementExtremiteDrainage):
        """
        Définir le type d'aménagement à l'extrémiter du début pour l'élément de drainage

        Args:
            type_amenagement_debut (TypeAmenagementExtremiteDrainage, str): Le type d'aménagement à l'extrémiter du début
        """
        if type_amenagement_debut is None: self._type_amenagement_debut = None
        else: self._type_amenagement_debut = TypeAmenagementExtremiteDrainage.from_value(type_amenagement_debut)

    @type_revetement_debut.setter
    def type_revetement_debut(self, type_revetement_debut:TypeMateriaux):
        """
        Définir le type de matériaux de l'aménagement à l'extrémiter du début pour l'élément de drainage

        Args:
            type_revetement_debut (TypeMateriaux, str): Le type de matériaux de l'aménagement à l'extrémiter du début
        """
        if type_revetement_debut is None: self._type_revetement_debut = None
        else:
            materiau = TypeMateriaux.from_value(type_revetement_debut)
            if materiau in self.MATERIAUX_EXTREMITE: self._type_revetement_debut = materiau
            else: raise ValueError(f"Le matériau {materiau} est pas un matériau possible pour l'aménagement à l'extrémiter d'un drainage.")

    @hauteur_extremite_debut.setter
    def hauteur_extremite_debut(self, hauteur_extremite_debut:int):
        """
        Permet de définir la hauteur en mm de l'aménagement à l'extrémiter du début pour le drainage conduite

        Args:
            hauteur_extremite_debut (int): La hauteur en mm de l'aménagement à l'extrémiter du début
        """
        if hauteur_extremite_debut is None: self._hauteur_extremite_debut = None
        else:
            try: 
                if int(hauteur_extremite_debut) >= 0 and int(hauteur_extremite_debut) <= 9999: self._hauteur_extremite_debut = int(hauteur_extremite_debut)
                else: raise Exception
            except Exception:
                raise ValueError(f"La hauteur de l'aménagement à l'extrémiter du début {hauteur_extremite_debut} doit être un entier positif entre 0 et 9999 ou None")

    @type_amenagement_fin.setter
    def type_amenagement_fin(self, type_amenagement_fin:TypeAmenagementExtremiteDrainage):
        """
        Définir le type d'aménagement à l'extrémiter de la fin pour l'élément de drainage

        Args:
            type_amenagement_fin (TypeAmenagementExtremiteDrainage, str): Le type d'aménagement à l'extrémiter de fin
        """
        if type_amenagement_fin is None: self._type_amenagement_fin = None
        else: self._type_amenagement_fin = TypeAmenagementExtremiteDrainage.from_value(type_amenagement_fin)

    @type_revetement_fin.setter
    def type_revetement_fin(self, type_revetement_fin:TypeMateriaux):
        """
        Définir le type de matériaux de l'aménagement à l'extrémiter de fin pour l'élément de drainage

        Args:
            type_revetement_fin (TypeMateriaux, str): Le type de matériaux de l'aménagement à l'extrémiter de fin
        """
        if type_revetement_fin is None: self._type_revetement_fin = None
        else:
            materiau = TypeMateriaux.from_value(type_revetement_fin)
            if materiau in self.MATERIAUX_EXTREMITE: self._type_revetement_fin = materiau
            else: raise ValueError(f"Le matériau {materiau} est pas un matériau possible pour l'aménagement à l'extrémiter d'un drainage.")

    @hauteur_extremite_fin.setter
    def hauteur_extremite_fin(self, hauteur_extremite_fin:int):
        """
        Permet de définir la hauteur en mm de l'aménagement à l'extrémiter de fin pour le drainage conduite

        Args:
            hauteur_extremite_fin (int): La hauteur en mm de l'aménagement à l'extrémiter de fin
        """
        if hauteur_extremite_fin is None: self._hauteur_extremite_fin = None
        else:
            try: 
                if int(hauteur_extremite_fin) >= 0 and int(hauteur_extremite_fin) <= 9999: self._hauteur_extremite_fin = int(hauteur_extremite_fin)
                else: raise Exception
            except Exception:
                raise ValueError(f"La hauteur de l'aménagement à l'extrémiter de fin {hauteur_extremite_fin} doit être un entier positif entre 0 et 9999 ou None")














