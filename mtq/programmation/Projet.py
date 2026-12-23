# -*- coding: utf-8 -*-
from typing import Union
import pandas as pd
import os
import webbrowser
from pathlib import Path

from qgis.core import QgsGeometry, QgsCoordinateReferenceSystem

from ..geomapping.Geocodage import Geocodage
from ..system.ContentServer import ContentServer

from ..region.Province import Province
from .IdProjet import IdProjet
from .Axe import Axe
from .PC import PC1, PC3, PC5, PC7, PC6, PC
from .LocalisationProjet import LocalisationProjet

from .reference_pps_access import (
    C_CODE_INTERVENTION, C_INTERVENTION, C_ANNEE_TR, C_CODE_AXE, C_NUM_PROJET,
    C_ETAT_COMPS_TR, C_CATEGORIE_INTERVENTION, C_OBJET_INTERVENTION_1, C_OBJET_INTERVENTION_2,
    C_VAL_ANNEE, C_LONG_ITINR, C_PRIORITE_DGT, C_ETAT_COMPS_ACTVT, C_COD_CARCT_PROJT_1, C_COD_CARCT_PROJT_2,
    C_ACTVT_PROJT, C_MNT_PROGR, C_COD_ACTVT_PROJT, C_DES_LOCLS, C_DES_INFRS, C_COD_COMPS_PROGR
)

