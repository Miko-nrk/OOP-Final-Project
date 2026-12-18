import json
import os
import uuid

from PyQt5.QtCore import QObject, QByteArray, QTimer, QUrl, pyqtSignal
from PyQt5.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PyQt5.QtWebSockets import QWebSocket


SERVER = os.environ.get("EQUIP_SERVER", "localhost:3000")


class SyncClient(QObject):
    """Talks to the Node.js server: REST for saving/loading, WebSocket for live updates."""

    state_received = pyqtSignal(dict)
    conflict = pyqtSignal(dict)
    status = pyqtSignal(str)
    online = pyqtSignal(bool)

    def __init__(self, server=SERVER):
        super().__init__()
        self.http_url = f"http://{server}"
        self.ws_url = f"ws://{server}/ws"
        self.client_id = uuid.uuid4().hex[:8]
        self.revision = 0
        self.connected = False

        self.nam = QNetworkAccessManager(self)
        self.ws = QWebSocket()
        self.ws.connected.connect(self._on_connected)
        self.ws.disconnected.connect(self._on_disconnected)
        self.ws.error.connect(lambda *_: self._on_disconnected())
        self.ws.textMessageReceived.connect(self._on_message)

        self._retry = QTimer(self)
        self._retry.setSingleShot(True)
        self._retry.setInterval(3000)
        self._retry.timeout.connect(self.start)


    def start(self):
        self.ws.open(QUrl(self.ws_url))

    def _on_connected(self):
        self.connected = True
        self.online.emit(True)
        self.status.emit("Live - connected")
        self.pull()

    def _on_disconnected(self):
        if self.connected:
            self.connected = False
        self.online.emit(False)
        self.status.emit("Offline - saved locally")
        self._retry.start()


    def _on_message(self, text):
        try:
            msg = json.loads(text)
        except ValueError:
            return
        if msg.get("type") != "state":
            return
        self.revision = msg["revision"]
        if msg.get("clientId") != self.client_id:     # ignore echoes of our own save
            self.state_received.emit(msg)

    def pull(self):
        reply = self.nam.get(QNetworkRequest(QUrl(f"{self.http_url}/api/state")))
        reply.finished.connect(lambda r=reply: self._on_pull_done(r))

    def _on_pull_done(self, reply):
        if reply.error() == QNetworkReply.NoError:
            state = json.loads(bytes(reply.readAll()).decode("utf-8"))
            self.revision = state["revision"]
            self.state_received.emit(state)
        reply.deleteLater()


    def push(self, snapshot, event=None):
        if not self.connected:
            return
        payload = dict(snapshot, baseRevision=self.revision,
                       clientId=self.client_id, event=event)
        request = QNetworkRequest(QUrl(f"{self.http_url}/api/state"))
        request.setHeader(QNetworkRequest.ContentTypeHeader, "application/json")
        reply = self.nam.put(request, QByteArray(json.dumps(payload).encode("utf-8")))
        reply.finished.connect(lambda r=reply: self._on_push_done(r))

    def _on_push_done(self, reply):
        code = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
        body = bytes(reply.readAll()).decode("utf-8")
        try:
            data = json.loads(body) if body else {}
        except ValueError:
            data = {}

        if reply.error() == QNetworkReply.NoError:
            self.revision = data.get("revision", self.revision)
            self.status.emit("Live - synced")
        elif code == 409 and "state" in data:
            self.revision = data["state"]["revision"]
            self.conflict.emit(data["state"])
        else:
            self.status.emit("Sync failed - saved locally")
        reply.deleteLater()
