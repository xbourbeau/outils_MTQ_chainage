# -*- coding: utf-8 -*-
from qgis.core import QgsField, QgsVectorLayer, QgsProject
from qgis.PyQt.QtCore import QMetaType

from .PluginParametres import PluginParametres
from ..mtq.fnt import validateLayer

class PluginTemporaryLayer:
    
    def __init__(self) -> None:
        pass

    @staticmethod
    def getLayerEcusson(crs_authid):
        """
        Permet de créer ou retourner la couche temporaire pour les écussons

        Args:
            canvas (QgsMapCanvas): La référence de la carte
            crs_authid (str): L'authid de la projection de la couche ex: "EPSG:3798"

        Returns (QgsVectorLayer): Couche temporaire pour les écussons
        """
        params = PluginParametres()
        layer_name = params.getValue("layer_ecusson_name")
        field_route = params.getValue("layer_ecusson_field_route")
        field_class = params.getValue("layer_ecusson_field_classe")
        
        # Rétourner la couche existante si elle est dans le projet
        layer = validateLayer(layer_name, fields_name=[field_route], geom_type=0, crs_authid=crs_authid)
        if layer: return layer

        # Create layer
        layer = QgsVectorLayer(f"point?crs={crs_authid}", params.getValue("layer_ecusson_name"), "memory")
        
        # Add fields
        if field_route == '': field_route = "num_route"
        if field_class == field_route or field_class == '': field_class = "Classification"
        
        layer.dataProvider().addAttributes([
            QgsField(field_route, QMetaType.Type.QString),
            QgsField(field_class, QMetaType.Type.QString)])
        layer.updateFields()

        map_layer = QgsProject.instance().addMapLayer(layer)
        map_layer.loadNamedStyle(params.getValue("layer_ecusson_style"))
        return map_layer
    
    @staticmethod
    def createLayerChainage(crs_authid):
        """
        Permet de creer une couche temporaire pour ajouter les points de recheche des chainages

        Args:
            canvas (QgsMapCanvas): La référence de la carte
            crs_authid (str): L'authid de la projection de la couche ex: "EPSG:3798"

        Returns (QgsVectorLayer): Couche temporaire résulante
        """
        params = PluginParametres()
        layer_name = params.getValue("layer_recherche_chainage_name")
        field_rtss = params.getValue("layer_chainage_field_rtss")
        field_chainage = params.getValue("layer_chainage_field_chainage")
        field_chainage_formater = params.getValue("layer_chainage_field_chainage_formater")

        # Rétourner la couche existante si elle est dans le projet
        layer = validateLayer(layer_name, fields_name=[field_rtss, field_chainage, field_chainage_formater], geom_type=0, crs_authid=crs_authid)
        if layer: return layer

        # Create layer
        layer = QgsVectorLayer(f"point?crs={crs_authid}", layer_name, "memory")
        layer.dataProvider().addAttributes([
            QgsField(field_rtss, QMetaType.Type.QString),
            QgsField(field_chainage, QMetaType.Type.Int),
            QgsField(field_chainage_formater, QMetaType.Type.QString)])
        layer.updateFields()

        map_layer = QgsProject.instance().addMapLayer(layer)
        map_layer.loadNamedStyle(params.getValue("layer_chainage_style"))
        return map_layer