// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property real nowSec: Date.now() / 1000
    property real endTime: sessionData.end_time !== undefined ? sessionData.end_time : root.nowSec
    property bool countUp: sessionData.count_up === true
    property real startTime: sessionData.start_time !== undefined ? sessionData.start_time : -1
    property bool expired: !countUp && nowSec >= endTime
    property real shown: countUp ? Math.max(0, nowSec - endTime) : Math.abs(endTime - nowSec)

    function fmt(sec) {
        var s = Math.floor(sec)
        var h = Math.floor(s / 3600)
        var m = Math.floor(s / 60) % 60
        var p = function(n) { return ("0" + n).slice(-2) }
        return (h > 0 ? h + ":" : "") + p(m) + ":" + p(s % 60)
    }

    Timer {
        interval: 1000; running: true; repeat: true
        onTriggered: root.nowSec = Date.now() / 1000
    }

    ColumnLayout {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.largeSpacing * 4
        spacing: Kirigami.Units.largeSpacing

        Label {
            Layout.fillWidth: true
            visible: text.length > 0
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
            font.pixelSize: Kirigami.Units.gridUnit * 2
            color: Kirigami.Theme.textColor
            text: sessionData.label ? sessionData.label : ""
        }
        Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            font.pixelSize: Math.min(root.width / 5, root.height / 3)
            color: root.expired ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
            text: (root.expired ? "+" : "") + root.fmt(root.shown)
        }
        Label {
            Layout.alignment: Qt.AlignHCenter
            visible: root.expired
            font.pixelSize: Kirigami.Units.gridUnit * 1.5
            color: Kirigami.Theme.negativeTextColor
            text: "Expired"
        }
        ProgressBar {
            Layout.fillWidth: true
            visible: !root.countUp && !root.expired && root.startTime >= 0 && root.endTime > root.startTime
            from: 0
            to: 1
            value: (root.endTime - root.nowSec) / (root.endTime - root.startTime)
        }
    }
}
