// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property string title: sessionData.title ? sessionData.title : ""
    property int columns: Math.max(1, Math.floor(root.width / (Kirigami.Units.gridUnit * 14)))

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing

        Label {
            Layout.fillWidth: true
            visible: root.title.length > 0
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            font.bold: true
            color: Kirigami.Theme.textColor
            text: root.title
        }
        GridView {
            id: grid
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            cellWidth: width / root.columns
            cellHeight: cellWidth * 0.85
            model: sessionData.items ? sessionData.items : []
            delegate: Item {
                width: grid.cellWidth
                height: grid.cellHeight

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: Kirigami.Units.smallSpacing
                    Image {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        fillMode: Image.PreserveAspectCrop
                        clip: true
                        source: modelData.image ? modelData.image : ""
                    }
                    Label {
                        Layout.fillWidth: true
                        visible: text.length > 0
                        horizontalAlignment: Text.AlignHCenter
                        elide: Text.ElideRight
                        color: Kirigami.Theme.textColor
                        text: modelData.title ? modelData.title : ""
                    }
                }
            }
        }
    }
}
