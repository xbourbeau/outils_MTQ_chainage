# -- coding: utf-8 --
from abc import ABC, abstractmethod
from .Types import (TypeTransaction, EnumTypeIIT, TypeElement,
                     TypeEmplacement, TypeSensReleves, TypeOrganisme)
from qgis.core import QgsGeometry


class ElementIIT(ABC):
    """
    Classe permettant de définir un élément d'inventaire routier à IIT.

    Attributes:
        id_iit (int): Identifiant de l'élément IIT
        organism_entretien (str): Type d'organisme d'entretien
        organism_gestion (str): Type d'organisme gestionnaire
        type_entretien (str): Type d'entretien
        sens_releve (str): Sens du relevé
        code_emplacement (str): Emplacement
        geom (any): Geometry de l'élément d'inventaire
        type_organisme (dict): Dictionnaire des types d'organismes possible
        sens_releves (dict): Sens du relevé possible
        codes_emplacement (dict): Emplacements possible
        types_entretien (dict): Types d'entretien possible
        transaction (str): Le code de transaction de l'éléments
    """

    __slots__ = ("_id", "_element", "_gestion", "_entretien",
                 "_sens_releve", "_emplacement", "geom", "_transaction",
                 )

    def __init__(
            self,
            element:TypeElement,
            id:int = None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            sens_releve:TypeSensReleves=None
            ):

        # Indentifiant IIT
        self.id = id
        # Code de l'élément d'inventaire
        self.element = element
        # Transaction de mise à jours à IIT
        self.transaction = transaction

        # Type d'organisme d'entretien
        self.gestion = gestion
        # Type d'organisme gestionnaire
        self.entretien = entretien

        # Sens du relevé
        self.sens_releve = sens_releve
        # Geometry de l'élément d'inventaire
        self.geometry = geom
        
    def __str__(self): return f"ElementIIT: [{self.element.code}] - {self.element.description}"
    
    def __repr__(self): return f"ElementIIT: [{self.element.code}] - {self.element.description}"

    def __bool__ (self): return self.is_export_valide()

    def is_export_valide(self):
        """ Permet de vérifier si l'élément est valide sans levé d'exceptions. """
        try: return self.validate_export()
        except: return False

    def validate_export(self):
        """ Valider que l'élément d'inventaire à toute les informations nécessaires pour être exporté. """
        # Valider que les attributs obligatoir de l'élément soit tous défini
        for att_name, att_val in self.attributs_obligatoires().items():
            if att_val is None: raise Exception(f"Le champs {att_name} est requis")
        # Vérifier qu'un code de transaction est bien défini
        if not self.transaction: raise Exception("Un code de type de transaction est requis")
        # Vérifier que l'identifant IIT est défini si besoin
        if self.id is None and self.transaction != TypeTransaction.AJOUT: raise Exception("Un identifiant IIT doit être défini pour toutes autres opération que les ajouts.")
        return True

    def get_properties(self):
        return {
            name: getattr(self)
            for name, value in vars(type(self)).items()
            if isinstance(value, property)
        }
    
    def export_dict(self):
        resultat = {}

        for nom, valeur in self.get_properties().items():

            if isinstance(valeur, EnumTypeIIT):
                resultat[nom] = valeur.code

            elif isinstance(valeur, QgsGeometry):
                resultat[nom] = valeur.asWkt()

            else:
                resultat[nom] = valeur

        return resultat

    def attributs(self): return self.attributs_obligatoires() | self.attributs_optionnel()

    # ======================= Abstract =======================
    @abstractmethod
    def description(self):
        """ Permet de retourner la liste des attributs nécéssaire à la description de l'élément d'inventaire """
        pass

    @abstractmethod
    def attributs_obligatoires(self)->dict:
        """ Permet de retourner un dictionnaire des attributs obligatoire """
        pass

    @abstractmethod
    def attributs_optionnel(self)->dict:
        """ Permet de retourner un dictionnaire des attributs optionnelle """
        pass

    @abstractmethod
    def help(self)->str:
        """ Permet de retourner le lien vers l'aide sur l'élément """
        pass
    
    # ======================= Property =======================
    @property
    def id(self):
        """ Permet de retourner l'identifiant IIT de l'élément d'inventaire. """
        return self._id
    
    @property
    def element(self):
        """ Permet de retourner le type de l'élément d'inventaire. """
        return self._element
    
    @property
    def transaction(self):
        """ Permet de retourner le type de transaction de l'élément d'inventaire. """
        return self._transaction

    @property
    def sens_releve(self):
        """ Permet de retourner le sens de relevé de l'élément d'inventaire. """
        return self._sens_releve

    @property
    def gestion(self):
        """ Permet de retourner l'organisme responsable de la gestion de l'élément d'inventaire.""" 
        return self._gestion

    @property
    def entretien(self):
        """ Permet de retourner l'organisme responsable de l'entretien de l'élément d'inventaire.""" 
        return self._entretien

    @property
    def geometry(self):
        """ Permet de retourner la géométrie de l'élément d'inventaire """
        return self.geom

    # ======================= Setter =======================
    @transaction.setter
    def transaction(self, transaction):
        """
        Définir le type de transaction de l'élément d'inventaire à IIT

        Args:
            transaction (TypeTransaction, str): Le type de transaction IIT de l'élément d'inventaire
        """
        self._transaction = TypeTransaction.from_value(transaction)

    @id.setter
    def id(self, id):
        """ Permer de définir l'identifiant unique de IIT """
        try: 
            if id is None: self._id = None
            else: self._id = int(id)
        except: TypeError("L'indentifiant de IIT doit etre un Entier.")

    @element.setter
    def element(self, element):
        """
        Définir le type d'élément d'inventaire à IIT

        Args:
            element (TypeElement, str): Le type d'élément d'inventaire
        """
        self._element = TypeElement.from_value(element)

    @sens_releve.setter
    def sens_releve(self, sens_releve):
        """
        Définir le sens de relevé de l'élément d'inventaire par rapport au sense du chainage.

        Args:
            sens_releve (TypeSensReleves, str): Le sens de relevé de l'élément d'inventaire par rapport au sense du chainage
        """
        if sens_releve is None: self._sens_releve = None
        else: self._sens_releve = TypeSensReleves.from_value(sens_releve)

    @gestion.setter
    def gestion(self, gestion):
        """
        Définir l'organisme responsable de la gestion de l'élément d'inventaire.

        Args:
            gestion (TypeOrganisme, str): L'organisme responsable de la gestion de l'élément d'inventaire.
        """
        self._gestion = TypeOrganisme.from_value(gestion)

    @entretien.setter
    def entretien(self, entretien):
        """
        Définir l'organisme responsable de l'entretien de l'élément d'inventaire.

        Args:
            entretien (TypeOrganisme, str): L'organisme responsable de l'entretien de l'élément d'inventaire.
        """
        self._entretien = TypeOrganisme.from_value(entretien)

    @geometry.setter
    def geometry(self, geometry:QgsGeometry):
        """
        Permet de définir la géométrie de l'élément d'inventaire

        Args:
            geom (any): Géométrie de l'élément d'inventaire
        """
        if isinstance(geometry, QgsGeometry): self.geom = geometry
        else: raise TypeError(f"La geometrie {geometry} doit être un objet QgsGeometry")

    # ======================= Static =======================
    @staticmethod
    def property_from_value(value, enum:EnumTypeIIT):
        if isinstance(value, enum): return value
        if enum_type := enum.from_code(value): return enum_type
        if enum_type := enum.from_description(str(value)): return enum_type

        raise ValueError(f"Type invalide! {enum.name()} : {value}")
        