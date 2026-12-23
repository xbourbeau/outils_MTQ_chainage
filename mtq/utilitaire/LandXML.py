import os
import math
from typing import Union
import xml.etree.ElementTree as ET

from qgis.core import (QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY,
    QgsProject, QgsField, QgsCoordinateReferenceSystem, QgsVectorLayerUtils
)
from qgis.PyQt.QtCore import QVariant


class LandXML:

    def __init__(self):
        pass

    def load_xml(self, xml_file):
        if not os.path.exists(xml_file): raise FileNotFoundError(f"Les fichier specifie est introuvable: {xml_file}")

        tree = ET.parse(xml_file)
        root = tree.getroot()

        namespace = ""
        if root.tag.startswith("{"): namespace = root.tag.split("}")[0] + "}"

        alignments = root.findall(".//{}Alignment".format(namespace))
        if not alignments: raise Exception("Aucun Alignment trouvé.")

        xml_data = {}
        for alignment in alignments:
            name = alignment.get("name", "")
            coords = []

            coord_geom = alignment.find("./{}CoordGeom".format(namespace))
            if coord_geom is None: continue

            for elem in coord_geom:
                tag = elem.tag.split("}")[-1]

                if tag == "Line":
                    start = self.parse_point(elem.find("{}Start".format(namespace)).text)
                    end = self.parse_point(elem.find("{}End".format(namespace)).text)
                    pts = [start, end]

                elif tag == "Curve":
                    start = self.parse_point(elem.find("{}Start".format(namespace)).text)
                    center = self.parse_point(elem.find("{}Center".format(namespace)).text)
                    end = self.parse_point(elem.find("{}End".format(namespace)).text)
                    rot = elem.get("rot", "ccw")

                    pts = self.densify_arc(start, center, end, rot)

                elif tag == "Spiral":
                    start = self.parse_point(elem.find("{}Start".format(namespace)).text)
                    end = self.parse_point(elem.find("{}End".format(namespace)).text)
                    pts = self.densify_spiral(start, end)

                else: continue

                if not coords: coords.extend(pts)
                else: coords.extend(pts[1:])

            if len(coords) < 2: continue
            xml_data[name] = coords

        return xml_data

    def xml_to_layer(self, xml_file, crs:Union[QgsCoordinateReferenceSystem, str], layer_name="LandXML"):

        try: crs = QgsCoordinateReferenceSystem(crs)
        except: raise Exception(f"Le CRS specifie est invalide: {crs}")

        layer = QgsVectorLayer(f"LineString?crs={crs.authid()}", layer_name, "memory")
        layer.dataProvider().addAttributes([QgsField("name", QVariant.String), QgsField("length_m", QVariant.Double)])
        layer.updateFields()

        feats = []
        for name, coords in self.load_xml(xml_file).items():
            geom = QgsGeometry.fromPolylineXY([QgsPointXY(x, y) for x, y in coords])
            feats.append(QgsVectorLayerUtils.createFeature(layer, geom, {0: name}))

        layer.dataProvider().addFeatures(feats)
        layer.updateExtents()

        return layer

    @staticmethod
    def parse_point(text):
        """
        LandXML = N E Z
        Retourne X,Y
        """
        vals = text.strip().split()
        return float(vals[1]), float(vals[0])

    @staticmethod
    def densify_arc(start, center, end, rot, step=2.0):
        xs, ys = start
        xc, yc = center
        xe, ye = end

        radius = math.hypot(xs - xc, ys - yc)

        a1 = math.atan2(ys - yc, xs - xc)
        a2 = math.atan2(ye - yc, xe - xc)

        if rot.lower() == "cw":
            if a2 > a1: a2 -= 2 * math.pi
            angle_span = a1 - a2
        else:
            if a2 < a1: a2 += 2 * math.pi
            angle_span = a2 - a1

        n = max(8, int(radius * angle_span / step))
        pts = []
        for i in range(n + 1):
            t = i / n
            if rot.lower() == "cw": ang = a1 - angle_span * t
            else: ang = a1 + angle_span * t

            x = xc + radius * math.cos(ang)
            y = yc + radius * math.sin(ang)

            pts.append((x, y))

        return pts

    @staticmethod
    def densify_spiral(start, end, step=1.0):
        """
        Approximation simple.
        Peut être remplacée plus tard
        par une vraie clothoïde.
        """
        xs, ys = start
        xe, ye = end
        length = math.hypot(xe - xs, ye - ys)
        n = max(6, int(length / step))

        pts = []
        for i in range(n + 1):
            t = i / n
            x = xs + (xe - xs) * t
            y = ys + (ye - ys) * t
            pts.append((x, y))

        return pts

