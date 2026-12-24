// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property real position: sessionData.media_position !== undefined ? sessionData.media_position : -1
    property real duration: sessionData.media_duration !== undefined ? sessionData.media_duration : -1
    property string state: sessionData.media_playback_state ? sessionData.media_playback_state : "stopped"
    property var playlist: sessionData.media_playlist ? sessionData.media_playlist : []
    property var results: sessionData.media_search_results ? sessionData.media_search_results : []
    property int current: sessionData.media_playlist_position !== undefined ? sessionData.media_playlist_position : -1
    property bool nowPlaying: state !== "stopped"

    function fmt(ms) {
        var s = Math.floor(ms / 1000)
        return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2)
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing * 2
        spacing: Kirigami.Units.largeSpacing * 2

        Image {
            Layout.preferredWidth: Math.min(root.height * 0.7, root.width * 0.35)
            Layout.preferredHeight: Layout.preferredWidth
            Layout.alignment: Qt.AlignVCenter
            visible: root.nowPlaying && sessionData.media_image ? true : false
            fillMode: Image.PreserveAspectCrop
            source: sessionData.media_image ? sessionData.media_image : ""
        }
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: root.nowPlaying
            Item { Layout.fillHeight: true }
            Label {
                Layout.fillWidth: true
                elide: Text.ElideRight
                font.pixelSize: Kirigami.Units.gridUnit * 2
                font.bold: true
                color: Kirigami.Theme.textColor
                text: sessionData.media_title ? sessionData.media_title : ""
            }
            Label {
                Layout.fillWidth: true
                elide: Text.ElideRight
                font.pixelSize: Kirigami.Units.gridUnit * 1.4
                color: Kirigami.Theme.textColor
                text: sessionData.media_artist ? sessionData.media_artist : ""
            }
            Label {
                Layout.fillWidth: true
                elide: Text.ElideRight
                color: Kirigami.Theme.disabledTextColor
                text: sessionData.media_album ? sessionData.media_album : ""
            }
            ProgressBar {
                Layout.fillWidth: true
                visible: root.duration > 0 && root.position >= 0
                from: 0
                to: root.duration
                value: root.position
            }
            Label {
                color: Kirigami.Theme.textColor
                text: root.state + (root.position >= 0 ? "  " + root.fmt(root.position) + (root.duration > 0 ? " / " + root.fmt(root.duration) : "") : "")
            }
            Item { Layout.fillHeight: true }
        }
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: !root.nowPlaying
            clip: true
            model: root.results.length > 0 ? root.results : root.playlist
            delegate: Label {
                width: ListView.view.width
                elide: Text.ElideRight
                font.pixelSize: Kirigami.Units.gridUnit * 1.3
                font.bold: root.results.length === 0 && index === root.current
                color: Kirigami.Theme.textColor
                text: modelData.title + (modelData.artist ? " - " + modelData.artist : "")
            }
        }
    }
}
