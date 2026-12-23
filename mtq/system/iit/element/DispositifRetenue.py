# -- coding: utf-8 --
from qgis.core import QgsGeometry
from ....geomapping.RTSS import RTSS
from ..geometry.ElementLineaireIIT import ElementLineaireIIT
from ..Global import EnumTypeIIT, TypeCodeIIT, TypeIIT
from ..Types import (
    TypeElement, TypeOrganisme, TypeTransaction, TypeMateriaux,
    TypeLiaisonTerrePlein, TypeEmplacement, TypeSensReleves) 

class TypeDispositifRetenue(EnumTypeIIT):
    """ Types de dispositifs de retenue """
    GLISSIERE_ACIER = TypeCodeIIT("01", "Glissière de sécurité en acier profilé")
    GLISSIERE_CABLE = TypeCodeIIT("02", "Glissière de sécurité en câbles d'acier")
    GLISSIERE_TUBE = TypeCodeIIT("03", "Glissière de sécurité en tube d'acier")
    POTEAUX = TypeCodeIIT("04", "Série de poteaux isolés")
    NEW_JERSEY = TypeCodeIIT("05", "Glissière de sécurité rigide (New-Jersey)")
    TELESCOPIQUE_CELLULES = TypeCodeIIT("06", "Système télescopique à cellules écrasables")
    TELESCOPIQUE = TypeCodeIIT("07", "Système télescopique sans cellule")
    INERTIEL = TypeCodeIIT("08", "Système inertiel")
    FILET = TypeCodeIIT("09", "Filet de sécurité")
    GLISSIERE_BOIS = TypeCodeIIT("10", "Glissière de sécurité en bois")
    DETECTEUR_DETRESSE = TypeCodeIIT("11", "Détecteur de véhicule en détresse")
    BANDE_RUGUEUSE = TypeCodeIIT("12", "Bandes rugueuses")
    LIT_ARRET = TypeCodeIIT("13", "Lit d'arrêt")

    @staticmethod
    def name(): return "Types de dispositifs de retenue"

class TypeModele(EnumTypeIIT):
    """ Types de modèles de dispositifs de retenue """
    POTEAUX_1 = TypeCodeIIT("01", "Espacement des poteaux à 1,9 m")
    POTEAUX_2 = TypeCodeIIT("02", "Espacement des poteaux à 3,8 m")
    TRIPLE_ONDULATION = TypeCodeIIT("03", "Profilé d'acier à triple ondulation")
    POTEAUX_3 = TypeCodeIIT("04", "Espacement des poteaux à 0,95 m")
    BETON_MOULE = TypeCodeIIT("20", "Béton moulé ou coulé en place")
    BETON_FIXE = TypeCodeIIT("21", "Préfabriqué en béton fixe")
    BETON_AMOVIBLE = TypeCodeIIT("22", "Préfabriqué en béton amovible")
    BETON_CHANTIER = TypeCodeIIT("23", "Préfabriqué en béton pour chantier")
    BETON_OBSTACLE = TypeCodeIIT("24", "Béton, élargissement aux obstacles")

    @staticmethod
    def name(): return "Types de modèles du dispositif de retenue"

class TypePoteau(EnumTypeIIT):
    """ Types de poteaux """
    BOIS_CARRE = TypeCodeIIT("01", "Bois carré")
    BOIS_RECTANGULAIRE = TypeCodeIIT("02", "Bois rectangulaire")
    BOIS_ROND = TypeCodeIIT("03", "Bois rond")
    ACIER_CARRE = TypeCodeIIT("04", "Acier profilé carré")
    ACIER_ROND = TypeCodeIIT("05", "Acier profilé rond")
    ACIER_WS = TypeCodeIIT("06", "Acier profilé de type W ou S")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")

    @staticmethod
    def name(): return "Types de poteaux"

