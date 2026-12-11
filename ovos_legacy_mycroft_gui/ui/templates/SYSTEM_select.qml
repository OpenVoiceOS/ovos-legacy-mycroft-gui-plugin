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
        anchors.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing

        Label {
            Layout.fillWidth: true
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            font.bold: true
            color: Kirigami.Theme.textColor
            text: sessionData.prompt ? sessionData.prompt : ""
        }
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: Kirigami.Units.smallSpacing
            model: sessionData.items ? sessionData.items : []
            delegate: ItemDelegate {
                width: ListView.view.width
                height: Kirigami.Units.gridUnit * 4
                onClicked: triggerGuiEvent("select", {"value": modelData.value})

                contentItem: RowLayout {
                    spacing: Kirigami.Units.largeSpacing
                    Image {
                        visible: modelData.image ? true : false
                        Layout.preferredWidth: Kirigami.Units.gridUnit * 3
                        Layout.preferredHeight: Kirigami.Units.gridUnit * 3
                        fillMode: Image.PreserveAspectCrop
                        source: modelData.image ? modelData.image : ""
                    }
                    Label {
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        font.pixelSize: Kirigami.Units.gridUnit * 1.5
                        color: Kirigami.Theme.textColor
                        text: modelData.label
                    }
                }
            }
        }
    }
}