class Projet:
    """
    Un objet qui permet de représenter un projet du MTQ dans le sytème PSS et
    identifiable par un numéro de projet unique (IdProjet).
    """

    def __init__(self, num_projet:Union[IdProjet, int, str], **kwargs):
        """
        Créer un objet projet PPS

        Args:
            num_projet (IdProjet): Numéro unique du projet
        """
        self.num_projet = IdProjet(num_projet)
        # Attibuts suplémentaire possible
        self.set_axe(kwargs.get("axe", None))
        self.set_intervention_principal(kwargs.get(C_INTERVENTION, None))
        self.set_categorie_intervention(kwargs.get(C_CATEGORIE_INTERVENTION, None))
        self.set_objet_intervention_1(kwargs.get(C_OBJET_INTERVENTION_1, None))
        self.set_objet_intervention_2(kwargs.get(C_OBJET_INTERVENTION_2, None))
        self.set_longueur_itineraire(kwargs.get(C_LONG_ITINR, None))
        self.set_priorite_dgt(kwargs.get(C_PRIORITE_DGT, None))
        self.set_etat_comps_actvt(kwargs.get(C_ETAT_COMPS_ACTVT, None))
        self.set_caracteristique_projet_1(kwargs.get(C_COD_CARCT_PROJT_1, None))
        self.set_caracteristique_projet_2(kwargs.get(C_COD_CARCT_PROJT_2, None))
        self.set_descriptions_infrs(kwargs.get(C_DES_INFRS, None))
        self.set_descriptions_locls(kwargs.get(C_DES_LOCLS, None))
        

        self.set_composante_tr(kwargs.get(C_ETAT_COMPS_TR, None))
        self.set_localisation(kwargs.get("loc", {}))
        self.set_annee_tr(kwargs.get("annee_min", None), kwargs.get("annee_max", None))
        self.set_pc(kwargs.get("pc", {}))
        self.set_montant_tr(kwargs.get("montant_tr", {}))

        # Conserver toute les autres attributs
        self.attributs = kwargs

    @classmethod
    def from_fiche_projet(cls, fiche_projet:pd.Series):
        return cls(fiche_projet.get(C_NUM_PROJET), axe=fiche_projet.get(C_CODE_AXE), **fiche_projet.to_dict())
    
    def __str__ (self): return self.numero_projet(formater=True)

    def __int__ (self): return self.numero_projet(as_int=True)

    def __repr__(self): return f"Projet: {self.numero_projet(True)} ({str(self.axe())})"

    def __getitem__(self, index): return self.attributs[index]

    def __hash__(self): return hash(self.numero_projet())

    def annee_tr(self, as_text=False):
        """
        Permet de retrourner la liste des années dont des travaux sont prévue.
        La liste peux être fourni sous forme de texte.
        Ex (as_text): 2025 à 2027 | 2024 et 2025 | 2023
        Ex liste: [2025, 2026, 2027]

        Args:
            as_text (bool): Retourner les années sous forme de text.
        """
        # Définir une liste avec toutes les années en travaux si les 2 dates son spécifié
        if self._annee_min and self._annee_max: list_annee = list(range(self._annee_min, self._annee_max + 1))
        # Définir la liste avec juste une année
        elif self._annee_min: list_annee =  [self._annee_min]
        elif self._annee_max: list_annee =  [self._annee_max]
        # Sinon aucune date n'est défini
        else: list_annee = None
        # Vérifier si les années peuvent être envoyer sous forme de texte
        if as_text and list_annee: 
            # Retourner la plage d'année sous forme de text
            if len(list_annee) > 1: return f"{self._annee_min} {'à' if len(list_annee) > 2 else 'et'} {self._annee_max}"
            # Retourner l'année unique sous forme de text
            else: return str(self._annee_min)
        # Sinon retourner la liste d'années
        else: return list_annee

    def annee_tr_min(self): return self._annee_min
    
    def annee_tr_max(self): return self._annee_max

    def montant_tr(self): return self.dict_montant

    def montant_programmer(self):
        """ Permet de retourner les montants travaux programmé du projet """
        montants = {}
        for i, serie_proj in self.t_montant_progr.iterrows():
            if serie_proj[C_ACTVT_PROJT] == "Travaux":
                annee = int(serie_proj[C_VAL_ANNEE])
                montant = serie_proj[C_MNT_PROGR]
                montants[annee] = montant
        return dict(sorted(montants.items()))

    def en_reserve(self):
        if self.composante_tr(as_code=True) in ("PL", "RT") and \
        self.priorite_dgt() is None and \
        self.composante_actvt(as_code=True) in ("PL", "RT"):   
            return True
        return False

    def axe(self, ponceau=False): 
        """
        Permet de retrourner l'axe de programmation du projet
        Les ponceau peuvent être différencié des chaussées si besoin.
        
        Args:
            ponceau (bool, optional): Permet de différencier les ponceaux des chaussées. Defaults to False.
        """
        if self._axe == "A" and ponceau: 
            if self.attributs.get(C_CODE_INTERVENTION, None) == "1505": return "Ponceau"
        return self._axe

    def composante_tr(self, as_code=False):
        """
        Permet de retrourner la composante travaux du projet sous forme de text ou code.

        Args:
            as_code(bool): Renvoyer la composante sous forme de code [Programmé=PR | Planifié=PL | Retiré=RT | Réalisé=RL]
        """
        if not as_code or not self._composante_tr: return self._composante_tr
        
        if self._composante_tr == "Programmé": return "PR"
        elif self._composante_tr == "Planifié": return "PL"
        elif self._composante_tr == "Retiré": return "RT"
        elif self._composante_tr == "Réalisé": return "RL"

    def composante_actvt(self, as_code=False):
        """
        Permet de retrourner la composante activité du projet sous forme de text ou code.

        Args:
            as_code(bool): Renvoyer la composante sous forme de code [Programmé=PR | Planifié=PL | Retiré=RT | Réalisé=RL]
        """
        if not as_code or not self._etat_comps_actvt: return self._etat_comps_actvt
        
        if self._etat_comps_actvt == "Programmé": return "PR"
        elif self._etat_comps_actvt == "Planifié": return "PL"
        elif self._etat_comps_actvt == "Retiré": return "RT"
        elif self._etat_comps_actvt == "Réalisé": return "RL"

    def dossier_p(self):
        """ Permet de retourner le dossier du P: si existant """
        dossier_possible = os.path.realpath(f"//Mtq.min.intra/fic/ESTRIE/Espace Collaboratif/projets/{self.numero_projet(formater=True)}")
        if os.path.exists(dossier_possible): return dossier_possible
        return None

    def dossier_devis(self):
        """ Permet de retourner le dossier des devis descriptif s'il existe pour le contrat. """
        if not self.dossier_p(): return False
        devis_par_contrat = {}
        for contrat, dossier in self.get_numero_dossier_paths().items():
            if not os.path.exists(dossier): continue
            for p in Path(dossier).iterdir():
                if p.is_dir() and "_DOCUMENTS FINAUX POUR AO" in str(p.name):
                    for p2 in p.iterdir():
                        if p2.is_dir() and "DEVIS" in str(p2.name):
                            devis_par_contrat[contrat] = p2
                            break
        return devis_par_contrat
                                
    def has_devis(self, devis:str):
        """
        Permet de vérifier si le projet a un devis spécifique

        Args:
            devis (str): Le nom ou numéro du devis à vérifier. Ex: "Devis 180"
        """
        if not self.dossier_p(): return False
        dossier_devis = self.dossier_devis()
        if dossier_devis == {}: return False

        for dossier in dossier_devis.values():
            for file in dossier.iterdir():
                if str(devis).lower() in str(file.name).lower():
                    return True
        return False

    def get_numero_dossier(self):
        """ Permet lister les numéro de dossier dans Contrat du P: pour le projet """
        return list(self.get_numero_dossier_paths().keys())

    def get_numero_dossier_paths(self):
        """
        Permet lister les numéro de dossier et le chemin dans Contrat du P: pour le projet.
        
        Returns: Dictionnaire des numéro dossier et de leur chemin. Ex: {9001-22-0501: P:/154-11-1176/Structure/Contrat/9001-23-0501}
        """
        names = {}
        try:
            dossiers = [os.path.join(self.dossier_p(), "Chaussee\Contrat")]
            if self.axe() == "E" or self.axe() == "B": dossiers.append(os.path.join(self.dossier_p(), "Structure\Contrat"))
            for dossier in dossiers:
                if not os.path.exists(dossier): continue
                for p in Path(dossier).iterdir():
                    if p.is_dir():
                        try: 
                            contrat = str(p.name)[:12]
                            if contrat[:4] == "9001" and contrat[5:7] != "XX": names[contrat] = p
                        except:pass
        except: pass
        return names

    def has_annne_tr(self, annee:int):
        """
        Permet de vérifier si le projet a des travaux prévu pour l'année spécifier.

        Args:
            annee (int): L'année à vérifier les travaux
        """
        return int(annee) in self.annee_tr()

    def has_taux_repartition(self):
        """ Permet de vérifier si le projet a des taux de répartition renseignés """
        for loc in self.localisations():
            if loc.has_taux_repartition(): return True
        return False

    def longueur(self): return self._longueur_itineraire

    def priorite_dgt(self): return self._priorite_dgt

    def caracteristique_projet_1(self): return self._caracteristique_projet_1

    def caracteristique_projet_2(self): return self._caracteristique_projet_2

    def composante_programmer(self):
        composants = {}
        for i, serie_proj in self.t_montant_progr.iterrows():
            code_composant = int(serie_proj[C_COD_ACTVT_PROJT])
            composant = serie_proj[C_ACTVT_PROJT]
            annee = int(serie_proj[C_VAL_ANNEE])
            montant = serie_proj[C_MNT_PROGR]
            order = int(str(annee) + str(code_composant))

            composants[order] = {
                "code_composant": code_composant,
                "composant": composant,
                "annee": annee,
                "montant": montant}

        return dict(sorted(composants.items()))
            
    def infrastructures(self): return self._descriptions_infrs

    def unite_realisation_ponceau(self):
        """
        Permet de renvoyer si les travaux pour les ponceaux sont fait
        en régie ou en DP selon ce qui est écrit dans la desciptions

        Returns: "Régie" ou "DP" si le projet est un ponceau, sinon None
        """
        if self.axe(ponceau=True) == "Ponceau":
            if "régie" in self.infrastructures().lower(): return "Régie"
            elif "dp" in self.infrastructures().lower(): return "DP"
        return None
    
    def type_intervention_ponceau(self):
        """
        Permet de renvoyer le type d'intervention pour les ponceaux selon ce qui est écrit dans la desciptions

        Returns: "Reconstruction" ou "Réfection" si le projet est un ponceau, sinon None
        """
        if self.axe(ponceau=True) == "Ponceau":
            if "reconstruction" in self.infrastructures().lower(): return "Reconstruction"
            elif "insertion" in self.infrastructures().lower(): return "Réfection"
            elif "réfection" in self.infrastructures().lower(): return "Réfection"
        return None

    def description_localisation(self): return self._descriptions_locls

    def localisation(self, id_loc:int): return self._localisation.get(id_loc, None)

    def localisations(self): return list(self._localisation.values())

    def list_elements(self): 
        """ Permet de retourner la liste des identifants des éléments (strucutre ou ponceau) pour les localisations """
        return [loc.element() for loc in self.localisations()]

    def municipalite(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner la liste des codes de municipalités que couvre les localisations projet.
        Si un objet Province est donnée, les codes sont converti en objet Municipalite

        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        return list(set([loc.code_mun(province, as_code=as_code, as_name=as_name) for loc in self.localisations()]))
    
    def mrc(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner la liste des codes de MRC que couvre les localisations projet.
        Si un objet Province est donnée, les codes sont converti en objet MRC

        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        return list(set([loc.code_mrc(province, as_code=as_code, as_name=as_name) for loc in self.localisations()]))

    def cs(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner la liste des codes de CS que couvre les localisations projet.
        Si un objet Province est donnée, les codes sont converti en objet CS

        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        return list(set([loc.code_cs(province, as_code=as_code, as_name=as_name) for loc in self.localisations()]))

    def cep(self, province:Province=None, as_code=False, as_name=False):
        """
        Permet de retourner la liste des codes de CEP que couvre les localisations projet.
        Si un objet Province est donnée, les codes sont converti en objet CEP

        Args
            as_code (bool): Retourner la liste sous forme des codes. Defaults to False
            as_name (bool): Retourner la liste sous forme des noms. Defaults to False
        """
        return list(set([loc.code_cep(province, as_code=as_code, as_name=as_name) for loc in self.localisations()]))

    def id(self):
        """ Permet de retourner numéro d'identification unique du projet """
        return self.num_projet

    def intervention(self):
        """ Permet de retrourner le type d'intervention du projet """
        return self._intervention
    
    def categorie_intervention(self):
        """ Permet de retrourner la catégorie d'intervention du projet """
        return self._categorie_intervention
    
    def objet_intervention(self, objet_1=True, objet_2=True):
        """ Permet de retrourner les objets d'interventions du projet """
        if objet_1 and objet_2: return self._objet_intervention_1, self._objet_intervention_2
        elif objet_1: return self._objet_intervention_1
        elif objet_2: return self._objet_intervention_2
        else: return None

    def numero_projet(self, formater=False, as_int=False):
        """
        Permet de retourner numéro d'identification unique du projet sous forme de text ou entier

        Args:
            formater (bool, optional): Retourner le numéro de projet sous forme de text formater. Defaults to False.
            as_int (bool, optional): Retourner le numéro de projet sous en chiffre entier. Defaults to False.
        """
        if formater: return self.id().value_formater()
        if as_int: return int(self.id())
        return str(self.id())
    
    def open_dossier_p(self):
        """ Permet d'ouvrir le dossier du P: si existant """
        dossier = self.dossier_p()
        if dossier: 
            os.startfile(dossier)
            return True
        return False

    def pc(self):
        """ Permet de retrourner le dictionnaire des points de contrôle du projet """
        return self.dict_pc

    def set_annee_tr(self, annee_min:int, annee_max:int):
        """
        Permet de définir la période des travaux du projet

        Args:
            annee_min (int): Année minimum des travaux du projet
            annee_max (int): Année maximum des travaux du projet
        """
        if annee_min: self._annee_min = int(annee_min)
        else: self._annee_min = None
        if annee_max: self._annee_max = int(annee_max)
        else: self._annee_max = None

    def set_annee_tr_from_table(self, t_annee_tr:pd.DataFrame):
        annee = [info_projet[C_ANNEE_TR] for i, info_projet in t_annee_tr.iterrows()]
        if annee == []: return self.set_annee_tr(None, None)
        else: self.set_annee_tr(min(annee), max(annee))
            
    def set_axe(self, axe:Union[Axe, str]):
        """
        Permet de définir l'axe de programmation du projet

        Args:
            axe (Axe): L'axe de programmation du projet
        """
        if axe: self._axe = Axe(axe)
        else: self._axe = None

    def set_composante_tr(self, composante:str):
        """
        Permet de définir la composante travaux du projet

        Args:
            composante (str): La composante travaux du projet
        """
        self._composante_tr = composante

    def set_intervention_principal(self, intervention:str):
        """
        Permet de définir le type d'intervention principale du projet

        Args:
            intervention (str): Le type d'intervention du projet
        """
        self._intervention = intervention

    def set_categorie_intervention(self, categorie_intervention:str):
        """
        Permet de définir la catégorie du projet

        Args:
            categorie_intervention (str): Catégorie d'intervation du projet
        """
        self._categorie_intervention = categorie_intervention
    
    def set_objet_intervention_1(self, objet_intervention:str):
        """
        Permet de définir l'objet 1 de l'intervention du projet

        Args:
            objet_intervention (str): objet 1 de l'intervention du projet
        """
        self._objet_intervention_1 = objet_intervention
    
    def set_objet_intervention_2(self, objet_intervention:str):
        """
        Permet de définir l'objet 2 de l'intervention du projet

        Args:
            objet_intervention (str): objet 2 de l'intervention du projet
        """
        self._objet_intervention_2 = objet_intervention

    def set_priorite_dgt(self, priorite_dgt:str):
        """
        Permet de définir la priorité DGT du projet

        Args:
            priorite_dgt (str): Priorité DGT du projet
        """
        self._priorite_dgt = str(priorite_dgt) if priorite_dgt else None

    def set_etat_comps_actvt(self, etat_comps_actvt:str):
        """
        Permet de définir l'état de la composante activité du projet

        Args:
            etat_comps_actvt (str): État de la composante activité du projet
        """
        self._etat_comps_actvt = etat_comps_actvt

    def set_caracteristique_projet_1(self, caracteristique:str):
        """
        Permet de définir la caractéristique projet 1 du projet

        Args:
            caracteristique (str): Caractéristique projet 1 du projet
        """
        self._caracteristique_projet_1 = caracteristique

    def set_caracteristique_projet_2(self, caracteristique:str):
        """
        Permet de définir la caractéristique projet 2 du projet

        Args:
            caracteristique (str): Caractéristique projet 2 du projet
        """
        self._caracteristique_projet_2 = caracteristique

    def set_longueur_itineraire(self, longueur_itineraire:str):
        """
        Permet de définir la longueur du projet

        Args:
            longueur_itineraire (str): Longueur du projet
        """
        try: self._longueur_itineraire = float(longueur_itineraire.replace(",", ".")) if longueur_itineraire else None
        except: self._longueur_itineraire = None

    def set_descriptions_infrs(self, descriptions_infrs:str):
        """
        Permet de définir la description des infrastructures du projet

        Args:
            descriptions_infrs (str): Description des infrastructures du projet
        """
        self._descriptions_infrs = descriptions_infrs
    
    def set_descriptions_locls(self, descriptions_locls:str):
        """
        Permet de définir la description des localisations du projet

        Args:
            descriptions_locls (str): Description des localisations du projet
        """
        self._descriptions_locls = descriptions_locls

    def set_localisation(self, loc:dict[int, LocalisationProjet]):
        """
        Permet de définir le dictionaire du dictionnaire
        Args:
            loc (dict[int, LocalisationProjet]): Dictionnaire des localisations du projet
        """
        self._localisation = loc

    def set_localisation_from_table(self, t_loc_carto:pd.DataFrame):
        locs = {}
        for i, loc in t_loc_carto.iterrows():
            loc_projet = LocalisationProjet.from_pps_access(loc)
            locs[loc_projet.id()] = loc_projet
            
        self.set_localisation(locs)

    def set_pc(self, dict_pc:dict[int, PC]):
        """
        Permet de définir les points de contrôle du projet

        Args:
            dict_pc (dict[int, PC]): Le dictionnaire qui contient les différents PC du projet
        """
        self.dict_pc = dict_pc

    def set_montant_tr(self, dict_montant:dict[str, str]):
        """
        Permet de définir les montants en travaux du projet

        Args:
            dict_montant (dict[str, str]): Le dictionnaire qui contient les montants travaux du projet
        """
        self.dict_montant = dict_montant
    
    def set_pc_from_table(self, t_pc:pd.DataFrame):
        pc = {}
        for i, serie_proj in t_pc.iterrows():
            pc[1] = PC1.from_pps_access(serie_proj)
            pc[3] = PC3.from_pps_access(serie_proj)
            pc[5] = PC5.from_pps_access(serie_proj)
            pc[6] = PC6.from_pps_access(serie_proj)
            pc[7] = PC7.from_pps_access(serie_proj)
        self.set_pc(pc)

    def set_montant_tr_from_table(self, t_montant_tr:pd.DataFrame):
        dict_montant = {}
        for i, serie_proj in t_montant_tr.iterrows():
            annee_ref = int(serie_proj[C_VAL_ANNEE])
            dict_montant["Ant"] = serie_proj["MNT_ANT"]
            dict_montant[str(annee_ref)] = serie_proj["MNT_AN1"]
            dict_montant[str(annee_ref+1)] = serie_proj["MNT_AN2"]
            dict_montant[str(annee_ref+2)] = serie_proj["MNT_AN3"]
            dict_montant[str(annee_ref+3)] = serie_proj["MNT_AN4"]
            dict_montant[str(annee_ref+4)] = serie_proj["MNT_AN5"]
            dict_montant[str(annee_ref+5)] = serie_proj["MNT_AN6"]
            dict_montant[str(annee_ref+6)] = serie_proj["MNT_AN7"]
            dict_montant["Ult"] = serie_proj["MNT_ULT"]
        self.set_montant_tr(dict_montant)

    def set_montant_programmer_from_table(self, t_montant_progr:pd.DataFrame):
        self.t_montant_progr = t_montant_progr

    def dossier_gid_pcr(self):
        content_server = ContentServer()
        content_server.start_session()
        
        annee = self.id().list_sections()[1]
        if int(annee) > 70: annee = f"19{annee}"
        else: annee = f"20{annee}"
        
        parent_url = "https://gid.mtq.min.intra/otcs/llisapi.dll?func=ll&objId=170696591&objAction=browse&viewType=1"
        new_parent = content_server.get_folder_url(parent_url, annee)
        return content_server.get_folder_url(new_parent, str(self.id()))

    def dossier_gid_pc7(self):
        content_server = ContentServer()
        content_server.start_session()
        
        annee = self.id().list_sections()[1]
        if int(annee) > 70: annee = f"19{annee}"
        else: annee = f"20{annee}"

        dossier_1 = "D - CONSTRUCTION ET SURVEILLANCE"
        dossier_2 = "D905"
        
        parent_url = "https://gid.mtq.min.intra/otcs/llisapi.dll?func=ll&objId=170696591&objAction=browse&viewType=1"
        new_parent = content_server.get_folder_url(parent_url, annee)
        
        dossier_projet = content_server.get_folder_url(new_parent, str(self.id()))
        dossier_1 = content_server.get_folder_url(dossier_projet, dossier_1)
        return content_server.get_folder_url(dossier_1, dossier_2)

    def open_gid_pcr(self):
        dossier_projet = self.dossier_gid_pcr()
        if dossier_projet:
            webbrowser.open(dossier_projet)
            return True
        return False

    def open_gid_pc7(self):    
        dossier_2 = self.dossier_gid_pc7()
        if dossier_2:
            webbrowser.open(dossier_2)
            return True
        return False

    def open_num_dossier(self):
        """ Permet d'ouvrir le dossier dans le server P: """
        num_dossiers = self.get_numero_dossier_paths()
        if len(num_dossiers) == 0: return
        path_to_open = list(num_dossiers.values())[0]
        if len(num_dossiers) != 1: path_to_open = os.path.dirname(path_to_open)

        os.startfile(path_to_open)