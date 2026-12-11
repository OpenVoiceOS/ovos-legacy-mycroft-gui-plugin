// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property real position: sessionData.position !== undefined ? sessionData.position : -1
    property real duration: sessionData.duration !== undefined ? sessionData.duration : -1
    property bool playing: sessionData.playing === true

    function fmt(ms) {
        var s = Math.floor(ms / 1000)
        var m = Math.floor(s / 60)
        return m + ":" + ("0" + (s % 60)).slice(-2)
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing * 2
        spacing: Kirigami.Units.largeSpacing * 2

        Image {
            Layout.preferredWidth: Math.min(root.height * 0.7, root.width * 0.4)
            Layout.preferredHeight: Layout.preferredWidth
            Layout.alignment: Qt.AlignVCenter
            fillMode: Image.PreserveAspectCrop
            visible: sessionData.image ? true : false
            source: sessionData.image ? sessionData.image : ""
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignVCenter
            spacing: Kirigami.Units.smallSpacing

            Label {
                Layout.fillWidth: true
                elide: Text.ElideRight
                font.pixelSize: Kirigami.Units.gridUnit * 2
                font.bold: true
                color: Kirigami.Theme.textColor
                text: sessionData.title ? sessionData.title : ""
            }
            Label {
                Layout.fillWidth: true
                visible: text.length > 0
                elide: Text.ElideRight
                font.pixelSize: Kirigami.Units.gridUnit * 1.4
                color: Kirigami.Theme.textColor
                text: sessionData.artist ? sessionData.artist : ""
            }
            Label {
                Layout.fillWidth: true
                visible: text.length > 0
                elide: Text.ElideRight
                color: Kirigami.Theme.disabledTextColor
                text: sessionData.album ? sessionData.album : ""
            }
            ProgressBar {
                Layout.fillWidth: true
                visible: root.duration > 0 && root.position >= 0
                from: 0
                to: root.duration
                value: root.position
            }
            RowLayout {
                Layout.fillWidth: true
                Label {
                    color: Kirigami.Theme.textColor
                    text: root.playing ? "▶" : "⏸"
                }
                Label {
                    visible: root.position >= 0
                    color: Kirigami.Theme.textColor
                    text: root.fmt(root.position) + (root.duration > 0 ? " / " + root.fmt(root.duration) : "")
                }
            }
        }
    }
}