class TypeLiaisonStructure(EnumTypeIIT):
    """ Types de liaison de structure """
    ADJACENTE_FIXEE = TypeIIT("AF", "Adjacente et fixée")
    ADJACENTE_NON_FIXEE = TypeIIT("AN", "Adjacente et non fixée")
    CHEVAUCHANTE_FIXEE = TypeIIT("CF", "Chevauchante et fixée")
    CHEVAUCHANTE_NON_FIXEE = TypeIIT("CN", "Chevauchante et non fixée")
    NON_APPLICABLE = TypeIIT("NA", "Non applicable")
    NON_RELEVE = TypeIIT("ZZ", "Non relevé")

    @staticmethod
    def name(): return "Types de liaison de structure"

class TypeExtremite(EnumTypeIIT):
    """ Types de liaison de structure """
    ACIER_PLAT = TypeCodeIIT("01", "Acier galvanisé plat (utilisé pour raccordement seulement)")
    ACIER_ROND = TypeCodeIIT("07", "Acier galvanisé tampon rond R280 (50 Km/h et moins)")
    ACIER_EFFILE = TypeCodeIIT("08", "Acier galvanisé effilé (voie unidirectionnelle)")
    ACIER_ANCRE_SOL = TypeCodeIIT("09", "Acier galvanisé effilé ancré dans le sol (glissère flexible)")
    SRT_350 = TypeCodeIIT("10", "SRT-350")
    FLEAT_350 = TypeCodeIIT("11", "Fleat-350")
    REGENT = TypeCodeIIT("12", "Regent (discontinu)")
    ET_2000 = TypeCodeIIT("13", "ET-2000")
    BEST = TypeCodeIIT("14", "Best")
    SKT_350 = TypeCodeIIT("15", "SKT-350")
    ET_2000_PLUS = TypeCodeIIT("17", "ET PLUS (ET-2000 Plus)")
    WY_BET = TypeCodeIIT("18", "Wy-Bet (glissière … tube seulement)")
    FLEAT_SP = TypeCodeIIT("19", "Fleat-SP")
    SKT_SP = TypeCodeIIT("20", "SKT-SP")
    SRT_27 = TypeCodeIIT("21", "SRT 27")
    ET_PLUS = TypeCodeIIT("23", "ET PLUS (… poteaux d'acier)")
    BEAT = TypeCodeIIT("25", "BEAT (glissière … tube seulement)")
    BEAT_MT = TypeCodeIIT("26", "BEAT MT (Médiane) (glissière … tube seulement)")
    BRAKEMASTER = TypeCodeIIT("27", "BRAKEMASTER 350 (Médiane)")
    FLEAT_MT = TypeCodeIIT("28", "FLEAT MT (Médiane)")
    X_TENSION = TypeCodeIIT("29", "X-TENSION (Médiane)")
    WY_BET_MB = TypeCodeIIT("30", "WY-BET (MB) (Médiane) (glissière … tube seulement)")
    CAT_350 = TypeCodeIIT("31", "CAT 350 (Médiane)")
    ANCREE_SOL = TypeCodeIIT("32", "Ancrée au sol dans un massif de béton (glissière … tube)")
    MANQUANTE = TypeCodeIIT("97", "Extrémité manquante ou non conforme")
    NON_APPLICABLE = TypeCodeIIT("98", "Non applicable")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")


    @staticmethod
    def name(): return "Types d'extrémitées d'un dispositif de retenue"

