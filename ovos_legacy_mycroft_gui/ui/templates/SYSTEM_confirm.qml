// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing * 2
        spacing: Kirigami.Units.largeSpacing * 2

        Label {
            Layout.fillWidth: true
            Layout.fillHeight: true
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2.5
            color: Kirigami.Theme.textColor
            text: sessionData.question ? sessionData.question : ""
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing * 2

            Button {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 4
                font.pixelSize: Kirigami.Units.gridUnit * 1.5
                text: sessionData.yes_label ? sessionData.yes_label : "Yes"
                onClicked: triggerGuiEvent("confirm", {"answer": true})
            }
            Button {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 4
                font.pixelSize: Kirigami.Units.gridUnit * 1.5
                text: sessionData.no_label ? sessionData.no_label : "No"
                onClicked: triggerGuiEvent("confirm", {"answer": false})
            }
        }
    }
}
