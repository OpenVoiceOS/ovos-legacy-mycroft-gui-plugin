// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

import QtMultimedia 5.12

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: "black"
    property bool playing: sessionData.playing !== false

    onPlayingChanged: playing ? video.play() : video.pause()

    Video {
        id: video
        anchors.fill: parent
        fillMode: VideoOutput.PreserveAspectFit
        source: sessionData.uri ? sessionData.uri : ""
        autoPlay: root.playing
    }

    Label {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.margins: Kirigami.Units.largeSpacing
        visible: text.length > 0
        font.pixelSize: Kirigami.Units.gridUnit * 1.5
        color: "white"
        text: sessionData.title ? sessionData.title : ""
    }
}
