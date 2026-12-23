# -*- coding: utf-8 -*-
import time
from qgis.PyQt.QtWidgets import QMessageBox
from qgis.core import Qgis

class Utilitaire:

    def __init__(self):
        self.timer = None

    def get_level(self, level):
        """
        Retourne le niveau de message QGIS correspondant à l'entier fourni.

        Args:
            level (int): Le niveau de message (0 = Info, 1 = Warning, 2 = Critical, 3 = Success).

        Returns:
            Qgis.MessageLevel: Le niveau de message QGIS correspondant.
        """
        if level == 0: return Qgis.Info
        elif level == 1: return Qgis.Warning
        elif level == 2: return Qgis.Critical
        elif level == 3: return Qgis.Success
        else: return Qgis.Info

    def getMessageSubject(self, level, custom_subject=None):
        if custom_subject is not None: return custom_subject
        level = self.get_level(level)
        if level == Qgis.Info: return "Info: "
        elif level == Qgis.Warning: return "Warning: "
        elif level == Qgis.Critical: return "Error: "
        elif level == Qgis.Success: return "Success: "
        else: return ""

    def afficherMessageQGIS(self, iface, message, level=Qgis.Info, temps=5, subject=None):
        """
        Méthode qui affiche un message dans la barre de messages de l'interface QGIS.

        Args:
            iface: L'interface QGIS.
            message (str): Le message à afficher.
            level (int): 0 = Info, 1 = Warning, 2 = Critical, 3 = Success
            temps (int): seconde d'affichage
            subject (str): Sujet du message (gras:)
        """
        subject = self.getMessageSubject(level, subject)
        messageQGIS = iface.messageBar().createMessage(subject, message)
        iface.messageBar().pushWidget(messageQGIS, level, temps)

    @staticmethod
    def criticalMessage(iface, message, temps=5, subject=None):
        """
        Méthode statique qui affiche un message critique dans la barre de messages de l'interface QGIS.

        Args:
            iface: L'interface QGIS.
            message (str): Le message à afficher.
            temps (int): seconde d'affichage
            subject (str): Sujet du message (gras:)
        """
        Utilitaire().afficherMessageQGIS(iface, message, level=Qgis.Critical, temps=temps, subject=subject)

    @staticmethod
    def InfoMessage(iface, message, temps=5, subject=None):
        """
        Méthode statique qui affiche un message critique dans la barre de messages de l'interface QGIS.

        Args:
            iface: L'interface QGIS.
            message (str): Le message à afficher.
            temps (int): seconde d'affichage
            subject (str): Sujet du message (gras:)
        """
        Utilitaire().afficherMessageQGIS(iface, message, level=Qgis.Info, temps=temps, subject=subject)

    @staticmethod
    def succesMessage(iface, message, temps=5, subject=None):
        """
        Méthode statique qui affiche un message critique dans la barre de messages de l'interface QGIS.

        Args:
            iface: L'interface QGIS.
            message (str): Le message à afficher.
            temps (int): seconde d'affichage
            subject (str): Sujet du message (gras:)
        """
        Utilitaire().afficherMessageQGIS(iface, message, level=Qgis.Success, temps=temps, subject=subject)

    @staticmethod
    def warningMessage(iface, message, temps=5, subject=None):
        """
        Méthode statique qui affiche un message critique dans la barre de messages de l'interface QGIS.

        Args:
            iface: L'interface QGIS.
            message (str): Le message à afficher.
            temps (int): seconde d'affichage
            subject (str): Sujet du message (gras:)
        """
        Utilitaire().afficherMessageQGIS(iface, message, level=Qgis.Warning, temps=temps, subject=subject)

    @staticmethod
    def warningQuestion(title, message):
        buttons = QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        answer = QMessageBox.warning(QMessageBox(), title, message, buttons)
        return answer == QMessageBox.StandardButton.Yes

    @staticmethod
    def printTime(start_time, sujet):
        """
        Imprime la durée d'exécution d'un bloc de code.

        Args:
            start_time (float): Le temps de début de l'exécution du bloc de code.
            sujet (str): Le sujet ou la description du bloc de code.
        """
        execution_time = time.time() - start_time
        print(f"Durée d'exécution ({sujet}) : {execution_time} secondes")
        return 
    
    def startTimer(self): self.timer = time.time()

    def endTimer(self): return time.time() - self.timer

    def printTimer(self, sujet=""):
        self.printTime(self.timer, sujet=sujet)