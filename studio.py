#!/usr/bin/env python
"""Endorfy LIV Studio: lighting, sensitivity, buttons and macros for the LIV Onyx White."""
import copy
import json
import os
import sys
import time

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import (QBrush, QColor, QConicalGradient, QIcon, QPainter, QPainterPath, QPalette, QPen, QPixmap,
                         QTransform)
from PyQt6.QtWidgets import (QApplication, QButtonGroup, QColorDialog, QComboBox, QDialog, QDialogButtonBox,
                             QFrame, QGridLayout, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QMenu,
                             QMessageBox, QPushButton, QSlider, QSpinBox, QStackedWidget, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

import liv

PROFILES = os.path.join(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")),
                        "endorfy-liv-studio", "profiles")
SPECTRUM = ["#ff0000", "#ffff00", "#00ff00", "#00ffff", "#0000ff", "#ff00ff"]
GREEN, YELLOW, RED, BLUE, MUTED = "#3fb950", "#d29922", "#f85149", "#58a6ff", "#8b949e"
STYLE = """
#root, QDialog { background: #0d1117; }
QWidget { color: #e6edf3; font-size: 13px; }
QLabel { background: transparent; }
QToolTip { background: #161b22; color: #e6edf3; border: 1px solid #30363d; padding: 4px 6px; }
QFrame#card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; }
QFrame#line { background: #30363d; border: none; }
QLabel#title { font-family: monospace; font-size: 17px; font-weight: 700; }
QLabel#heading { font-family: monospace; font-size: 12px; font-weight: 700; color: #8b949e; }
QLabel#muted { color: #8b949e; }
QLabel#mono { font-family: monospace; font-size: 12px; color: #8b949e; }
QLabel#badge { font-family: monospace; font-size: 12px; border: 1px solid #30363d; border-radius: 13px;
               padding: 5px 12px; background: #161b22; }
QPushButton { background: #21262d; color: #e6edf3; border: 1px solid #30363d; border-radius: 6px;
              padding: 6px 14px; font-weight: 600; }
QPushButton:hover { background: #30363d; border-color: #8b949e; }
QPushButton:pressed { background: #282e33; }
QPushButton:checked { background: #0d1117; border-color: #58a6ff; color: #58a6ff; }
QPushButton:disabled { color: #484f58; background: #161b22; border-color: #21262d; }
QPushButton#tab { background: transparent; border: none; border-bottom: 2px solid transparent;
                  border-radius: 0; padding: 11px 14px; color: #8b949e; }
QPushButton#tab:hover { color: #e6edf3; }
QPushButton#tab:checked { color: #e6edf3; border-bottom-color: #f78166; }
QPushButton#primary { background: #238636; border-color: #2ea043; color: white; padding: 8px 24px; }
QPushButton#primary:hover { background: #2ea043; }
QPushButton#effect { text-align: left; padding: 8px 10px; font-weight: 400; }
QPushButton#effect:checked { color: #e6edf3; border-color: #3fb950; }
QPushButton#action { text-align: left; padding: 9px 12px; font-family: monospace; font-weight: 400; }
QPushButton#action::menu-indicator { subcontrol-position: right center; right: 10px; }
QSlider { background: transparent; min-height: 20px; }
QSlider::groove:horizontal { height: 4px; border-radius: 2px; background: #30363d; }
QSlider::sub-page:horizontal { border-radius: 2px; background: #3fb950; }
QSlider::handle:horizontal { width: 14px; margin: -5px 0; border-radius: 7px; background: #e6edf3; }
QSlider::sub-page:horizontal:disabled { background: #21262d; }
QSlider::handle:horizontal:disabled { background: #30363d; }
QSpinBox, QComboBox { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 5px 8px;
                      font-family: monospace; }
QSpinBox:focus, QComboBox:hover { border-color: #58a6ff; }
QComboBox QAbstractItemView { background: #161b22; border: 1px solid #30363d; selection-background-color: #1f6feb; }
QMenu { background: #161b22; border: 1px solid #30363d; border-radius: 6px; padding: 4px; }
QMenu::item { padding: 6px 28px 6px 14px; border-radius: 4px; }
QMenu::item:selected { background: #1f6feb; }
QTableWidget { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; gridline-color: #21262d;
               font-family: monospace; }
QHeaderView::section { background: #161b22; color: #8b949e; border: none; border-bottom: 1px solid #30363d;
                       padding: 6px; font-weight: 700; }
"""

# Linux key code -> (USB HID usage, name)
_ROWS = """1:29:Esc 2:1e:1 3:1f:2 4:20:3 5:21:4 6:22:5 7:23:6 8:24:7 9:25:8 10:26:9 11:27:0 12:2d:- 13:2e:=
14:2a:Backspace 15:2b:Tab 16:14:Q 17:1a:W 18:08:E 19:15:R 20:17:T 21:1c:Y 22:18:U 23:0c:I 24:12:O 25:13:P
26:2f:[ 27:30:] 28:28:Enter 29:e0:LeftCtrl 30:04:A 31:16:S 32:07:D 33:09:F 34:0a:G 35:0b:H 36:0d:J 37:0e:K
38:0f:L 39:33:; 40:34:' 41:35:` 42:e1:LeftShift 43:31:\\ 44:1d:Z 45:1b:X 46:06:C 47:19:V 48:05:B 49:11:N
50:10:M 51:36:, 52:37:. 53:38:/ 54:e5:RightShift 55:55:Num* 56:e2:LeftAlt 57:2c:Space 58:39:CapsLock
59:3a:F1 60:3b:F2 61:3c:F3 62:3d:F4 63:3e:F5 64:3f:F6 65:40:F7 66:41:F8 67:42:F9 68:43:F10 69:53:NumLock
70:47:ScrollLock 71:5f:Num7 72:60:Num8 73:61:Num9 74:56:Num- 75:5c:Num4 76:5d:Num5 77:5e:Num6 78:57:Num+
79:59:Num1 80:5a:Num2 81:5b:Num3 82:62:Num0 83:63:Num. 86:64:< 87:44:F11 88:45:F12 96:58:NumEnter
97:e4:RightCtrl 98:54:Num/ 99:46:PrintScreen 100:e6:AltGr 102:4a:Home 103:52:Up 104:4b:PageUp 105:50:Left
106:4f:Right 107:4d:End 108:51:Down 109:4e:PageDown 110:49:Insert 111:4c:Delete 119:48:Pause 125:e3:Super
126:e7:RightSuper 127:65:Menu"""
KEYS = {int(a): int(b, 16) for a, b, _ in (item.split(":", 2) for item in _ROWS.split())}
KEY_NAMES = {int(b, 16): c for _, b, c in (item.split(":", 2) for item in _ROWS.split())}


def usage_of(event):
    return KEYS.get(event.nativeScanCode() - 8)


def action_name(button):
    if "macro" in button:
        macro = button["macro"]
        return f"Macro · {len(macro['events'])} steps × {macro['loops']}"
    code = button["code"]
    if code in liv.CODE_NAMES:
        return liv.CODE_NAMES[code]
    kind, mods, key, _ = bytes.fromhex(code)
    if kind == 0:
        names = [n for bit, n in ((1, "Ctrl"), (2, "Shift"), (4, "Alt"), (8, "Super")) if mods & bit]
        return "+".join(names + [KEY_NAMES.get(key, f"key {key:#x}")])
    return f"Custom · {code}"


def dot(color, text):
    return f"<span style='color:{color}'>●</span>&nbsp;&nbsp;{text}"


def canvas(size):
    pixmap = QPixmap(size * 2, size * 2)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    return pixmap, p


def icon(name, color=MUTED):
    """Small 16 px line icons."""
    pixmap, p = canvas(16)
    p.setPen(QPen(QColor(color), 1.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))
    line = lambda x1, y1, x2, y2: p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
    if name == "light":
        p.drawEllipse(QPointF(8, 8), 3, 3)
        for a in ((8, 1, 8, 2.5), (8, 13.5, 8, 15), (1, 8, 2.5, 8), (13.5, 8, 15, 8), (3, 3, 4, 4),
                  (12, 12, 13, 13), (3, 13, 4, 12), (12, 4, 13, 3)):
            line(*a)
    elif name == "gauge":
        p.drawArc(QRectF(1.5, 3, 13, 13), 0, 180 * 16)
        line(1.5, 9.5, 1.5, 12), line(14.5, 9.5, 14.5, 12), line(8, 10, 11, 6.5)
    elif name == "mouse":
        p.drawRoundedRect(QRectF(3.5, 1.5, 9, 13), 4.5, 4.5)
        line(8, 4, 8, 6.5)
    elif name == "save":
        p.drawRoundedRect(QRectF(2, 2, 12, 12), 2, 2)
        p.drawRect(QRectF(5, 9, 6, 5)), line(5, 4.5, 10, 4.5)
    elif name == "plus":
        line(8, 3, 8, 13), line(3, 8, 13, 8)
    elif name == "trash":
        line(2.5, 4, 13.5, 4), line(6, 2, 10, 2)
        p.drawRoundedRect(QRectF(4, 4, 8, 10.5), 1.5, 1.5), line(6.5, 7, 6.5, 11.5), line(9.5, 7, 9.5, 11.5)
    elif name == "record":
        p.drawEllipse(QPointF(8, 8), 6, 6)
        p.setBrush(QColor(color)), p.drawEllipse(QPointF(8, 8), 2.5, 2.5)
    elif name == "move":
        line(8, 2, 8, 14), line(2, 8, 14, 8)
        for a in ((8, 2, 6, 4), (8, 2, 10, 4), (8, 14, 6, 12), (8, 14, 10, 12), (2, 8, 4, 6),
                  (2, 8, 4, 10), (14, 8, 12, 6), (14, 8, 12, 10)):
            line(*a)
    elif name == "send":
        p.drawPolygon(QPointF(2, 3), QPointF(14.5, 8), QPointF(2, 13), QPointF(4.5, 8))
    p.end()
    return QIcon(pixmap)


def dot_icon():
    """Gray dot that turns green when its button is checked."""
    result = QIcon()
    for state, color in [(QIcon.State.Off, "#484f58"), (QIcon.State.On, GREEN)]:
        pixmap, p = canvas(16)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(color))
        p.drawEllipse(4, 4, 8, 8)
        p.end()
        result.addPixmap(pixmap, QIcon.Mode.Normal, state)
    return result


