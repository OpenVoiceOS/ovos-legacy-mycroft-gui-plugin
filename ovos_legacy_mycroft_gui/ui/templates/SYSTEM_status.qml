// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property bool ok: sessionData.success === true
    property string label: sessionData.label ? sessionData.label : ""

    ColumnLayout {
        anchors.centerIn: parent
        spacing: Kirigami.Units.largeSpacing

        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: Kirigami.Units.gridUnit * 7
            Layout.preferredHeight: Kirigami.Units.gridUnit * 7
            radius: width / 2
            color: root.ok ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.negativeTextColor

            Label {
                anchors.centerIn: parent
                font.pixelSize: parent.height * 0.6
                font.bold: true
                color: Kirigami.Theme.backgroundColor
                text: root.ok ? "✓" : "✗"
            }
        }
        Label {
            Layout.alignment: Qt.AlignHCenter
            visible: root.label.length > 0
            font.pixelSize: Kirigami.Units.gridUnit * 2
            color: Kirigami.Theme.textColor
            text: root.label
        }
    }
}
