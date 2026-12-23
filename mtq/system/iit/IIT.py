# -*- coding: utf-8 -*-
import os
import inspect
import shutil
from datetime import datetime
from typing import Union
from ...region.Province import Province

from qgis.core import (QgsVectorFileWriter, QgsFields, QgsField, QgsFeature, QgsRectangle,
                       QgsGeometry, QgsCoordinateReferenceSystem, QgsVectorLayerUtils,
                       QgsCoordinateTransformContext, NULL, QgsVectorLayer)
from qgis.PyQt.QtCore import QVariant

from ...functions.reprojections import reprojectGeometry

from ...geomapping.RTSS import RTSS
from .ElementIIT import ElementIIT
from .Types import TypeMethodeReleve, TypePrecision, TypeTransaction, TypeElement
from .Global import EnumTypeIIT
from .element.Bordure import Bordure
from .element.Ilot import Ilot
from .element.TerrePlein import TerrePlein
from .element.Trottoir import Trottoir
from .element.DispositifRetenue import DispositifRetenue
from .element.EspaceVert import EspaceVert
from .element.divers.MurSoutenement import MurSoutenement
from .element.divers.Rocher import Rocher
from .element.divers.ElementDivers import TypeElementDivers


class IIT:

    ID_IIT_NAME = {
        TypeElement.BORD: "IDE_BORDR",
        TypeElement.DISP: "IDE_DISPS_RETN",
        TypeElement.COND: "IDE_DRANG_CONDU",
        TypeElement.TROT: "IDE_TROTR",
        TypeElement.TERR: "IDE_TERRE_PLEIN",
        TypeElement.ILOT: "IDE_ILOT",
        TypeElement.VERT: "IDE_ESPC_VERT",
        TypeElement.ELEM: "IDE_ELEMN_DIVRS",
        TypeElement.LONG: "IDE_SEGMN_MARQ_CHAS",
    }

    def __init__(self):
        # Séparateur utiliser par les fichiers textes 
        self.separateur = ";"
        # Offest use for creating new ids
        self.offset_id = 100
    
    def help(self): os.startfile("https://gid.mtq.min.intra/otcs/llisapi.dll/open/484189651")
    
    def create_chargement(self,
                     liste_element_iit:list[ElementIIT],
                     output_path:str,
                     methode_releve:str=TypeMethodeReleve.IMAGE_VERTICAL,
                     precision:str=TypePrecision.NIVEAU_1,
                     file_metadata:str="metadata",
                     file_description:str="description",
                     file_localisation:str="localisation"
                     ):
        """
        Créer les fichiers de chargement IIT pour une liste d'éléments d'inventaire.

        Args:
            liste_element_iit (list[ElementInventaire]): La liste des éléments d'inventaire à ajouter
            output_path (str): Le repertoire de sortie pour les fichiers de chargement
            methode_releve (str, optional): La méthode de relevé. Defaults to LIDAR_MOBILE.
            precision (str, optional): La précision. Defaults to NIVEAU_1.
            file_metadata (str, optional): Le nom du fichier des metadonnée. Defaults to metadata.
            file_description (str, optional): Le nom du fichier de description. Defaults to description.
            file_localisation (str, optional): Le nom du fichier des localisations. Defaults to localisation.
        """
        # Vérifier si la liste des éléments d'inventaire est vide
        if liste_element_iit is None or len(liste_element_iit) == 0:
            raise ValueError("La liste des éléments d'inventaire est vide.")
        
        # Définir le nom du répertoire pour les fichiers de chargement
        folder = os.path.dirname(output_path)
        # Vérifier si le répertoire de sortie existe
        if not os.path.exists(folder): raise FileNotFoundError(f"Le répertoire {folder} n'existe pas.")
        # Vérifier si le répertoire de sortie à créer existe
        if os.path.exists(output_path): raise FileExistsError(f"Le répertoire {output_path} existe déjà.")
        # Créer le répertoire de sortie
        os.makedirs(output_path)
        
        try:
            # Créer le fichier de métadonnée
            self.write_metadata(os.path.join(output_path, f"{file_metadata.split('.')[0]}.txt"), methode_releve, precision)
            # Créer le fichier de description
            self.write_description(liste_element_iit, os.path.join(output_path, f"{file_description.split('.')[0]}.txt"))
            # Créer le fichier de localisation
            self.write_localisation(liste_element_iit, os.path.join(output_path, file_localisation))
        except Exception as e:
            # Supprimer le répertoire de sortie
            shutil.rmtree(output_path)
            # Retourner l'erreur
            raise e
        
        return True

    def write_metadata(self, output_file:str, methode_releve:TypeMethodeReleve, precision:TypePrecision):
        """
        Écrire le fichier de métadonnée de relevé dans un fichier texte.

        Args:
            output_file (str): Le chemin du fichier de sortie
            methode_releve (str): Le code de la méthode de relevé
            precision (str): Le code de la précision
        """
        # Vérifier si le répertoire de sortie existe
        if not os.path.exists(os.path.dirname(output_file)): raise FileNotFoundError(f"Le répertoire {output_file} n'existe pas.")
        # Déterminer la méthode de relevé
        methode_releve = TypeMethodeReleve.from_value(methode_releve)
        # Déterminer la précision
        precision = TypePrecision.from_value(precision)
        
        # Écrire les informations dans le fichier
        with open(output_file, 'w') as meta:
            meta.write(methode_releve.code + self.separateur + precision.code)
        
        return True
    
    def write_description(self, liste_element_iit:list[ElementIIT], output_file:str):
        """
        Écrire le fichier de descriptions des éléments d'inventaire.

        Args:
            liste_element_iit (list[ElementInventaire]): La liste des éléments d'inventaire à écrire
            output_file (str): Le chemin du fichier de sortie
            code_transaction (str): Le code de la transaction à effectuer
        """
        # Vérifier si le répertoire de sortie existe
        if not os.path.exists(os.path.dirname(output_file)): raise FileNotFoundError(f"Le répertoire {output_file} n'existe pas.")

        # Liste des lignes de description
        lines = []
        # Parcourir les éléments d'inventaire de la liste
        for i, elem in enumerate(liste_element_iit):
            # Vérifier si l'élément d'inventaire est valide
            try: elem.validate_export()
            except Exception as e: raise ValueError(f"{elem} (#{i}) est invalide. {str(e)}")

            # Créer le début de description de l'élément d'inventaire
            desc = [
                elem.element.code,
                elem.transaction.code,
                self.export_date(),
                str(self.offset_id+i) if elem.transaction == TypeTransaction.AJOUT else str(elem.id)
            ]
            # Ajouter les attributs de description spécifique de l'élément d'inventaire
            desc.extend(elem.description())
            # Ajouter la ligne de description de l'élément d'inventaire à la liste
            lines.append(self.separateur.join(desc))
        
        # Écrire les informations dans le fichier
        with open(output_file, 'w') as desc_file:
            # Écrire les lignes de description dans le fichier
            desc_file.write("\n".join(lines))
        
        return True

    def write_localisation(self, liste_element_iit:list[ElementIIT], output_folder:str):
        """
        Écrire le fichier de localisation des éléments d'inventaire.

        Args:
            liste_element_iit (list[ElementInventaire]): La liste des éléments d'inventaire à écrire
            output_file (str): Le chemin du fichier de sortie
        """
        repertoire = os.path.dirname(output_folder)
        # Vérifier si le répertoire de sortie existe
        if not os.path.exists(repertoire): raise FileNotFoundError(f"Le répertoire {repertoire} n'existe pas.")
        if os.path.exists(output_folder): raise FileExistsError(f"Le fichier {output_folder} existe déjà.")
        
        # Créer le repertoire de sortie pour les fichiers mapinfo
        os.makedirs(output_folder)

        # Create output filename
        output_file = os.path.join(output_folder, "localisation.tab")
        
        # Setup fields
        fields = QgsFields()
        fields.append(QgsField("NoObjet", QVariant.String))
        # Parcourir les éléments d'inventaire de la liste
        feats, extent = [], QgsRectangle()
        for i, elem in enumerate(liste_element_iit):
            if elem.transaction == TypeTransaction.AJOUT: elem_id = self.offset_id + i
            else: elem_id = elem.id
            feat = QgsFeature()
            feat.setGeometry(
                reprojectGeometry(
                    elem.geometry,
                    QgsCoordinateReferenceSystem("EPSG:3798"),
                    QgsCoordinateReferenceSystem("EPSG:4269")))
            extent.combineExtentWith(feat.geometry().boundingBox())
            feat.setAttributes([str(elem_id)])
            feats.append(feat)

        # Setup writer options
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "MapInfo File"
        
        xmin = extent.xMinimum() - 0.01
        ymin = extent.yMinimum() - 0.01
        xmax = extent.xMaximum() + 0.01
        ymax = extent.yMaximum() + 0.01

        bounds = f"BOUNDS={xmin:.10f},{ymin:.10f},{xmax:.10f},{ymax:.10f}"
        options.layerOptions = [bounds]

        # Create writer
        writer = QgsVectorFileWriter.create(
            output_file,
            fields,
            elem.geometry.wkbType(),
            QgsCoordinateReferenceSystem("EPSG:4269"),
            QgsCoordinateTransformContext(),
            options)
        writer.addFeatures(feats)
        # Close writer
        del writer

        # Créer un fichier IND vide avec le fichier mapinfo
        with open(os.path.join(output_folder, "localisation.IND"), 'w') as ind:
            ind.write("")

        # Create zip file
        shutil.make_archive(
            base_name=os.path.join(repertoire, "localisation"),
            format='zip',
            root_dir=output_folder)

        return True

    def create_element(self, type_element:Union[TypeElement,TypeElementDivers], geom:QgsGeometry=QgsGeometry(), **kwargs):
        type_element =  self.get_type_element(type_element)
        if type_element == TypeElement.BORD: return Bordure(**kwargs, geom=geom)
        elif type_element == TypeElement.TROT: return Trottoir(**kwargs, geom=geom)
        elif type_element == TypeElement.TERR: return TerrePlein(**kwargs, geom=geom)
        elif type_element == TypeElement.ILOT: return Ilot(**kwargs, geom=geom)
        elif type_element == TypeElement.DISP: return DispositifRetenue(**kwargs, geom=geom)
        elif type_element == TypeElement.VERT: return EspaceVert(**kwargs, geom=geom)

        elif type_element == TypeElementDivers.MUR_SOUTENEMENT: return MurSoutenement(**kwargs, geom=geom)
        elif type_element == TypeElementDivers.ROCHER: return Rocher(**kwargs, geom=geom)

        else: raise ValueError(f"L'élément {type_element} n'est pas défini dans les types d'éléments")

    def create_element_from_feat(self, type:Union[TypeElement,TypeElementDivers], feat:QgsFeature, atts:dict, **kwargs):
        dict_values = {param: None if feat[field_name] == NULL else feat[field_name] for field_name, param in atts.items()}
        return self.create_element(type, **dict_values, geom=feat.geometry(), **kwargs) 

    def create_selection_iit(self, liste_element_iit:list[ElementIIT]):
        """
        Permet de retourner la requête de selection d'élément par identifiant dans IIT

        Args:
            feats (list[ElementIIT]): Liste des ElementIIT à copier la selection dans IIT
        """
        if liste_element_iit == []: return ""
        return self.create_selection_iit_from_ids([elem.id for elem in liste_element_iit if elem.transaction != TypeTransaction.AJOUT], liste_element_iit[0].element)

    def create_selection_iit_from_ids(self, list_ids:list, type_element:TypeElement):
        """
        Permet de retourner la requête de selection d'élément par identifiant dans IIT

        Args:
            list_ids (list): Liste des identifiant à copier la selection dans IIT
            type_element (TypeElement): LE type d'élément sur laquelle faire la requete
        """
        return " OR ".join([f'[{self.ID_IIT_NAME.get(type_element)}] = {str(id)}' for id in list_ids])

    # ======================= Static methods =======================
    @staticmethod
    def export_date():
        """ Retourne la date du jour pour les fichiers de chargement """
        return datetime.today().strftime("%Y-%m-%d")

    @staticmethod
    def get_mrc_by_code(code):
        """ Permet de retourner le nom de la MRC selon le code inscrit dans IIT """
        qc = Province.fromMemory(load_mtq=False, load_admin=True)
        if len(str(code)) == 2: code = str(code) + '0'
        mrc = qc.getMRC(code)
        if mrc: return mrc.name()
        else: return None

    @staticmethod
    def get_cep_by_code(code):
        """ Permet de retourner le nom du CEP selon le code inscrit dans IIT """
        qc = Province.fromMemory(load_mtq=False, load_admin=True)
        cep = qc.getCEP(str(code))
        if cep: return cep.name()
        else: return None

    @staticmethod
    def get_type_element(type_element:Union[TypeElement,TypeElementDivers]):
        """ Perment de retourner le type d'élément IIT en considérant les éléments divers"""
        if isinstance(type_element, TypeElement): return TypeElement.from_value(type_element)
        elif isinstance(type_element, TypeElementDivers): return TypeElementDivers.from_value(type_element)

        raise ValueError(f"Aucun element trouve pour la valeur: {type_element}")

    @staticmethod
    def get_properties(element:ElementIIT):
        props = {}
        for _, member in inspect.getmembers(type(element)):
            if isinstance(member, property):
                props[member.fget.__name__] = getattr(element, member.fget.__name__)
        return props
    
    @staticmethod
    def get_element_export_values(element:ElementIIT):
        resultat = {}
        for nom, valeur in IIT.get_properties(element).items():
            # Définir comment retourner les objets de type EnumTypeIIT pour l'exportation
            if isinstance(valeur, EnumTypeIIT): resultat[nom] = valeur.code
            # Définir comment retourner les objets de type RTSS pour l'exportation
            elif isinstance(valeur, RTSS): resultat[nom] = valeur.value()
            # Définir comment retourner toute les autres valeurs pour l'exportation
            else: resultat[nom] = valeur
        # Retourner le dictionnaire résultant
        return resultat