def number_icon(number):
    pixmap, p = canvas(20)
    p.setPen(QPen(QColor(BLUE), 1.3))
    p.drawEllipse(QRectF(1.5, 1.5, 17, 17))
    font = p.font()
    font.setPixelSize(11)
    font.setBold(True)
    p.setFont(font)
    p.drawText(QRectF(0, 0, 20, 20), Qt.AlignmentFlag.AlignCenter, str(number))
    p.end()
    return pixmap


class MouseArt(QWidget):
    """Top view of the mouse. Shows the light colours, or numbered buttons."""

    WIDEN = 1.17                      # horizontal stretch of the outline below
    LOGO = (QPointF(125, 286), 0.2)   # centre and size of the logo

    def __init__(self, numbered=False):
        super().__init__()
        self.numbered = numbered
        self.colors, self.level, self.parts = ["#30363d"], 0.0, False
        self.setMinimumSize(300, 390)

    def light(self, colors, level, parts=False):
        """parts: show each colour on its own stretch of the outline instead of blending them."""
        self.colors, self.level, self.parts = colors, level, parts
        self.update()

    def brush(self):
        """The light colour; several colours go around the mouse as one ring."""
        if len(self.colors) == 1:
            return QBrush(QColor(self.colors[0]))
        ring = QConicalGradient(QPointF(125, 200), 90)
        for i, color in enumerate(self.colors + self.colors[:1]):
            ring.setColorAt(i / len(self.colors), QColor(color))
        return QBrush(ring)

    def stroke(self, p, body, light, width):
        """Draw the outline in the light colour, or cut into one piece per loop colour."""
        cap = Qt.PenCapStyle.FlatCap if self.parts else Qt.PenCapStyle.RoundCap
        pen = lambda brush: QPen(brush, width, Qt.PenStyle.SolidLine, cap, Qt.PenJoinStyle.RoundJoin)
        p.setBrush(Qt.BrushStyle.NoBrush)
        if not self.parts:
            p.setPen(pen(light))
            p.drawPath(body)
            return
        for i, color in enumerate(self.colors):          # clockwise from the top
            piece = QPainterPath(body.pointAtPercent(i / len(self.colors)))
            for step in range(1, 33):
                piece.lineTo(body.pointAtPercent(min((i + step / 32) / len(self.colors), 1.0)))
            p.setPen(pen(QBrush(QColor(color))))
            p.drawPath(piece)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale = min(self.width() / 320, self.height() / 400)
        p.translate(self.width() / 2 - 125 * scale, self.height() / 2 - 191 * scale)
        p.scale(scale, scale)
        wide = QTransform().translate(125, 0).scale(self.WIDEN, 1).translate(-125, 0)
        at = lambda x, y: wide.map(QPointF(x, y))

        body = QPainterPath(QPointF(125, 20))
        body.cubicTo(185, 20, 202, 50, 200, 120)
        body.cubicTo(198, 170, 188, 190, 194, 250)
        body.cubicTo(202, 330, 170, 362, 125, 362)
        body.cubicTo(80, 362, 48, 330, 56, 250)
        body.cubicTo(62, 190, 52, 170, 50, 120)
        body.cubicTo(48, 50, 65, 20, 125, 20)
        body = wide.map(body)

        light = self.brush()
        if self.level:                                    # soft glow that follows the outline
            p.setOpacity(0.045 * self.level)
            for width in range(64, 4, -5):
                self.stroke(p, body, light, width)
            p.setOpacity(1)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#161b22"))
        p.drawPath(body)

        # honeycomb: only whole triangles that stay clear of the edge and the logo
        center = body.boundingRect().center()
        inner = QTransform().translate(center.x(), center.y()).scale(0.9, 0.94).translate(
            -center.x(), -center.y()).map(body)
        logo, size = self.LOGO
        p.setPen(QPen(QColor("#30363d"), 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for row in range(7):
            for col in range(-2, 11):
                x, y = 20 + col * 28 + (row % 2) * 14, 178 + row * 26
                corners = [QPointF(x, y), QPointF(x + 22, y), QPointF(x + 11, y + 19)]
                middle = QPointF(x + 11, y + 7)
                clear = (middle.x() - logo.x()) ** 2 + (middle.y() - logo.y()) ** 2 > 46 ** 2
                if clear and all(inner.contains(c) for c in corners):
                    p.drawPolygon(*corners)

        if self.level:
            self.stroke(p, body, light, 3.2 if self.parts else 2.2)
        else:
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor("#484f58"), 1.5))
            p.drawPath(body)

        p.setPen(QPen(QColor("#484f58"), 1.5))
        p.drawLine(125, 22, 125, 62)
        p.drawLine(125, 116, 125, 168)
        seam = QPainterPath(at(52, 150))
        seam.quadTo(at(125, 186), at(198, 150))
        p.drawPath(seam)
        p.setBrush(QColor("#21262d"))
        p.drawRoundedRect(QRectF(115, 60, 20, 56), 9, 9)      # wheel
        p.drawRoundedRect(QRectF(118, 128, 14, 24), 6, 6)     # top button
        for x, y in ((52, 162), (55, 208)):                   # side buttons
            c = at(x, y)
            p.drawRoundedRect(QRectF(c.x() - 5, c.y() - 20, 10, 40), 4, 4)

        # Endorfy logo: two mirrored halves
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(light if self.level else QBrush(QColor("#484f58")))
        p.setOpacity(0.4 + 0.6 * self.level if self.level else 1)
        shapes = ([(68, 76), (156, 28), (156, 236), (146, 236)],
                  [(28, 98), (70, 76), (78, 100), (78, 238), (156, 284), (156, 328), (28, 252)])
        for shape in shapes:
            for mirror in (False, True):
                p.drawPolygon(*[QPointF(logo.x() + ((336 - x if mirror else x) - 168) * size,
                                        logo.y() + (y - 178) * size) for x, y in shape])
        p.setOpacity(1)

        if self.numbered:
            points = [at(92, 88), at(158, 88), QPointF(125, 88), at(35, 162), at(38, 208), QPointF(125, 140)]
            for number, point in enumerate(points, 1):
                p.drawPixmap(point - QPointF(10, 10), number_icon(number))
        p.end()


class ShortcutDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Keyboard shortcut")
        self.code = None
        box = QVBoxLayout(self)
        box.setContentsMargins(24, 20, 24, 16)
        box.addWidget(QLabel(dot(YELLOW, "Press the shortcut now, for example Ctrl+Shift+A")))
        cancel = QPushButton("Cancel")
        cancel.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        cancel.clicked.connect(self.reject)
        box.addWidget(cancel, alignment=Qt.AlignmentFlag.AlignRight)
        QTimer.singleShot(0, self.grabKeyboard)

    def keyPressEvent(self, event):
        usage = usage_of(event)
        if usage is None or 0xe0 <= usage <= 0xe7:
            return
        held = event.modifiers()
        mods = sum(bit for bit, flag in ((1, Qt.KeyboardModifier.ControlModifier),
                                         (2, Qt.KeyboardModifier.ShiftModifier),
                                         (4, Qt.KeyboardModifier.AltModifier),
                                         (8, Qt.KeyboardModifier.MetaModifier)) if held & flag)
        self.code = bytes((0, mods, usage, 0)).hex()
        self.accept()

    def done(self, result):
        self.releaseKeyboard()
        super().done(result)


class MacroDialog(QDialog):
    def __init__(self, parent, macro):
        super().__init__(parent)
        self.setWindowTitle("Macro")
        self.resize(560, 500)
        self.macro = copy.deepcopy(macro)
        self.recording, self.last = False, 0.0
        box = QVBoxLayout(self)
        box.setContentsMargins(16, 14, 16, 14)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Step", "Key / movement", "Then wait (ms)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        box.addWidget(self.table)

        self.record = self.tool("Record", "record", self.toggle_record, RED)
        self.record.setCheckable(True)
        bar = QHBoxLayout()
        for widget in (self.record, self.tool("Mouse move", "move", self.add_move),
                       self.tool("Remove", "trash", self.remove)):
            bar.addWidget(widget)
        bar.addStretch()
        bar.addWidget(QLabel("Repeat"))
        self.loops = QSpinBox()
        self.loops.setRange(1, 255)
        self.loops.setValue(self.macro["loops"])
        bar.addWidget(self.loops)
        box.addLayout(bar)
        self.hint = QLabel(dot(MUTED, "Press Record, type, then press Stop."))
        self.hint.setObjectName("muted")
        box.addWidget(self.hint)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        for button in buttons.buttons():
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        buttons.accepted.connect(self.finish)
        buttons.rejected.connect(self.reject)
        box.addWidget(buttons)
        self.fill()

    def tool(self, text, name, action, color=MUTED):
        button = QPushButton(icon(name, color), text)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(lambda _: action())
        return button

    def fill(self):
        self.table.setRowCount(len(self.macro["events"]))
        for row, e in enumerate(self.macro["events"]):
            step = {"press": "▼ press", "release": "▲ release", "move": "✥ move"}[e["type"]]
            what = f"x {e['x']}, y {e['y']}" if e["type"] == "move" else KEY_NAMES.get(e["key"], hex(e["key"]))
            for column, text in enumerate((step, what)):
                item = QTableWidgetItem(text)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row, column, item)
            self.table.setItem(row, 2, QTableWidgetItem(str(e["delay"])))
        self.table.scrollToBottom()

    def read_delays(self):
        for row, e in enumerate(self.macro["events"]):
            text = self.table.item(row, 2).text().strip()
            if text.isdigit():
                e["delay"] = min(int(text), 600000)

    def toggle_record(self):
        self.read_delays()
        self.recording = not self.recording
        self.record.setChecked(self.recording)
        self.record.setText("Stop" if self.recording else "Record")
        self.hint.setText(dot(RED, "Recording. Everything you type goes into the macro.") if self.recording
                          else dot(MUTED, "Press Record, type, then press Stop."))
        self.last = 0.0
        if self.recording:
            self.grabKeyboard()
        else:
            self.releaseKeyboard()

    def capture(self, event, kind):
        usage = usage_of(event)
        if usage is None or event.isAutoRepeat():
            return
        now = time.monotonic()
        events = self.macro["events"]
        self.read_delays()
        if self.last and events:
            events[-1]["delay"] = max(10, round((now - self.last) * 100) * 10)
        self.last = now
        events.append({"type": kind, "key": usage, "delay": 10})
        self.fill()

    def keyPressEvent(self, event):
        if self.recording:
            self.capture(event, "press")
        else:
            super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        if self.recording:
            self.capture(event, "release")

    def add_move(self):
        self.read_delays()
        x, ok = QInputDialog.getInt(self, "Mouse movement", "Move right (negative = left):", 100, -32768, 32767)
        if ok:
            y, ok = QInputDialog.getInt(self, "Mouse movement", "Move down (negative = up):", 0, -32768, 32767)
        if ok:
            self.macro["events"].append({"type": "move", "x": x, "y": y, "delay": 10})
            self.fill()

    def remove(self):
        self.read_delays()
        rows = {index.row() for index in self.table.selectedIndexes()}
        self.macro["events"] = [e for i, e in enumerate(self.macro["events"]) if i not in rows]
        self.fill()

    def finish(self):
        self.read_delays()
        self.macro["loops"] = self.loops.value()
        try:
            if not self.macro["events"]:
                raise ValueError("The macro is empty.")
            liv.macro_data(self.macro)
        except ValueError as error:
            QMessageBox.warning(self, "Macro", str(error))
            return
        self.accept()

    def done(self, result):
        if self.recording:
            self.releaseKeyboard()
            self.recording = False
        super().done(result)


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setWindowTitle("Endorfy LIV Studio")
        self.loading = False
        self.name = ""
        self.profile, self.saved = copy.deepcopy(liv.DEFAULT), None
        self.sent = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(self.header())
        layout.addWidget(self.line())
        self.pages = QStackedWidget()
        for page in (self.lighting_page(), self.performance_page(), self.buttons_page()):
            self.pages.addWidget(page)
        body = QVBoxLayout()
        body.setContentsMargins(20, 16, 20, 16)
        body.addWidget(self.pages)
        layout.addLayout(body, 1)
        layout.addWidget(self.line())
        layout.addLayout(self.footer())

        self.watch = QTimer(self)
        self.watch.timeout.connect(self.check_mouse)
        self.watch.start(2000)
        self.check_mouse()
        self.list_profiles()

    # ---- building blocks
    def line(self):
        line = QFrame()
        line.setObjectName("line")
        line.setFixedHeight(1)
        return line

    def label(self, text, name=None):
        label = QLabel(text)
        if name:
            label.setObjectName(name)
        return label

    def button(self, text, action=None, name=None, checkable=False, picture=None):
        button = QPushButton(text)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setCheckable(checkable)
        if picture:
            button.setIcon(picture)
        if name:
            button.setObjectName(name)
        if action:
            button.clicked.connect(lambda _: action())
        return button

    def card(self, heading):
        card = QFrame()
        card.setObjectName("card")
        box = QVBoxLayout(card)
        box.setContentsMargins(14, 12, 14, 14)
        box.setSpacing(10)
        box.addWidget(self.label(dot(GREEN, heading), "heading"))
        return card, box

    def slider(self, low, high, changed):
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(low, high)
        slider.setPageStep(1)
        slider.valueChanged.connect(lambda value: None if self.loading else changed(value))
        return slider

    def swatch(self, action, size=30):
        swatch = self.button("", action)
        swatch.setFixedSize(size, size)
        return swatch

    def paint_swatch(self, swatch, color):
        swatch.setStyleSheet(
            f"QPushButton {{ background: {color}; border: 2px solid #30363d; padding: 0;"
            f" border-radius: {swatch.width() // 2}px; }} QPushButton:hover {{ border-color: white; }}")
        swatch.setToolTip(color)

    def pick(self, current):
        color = QColorDialog.getColor(QColor(current), self, "Colour",
                                      QColorDialog.ColorDialogOption.DontUseNativeDialog)
        return color.name() if color.isValid() else None

    # ---- header and footer
    def header(self):
        row = QHBoxLayout()
        row.setContentsMargins(20, 0, 20, 0)
        row.setSpacing(4)
        row.addWidget(self.label(dot(GREEN, "endorfy-liv-studio"), "title"))
        row.addSpacing(24)
        self.tabs = QButtonGroup(self)
        for number, (text, picture) in enumerate([("Lighting", "light"), ("Performance", "gauge"),
                                                  ("Buttons", "mouse")]):
            tab = self.button(text, lambda n=number: self.pages.setCurrentIndex(n), "tab", True, icon(picture))
            tab.setChecked(number == 0)
            self.tabs.addButton(tab, number)
            row.addWidget(tab)
        row.addStretch()
        self.connection = self.label("", "badge")
        row.addWidget(self.connection)
        return row

    def footer(self):
        row = QHBoxLayout()
        row.setContentsMargins(20, 12, 20, 12)
        row.addWidget(self.label("profile", "mono"))
        self.chooser = QComboBox()
        self.chooser.setMinimumWidth(180)
        self.chooser.activated.connect(lambda _: self.switch(self.chooser.currentText()))
        row.addWidget(self.chooser)
        row.addWidget(self.button("Save", self.save, picture=icon("save")))
        row.addWidget(self.button("New", self.new_profile, picture=icon("plus")))
        row.addWidget(self.button("Delete", self.delete_profile, picture=icon("trash")))
        row.addSpacing(12)
        self.state = self.label("", "badge")
        row.addWidget(self.state)
        row.addStretch()
        self.send_button = self.button("Apply to mouse", self.apply, "primary", picture=icon("send", "#ffffff"))
        self.send_button.setToolTip("The mouse cannot be read, so Apply replaces all of its settings with these.")
        row.addWidget(self.send_button)
        return row

    # ---- pages
    def lighting_page(self):
        page = QWidget()
        row = QHBoxLayout(page)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)

        card, box = self.card("effect")
        grid = QGridLayout()
        grid.setSpacing(6)
        self.effects = QButtonGroup(self)
        for number, name in enumerate(liv.EFFECTS):
            button = self.button(name, lambda n=number: self.edit("light", "effect", n), "effect", True,
                                 dot_icon())
            self.effects.addButton(button, number)
            grid.addWidget(button, number % 6, number // 6)
        box.addLayout(grid)
        box.addStretch()
        card.setFixedWidth(360)
        row.addWidget(card)

        self.art = MouseArt()
        row.addWidget(self.art, 1)

        card, box = self.card("settings")
        self.sliders, self.rows = {}, {}
        for key, title, low, high in (("brightness", "Brightness", 0, 255), ("speed", "Speed", 0, 4),
                                      ("length", "Trail length", 0, 4)):
            holder = QWidget()
            inner = QVBoxLayout(holder)
            inner.setContentsMargins(0, 0, 0, 0)
            inner.addWidget(self.label(title))
            self.sliders[key] = self.slider(low, high, lambda value, k=key: self.edit("light", k, value))
            inner.addWidget(self.sliders[key])
            box.addWidget(holder)
            self.rows[key] = holder

        holder = QWidget()
        inner = QVBoxLayout(holder)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(10)
        modes = QHBoxLayout()
        self.fixed = self.button("Fixed colour", lambda: self.edit("light", "loop", False), checkable=True,
                                 picture=dot_icon())
        self.loop = self.button("Colour loop", lambda: self.edit("light", "loop", True), checkable=True,
                                picture=dot_icon())
        modes.addWidget(self.fixed)
        modes.addWidget(self.loop)
        inner.addLayout(modes)
        inner.addWidget(self.label("fixed", "mono"))
        self.fixed_swatch = self.swatch(self.pick_fixed)
        inner.addWidget(self.fixed_swatch)
        inner.addWidget(self.label("loop", "mono"))
        grid = QGridLayout()
        self.palette_swatches = []
        for i in range(8):
            swatch = self.swatch(lambda n=i: self.pick_palette(n))
            grid.addWidget(swatch, i // 4, i % 4)
            self.palette_swatches.append(swatch)
        inner.addLayout(grid)
        box.addWidget(holder)
        self.rows["color"] = holder
        self.nothing = self.label("The lights are off.", "muted")
        box.addWidget(self.nothing)
        box.addStretch()
        card.setFixedWidth(290)
        row.addWidget(card)
        return page

    def performance_page(self):
        page = QWidget()
        row = QHBoxLayout(page)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)

        card, box = self.card("sensitivity (DPI)")
        top = QHBoxLayout()
        top.addWidget(self.label("Stages the top button cycles through"))
        top.addSpacing(12)
        self.count = QButtonGroup(self)
        for number in range(1, 7):
            button = self.button(str(number), lambda n=number: self.edit("dpi", "count", n), checkable=True)
            self.count.addButton(button, number)
            top.addWidget(button)
        top.addStretch()
        box.addLayout(top)
        self.stages = []
        for i in range(6):
            line = QHBoxLayout()
            line.setSpacing(12)
            color = self.swatch(lambda n=i: self.pick_stage(n), 18)
            slider = self.slider(1, 120, lambda value, n=i: self.set_stage(n, value * 100))
            spin = QSpinBox()
            spin.setRange(100, 12000)
            spin.setSingleStep(100)
            spin.setKeyboardTracking(False)
            spin.setFixedWidth(90)
            spin.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
            spin.valueChanged.connect(lambda value, n=i: None if self.loading else self.set_stage(n, value))
            line.addWidget(color)
            line.addWidget(self.label(f"{i + 1}", "mono"))
            line.addWidget(slider, 1)
            line.addWidget(spin)
            box.addLayout(line)
            self.stages.append((color, slider, spin))
        box.addStretch()
        row.addWidget(card, 1)

        card, box = self.card("mouse")
        box.addWidget(self.label("Polling rate"))
        line = QHBoxLayout()
        self.rates = QButtonGroup(self)
        for rate in liv.POLLING:
            button = self.button(f"{rate}", lambda r=rate: self.edit(None, "polling", r), checkable=True)
            self.rates.addButton(button, rate)
            line.addWidget(button)
        box.addLayout(line)
        box.addWidget(self.label("Hz", "mono"))
        box.addSpacing(12)
        self.response_label = self.label("")
        box.addWidget(self.response_label)
        self.response = self.slider(1, 20, lambda value: self.edit(None, "response", value))
        box.addWidget(self.response)
        note = self.label("Click response (debounce). Lower is faster; too low can cause double clicks.", "muted")
        note.setWordWrap(True)
        box.addWidget(note)
        box.addStretch()
        card.setFixedWidth(340)
        row.addWidget(card)
        return page

    def buttons_page(self):
        page = QWidget()
        row = QHBoxLayout(page)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(14)
        row.addWidget(MouseArt(numbered=True), 1)
        card, box = self.card("buttons")
        self.actions = []
        for number, name in enumerate(liv.BUTTON_NAMES):
            line = QHBoxLayout()
            line.setSpacing(10)
            badge = QLabel()
            badge.setPixmap(number_icon(number + 1))
            line.addWidget(badge)
            title = self.label(name)
            title.setFixedWidth(100)
            line.addWidget(title)
            button = self.button("", name="action")
            menu = QMenu(button)
            for group, actions in liv.ACTIONS.items():
                sub = menu.addMenu(group)
                for text, code in actions.items():
                    sub.addAction(text, lambda n=number, c=code: self.set_button(n, {"code": c}))
            menu.addSeparator()
            menu.addAction("Keyboard shortcut…", lambda n=number: self.choose_shortcut(n))
            menu.addAction("Macro…", lambda n=number: self.edit_macro(n))
            button.setMenu(menu)
            line.addWidget(button, 1)
            box.addLayout(line)
            self.actions.append(button)
        note = self.label("Macros work on up to three buttons. One button must stay Left click.", "muted")
        note.setWordWrap(True)
        box.addWidget(note)
        box.addStretch()
        card.setFixedWidth(520)
        row.addWidget(card)
        return page

    # ---- editing
    def edit(self, section, key, value):
        (self.profile[section] if section else self.profile)[key] = value
        self.refresh()

    def set_stage(self, number, value):
        self.profile["dpi"]["stages"][number] = round(value / 100) * 100
        self.refresh()

    def pick_fixed(self):
        color = self.pick(self.profile["light"]["color"])
        if color:
            self.profile["light"].update(color=color, loop=False)
            self.refresh()

    def pick_palette(self, number):
        color = self.pick(self.profile["light"]["palette"][number])
        if color:
            self.profile["light"]["palette"][number] = color
            self.refresh()

    def pick_stage(self, number):
        color = self.pick(self.profile["dpi"]["colors"][number])
        if color:
            self.profile["dpi"]["colors"][number] = color
            self.refresh()

    def set_button(self, number, value):
        self.profile["buttons"][number] = value
        self.refresh()

    def choose_shortcut(self, number):
        dialog = ShortcutDialog(self)
        if dialog.exec():
            self.set_button(number, {"code": dialog.code})

    def edit_macro(self, number):
        current = self.profile["buttons"][number].get("macro", {"loops": 1, "events": []})
        dialog = MacroDialog(self, current)
        if dialog.exec():
            self.set_button(number, {"macro": dialog.macro})

    def refresh(self):
        self.loading = True
        light, dpi = self.profile["light"], self.profile["dpi"]
        mode = light["effect"]
        controls = liv.CONTROLS[mode].split()
        self.effects.button(mode).setChecked(True)
        for key, holder in self.rows.items():
            holder.setVisible(key in controls)
        self.nothing.setVisible(mode == 0)
        for key, slider in self.sliders.items():
            slider.setValue(light[key])
        self.fixed.setChecked(not light["loop"])
        self.loop.setChecked(light["loop"])
        self.paint_swatch(self.fixed_swatch, light["color"])
        for swatch, color in zip(self.palette_swatches, light["palette"]):
            self.paint_swatch(swatch, color)
        rainbow = "color" not in controls or light["loop"]
        level = 0 if mode == 0 else (0.2 + 0.8 * light["brightness"] / 255 if "brightness" in controls else 1)
        # a colour loop shows its eight colours; effects without a colour choice show a plain rainbow
        loop = "color" in controls and light["loop"]
        colors = light["palette"] if loop else SPECTRUM if rainbow else [light["color"]]
        self.art.light(colors, level, loop)

        self.count.button(dpi["count"]).setChecked(True)
        for i, (color, slider, spin) in enumerate(self.stages):
            self.paint_swatch(color, dpi["colors"][i])
            slider.setValue(dpi["stages"][i] // 100)
            spin.setValue(dpi["stages"][i])
            for widget in (color, slider, spin):
                widget.setEnabled(i < dpi["count"])
        self.rates.button(self.profile["polling"]).setChecked(True)
        self.response.setValue(self.profile["response"])
        self.response_label.setText(f"Click response: {self.profile['response']}")
        for button, value in zip(self.actions, self.profile["buttons"]):
            button.setText(action_name(value))
        self.loading = False
        self.show_state()

    def show_state(self):
        saved = dot(GREEN, "saved") if self.profile == self.saved else dot(YELLOW, "not saved")
        sent = dot(GREEN, "on the mouse") if self.profile == self.sent else dot(MUTED, "not sent")
        self.state.setText(saved + "&nbsp;&nbsp;&nbsp;&nbsp;" + sent)

    # ---- profiles
    def path(self, name):
        return os.path.join(PROFILES, name + ".json")

    def list_profiles(self, select=None):
        os.makedirs(PROFILES, exist_ok=True)
        names = sorted(f[:-5] for f in os.listdir(PROFILES) if f.endswith(".json"))
        if not names:
            self.write("Default", liv.DEFAULT)
            names = ["Default"]
        self.chooser.clear()
        self.chooser.addItems(names)
        self.load(select or ("My settings" if "My settings" in names else names[0]))

    def load(self, name):
        try:
            profile = liv.load(self.path(name))
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Profile", f"Could not open {name}: {error}")
            return
        self.name, self.profile, self.saved = name, profile, copy.deepcopy(profile)
        self.chooser.setCurrentText(name)
        self.refresh()

    def keep_changes(self):
        """False if the user wants to stay on the unsaved profile."""
        if self.profile == self.saved:
            return True
        buttons = QMessageBox.StandardButton
        answer = QMessageBox.question(self, "Unsaved changes", f"Save the changes to {self.name}?",
                                      buttons.Save | buttons.Discard | buttons.Cancel)
        if answer == buttons.Save:
            self.save()
        return answer != buttons.Cancel

    def switch(self, name):
        if name != self.name and self.keep_changes():
            self.load(name)
        else:
            self.chooser.setCurrentText(self.name)

    def write(self, name, profile):
        os.makedirs(PROFILES, exist_ok=True)
        with open(self.path(name) + ".tmp", "w") as f:
            json.dump(profile, f, indent=1)
        os.replace(self.path(name) + ".tmp", self.path(name))

    def save(self):
        self.write(self.name, self.profile)
        self.saved = copy.deepcopy(self.profile)
        self.show_state()

    def new_profile(self):
        name, ok = QInputDialog.getText(self, "New profile", "Name (starts as a copy of this one):")
        name = name.strip().replace("/", "-")
        if ok and name:
            if os.path.exists(self.path(name)):
                QMessageBox.warning(self, "New profile", "A profile with that name already exists.")
                return
            self.write(name, self.profile)
            self.saved = copy.deepcopy(self.profile)
            self.list_profiles(name)

    def delete_profile(self):
        buttons = QMessageBox.StandardButton
        if QMessageBox.question(self, "Delete profile", f"Delete {self.name}?") == buttons.Yes:
            os.remove(self.path(self.name))
            self.list_profiles()

    # ---- mouse
    def check_mouse(self):
        node = liv.find()
        if not node:
            self.sent = None
            self.connection.setText(dot(RED, "Mouse not found"))
        elif not os.access(node, os.R_OK | os.W_OK):
            self.connection.setText(dot(YELLOW, "No permission (see README)"))
        else:
            self.connection.setText(dot(GREEN, "Mouse connected"))
        self.send_button.setEnabled(bool(node))

    def apply(self):
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        error = None
        try:
            liv.apply(self.profile)
        except (OSError, ValueError) as problem:
            error = str(problem)
        finally:
            QApplication.restoreOverrideCursor()
        if error:
            QMessageBox.warning(self, "Could not send", error)
        else:
            self.sent = copy.deepcopy(self.profile)
        self.show_state()

    def closeEvent(self, event):
        event.accept() if self.keep_changes() else event.ignore()


def dark_palette():
    """Colors for the parts the style sheet does not cover."""
    palette = QPalette()
    role = QPalette.ColorRole
    for name, color in [(role.Window, "#0d1117"), (role.WindowText, "#e6edf3"), (role.Base, "#0d1117"),
                        (role.AlternateBase, "#161b22"), (role.Text, "#e6edf3"), (role.Button, "#21262d"),
                        (role.ButtonText, "#e6edf3"), (role.Highlight, "#1f6feb"),
                        (role.HighlightedText, "#ffffff"), (role.ToolTipBase, "#21262d"),
                        (role.ToolTipText, "#e6edf3")]:
        palette.setColor(name, QColor(color))
    return palette


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setPalette(dark_palette())
    app.setStyleSheet(STYLE)
    app.setDesktopFileName("endorfy-liv-studio")
    window = Window()
    window.resize(1180, 720)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
