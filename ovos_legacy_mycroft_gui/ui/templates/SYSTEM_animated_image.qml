// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: sessionData.background_color ? sessionData.background_color : Kirigami.Theme.backgroundColor
    property string title: sessionData.title ? sessionData.title : ""
    property string caption: sessionData.caption ? sessionData.caption : ""
    property int fillMode: {
        if (sessionData.fill === "crop") return Image.PreserveAspectCrop
        if (sessionData.fill === "stretch") return Image.Stretch
        return Image.PreserveAspectFit
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: Kirigami.Units.smallSpacing

        Label {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.largeSpacing
            visible: root.title.length > 0
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            font.bold: true
            color: Kirigami.Theme.textColor
            text: root.title
        }
        AnimatedImage {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            fillMode: root.fillMode
            source: sessionData.image ? sessionData.image : ""
        }
        Label {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.largeSpacing
            visible: root.caption.length > 0
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 1.2
            color: Kirigami.Theme.textColor
            text: root.caption
        }
    }
}
