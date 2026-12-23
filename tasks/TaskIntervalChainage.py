# -*- coding: utf-8 -*-
from typing import Dict, Union

from qgis.PyQt.QtCore import QMetaType

from qgis.core import (
    QgsTask, QgsMessageLog, Qgis, QgsField, QgsVectorLayer,
    QgsVectorLayerUtils)
from ..mtq.core import Geocodage, Chainage, RTSS, FeatRTSS

MESSAGE_CATEGORY = 'Interval de chainage'

class TaskIntervalChainage(QgsTask):

    def __init__(self, geocode:Geocodage, selected_rtss:list[RTSS], interval_chainage:Union[float, int]):
        self.geocode = geocode
        self.selected_rtss = selected_rtss
        # Set la valeur d'interval 
        if interval_chainage == int(interval_chainage): self.interval_chainage = int(interval_chainage)
        else: self.interval_chainage = interval_chainage

        # La référence pour la couche en mémoire
        self.layer_chainage = None

        # Suivi des erreurs
        self.exception = None
        super().__init__(MESSAGE_CATEGORY, QgsTask.CanCancel)

    def run(self):
        QgsMessageLog.logMessage('Started task "{}"'.format(self.description()), MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage("Information:", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Nombre de RTSS: {len(self.selected_rtss)}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - L'interval des chainages: {self.interval_chainage}", MESSAGE_CATEGORY, Qgis.Info)

        # Vérifier que la valeur d'intervalle soit valide
        if self.interval_chainage <= 0 : 
            self.exception = Exception(f"Impossible de calculer des intervalles pour une valeur de {self.interval_chainage}")
            return False
        
        QgsMessageLog.logMessage('Création de la couche...', MESSAGE_CATEGORY, Qgis.Info)

        # Créer la couche ponctuelle en mémoire
        self.layer_chainage = QgsVectorLayer(f"Point?crs={self.geocode.getCrs().authid()}", f"Chainages ({self.interval_chainage})", "memory")
        # Ajouter les champs
        self.layer_chainage.dataProvider().addAttributes([
            QgsField("RTSS", QMetaType.Type.QString),
            QgsField("Chainage", QMetaType.Type.Double),
            QgsField("Chainage_formater", QMetaType.Type.QString),
            QgsField("Angle", QMetaType.Type.Double)
        ])
        # Actualiser les champs
        self.layer_chainage.updateFields()

        QgsMessageLog.logMessage('Estimation du temps...', MESSAGE_CATEGORY, Qgis.Info)
        # Dictionnaire des RTSS et leurs chainages à créer 
        feat_rtss_chainage:Dict[FeatRTSS, list[float]] = {}
        total_count = 0
        # Parcourir toutes les RTSS
        for rtss in set(self.selected_rtss):
            feat_rtss = self.geocode.get(rtss)
            valeurs, i = [], 0
            # Créer les intervalles de chainage pour le RTSS
            while i * self.interval_chainage < feat_rtss.chainageFin().value():
                valeurs.append(i * self.interval_chainage)
                i += 1
            # Ajouter le chainage de fin du RTSS
            valeurs.append(feat_rtss.chainageFin().value())
            feat_rtss_chainage[feat_rtss] = valeurs
            total_count += i + 2

        QgsMessageLog.logMessage(f'{total_count} points de chainages à créer au total.', MESSAGE_CATEGORY, Qgis.Info)
        
        QgsMessageLog.logMessage('Création des chainages...', MESSAGE_CATEGORY, Qgis.Info)
        self.setProgress(0)
        new_feats = []
        count = 0
        try:
            for feat_rtss, list_chainage in feat_rtss_chainage.items():
                # Parcourire chaque interval du RTSS
                for chainage in list_chainage:
                    # Stop the algorithm if cancel button has been clicked
                    if self.isCanceled(): break

                    geom_point_chainage = feat_rtss.geocoderPointFromChainage(chainage)
                    angle = feat_rtss.getAngleAtChainage(chainage)
                    atts = {0: feat_rtss.value(), 1: float(chainage), 2: Chainage(chainage).valueFormater(), 3:angle}
                    
                    new_feats.append(QgsVectorLayerUtils.createFeature(self.layer_chainage, geom_point_chainage, atts))
                    
                    count += 1 
                    # Update the progress bar
                    self.setProgress((count/total_count) * 100)

            self.setProgress(100)
            QgsMessageLog.logMessage('Compiler les résultats dans la couche...', MESSAGE_CATEGORY, Qgis.Info)
            self.layer_chainage.dataProvider().addFeatures(new_feats)
            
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

    def get_layer(self): return self.layer_chainage


        
        
        
        
        
        
        
        
        
        
        
        
        