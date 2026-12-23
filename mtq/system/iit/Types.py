from .Global import EnumTypeIIT, TypeIIT, TypeCodeIIT


class TypePrecision(EnumTypeIIT):
    NIVEAU_1 = TypeCodeIIT("01", "Moins de 1m")
    NIVEAU_2 = TypeCodeIIT("02", "De 1 à 3m")
    NIVEAU_3 = TypeCodeIIT("03", "Moins de 3m")

    @staticmethod
    def name(): return "Types de précision"

class TypeMethodeReleve(EnumTypeIIT):
    GPS_ABSOLU = TypeCodeIIT("01", "GPS Absolu")
    IMAGE_VERTICAL = TypeCodeIIT("02", "Imagerie Verticale")
    IMAGE_HORIZONTAL = TypeCodeIIT("03", "Imagerie Horizontale")
    PHOTOGRAMMETRIE = TypeCodeIIT("04", "Photogrammétrie")
    ARPENTAGE = TypeCodeIIT("05", "Arpentage par GPS")
    GPS_OFFSET = TypeCodeIIT("10", "GPS avec décalage par repport à la trace")
    IMAGE_OFFSET = TypeCodeIIT("11", "Imagerie Verticale avec décalage par repport à la trace")
    PHOTOGRAMMETRIE_OFFSET = TypeCodeIIT("12", "Photogrammétrie avec décalage par repport à la trace")
    ODOMETRE = TypeCodeIIT("20", "Odomèetre electronique")
    GPS_CHAINAGE = TypeCodeIIT("21", "GPS, chainage avec décalage trace")
    LIDAR_MOBILE = TypeCodeIIT("22", "Imagerie verticale (vidéo terrestre) (par chainage - distance trace)")

    @staticmethod
    def name(): return "Types de méthode de relevé"

class TypeElement(EnumTypeIIT):
    """ Type d'éléments d'inventaire possible à IIT """
    BORD = TypeIIT("BORD", "Bordure")
    CLOT = TypeIIT("CLOT", "Cloture")
    COND = TypeIIT("COND", "Drainage conduite")
    COUR = TypeIIT("COUR", "Courbe")
    DISP = TypeIIT("DISP", "Dispositif de retenue")
    ELEM = TypeIIT("ELEM", "Éléments divers")
    EXDR = TypeIIT("EXDR", "Extrémité de drainage")
    ILOT = TypeIIT("ILOT", "Ilot")
    LONG = TypeIIT("LONG", "Marque longitudinale sur la chaussée")
    AUTR = TypeIIT("AUTR", "Marque transversale sur la chaussée et autres marques")
    MUR = TypeIIT("MUR", "Mur d'extrémité de drainage")
    MUS = TypeIIT("MUS", "Musoir")
    OCCU = TypeIIT("OCCU", "Occupation actuelle")
    PEN = TypeIIT("PEN", "Pente")
    PONC = TypeIIT("PONC", "Drainage ponctuel")
    SERV = TypeIIT("SERV", "Servitude ou permission")
    TERR = TypeIIT("TERR", "Terre-plein")
    TROT = TypeIIT("TROT", "Trottoir")
    VERT = TypeIIT("VERT", "Espace vert")
    VOIE = TypeIIT("VOIE", "Voie de circulation")
    SEMC = TypeIIT("SEMC", "Segment de marque longitudinale")
    SEVC = TypeIIT("SEVC", "Segment de voie de circulation")
    IMAG = TypeIIT("IMAG", "Image")

    @staticmethod
    def name(): return "Types d'éléments d'inventaire"

class TypeTransaction(EnumTypeIIT):
    """ Types de transaction lors des chargements par lot à IIT """
    AJOUT = TypeIIT("A", "Ajout")
    MODIF_DESC = TypeIIT("M", "Modification descriptive")
    MODIF_GEOM = TypeIIT("G", "Modification géométrique")
    SUPPRESSION = TypeIIT("S", "Suppression")
    AUCUNE = TypeIIT("N", "Non modifié")

    @staticmethod
    def name(): return "Types de transaction lors des chargements par lot à IIT"

