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
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.largeSpacing * 4
        spacing: Kirigami.Units.largeSpacing * 2

        Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            color: Kirigami.Theme.textColor
            text: sessionData.prompt ? sessionData.prompt : ""
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing

            TextField {
                id: field
                Layout.fillWidth: true
                font.pixelSize: Kirigami.Units.gridUnit * 1.5
                placeholderText: sessionData.placeholder ? sessionData.placeholder : ""
                echoMode: sessionData.secret === true ? TextInput.Password : TextInput.Normal
                onAccepted: triggerGuiEvent("input", {"text": field.text})
            }
            Button {
                text: "OK"
                font.pixelSize: Kirigami.Units.gridUnit * 1.5
                onClicked: triggerGuiEvent("input", {"text": field.text})
            }
        }
    }
}
