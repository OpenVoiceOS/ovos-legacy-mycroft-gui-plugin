// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: "black"
    property bool sleeping: sessionData.sleeping === true
    property real eye: Math.min(root.width / 4, root.height / 2)

    Row {
        anchors.centerIn: parent
        spacing: root.eye

        Repeater {
            model: 2
            Rectangle {
                width: root.eye
                height: root.sleeping ? Kirigami.Units.smallSpacing * 2 : root.eye * 1.3
                radius: root.sleeping ? height / 2 : width / 2
                color: "white"
                anchors.verticalCenter: parent.verticalCenter
                Behavior on height { NumberAnimation { duration: 200 } }
            }
        }
    }
}
