from ast import literal_eval

from qgis.core import QgsGeometry, qgsfunction, QgsCoordinateReferenceSystem, QgsPointXY

from ..mtq.functions.reprojections import reprojectPoint
from ..mtq.core import SVN360, LocalisationSVN
from ..modules.PluginParametres import PluginParametres

GROUP_NAME = PluginParametres().getValue("expression_group_name")

@qgsfunction(args='auto', group=GROUP_NAME, referenced_columns=[])
def lien_svn360(point:QgsGeometry, point_direction:QgsGeometry, crs:QgsCoordinateReferenceSystem, rayon=50, feature=None, parent=None):
    """
    Permet de retourner un lien SIGO avec une vue sur un étendu d'une géometrie en entrée.<br>
    
    <ul>
        <li>geom(QgsGeometry) -> La géometry à utiliser pour l'étendue (bounding box)</li>
        <li>crs(int/str) -> Le CRS de la géometry donnée. Ex: 'EPSG:3857' ou 3857</li>
    </ul>
    <h2>Example usage:</h2>
    <ul>
        <li>lien_sigo($geometry, 3857)<br>
        Permet de retourner le lien pour ouvrir SIGO avec une vue sur la géométrie courant</li>
        <li>lien_sigo(buffer($geometry, 100), 'EPSG:3857')<br>
        Permet de retourner le lien pour ouvrir SIGO avec une vue sur la géométrie courant</li>
    </ul>
    """
    if isinstance(point, QgsGeometry): point:QgsPointXY = point.asPoint()
    if point_direction:
        if isinstance(point_direction, QgsGeometry): point_direction:QgsPointXY = point_direction.asPoint()
    else: point_direction = None
    if point == point_direction: point_direction = None

    crs = QgsCoordinateReferenceSystem(crs)
    # Définir le point cliqué sur la route dans la bonne projection
    point = reprojectPoint(point, crs, 4326)
    
    # Définir le module SVN360
    svn = SVN360()
    # Démarrer la session SV360 avec les authentification de l'utilisateur courant
    svn.start_session()
    loc = svn.create_loc_from_point(point, 4326)
    if point_direction is None: h_az = None
    else:
        # Définir le point cliqué sur la route dans la bonne projection
        point_direction = reprojectPoint(point_direction, crs, 4326)
        # Calculer l'azimut en degres pour une localisation donnée.
        az_svn = svn.get_azimuth(loc, rayon=rayon)
        # Si l'azimut est null, alors on considère que l'angle horizontal n'est pas défini
        # (probablement parce que la localisation n'a pas d'images dans SVN360)
        if az_svn is None: h_az = None
        else: h_az = 360 - (az_svn - point.azimuth(point_direction))
    # Ouvrir SVN360 avec les paramètres définies
    return svn.get_url(loc, rayon=rayon, ahoriz=h_az)
