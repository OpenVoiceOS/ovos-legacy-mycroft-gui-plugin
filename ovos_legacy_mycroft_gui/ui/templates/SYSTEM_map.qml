// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property real lat: sessionData.latitude !== undefined ? sessionData.latitude : 0
    property real lon: sessionData.longitude !== undefined ? sessionData.longitude : 0

    ColumnLayout {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.largeSpacing * 4
        spacing: Kirigami.Units.largeSpacing

        Label {
            Layout.alignment: Qt.AlignHCenter
            font.pixelSize: Kirigami.Units.gridUnit * 5
            color: Kirigami.Theme.negativeTextColor
            text: "⌖"
        }
        Label {
            Layout.fillWidth: true
            visible: text.length > 0
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            font.bold: true
            color: Kirigami.Theme.textColor
            text: sessionData.label ? sessionData.label : ""
        }
        Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            font.pixelSize: Kirigami.Units.gridUnit * 1.5
            color: Kirigami.Theme.textColor
            text: root.lat.toFixed(5) + ", " + root.lon.toFixed(5)
        }
        Label {
            Layout.fillWidth: true
            visible: sessionData.zoom !== undefined
            horizontalAlignment: Text.AlignHCenter
            color: Kirigami.Theme.disabledTextColor
            text: "zoom " + sessionData.zoom
        }
    }
}
