# -*- coding: utf-8 -*-
import os
from qgis.core import QgsMapLayerProxyModel, QgsFieldProxyModel

from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog
from qgis.PyQt.QtCore import pyqtSignal

FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), 'fenetre_selection_couche.ui'))

class fenetreSelectionCouche(QDialog, FORM_CLASS):

    closing_window = pyqtSignal()

    def __init__(self, layer_rtss_name, field_rtss_name, field_chainage_f_name, field_chainage_d_name, field_class_name, parent=None):
        self.layer_rtss_name = layer_rtss_name
        self.field_rtss_name = field_rtss_name
        self.field_chainage_f_name = field_chainage_f_name
        self.field_chainage_d_name = field_chainage_d_name
        self.field_class_name = field_class_name

        super(fenetreSelectionCouche, self).__init__(parent)
        self.setupUi(self)

        self.cbx_layer_rtss.setFilters(QgsMapLayerProxyModel.LineLayer)
        self.cbx_field_rtss.setFilters(QgsFieldProxyModel.String)
        self.cbx_field_chainage_d.setFilters(QgsFieldProxyModel.String|QgsFieldProxyModel.Numeric)
        self.cbx_field_chainage.setFilters(QgsFieldProxyModel.String|QgsFieldProxyModel.Numeric)
        self.cbx_field_class.setFilters(QgsFieldProxyModel.String)
        
        # Set Layer comboBox 
        idx = self.cbx_layer_rtss.findText(self.layer_rtss_name)
        if idx != -1: self.cbx_layer_rtss.setCurrentIndex(idx)
        self.update_fields_comboboxs(self.cbx_layer_rtss.currentLayer())

        self.cbx_layer_rtss.layerChanged.connect(self.update_fields_comboboxs)
        self.btn_ok.clicked.connect(self.accept)
        self.btn_annuler.clicked.connect(self.reject)

        self.set_groupbox_style(self.groupBox_2)
        self.set_groupbox_style(self.groupBox)
        self.set_button_style(self.btn_annuler, hover=True)
        self.set_button_style(self.btn_ok, hover=True)

    def closeEvent(self, event):
        if self.isVisible():
            self.closing_window.emit()
            event.accept()

    def update_fields_comboboxs(self, layer):
        self.cbx_field_rtss.setLayer(layer)
        self.cbx_field_rtss.setField(self.field_rtss_name)

        self.cbx_field_chainage.setLayer(layer)
        self.cbx_field_chainage.setField(self.field_chainage_f_name)

        self.cbx_field_chainage_d.setLayer(layer)
        self.cbx_field_chainage_d.setField(self.field_chainage_d_name)

        self.cbx_field_class.setLayer(layer)
        self.cbx_field_class.setField(self.field_class_name)

    # ===========================================================
    #                    Styles
    # ===========================================================
    def set_groupbox_style(self, groupbox):
        groupbox.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 1px solid #B0B0B0;
                border-radius: 5px;
                margin-top: 12px;
                padding: 4px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                background-color: #4682b4;
                color: white;
                padding: 4px 6px;
                border-radius: 3px;
                left: 10px;
            }
            /* GroupBox cochable */
            QGroupBox:checkable::indicator {
                width: 14px;
                height: 14px;
            }

            QGroupBox:checkable::title {
                padding-left: 6px;
            }

            /* GroupBox désactivé */
            QGroupBox:disabled {
                background-color: #F5F5F5;
                border-color: #D0D0D0;
            }

            QGroupBox::title:disabled {
                background-color: #A0A0A0;
                color: #EEEEEE;
            }
        """)

    def set_button_style(self, button, hover=False):
        if button.isChecked():
            button.setStyleSheet("""
                QPushButton {
                    background-color: #4682b4;
                    color: white;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
            """)
        else:
            if hover: button.setStyleSheet("""
                    QPushButton {
                        background-color: #d3d3d3;
                        color: black;
                        border-radius: 6px;
                        padding: 8px 16px;
                    }
                    QPushButton:hover {
                        background-color: #4682b4;
                        color: white;
                    }
                """)
            else: button.setStyleSheet("""
                    QPushButton {
                        background-color: #d3d3d3;
                        color: black;
                        border-radius: 6px;
                        padding: 8px 16px;
                    }
                    QPushButton:disabled {
                        color: #787878;
                    }
                """)