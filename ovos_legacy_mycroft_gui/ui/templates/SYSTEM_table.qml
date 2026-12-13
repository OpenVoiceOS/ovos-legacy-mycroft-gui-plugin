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
    property var columns: sessionData.columns ? sessionData.columns : []
    property var rows: sessionData.rows ? sessionData.rows : []
    property real cellWidth: columns.length > 0 ? (width - Kirigami.Units.largeSpacing * 2) / columns.length : 0

    function cell(row, col) {
        var v = row && col < row.length ? row[col] : null
        return v === null || v === undefined || typeof v === "object" ? "" : String(v)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.smallSpacing

        Label {
            Layout.fillWidth: true
            visible: root.title.length > 0
            wrapMode: Text.Wrap
            font.pixelSize: Kirigami.Units.gridUnit * 2
            font.bold: true
            color: Kirigami.Theme.textColor
            text: root.title
        }
        Row {
            Repeater {
                model: root.columns
                Label {
                    width: root.cellWidth
                    elide: Text.ElideRight
                    font.bold: true
                    font.pixelSize: Kirigami.Units.gridUnit * 1.2
                    color: Kirigami.Theme.highlightColor
                    text: modelData
                }
            }
        }
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            model: root.rows
            delegate: Row {
                property var rowData: modelData
                Repeater {
                    model: root.columns.length
                    Label {
                        width: root.cellWidth
                        elide: Text.ElideRight
                        font.pixelSize: Kirigami.Units.gridUnit
                        color: Kirigami.Theme.textColor
                        text: root.cell(rowData, index)
                    }
                }
            }
        }
    }
}
