// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property var now: new Date()

    Timer {
        interval: 1000; running: true; repeat: true
        onTriggered: root.now = new Date()
    }

    Label {
        anchors.centerIn: parent
        font.pixelSize: Math.min(parent.width / 5, parent.height / 2)
        color: Kirigami.Theme.textColor
        text: Qt.formatTime(root.now, "hh:mm")
    }
}
