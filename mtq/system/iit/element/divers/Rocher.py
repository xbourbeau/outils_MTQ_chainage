# -- coding: utf-8 --
from qgis.core import QgsGeometry
from .ElementDivers import ElementDiversLineaire, TypeElementDivers
from ...Types import (
    TypeTransaction, TypeOrganisme, TypeSensReleves,
    TypeEmplacement, TypeLiaisonTerrePlein)
from .....geomapping.RTSS import RTSS

class Rocher(ElementDiversLineaire):
    """ Élément d'inventaire Divers - Rocher """

    def __init__(
            self,
            id_iit:int=None,
            transaction:TypeTransaction=TypeTransaction.AUCUNE,
            gestion:TypeOrganisme=TypeOrganisme.INCONNU,
            entretien:TypeOrganisme=TypeOrganisme.INCONNU,
            geom:QgsGeometry=QgsGeometry(),
            rtss_debut:RTSS=None,
            sens_releve:TypeSensReleves=None,
            emplacement_debut:TypeEmplacement=None,
            liaison_terre_plein:TypeLiaisonTerrePlein=TypeLiaisonTerrePlein.NON_RELEVE,
            degagement_lateral_debut=None,
            degagement_lateral_fin=None,
            **kwargs
        ):

        super().__init__(
            id_iit=id_iit,
            transaction=transaction,
            gestion=gestion,
            entretien=entretien,
            geom=geom,
            sens_releve=sens_releve
        )

        # Définir le types d'élément divers
        self.set_type = TypeElementDivers.ROCHER

        self.set_rtss_debut = rtss_debut
        self.set_emplacement_debut = emplacement_debut
        self.set_liaison_terre_plein = liaison_terre_plein
        self.set_degagement_lateral_debut = degagement_lateral_debut
        self.set_degagement_lateral_fin = degagement_lateral_fin

    def __str__(self): return f"{super().__str__()} ({self.type.description})"
        
    def __repr__(self): return f"{super().__repr__()} ({self.type.description})"

    def attributs_obligatoires(self):
        # Valider les attributs obligatoire pour le type
        return {
            "RTSS de debut": self.rtss_debut,
            "Sens de releve": self.sens_releve,
            "Emplacement": self.emplacement_debut,
            "Organisme responsable de la gestion": self.gestion,
            "Organisme responsable de l'entretien": self.entretien,
            "Type de Element divers": self.type,
            "Code de liaison terre-plein": self.liaison_terre_plein
        }

    def attributs_optionnel(self):
        return {
            "Dégagement latéral minimum début": self.degagement_lateral_debut,
            "Dégagement latéral minimum fin": self.degagement_lateral_fin
        }

    def description(self):
        """ Retourner la liste des attributs de description de l'élément divers """
        description = [
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            self.sens_releve.code,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None, 
            self.emplacement_debut.code,
            None,
            self.liaison_terre_plein.code,
            self.type.code,
            None,
            self.gestion.code,
            self.entretien.code,
            None,
            None,
            None,
            self.degagement_lateral_debut,
            self.degagement_lateral_fin,
            self.rtss_debut.getRoute(),
            self.rtss_debut.getTroncon(),
            self.rtss_debut.getSection(),
            self.rtss_debut.getSousSection(),
            None,
            None,
            None
        ]
    
        return ["" if value is None else str(value) for value in description]




