// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor

    ScrollView {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing
        clip: true
        Text {
            width: root.width - Kirigami.Units.largeSpacing * 3
            textFormat: Text.RichText
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 1.2
            color: Kirigami.Theme.textColor
            text: sessionData.html ? sessionData.html : ""
        }
    }
}