class TypeOrganisme(EnumTypeIIT):
    """ Types d'organisme possible dans IIT """
    GOUV_QC = TypeCodeIIT("01", "Gouvernement du Québec")
    GOUV_FED = TypeCodeIIT("02", "Gouvernement du fédéral")
    GOUV_AUTRE = TypeCodeIIT("03", "Autres gouvernements")
    REGIONAL = TypeCodeIIT("04", "Régional")
    UNIVERSITE = TypeCodeIIT("05", "Université")
    ENRTREPRISE = TypeCodeIIT("06", "Entreprise privée")
    OPT = TypeCodeIIT("07", "Organisme public de transport (OPT)")
    CIT = TypeCodeIIT("08", "Conseil intermunicipal de transport (CIT)")
    OMIT = TypeCodeIIT("09", "Organisme municipal et intermunicipal de transport (OMIT)")
    OTA = TypeCodeIIT("10", "Organisme de transport adapté (OTA)")
    PARA_PUBLIC = TypeCodeIIT("11", "Para-public")
    MUNICIPALITE = TypeCodeIIT("12", "Municipalité")
    PARTENARIAT = TypeCodeIIT("14", "Partenariat public-privé")
    OBNL = TypeCodeIIT("15", "Organisme sans but lucratif")
    PRIVE = TypeCodeIIT("16", "Propriétaire privé")
    INCONNU = TypeCodeIIT("99", "Inconnu")

    @staticmethod
    def name(): return "Types d'organisme possible dans IIT"

class TypeSensReleves(EnumTypeIIT):
    """ Senses de relevée possible pour la localisation avec chainage """
    CHAINAGE = TypeIIT("C", "Sens du chainage")
    INVERSE = TypeIIT("I", "Sens inverse du chainage")

    @staticmethod
    def name(): return "Senses de relevée de la geometrie"

class TypeEmplacement(EnumTypeIIT):
    """ Emplacements possible d'un élément d'inventaire par rapport à son RTSS  """
    CENTRE = TypeIIT("C", "Centre")
    DROITE = TypeIIT("D", "Droite")
    GAUCHE = TypeIIT("G", "Gauche")
    CENTRE_DROITE = TypeIIT("CD", "Centre-droite")
    CENTRE_GAUCHE = TypeIIT("CG", "Centre-gauche")

    @staticmethod
    def name(): return "Emplacements possible d'un élément d'inventaire par rapport à son RTSS"

class TypeMateriaux(EnumTypeIIT):
    """ Types de matériaux possible pour un élément d'inventaire """
    ENROBE_BITUMINEUX = TypeCodeIIT("05", "Enrobé bitumineux")
    BETON_REMBLAI = TypeCodeIIT("07", "Béton (bloc de remblai)")
    BETON_1 = TypeCodeIIT("08", "Béton de ciment")  
    BETON_2 = TypeCodeIIT("09", "Béton de ciment (coulé, moulé ou préfabriqué)")  
    BOIS = TypeCodeIIT("15", "Bois")
    BOIS_TRAITE = TypeCodeIIT("16", "Bois traité")  
    CAISSON_ACIER = TypeCodeIIT("20", "Caisson d'acier")
    ESPACE_VERT = TypeCodeIIT("25", "Espace vert")  
    GABION = TypeCodeIIT("27", "Gabions")
    GAZON = TypeCodeIIT("30", "Gazon (tourbe)")
    GRANITE = TypeCodeIIT("32", "Granite")  
    GRANULAIRE = TypeCodeIIT("35", "Matériaux granulaires")
    METAL = TypeCodeIIT("37", "Métal")
    PAVE = TypeCodeIIT("40", "Pavé")
    PAVE_BLOC = TypeCodeIIT("41", "Pavé (bloc)")
    PAVE_CIMENT = TypeCodeIIT("42", "Pavé de ciment")
    PAVE_PIERRE = TypeCodeIIT("43", "Pavé de pierre")
    PIERRE = TypeCodeIIT("50", "Pierre")
    PIERRE_CIMENT = TypeCodeIIT("51", "Pierres cimentées")
    PIERRE_CONCASSE = TypeCodeIIT("52", "Pierre concassée")
    PIERRE_TAILLE = TypeCodeIIT("53", "Pierres taillées")
    SAC_SABLE = TypeCodeIIT("57", "Sac sable-ciment")
    NON_RELEVE = TypeCodeIIT("99", "Non relevé")
    
    @staticmethod
    def name(): return "Types de matériaux"

class TypeLiaisonTerrePlein(EnumTypeIIT):
    """ Types de liaison à un terre-plein/îlot possible pour un élément d'inventaire  """
    TERRE_PLEIN = TypeIIT("T", "Terre-plein")
    ILOT = TypeIIT("I", "îlot")
    NON_APPLICABLE = TypeIIT("N", "Non applicable")
    NON_RELEVE = TypeIIT("Z", "Non relevé")

    @staticmethod
    def name(): return "Types de liaison à un terre-plein/îlot"