# -*- coding: utf-8 -*-
import math
import webbrowser
from qgis.core import QgsWkbTypes, QgsPointXY, QgsVectorLayer, QgsTask, QgsApplication
from qgis.gui import QgsMapTool, QgsMapCanvas, QgisInterface

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QCursor

from ..mtq.core import  Geocodage, SVN360, LocalisationSVN
from ..mtq.fnt import reprojectGeometry
from ..mtq.utils import Utilitaire
from ..modules.PluginParametres import PluginParametres
from ..modules.TemporaryGeometry import TemporaryGeometry

class MaptoolOpenSVN360(QgsMapTool):

    def __init__(self, iface:QgisInterface, geocode:Geocodage, layer_rtss:QgsVectorLayer):
        self.iface = iface
        # Class de géocodage
        self.geocode = geocode
        self.layer_rtss = layer_rtss
        # Rayon par défaut à utiliser
        self.rayon = 20
        QgsMapTool.__init__(self, self.iface.mapCanvas())
        # Définir le module de paramètres
        self.params = PluginParametres()
        # Définir le module SVN360
        self.svn = SVN360()

        # Définir l'epsg de la couche des RTSS
        self.layer_epsg = self.layer_rtss.crs().authid().split(":")[-1]
        # Définir l'epsg à utiliser selon la couche et les epsg disponible
        if not self.layer_epsg in self.svn.list_epsg_possible: self.layer_epsg = 4326
        
        # Définir le cursor personnalisé
        cursor_pixmap = self.params.getPixmap("svn_cursor").scaled(
            18, 18,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation)
        self.mCursor = QCursor(cursor_pixmap, cursor_pixmap.width() // 2, cursor_pixmap.height() // 2)

    def activate(self):
        """ Méthode appelée quand l'outil est activé """
        # Définir le cursor à utiliser
        self.canvas().setCursor(self.mCursor)
        # Définir les 2 géométries temporaires pour faire la flèche
        self.arrow = TemporaryGeometry.createNewGeomArrow(self.canvas())
        self.line = TemporaryGeometry.createNewGeomArrow(self.canvas())
        # Démarrer la session SV360 avec les authentification de l'utilisateur courant
        self.svn.start_session()

        self.reset()

    def reset(self):
        # Lien SVN 360 par défault
        self.first_point_on_rtss = None
        # Chacher les géométries temporaires
        self.arrow.hide()
        self.line.hide()
        # Reset les points de la flèche temporaire dans la carte
        self.fleche_pt_1 = None
        self.fleche_pt_2 = None
        # Reset la localisation pour SVN
        self.loc:LocalisationSVN = None

    def canvasPressEvent(self, e):
        self.reset()
        try:
            # Click Gauche    
            if e.button() == Qt.MouseButton.LeftButton:
                self.first_point_on_rtss = self.toLayerCoordinates(self.layer_rtss, e.pos())
                self.fleche_pt_1 = self.toMapCoordinates(self.layer_rtss, self.first_point_on_rtss)
                # Geometrie du point dans la projection de la couche des RTSS
                point_on_rtss = self.geocode.geocoderPointOnRTSS(self.first_point_on_rtss)
                # Définir le point cliqué sur la route dans la bonne projection
                center_point = reprojectGeometry(point_on_rtss.getGeometry(), self.layer_rtss.crs(), self.layer_epsg).asPoint()
                # Définir le point de localisation pour l'ouverture de SVN360
                self.loc = self.svn.create_loc_from_point(center_point, self.layer_epsg)
        except: self.reset()
    
    def canvasMoveEvent(self, e):
        """
        Méthode activé quand le curseur se déplace dans la carte
        Entrée:
            - e (QgsMouseEvent) = Objet regroupant les information sur la position du curseur
                                    dans la carte
        """
        # Skip si le premier point n'est pas encore défini 
        if self.fleche_pt_1 is None: return
        # Définir le deuxième point de la flèche
        self.fleche_pt_2 = self.toMapCoordinates(self.layer_rtss, self.toLayerCoordinates(self.layer_rtss, e.pos()))
        # Dessiner la flèche
        self.draw_arrow()

    def canvasReleaseEvent(self, e):
        """ Méthode appelée quand le bouton de la souris est relaché """
        # Skip si le premier point n'est pas encore défini
        if self.first_point_on_rtss is None: return
        self.arrow.hide()
        self.line.hide()
        # Geometrie du point dans la projection de la couche des RTSS
        last_point_on_rtss = self.toLayerCoordinates(self.layer_rtss, e.pos())

        # Définir l'azimut horizontal
        if self.first_point_on_rtss.distance(last_point_on_rtss) <= 1: 
            # Ouvrir SVN360 avec les paramètres définies
            self.svn.open(self.loc, rayon=self.rayon, ahoriz=None)
        else: 
            def task_get_svn360_url(task, svn:SVN360, loc:LocalisationSVN, first_point_on_rtss:QgsPointXY, last_point_on_rtss:QgsPointXY, rayon:int):
                # Calculer l'azimut en degres pour une localisation donnée.
                az_svn = svn.get_azimuth(loc, rayon=rayon)
                # Si l'azimut est null, alors on considère que l'angle horizontal n'est pas défini
                # (probablement parce que la localisation n'a pas d'images dans SVN360)
                if az_svn is None: return svn.get_url(loc, rayon, ahoriz=None)
                else: return svn.get_url(loc, rayon, ahoriz=360 - (az_svn - first_point_on_rtss.azimuth(last_point_on_rtss)))

            self.svn360_task = QgsTask.fromFunction(
                "SVN360",
                task_get_svn360_url,
                on_finished=self.open_svn360,
                svn=self.svn,
                loc=self.loc,
                first_point_on_rtss=self.first_point_on_rtss,
                last_point_on_rtss=last_point_on_rtss,
                rayon=self.rayon)

            QgsApplication.taskManager().addTask(self.svn360_task)
            Utilitaire.InfoMessage(self.iface, "Loading azimuth SVN360...", temps=2)
        
        # Reset pour le prochain usage
        self.reset()

    def open_svn360(self, exception, url):
        if exception: Utilitaire.criticalMessage(self.iface, "Une erreur est survenu avec l'analyse d'angle pour l'ouverture de SVN360")
        try: webbrowser.open(url) 
        except Exception as e: Utilitaire.criticalMessage(self.iface, f"Un problème est survenu avec l'ouverture de SVN360: {str(e)}")

    def draw_arrow(self):
        """Draw an arrow head at the end of the line"""
        if self.fleche_pt_1 and self.fleche_pt_2:
            
            angle = math.atan2(self.fleche_pt_2.y() - self.fleche_pt_1.y(), self.fleche_pt_2.x() - self.fleche_pt_1.x())
            
            arrow_length = 20
            
            map_units_per_pixel = self.canvas().mapUnitsPerPixel()
            arrow_length_map = arrow_length * map_units_per_pixel
            
            left_angle = angle + math.radians(150)
            left_x = self.fleche_pt_2.x() + arrow_length_map * math.cos(left_angle)
            left_y = self.fleche_pt_2.y() + arrow_length_map * math.sin(left_angle)
            left_point = QgsPointXY(left_x, left_y)
            
            right_angle = angle - math.radians(150)
            right_x = self.fleche_pt_2.x() + arrow_length_map * math.cos(right_angle)
            right_y = self.fleche_pt_2.y() + arrow_length_map * math.sin(right_angle)
            right_point = QgsPointXY(right_x, right_y)
            
            self.arrow.reset(QgsWkbTypes.LineGeometry)
            self.arrow.addPoint(left_point)
            self.arrow.addPoint(self.fleche_pt_2)
            self.arrow.addPoint(right_point)

            self.line.reset(QgsWkbTypes.LineGeometry)
            self.line.addPoint(self.fleche_pt_1)
            self.line.addPoint(self.fleche_pt_2)
            
            self.line.show()
            self.arrow.show()

    def deactivate(self):
        if self.isActive():
            # Émettre le signal de desactivation de l'outil
            self.deactivated.emit()
            # Retirer les Géometrie temporaire
            self.canvas().scene().removeItem(self.arrow)
            self.canvas().scene().removeItem(self.line)

            self.canvas().unsetMapTool(self)
            # Désactiver l'outil
            QgsMapTool.deactivate(self)

