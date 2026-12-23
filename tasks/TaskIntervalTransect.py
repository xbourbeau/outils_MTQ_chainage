# -*- coding: utf-8 -*-
from typing import Dict, Union

from qgis.PyQt.QtCore import QMetaType

from qgis.core import (
    QgsTask, QgsMessageLog, Qgis, QgsField, QgsVectorLayer,
    QgsVectorLayerUtils)
from ..mtq.core import Geocodage, Chainage, RTSS, FeatRTSS

MESSAGE_CATEGORY = 'Interval de transect'

class TaskIntervalTransect(QgsTask):

    def __init__(
            self,
            geocode:Geocodage,
            selected_rtss:list[RTSS],
            interval_chainage:Union[float, int],
            distance_droite:float,
            distance_gauche:float,
            droite_vers_gauche:bool=True):
        self.geocode = geocode
        self.selected_rtss = selected_rtss
        # Set la valeur d'interval 
        if interval_chainage == int(interval_chainage): self.interval_chainage = int(interval_chainage)
        else: self.interval_chainage = interval_chainage

        self.distance_droite = distance_droite
        self.distance_gauche = distance_gauche
        self.droite_vers_gauche = droite_vers_gauche

        # La référence pour la couche en mémoire
        self.layer_transect = None

        # Suivi des erreurs
        self.exception = None
        super().__init__(MESSAGE_CATEGORY, QgsTask.CanCancel)

    def run(self):
        QgsMessageLog.logMessage('Started task "{}"'.format(self.description()), MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage("Information:", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Nombre de RTSS: {len(self.selected_rtss)}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - L'interval des transect: {self.interval_chainage}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Distance à droite: {self.distance_droite}", MESSAGE_CATEGORY, Qgis.Info)
        QgsMessageLog.logMessage(f"   - Distance à gauche: {self.distance_gauche}", MESSAGE_CATEGORY, Qgis.Info)
        if self.droite_vers_gauche: QgsMessageLog.logMessage(f"   - Direction de droite vers la gauche", MESSAGE_CATEGORY, Qgis.Info)
        else: QgsMessageLog.logMessage(f"   - Direction de gauche vers la droite", MESSAGE_CATEGORY, Qgis.Info)

        # Vérifier que la valeur d'intervalle soit valide
        if self.interval_chainage <= 0 : 
            self.exception = Exception(f"Impossible de calculer des intervalles pour une valeur de {self.interval_chainage}")
            return False

        # Vérifier que les distances soit valide
        if self.distance_droite < 0 or self.distance_gauche < 0: 
            self.exception = Exception(f"Les distances doit être plus grande ou égale à zéro.")
            return False

        # Vérifier que les distances soit valide
        if self.distance_droite == 0 and self.distance_gauche == 0: 
            self.exception = Exception(f"Les deux distances ne peuvent pas être plus égale à zéro.")
            return False
        
        QgsMessageLog.logMessage('Création de la couche...', MESSAGE_CATEGORY, Qgis.Info)

        # Créer la couche ponctuelle en mémoire
        self.layer_transect = QgsVectorLayer(f"Linestring?crs={self.geocode.getCrs().authid()}", f"Transects ({self.interval_chainage})", "memory")
        # Ajouter les champs
        self.layer_transect.dataProvider().addAttributes([
            QgsField("RTSS", QMetaType.Type.QString),
            QgsField("chainage", QMetaType.Type.Double),
            QgsField("chainage_format", QMetaType.Type.QString),
            QgsField("long", QMetaType.Type.Double),
            QgsField("dist_d", QMetaType.Type.Double),
            QgsField("dist_f", QMetaType.Type.Double)
        ])
        # Actualiser les champs
        self.layer_transect.updateFields()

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

        QgsMessageLog.logMessage(f'{total_count} transects à créer au total.', MESSAGE_CATEGORY, Qgis.Info)
        
        QgsMessageLog.logMessage('Création des transects...', MESSAGE_CATEGORY, Qgis.Info)
        self.setProgress(0)
        new_feats = []
        count = 0
        try:
            for feat_rtss, list_chainage in feat_rtss_chainage.items():                
                # Parcourire chaque interval du RTSS
                for chainage in list_chainage:
                    # Stop the algorithm if cancel button has been clicked
                    if self.isCanceled(): break

                    geom_line_transect = feat_rtss.getTransect(chainage, self.distance_droite, self.distance_gauche, inverse=self.droite_vers_gauche)

                    atts = {
                        0: feat_rtss.value(),
                        1: float(chainage),
                        2: Chainage(chainage).valueFormater(),
                        3: self.distance_droite + self.distance_gauche,
                        4: self.distance_droite,
                        5: self.distance_gauche}
                    
                    new_feats.append(QgsVectorLayerUtils.createFeature(self.layer_transect, geom_line_transect, atts))
                    count += 1
                    # Update the progress bar
                    self.setProgress((count/total_count) * 100)

            self.setProgress(100)
            QgsMessageLog.logMessage('Compiler les résultats dans la couche...', MESSAGE_CATEGORY, Qgis.Info)
            self.layer_transect.dataProvider().addFeatures(new_feats)
            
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

    def get_layer(self): return self.layer_transect


        
        
        
        
        
        
        
        
        
        
        
        
        