class DispositifRetenue(ElementLineaireIIT):

    __slots__ = ElementLineaireIIT.__slots__ + (
        "_type", "_poteau", "_liaison_terre_plein", "_emplacement", "_model", "_type_extremite_debut",
        "_type_extremite_fin", "_liaison_structure_debut", "_liaison_structure_fin", "_liaison_structure_debut",
        "_liaison_structure_fin", "_rtss_desservi_debut", "_rtss_desservi_fin", "_emplacement_desservi", 
        "_nbr_transition_1", "_nbr_transition_2", "_nbr_face_1", "_nbr_face_2", "_hauteur_montage",
        "_largeur_base", "_annee_construction", "_degagement_lateral_min", "_nbr_element",
        "_profondeur", "_pente", "_type_granulat")

    def __init__(
            self,
            id:int=None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            type:TypeDispositifRetenue=TypeDispositifRetenue.GLISSIERE_ACIER,
            model:TypeModele=None,
            poteau:TypePoteau=None,
            liaison_terre_plein:TypeLiaisonTerrePlein=TypeLiaisonTerrePlein.NON_RELEVE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            rtss_fin:RTSS=None,
            emplacement:TypeEmplacement=None,
            sens_releve:TypeSensReleves=None,
            type_extremite_debut:TypeExtremite=None,
            type_extremite_fin:TypeExtremite=None,
            liaison_structure_debut:TypeLiaisonStructure=None,
            liaison_structure_fin:TypeLiaisonStructure=None,
            rtss_desservi_debut:RTSS=None,
            rtss_desservi_fin:RTSS=None,
            emplacement_desservi:TypeEmplacement=None,
            nbr_transition_1:int=None,
            nbr_transition_2:int=None,
            nbr_face_1:int=None,
            nbr_face_2:int=None,
            hauteur_montage:int=None,
            largeur_base:int=None,
            nbr_element:int=None,
            degagement_lateral_min:int=None,
            annee_construction:int=None,
            type_granulat:str=None,
            pente:int=None,
            profondeur:int=None):
            
        super().__init__(
            element=TypeElement.DISP,
            id=id,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            sens_releve=sens_releve,
            geom=geom
        )

        self.type = type
        self.model = model
        self.poteau = poteau
        self.type_extremite_debut = type_extremite_debut
        self.type_extremite_fin = type_extremite_fin
        self.liaison_structure_debut = liaison_structure_debut
        self.liaison_structure_fin = liaison_structure_fin
        self.liaison_terre_plein = liaison_terre_plein
        self.rtss_debut = rtss_debut
        self.rtss_fin = rtss_fin
        self.emplacement = emplacement
        self.rtss_desservi_debut = rtss_desservi_debut
        self.rtss_desservi_fin = rtss_desservi_fin
        self.emplacement_desservi = emplacement_desservi
        self.nbr_transition_1 = nbr_transition_1
        self.nbr_transition_2 = nbr_transition_2
        self.nbr_face_1 = nbr_face_1
        self.nbr_face_2 = nbr_face_2
        self.hauteur_montage = hauteur_montage
        self.largeur_base = largeur_base
        self.nbr_element = nbr_element
        self.degagement_lateral_min = degagement_lateral_min
        self.annee_construction = annee_construction
        self.type_granulat = type_granulat
        self.pente = pente
        self.profondeur = profondeur

    @staticmethod
    def help(): return "https://gid.mtq.min.intra/otcs/llisapi.dll?func=Edit.Edit&nodeid=484206070&ReadOnly=True&uiType=1&viewType=1"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        attributs = {
                "RTSS de debut": "rtss_debut",
                "RTSS de fin": "rtss_fin",
                "Sens de releve": "sens_releve",
                "Emplacement": "emplacement",
                "Organisme responsable de la gestion": "gestion",
                "Organisme responsable de l'entretien": "entretien",
                "Type de dispositif": "type",
                "Code de liaison terre-plein": "liaison_terre_plein"}
        
        if self.type == TypeDispositifRetenue.GLISSIERE_ACIER:
            attributs["Type de modele"] = "model"
            attributs["Type de poteau"] = "poteau"
            attributs["Type d'extremite debut"] = "type_extremite_debut"
            attributs["Type d'extremite fin"] = "type_extremite_fin"
            attributs["Liaison structure debut"] = "liaison_structure_debut"
            attributs["Liaison structure fin"] = "liaison_structure_fin"
        
        elif self.type == TypeDispositifRetenue.NEW_JERSEY:
            attributs["Type de modele"] = "model"
            attributs["Liaison structure debut"] = "liaison_structure_debut"
            attributs["Liaison structure fin"] = "liaison_structure_fin"

        elif self.type == TypeDispositifRetenue.BANDE_RUGUEUSE: pass

        else: raise Exception(f"Le type {self.type} n'est pas encore défini.")

        return attributs

    def attributs_optionnel(self):
        # Valider les attributs obligatoire pour le type
        attributs = {"Année de construction": self.annee_construction}
        
        if self.type == TypeDispositifRetenue.GLISSIERE_ACIER:
            attributs["RTSS desservi début"] = self.rtss_desservi_debut
            attributs["RTSS desservi fin"] = self.rtss_desservi_fin
            attributs["Emplacement desservi"] = self.emplacement_desservi
            attributs["Nombre de transition 1"] = self.nbr_transition_1
            attributs["Nombre de transition 2"] = self.nbr_transition_2
            attributs["Nombre de faces 1"] = self.nbr_face_1
            attributs["Nombre de faces 2"] = self.nbr_face_2
            attributs["Hauteur montage"] = self.hauteur_montage
            attributs["Dégagement latéral minimum"] = self.degagement_lateral_min
        
        
        elif self.type == TypeDispositifRetenue.NEW_JERSEY:
            attributs["RTSS desservi début"] = self.rtss_desservi_debut
            attributs["RTSS desservi fin"] = self.rtss_desservi_fin
            attributs["Emplacement desservi"] = self.emplacement_desservi
            attributs["Nombre de faces 1"] = self.nbr_face_1
            attributs["Nombre de faces 2"] = self.nbr_face_2
            attributs["Hauteur montage"] = self.hauteur_montage
            attributs["Largeur de la base"] = self.largeur_base
            attributs["Dégagement latéral minimum"] = self.degagement_lateral_min

        elif self.type == TypeDispositifRetenue.BANDE_RUGUEUSE: pass

        else: raise Exception(f"Le type {self.type} n'est pas encore défini.")

        return attributs

    def description(self):
        """ Retourner la liste des attributs de description de l'espace vert """
        description = [
            None, # No Objet lié usager
            None, # No Objet lié système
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
            self.liaison_terre_plein.code,
            None if self.liaison_structure_debut is None else self.liaison_structure_debut.code,
            None if self.liaison_structure_fin is None else self.liaison_structure_fin.code,
            self.type.code,
            None if self.model is None else self.model.code,
            None if self.poteau is None else self.poteau.code,
            self.nbr_transition_1, 
            self.nbr_transition_2, 
            self.nbr_face_1, 
            self.nbr_face_2, 
            self.hauteur_montage, 
            self.largeur_base, 
            self.nbr_element, 
            None if self.type_extremite_debut is None else self.type_extremite_debut.code,
            None if self.type_extremite_fin is None else self.type_extremite_fin.code,
            self.degagement_lateral_min,
            self.rtss_fin.getRoute(),
            self.rtss_fin.getTroncon(),
            self.rtss_fin.getSection(),
            self.rtss_fin.getSousSection(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getRoute(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getTroncon(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getSection(),
            None if self.rtss_desservi_fin is None else RTSS(self.rtss_desservi_fin).getSousSection(),
            self.type_granulat,
            self.profondeur,
            self.pente,
            self.annee_construction,
            self.gestion.code,
            self.entretien.code
        ]

        return ["" if value is None else str(value) for value in description]


    # ======================= Property =======================
    @property
    def type(self):
        """ Permet de retourner le type de dispositif de retenue """
        return self._type

    @property
    def model(self):
        """ Permet de retourner le type de model du dispositif de retenue """
        return self._model

    @property
    def liaison_terre_plein(self):
        """ Permet de retourner le type de liaison avec terre plein ou ilot pour le dispositif de retenue """
        return self._liaison_terre_plein

    @property
    def emplacement(self):
        """ Permet de retourner l'emplacement du dispositif de retenue par rapport à son RTSS. """
        return self._emplacement

    @property
    def poteau(self):
        """ Permet de retourner le type de poteau du dispositif de retenue """
        return self._poteau

    @property
    def type_extremite_debut(self):
        """ Permet de retourner le type d'extrémité du début du dispositif de retenue """
        return self._type_extremite_debut
    
    @property
    def type_extremite_fin(self):
        """ Permet de retourner le type d'extrémité de la fin du dispositif de retenue """
        return self._type_extremite_fin

    @property
    def liaison_structure_debut(self):
        """ Permet de retourner le type de liaison avec la structure pour le début dispositif de retenue """
        return self._liaison_structure_debut

    @property
    def liaison_structure_fin(self):
        """ Permet de retourner le type de liaison avec la structure pour la fin dispositif de retenue """
        return self._liaison_structure_fin

    @property
    def rtss_desservi_debut(self):
        """ Permet de retourner le RTSS desservie au début du dispositif de retenue """
        return self._rtss_desservi_debut

    @property
    def rtss_desservi_fin(self):
        """ Permet de retourner le RTSS desservie à la fin du dispositif de retenue """
        return self._rtss_desservi_fin

    @property
    def emplacement_desservi(self):
        """ Permet de retourner l'emplacement du dispositif de retenue par rapport à son RTSS desservi. """
        return self._emplacement_desservi

    @property
    def nbr_transition_1(self):
        """ Permet de retourner le nombre de transition flexible à semi-régide dans le dispositif de retenue """
        return self._nbr_transition_1

    @property
    def nbr_transition_2(self):
        """ Permet de retourner le nombre de transition semi-régide à rigide dans le dispositif de retenue """
        return self._nbr_transition_2

    @property
    def nbr_face_1(self):
        """ Permet de retourner le nombre de face (#1) du dispositif de retenue """
        return self._nbr_face_1

    @property
    def nbr_face_2(self):
        """ Permet de retourner le nombre de face (#2) du dispositif de retenue """
        return self._nbr_face_2

    @property
    def hauteur_montage(self):
        """ Permet de retourner la hauteur du montage du dispositif de retenue """
        return self._hauteur_montage

    @property
    def largeur_base(self):
        """ Permet de retourner la largeure de base du dispositif de retenue """
        return self._largeur_base

    @property
    def nbr_element(self):
        """ Permet de retourner le nombre d'élément du dispositif de retenue """
        return self._nbr_element

    @property
    def degagement_lateral_min(self):
        """ Permet de retourner la distance de dégagement minimum du dispositif de retenue """
        return self._degagement_lateral_min

    @property
    def annee_construction(self):
        """ Permet de retourner l'année de construction du dispositif de retenue """
        return self._annee_construction

    @property
    def type_granulat(self):
        """ Permet de retourner le type de granulat du dispositif de retenue """
        return self._type_granulat

    @property
    def pente(self):
        """ Permet de retourner la pente du dispositif de retenue """
        return self._pente

    @property
    def profondeur(self):
        """ Permet de retourner la profondeur du dispositif de retenue """
        return self._profondeur
    

    # ======================= Setter =======================
    @type.setter
    def type(self, type:TypeDispositifRetenue):
        """
        Permet de définir le type du dispositif de retenue

        Args:
            type (TypeDispositifRetenue): Le type du dispositif de retenue
        """
        self._type = TypeDispositifRetenue.from_value(type)

    @model.setter
    def model(self, model:TypeModele):
        """
        Permet de définir le modèle du dispositif de retenue

        Args:
            model (TypeModele): Le modèle du dispositif de retenue
        """
        if model is None: self._model = None
        else: self._model = TypeModele.from_value(model)

    @poteau.setter
    def poteau(self, poteau:TypePoteau):
        """
        Permet de définir le type de poteau du dispositif de retenue

        Args:
            poteau (TypePoteau): Le type de poteau du dispositif de retenue
        """
        if poteau is None: self._poteau = None
        else: self._poteau = TypePoteau.from_value(poteau)

    @type_extremite_debut.setter
    def type_extremite_debut(self, type_extremite_debut:TypeExtremite):
        """
        Permet de définir le type d'extrémtié au début du dispositif de retenue

        Args:
            type_extremite_debut (TypeExtremite): Le type d'extrémtié au début du dispositif de retenue
        """
        if type_extremite_debut is None: self._type_extremite_debut = None
        else: self._type_extremite_debut = TypeExtremite.from_value(type_extremite_debut)

    @type_extremite_fin.setter
    def type_extremite_fin(self, type_extremite_fin:TypeExtremite):
        """
        Permet de définir le type d'extrémtié à la fin du dispositif de retenue

        Args:
            type_extremite_fin (TypeExtremite): Le type d'extrémtié à la fin du dispositif de retenue
        """
        if type_extremite_fin is None: self._type_extremite_fin = None
        else: self._type_extremite_fin = TypeExtremite.from_value(type_extremite_fin)

    @liaison_structure_debut.setter
    def liaison_structure_debut(self, liaison_structure_debut:TypeLiaisonStructure):
        """
        Permet de définir le type de liaison à la structure au début du dispositif de retenue

        Args:
            liaison_structure_debut (TypeLiaisonStructure): Le type de liaison à la structure au début du dispositif de retenue
        """
        if liaison_structure_debut is None: self._liaison_structure_debut = None
        else: self._liaison_structure_debut = TypeLiaisonStructure.from_value(liaison_structure_debut)

    @liaison_structure_fin.setter
    def liaison_structure_fin(self, liaison_structure_fin:TypeLiaisonStructure):
        """
        Permet de définir le type de liaison à la structure à la fin du dispositif de retenue

        Args:
            liaison_structure_fin (TypeLiaisonStructure): Le type de liaison à la structure à la fin du dispositif de retenue
        """
        if liaison_structure_fin is None: self._liaison_structure_fin = None
        else: self._liaison_structure_fin = TypeLiaisonStructure.from_value(liaison_structure_fin)

    @emplacement.setter
    def emplacement(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement du dispositif de retenue par rapport à son RTSS.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement du dispositif de retenue par rapport à son RTSS
        """
        if emplacement is None: self._emplacement = None
        else: self._emplacement = TypeEmplacement.from_value(emplacement)

    @liaison_terre_plein.setter
    def liaison_terre_plein(self, liaison:TypeLiaisonTerrePlein):
        """
        Permet de définir le type de liaison avec terre plein ou ilot pour le dispositif de retenue

        Args:
            liaison (TypeLiaisonTerrePlein): Le type de liaison avec terre plein ou ilot pour le dispositif de retenue
        """
        self._liaison_terre_plein = TypeLiaisonTerrePlein.from_value(liaison)

    @rtss_desservi_debut.setter
    def rtss_desservi_debut(self, rtss:RTSS):
        """
        Définir le RTSS desservie au début du dispositif de retenue.

        Args:
            rtss (RTSS): le RTSS desservie au début du dispositif de retenue
        """
        if rtss is None: self._rtss_desservi_debut = None
        else:
            try: self._rtss_desservi_debut = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @rtss_desservi_fin.setter
    def rtss_desservi_fin(self, rtss:RTSS):
        """
        Définir le RTSS desservie à la fin du dispositif de retenue.

        Args:
            rtss (RTSS): le RTSS desservie à la fin du dispositif de retenue
        """
        if rtss is None: self._rtss_desservi_fin = None
        else:
            try: self._rtss_desservi_fin = RTSS(rtss)
            except Exception as e: raise ValueError(f"Le RTSS est invalide!: {str(e)}")

    @emplacement_desservi.setter
    def emplacement_desservi(self, emplacement:TypeEmplacement):
        """
        Définir l'emplacement du dispositif de retenue par rapport à son RTSS desservi.

        Args:
            emplacement (TypeEmplacement, str): L'emplacement du dispositif de retenue par rapport à son RTSS desservi
        """
        if emplacement is None: self._emplacement_desservi = None
        else: self._emplacement_desservi = TypeEmplacement.from_value(emplacement)

    @nbr_transition_1.setter
    def nbr_transition_1(self, nbr_transition:int):
        """
        Définir le nombre de transition du dispositif de retenue.

        Args:
            nbr_transition (int): Le nombre de transition du dispositif de retenue
        """
        if nbr_transition is None: self._nbr_transition_1 = None
        else: 
            try: self._nbr_transition_1 = int(nbr_transition)
            except Exception as e: raise TypeError(f"Le nombre de transition doit être un entier: {nbr_transition}")

    @nbr_transition_2.setter
    def nbr_transition_2(self, nbr_transition:int):
        """
        Définir le nombre de transition du dispositif de retenue.

        Args:
            nbr_transition (int): Le nombre de transition du dispositif de retenue
        """
        if nbr_transition is None: self._nbr_transition_2 = None
        else: 
            try: self._nbr_transition_2 = int(nbr_transition)
            except Exception as e: raise TypeError(f"Le nombre de transition doit être un entier: {nbr_transition}")

    @nbr_face_1.setter
    def nbr_face_1(self, nbr_face:int):
        """
        Définir le nombre de face du dispositif de retenue.

        Args:
            nbr_face (int): Le nombre de face du dispositif de retenue
        """
        if nbr_face is None: self._nbr_face_1 = None
        else: 
            try: self._nbr_face_1 = int(nbr_face)
            except Exception as e: raise TypeError(f"Le nombre de face doit être un entier: {nbr_face}")

    @nbr_face_2.setter
    def nbr_face_2(self, nbr_face:int):
        """
        Définir le nombre de face du dispositif de retenue.

        Args:
            nbr_face (int): Le nombre de face du dispositif de retenue
        """
        if nbr_face is None: self._nbr_face_2 = None
        else: 
            try: self._nbr_face_2 = int(nbr_face)
            except Exception as e: raise TypeError(f"Le nombre de face doit être un entier: {nbr_face}")

    @hauteur_montage.setter
    def hauteur_montage(self, hauteur_montage:int):
        """
        Définir la hauteur du montage du dispositif de retenue.

        Args:
            hauteur_montage (int): La hauteur du montage du dispositif de retenue
        """
        if hauteur_montage is None: self._hauteur_montage = None
        else: 
            try: self._hauteur_montage = int(hauteur_montage)
            except Exception as e: raise TypeError(f"La hauteur du montage doit être un entier: {hauteur_montage}")

    @largeur_base.setter
    def largeur_base(self, largeur_base:int):
        """
        Définir la largeur de la base du dispositif de retenue.

        Args:
            largeur_base (int): La largeur de la base du dispositif de retenue
        """
        if largeur_base is None: self._largeur_base = None
        else: 
            try: self._largeur_base = int(largeur_base)
            except Exception as e: raise TypeError(f"La hauteur du montage doit être un entier: {largeur_base}")


    @nbr_element.setter
    def nbr_element(self, nbr_element:int):
        """
        Définir le nombre d'élément du dispositif de retenue.

        Args:
            nbr_element (int): Le nombre d'élément du dispositif de retenue
        """
        if nbr_element is None: self._nbr_element = None
        else: 
            try: self._nbr_element = int(nbr_element)
            except Exception as e: raise TypeError(f"Le nombre d'élément doit être un entier: {nbr_element}")

    @degagement_lateral_min.setter
    def degagement_lateral_min(self, degagement_lateral_min:int):
        """
        Définir la largeur du dégagment latéral minimum du dispositif de retenue.

        Args:
            degagement_lateral_min (int): La largeur du dégagment latéral minimum du dispositif de retenue
        """
        if degagement_lateral_min is None: self._degagement_lateral_min = None
        else: 
            try: self._degagement_lateral_min = int(degagement_lateral_min)
            except Exception as e: raise TypeError(f"Le nombre d'élément doit être un entier: {degagement_lateral_min}")

    @annee_construction.setter
    def annee_construction(self, annee_construction:int):
        """
        Définir l'année de construction du dispositif de retenue.

        Args:
            annee_construction (int): L'année de construction du dispositif de retenue
        """
        if annee_construction is None: self._annee_construction = None
        else: 
            try: self._annee_construction = int(annee_construction)
            except Exception as e: raise TypeError(f"L'année de construction doit être un entier: {annee_construction}")

    @type_granulat.setter
    def type_granulat(self, type_granulat:str):
        """
        Définir le type de granulat du dispositif de retenue.

        Args:
            type_granulat (str): Le type de granulat du dispositif de retenue
        """
        self._type_granulat = type_granulat

    @profondeur.setter
    def profondeur(self, profondeur:int):
        """
        Définir la profondeur du dispositif de retenue.

        Args:
            profondeur (int): La profondeur du dispositif de retenue
        """
        if profondeur is None: self._profondeur = None
        else: 
            try: self._profondeur = int(profondeur)
            except Exception as e: raise TypeError(f"La profondeur doit être un entier: {profondeur}")

    @pente.setter
    def pente(self, pente:int):
        """
        Définir la pente du dispositif de retenue.

        Args:
            pente (int): La pente du dispositif de retenue
        """
        if pente is None: self._pente = None
        else: 
            try: self._pente = int(pente)
            except Exception as e: raise TypeError(f"La pente doit être un entier: {pente}")

    

