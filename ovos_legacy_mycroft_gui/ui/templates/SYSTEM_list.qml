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
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: Kirigami.Units.smallSpacing
            model: sessionData.items ? sessionData.items : []
            delegate: RowLayout {
                width: ListView.view.width
                spacing: Kirigami.Units.largeSpacing

                Image {
                    visible: modelData.image !== undefined && modelData.image !== ""
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 4
                    Layout.preferredHeight: Kirigami.Units.gridUnit * 4
                    fillMode: Image.PreserveAspectCrop
                    source: modelData.image ? modelData.image : ""
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    Label {
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                        font.pixelSize: Kirigami.Units.gridUnit * 1.5
                        color: Kirigami.Theme.textColor
                        text: modelData.title
                    }
                    Label {
                        Layout.fillWidth: true
                        visible: text.length > 0
                        wrapMode: Text.Wrap
                        font.pixelSize: Kirigami.Units.gridUnit
                        color: Kirigami.Theme.disabledTextColor
                        text: modelData.subtitle ? modelData.subtitle : ""
                    }
                }
            }
        }
    }
}
