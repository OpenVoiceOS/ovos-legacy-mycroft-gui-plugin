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

    ColumnLayout {
        anchors.centerIn: parent
        spacing: Kirigami.Units.smallSpacing

        Label {
            Layout.alignment: Qt.AlignHCenter
            font.pixelSize: Math.min(root.width / 5, root.height / 2.5)
            color: Kirigami.Theme.textColor
            text: Qt.formatTime(root.now, "hh:mm:ss")
        }
        Label {
            Layout.alignment: Qt.AlignHCenter
            font.pixelSize: Kirigami.Units.gridUnit * 2
            color: Kirigami.Theme.disabledTextColor
            text: Qt.formatDate(root.now, Qt.DefaultLocaleLongDate)
        }
    }
}
