// SPDX-License-Identifier: Apache-2.0
import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.11 as Kirigami
import Mycroft 1.0 as Mycroft

Mycroft.Delegate {
    id: root
    skillBackgroundColorOverlay: Kirigami.Theme.backgroundColor
    property string unit: sessionData.unit ? "°" + sessionData.unit : "°"
    property var forecast: sessionData.forecast ? sessionData.forecast : []
    readonly property var glyphs: ({
        "clear": "☀", "partly_cloudy": "⛅", "cloudy": "☁",
        "fog": "≈", "drizzle": "☂", "rain": "☔", "snow": "❄",
        "sleet": "❄", "thunder": "⚡", "wind": "≈"
    })

    function glyph(code) { return glyphs[code] ? glyphs[code] : "" }
    function temp(v) { return v === undefined || v === null ? "" : Math.round(v) + unit }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Kirigami.Units.largeSpacing * 2
        spacing: Kirigami.Units.largeSpacing

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: Kirigami.Units.largeSpacing * 2

            Label {
                font.pixelSize: Kirigami.Units.gridUnit * 8
                color: Kirigami.Theme.highlightColor
                text: root.glyph(sessionData.condition_code)
            }
            ColumnLayout {
                Layout.fillWidth: true
                Label {
                    font.pixelSize: Kirigami.Units.gridUnit * 5
                    color: Kirigami.Theme.textColor
                    text: root.temp(sessionData.current_temp)
                }
                Label {
                    Layout.fillWidth: true
                    wrapMode: Text.Wrap
                    font.pixelSize: Kirigami.Units.gridUnit * 2
                    color: Kirigami.Theme.textColor
                    text: sessionData.condition ? sessionData.condition : ""
                }
                Label {
                    visible: text.length > 0
                    color: Kirigami.Theme.disabledTextColor
                    text: (root.temp(sessionData.min_temp) ? "↓ " + root.temp(sessionData.min_temp) + "  " : "")
                        + (root.temp(sessionData.max_temp) ? "↑ " + root.temp(sessionData.max_temp) : "")
                }
                Label {
                    visible: text.length > 0
                    color: Kirigami.Theme.disabledTextColor
                    text: sessionData.location ? sessionData.location : ""
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            visible: root.forecast.length > 0
            Repeater {
                model: root.forecast
                ColumnLayout {
                    Layout.fillWidth: true
                    Label {
                        Layout.alignment: Qt.AlignHCenter
                        color: Kirigami.Theme.textColor
                        text: Qt.formatDateTime(new Date(modelData.time * 1000), "ddd hh:mm")
                    }
                    Label {
                        Layout.alignment: Qt.AlignHCenter
                        font.pixelSize: Kirigami.Units.gridUnit * 2
                        color: Kirigami.Theme.highlightColor
                        text: root.glyph(modelData.condition_code)
                    }
                    Label {
                        Layout.alignment: Qt.AlignHCenter
                        color: Kirigami.Theme.textColor
                        text: root.temp(modelData.min_temp) + (modelData.max_temp !== undefined ? " / " + root.temp(modelData.max_temp) : "")
                    }
                }
            }
        }
    }
}
