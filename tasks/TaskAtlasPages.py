# -*- coding: utf-8 -*-
from qgis.core import (QgsTask, QgsMessageLog, Qgis)
from ..mtq.core import Geocodage, LineRTSS

MESSAGE_CATEGORY = 'Atlas pages'

class TaskAtlasPages(QgsTask):

    def __init__(self, geocode:Geocodage, list_line_rtss:list[LineRTSS], width, height, overlap, start_offset, vertical_margin):
        self.geocode = geocode
        self.list_line_rtss = list_line_rtss
        self.width = width
        self.height = height
        self.overlap = overlap
        self.start_offset = start_offset
        self.vertical_margin = vertical_margin

        # La référence pour la couche en mémoire
        self.layer_atlas = None

        # Suivi des erreurs
        self.exception = None
        super().__init__(MESSAGE_CATEGORY, QgsTask.CanCancel)

    def run(self):
        QgsMessageLog.logMessage('Started task "{}"'.format(self.description()), MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage("Information:", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Nombre de RTSS: {len(self.list_line_rtss)}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - La largeur des pages: {self.width}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - La hauteur des pages: {self.height}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Le pourcentage d'overlap entre 2 pages: {self.overlap}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Le pourcentage de la longeurs du premier polygone qui est décaler pour couvrir le début: {self.start_offset}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Le pourcentage de la hauteur des marges verticales que le RTSS ne doit pas dépasser: {self.vertical_margin}", MESSAGE_CATEGORY, Qgis.Info)
        
        QgsMessageLog.logMessage("Création des pages de l'atlas...", MESSAGE_CATEGORY, Qgis.Info)
        self.setProgress(0)
        try:
            # Création des géométries des pages d'atlas
            self.layer_atlas = self.geocode.getAtlasLayer(
                list_locs=self.list_line_rtss,
                width=self.width,
                height=self.height,
                overlap=self.overlap,
                start_offset=self.start_offset,
                vertical_margin=self.vertical_margin)
        except Exception as error:
            self.exception = error
            return False
        
        return True

    def finished(self, result):
        if result: QgsMessageLog.logMessage('"{name}" completed\n'.format(name=self.description()), MESSAGE_CATEGORY, Qgis.Success)
        else:
            if self.exception is None:
                QgsMessageLog.logMessage( '"{name}" not successful but without exception (probably the task was manually canceled by the user)'.format(name=self.description()),
                    MESSAGE_CATEGORY, Qgis.Warning)
            else:
                QgsMessageLog.logMessage( '"{name}" Exception: {exception}'.format(name=self.description(), exception=self.exception), MESSAGE_CATEGORY, Qgis.Critical)
                raise self.exception

    def cancel(self):
        QgsMessageLog.logMessage('"{name}" was canceled'.format(name=self.description()), MESSAGE_CATEGORY, Qgis.Info)
        super().cancel()

    def get_layer(self): return self.layer_atlas


        
        
        
        
        
        
        
        
        
        
        
        
        