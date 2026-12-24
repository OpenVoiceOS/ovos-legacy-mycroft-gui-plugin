// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property string label: sessionData.label ? sessionData.label : ""
    property string detail: sessionData.detail ? sessionData.detail : ""

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing * 2
        spacing: Kirigami.Units.largeSpacing

        Label {
            Layout.alignment: Qt.AlignHCenter
            font.pixelSize: Kirigami.Units.gridUnit * 5
            color: Kirigami.Theme.negativeTextColor
            text: "⚠"
        }
        Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            font.bold: true
            color: Kirigami.Theme.textColor
            text: root.label
        }
        Label {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: root.detail.length > 0
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            elide: Text.ElideRight
            font.pixelSize: Kirigami.Units.gridUnit
            color: Kirigami.Theme.disabledTextColor
            text: root.detail
        }
    }
}
