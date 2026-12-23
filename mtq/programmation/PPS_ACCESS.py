# -*- coding: utf-8 -*-
import os.path
import subprocess
from datetime import datetime
import pyodbc
import pandas as pd

from .IdProjet import IdProjet
from .Axe import Axe
from .Projet import Projet

from .reference_pps_access import (
    T_PROJET, T_LOC_CARTO, T_LOC_ROUTE, T_ANNEE_TR, T_DATE_PC, C_NUM_PROJET, C_ETAT_COMPS_TR, T_MONTANT_SUIVI,
    C_NOM_CONTB_ACTVT_PROJT, T_LOC_TRAT, R_ANNEE_PROG, T_MONTANT_PROGR
)

class PPS_ACCESS:
    
    # Options de base de données
    database_options = ["Planifier", "Suivre"]

    def __init__(self, database="Suivre"):
        """
        Initialiser la BD PPS-ACCESS.

        Args:
            database (str, optional): La base de donnée à utiliser par défault (Planifier|Suivre). Defaults to Suivre. 
        """
        self.default_dir = "//mtq/min/Donnees/PPS-ACCESS/PROD/DT90"
        # Vérifier si l'utilisateur à les accès au répertoire de PPS-ACCESS
        self._is_valide = os.path.exists(self.default_dir)
        # Vérifier si la database est disponible en mode local seuelment
        self._local_database_valid = os.path.exists(self.database_path(database))

        # Définir la base de donnée par défault à PPS-ACCESS Suivi
        self.set_default_database(database)

    def annee_ref_prog(self, database=None):
        """ Permet de retourner l'année de référence de la programmation """
        # Définir la database à utiliser
        if database is None: database = self.default_database()
        # Lire la table de l'année de référence de la programmation
        data = self.read(f"SELECT * FROM {R_ANNEE_PROG}", database=database)
        # Retourner l'année de référence de la programmation
        return int(data.iloc[0].iloc[0])

    def create_where_clause(self, list_of_projects:list[IdProjet, Projet]=[], where:str="", join="AND", field_num_projet=C_NUM_PROJET):
        """
        Permet de retourner la une clause where pour une liste de projet et des clauses suplémentaire

        Args:
            list_of_projects (list[IdProjet, Projet], optional): Définir une liste de projet a utiliser pour la requete
            where (str, optional): La clause "where" de la requete SQL à utiliser. Defaults to aucune.
            join (str, optional): Opérateur à utiliser pour combinier les 2 expressions. Defaults to "AND"
            field_num_projet (str): Le nom du champ avec les numéro de projet Defaults to Global Variable
        """
        where_clause = []
        # Ajouter une clause pour filtrer les projets
        if list_of_projects: where_clause.append(f"""{field_num_projet} IN ('{"','".join([str(IdProjet(str(i))) for i in list_of_projects])}')""")
        # Ajouter la clause suplémentaire
        if where: where_clause.append(f" {where}")
        # Retourner les 2 clauses joint
        return f" {join} ".join(where_clause)

    def database_suivre(self):
        return os.path.realpath(os.path.join(self.folder(), "PPS-ACCESS_SUIVRE.accdb"))
    
    def database_planifier(self):
        return os.path.realpath(os.path.join(self.folder(), "PPS-ACCESS_PLANIFIER.accdb"))

    def database_path(self, database:str=None):
        """ 
        Permet de retourner le chemin de la BD par défautl
        
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        if database is None: database = self.default_database()
        # Retrouner le chemin de la BD choisi
        if database == "Suivre": return self.database_suivre()
        else: return self.database_planifier()

    def default_database(self): return self._default_database

    def folder(self):
        """ Permet de retrouner le dossier de BD PPS-ACCESS """
        return os.path.join(os.environ["USERPROFILE"], "Documents/PPS-ACCESS")

    def get_list_projet(self, sql:str, database=None):
        data = self.read(sql, database=database)
        liste_project = [IdProjet(info[C_NUM_PROJET]) for i, info in data.iterrows()]

        return liste_project

    def get_list_projet_par_annee_tr(self, annee_min=None, annee_max=None, database=None):
        liste_project, where_clauses = [], []

        if annee_min or annee_max:
            where_clause = []
            if annee_min: where_clause.append(f"CInt(STR_AN) >= {annee_min}")
            if annee_max: where_clause.append(f"CInt(STR_AN) <= {annee_max}")
            where_clauses.append(f"({' AND '.join(where_clause)})")

        where_clause = self.create_where_clause(list_of_projects=liste_project, where=" AND ".join(where_clauses))
        
        sql = f"SELECT * FROM {T_ANNEE_TR}"
        if where_clause: sql += f" WHERE {where_clause}"

        return self.get_list_projet(sql, database=database)

    def get_all_projects(self, localisation=False, annee_tr=False, pc=False, montant=False, montant_programmer=False, database=None):
        sql = f"SELECT {C_NUM_PROJET} FROM {T_PROJET}"
        data = self.read(sql, database=database)
        list_of_projets = [serie.get(C_NUM_PROJET) for i, serie in data.iterrows()]

        return self.get_projects(list_of_projets, localisation=localisation, annee_tr=annee_tr, pc=pc, montant=montant, montant_programmer=montant_programmer, database=database)

    def get_project(self,
                    num_projet:IdProjet,
                    localisation=False,
                    annee_tr=False,
                    pc=False,
                    montant=False,
                    montant_programmer=False,
                    database=None):
        """
        Permet de retourner les informations pour un projet spécifique

        Args:
            num_projet (IdProjet): le numéro du projet PPS 
            geom (bool): Calculer leur géometrie ou pas. Défaults to False
            annee_tr(bool): Calculer leur années en travaux. Défaults to False
            pc(bool): Calculer leur point de controle. Défaults to False
            montant(bool): Calculer les montants en travaux. Défaults to False
            montant_programmer(bool): Calculer les montants programmés. Défaults to False
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        projets = self.get_projects([num_projet], localisation=localisation, annee_tr=annee_tr, pc=pc, montant=montant, database=database)
        return projets.get(num_projet, None)

    def get_projects(self,
                    num_projets:list[IdProjet],
                    localisation=False,
                    annee_tr=False,
                    pc=False,
                    montant=False,
                    montant_programmer=False,
                    database=None):
        """
        Permet de retourner les informations à partir d'une liste de projet et d'une condition suplémentaire

        Args:
            num_projet (list[IdProjet]): la liste des numéros de projet PPS 
            localisation (bool): Calculer leur localisation. Défaults to False
            annee_tr(bool): Calculer leur années en travaux. Défaults to False
            pc(bool): Calculer leur point de controle. Défaults to False
            montant(bool): Calculer les montants en travaux. Défaults to False
            montant_programmer(bool): Calculer les montants programmés. Défaults to False
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        num_projets = [str(IdProjet(i)) for i in num_projets]        
        # Lire la BD et retourner le Pandas DataFrame
        data = self.read_fiche_projet(list_of_projects=num_projets, database=database)
        # Créer un dictionnaire des projets
        projets = {IdProjet(serie.get(C_NUM_PROJET)): Projet.from_fiche_projet(serie) for i, serie in data.iterrows()}
        
        # Lire la table des localisations si besoin
        if localisation: data_loc = self.read_localisation_carto(list(projets.keys()), database=database)
        # Lire la table des années de travaux si besoin
        if annee_tr: data_annee = self.read_annee_tr(list(projets.keys()), database=database)
        # Lire la table des PC si besoin
        if pc: data_pc = self.read_date_pc(list(projets.keys()), database=database)
        # Lire la table des montant suivi si besoin
        if montant: data_montant = self.read_montant_tr(list(projets.keys()), database=database)
        # Lire la table des montant programmer si besoin
        if montant_programmer: data_montant_prog = self.read_montant_programmer(list(projets.keys()), database=database)
        
        # Parcourir les projets
        for p in projets.values():
            # Définir la localisation du projet si besoin 
            if localisation: p.set_localisation_from_table(data_loc[data_loc[C_NUM_PROJET] == p.numero_projet()])
            # Définir les années en travaux du projet si besoin 
            if annee_tr: p.set_annee_tr_from_table(data_annee[data_annee[C_NUM_PROJET] == p.numero_projet()])
            # Définir les dates de points de controle du projet si besoin 
            if pc: p.set_pc_from_table(data_pc[data_pc[C_NUM_PROJET] == p.numero_projet()])
            # Définir les montants travaux du projet si besoin 
            if montant: p.set_montant_tr_from_table(data_montant[data_montant[C_NUM_PROJET] == p.numero_projet()])
            # Définir les montants programmés du projet si besoin 
            if montant_programmer: p.set_montant_programmer_from_table(data_montant_prog[data_montant_prog[C_NUM_PROJET] == p.numero_projet()])

        return projets

    def is_valide(self):
        """ Permet de vérifier si l'utilisateur à accès au répértoire de mise à jour PPS """
        return self._is_valide

    def is_local_avalible(self):
        """ Permet de vérifier si l'utilisateur une copie local du répértoire. """
        return self._local_database_valid
    
    def last_update_suivre(self, as_text=False):
        """ Permet de retourner la date de la dernière mise à jour de la BD suivi de la programmation """
        return self.last_update(database="Suivre", as_text=as_text)
    
    def last_update_planifier(self, as_text=False):
        """ Permet de retourner la date de la dernière mise à jour de la BD suivi de la programmation """
        return self.last_update(database="Planifier", as_text=as_text)

    def last_update(self, database:str=None, as_text=False, format_text="%Y-%m-%d %H:%M:%S"):
        """ 
        Permet de retourner la date de la dernière mise à jour de la BD ACCESS.

        Args:
            database (str, optional): La base de donnée à utiliser par défault (Planifier|Suivre).
            as_text (bool): Retrouner la date sous forme de text. Default to False
            format_text: Le format de la date à utiliser pour le retoure text. Default to "%Y-%m-%d %H:%M:%S" (2026-03-19 07:51:52)
        """
        if database is None: database = self.default_database()
        # Définir le chemin de la BD
        if database == "Suivre": file_path = os.path.join(self.folder(), "0_MAJ_locale\FilesVersion_SUIVRE.ini")
        else: file_path = os.path.join(self.folder(), "0_MAJ_locale\FilesVersion_PLANIFIER.ini")
        # Lire la date de dernière mise à jour
        with open(file_path, "r", encoding="utf-8") as f:
            last_update = datetime.strptime(f.read().strip(), "%Y-%m-%d %H:%M:%S")
        # Retrourner la date en text formater ou en datetime
        if as_text: return last_update.strftime(format_text)
        else: return last_update

    def read(self, sql:str, database:str=None):
        """
        Permet de lire la BD PPS ACCESS et retourner l'info sous forme de DataFrame

        Args:
            sql (str): La commande SQL à utiliser pour lire la BD
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database

        Returns (DataFrame): Le résultat de la requete
        """
        database_path = self.database_path(database=database)

        if not self.is_local_avalible():
            raise FileNotFoundError("Base de données PPS-ACCESS introuvable.")

        conn_str = (
            r"Driver={Microsoft Access Driver (*.mdb, *.accdb)};"
            f"DBQ={database_path};"
        )

        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        cursor.execute(sql)

        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

        df = pd.DataFrame.from_records(rows, columns=columns)

        cursor.close()
        conn.close()

        return df

    def read_table(self, table:str, list_of_projects:list[IdProjet, Projet]=[], where:str="", database:str=None):
        """
        Permet de retourner le contenu d'une table de PPS Access avec des options de filtre

        Args:
            table (str): le nom de la table à lire dans la BD
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            where (str, optional): :La clause "where" de la requete SQL à utiliser. Defaults to aucune.
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        # SQL de la requete 
        sql = f"SELECT * FROM {table}"
        where_clause = self.create_where_clause(list_of_projects=list_of_projects, where=where)
        
        if where_clause: sql += f" WHERE {where_clause}"
        return self.read(sql, database=database)

    def read_fiche_projet(self, list_of_projects:list[IdProjet, Projet]=[], where:str="", database:str=None):
        """
        Permet de retourner la table des fiches de projet de PPS Access

        Args:
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            where (str, optional): :La clause "where" de la requete SQL à utiliser. Defaults to aucune.
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        return self.read_table(table=T_PROJET, list_of_projects=list_of_projects, where=where, database=database)

    def read_localisation_carto(self, list_of_projects:list[IdProjet, Projet]=[], where:str="", database:str=None):
        """
        Permet de retourner la table des fiches de projet de PPS Access

        Args:
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            where (str, optional): :La clause "where" de la requete SQL à utiliser. Defaults to aucune.
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        # SQL de la requete 
        sql = f"""
        SELECT loc_carto.*, trat.TAU_TRAT_AN_00, trat.TAU_TRAT_AN_01, trat.TAU_TRAT_AN_02, trat.TAU_TRAT_AN_03, trat.TAU_TRAT_AN_04, trat.TAU_TRAT_AN_05, trat.TAU_TRAT_AN_ULTR
        FROM (
            SELECT carto.*, loc.IDE_DRANG_CONDU, loc.NUM_REFRN_PONC
            FROM {T_LOC_CARTO} AS carto 
            INNER JOIN {T_LOC_ROUTE} AS loc ON carto.IDE_LOCLS_ROUTR_PROJT = loc.IDE_LOCLS_ROUTR_PROJT) AS loc_carto
        INNER JOIN {T_LOC_TRAT} AS trat ON loc_carto.IDE_LOCLS_ROUTR_PROJT = trat.IDE_LOCLS_ROUTR_PROJT
        """
        where_clause = self.create_where_clause(list_of_projects=list_of_projects, where=where, field_num_projet=f"loc_carto.{C_NUM_PROJET}")
        
        if where_clause: sql += f" WHERE {where_clause}"
        return self.read(sql, database=database)
    
    def read_annee_tr(self, list_of_projects:list[IdProjet, Projet]=[], where:str="", database:str=None):
        """
        Permet de retourner la table des montants programmer en travaux par années de PPS Access

        Args:
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            where (str, optional): :La clause "where" de la requete SQL à utiliser. Defaults to aucune.
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        return self.read_table(table=T_ANNEE_TR, list_of_projects=list_of_projects, where=where, database=database)

    def read_date_pc(self, list_of_projects:list[IdProjet, Projet]=[], where:str="", database:str=None):
        """
        Permet de retourner la table des dates de point de controle des projets de PPS Access

        Args:
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            where (str, optional): :La clause "where" de la requete SQL à utiliser. Defaults to aucune.
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        return self.read_table(table=T_DATE_PC, list_of_projects=list_of_projects, where=where, database=database)

    def read_montant_tr(self, list_of_projects:list[IdProjet, Projet]=[], database:str=None):
        """
        Permet de retourner la table des suivi de montant travaux des projets de PPS Access

        Args:
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        where = f"{C_NOM_CONTB_ACTVT_PROJT} = 'Travaux'"
        return self.read_table(table=T_MONTANT_SUIVI, list_of_projects=list_of_projects, where=where, database=database)
    
    def read_montant_programmer(self, list_of_projects:list[IdProjet, Projet]=[], database:str=None):
        """
        Permet de retourner la table des montants programmés des projets de PPS Access

        Args:
            list_of_projects (list[IdProjet, Projet]): Définir une liste de projet a utiliser pour la requete
            database (str): La database par défault à utiliser (Planifier|Suivre). Defaults to _default_database
        """
        return self.read_table(table=T_MONTANT_PROGR, list_of_projects=list_of_projects, database=database)

    def set_default_database(self, database:str):
        """
        Permet de définir la database par défault à utiliser.

        Args:
            database (str): La database par défault à utiliser (Planifier|Suivre)
        """
        # Vérifier si la database est dans les options
        if database not in self.database_options: raise ValueError("Database not in options")
        # Définir la database par défault
        if database == "Planifier": self._default_database = "Planifier"
        else: self._default_database = "Suivre"

        return self._default_database

    def update(self, database:str=None):
        """
        Permet de lancer les mise à jour des BD si nécéssaire.

        Args:
            database (str): La database à utiliser (Planifier|Suivre). Défaults to Objet _default_database
        """
        if not self.is_valide():
            raise ConnectionError("Impossible d'acceder au repertoire. Vous devez demander les autorisations pour PPS-ACCESS")

        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        if database is None: database = self.default_database()
        
        if database == "Suivre": bat_file = os.path.realpath(os.path.join(self.default_dir, "PPS-ACCESS_SUIVRE_MAJ.bat"))
        else: bat_file = os.path.realpath(os.path.join(self.default_dir, "PPS-ACCESS_PLANIFIER_MAJ.bat"))

        subprocess.run(bat_file, startupinfo=startupinfo)



