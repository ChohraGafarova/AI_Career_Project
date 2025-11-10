from typing import Dict, List
from fastapi import WebSocket
from collections import defaultdict


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = defaultdict(list)
        self.user_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str, room: str):
        await websocket.accept()
        self.active_connections[room].append(websocket)
        self.user_connections[user_id] = websocket

    def disconnect(self, websocket: WebSocket, user_id: str, room: str):
        if websocket in self.active_connections.get(room, []):
            self.active_connections[room].remove(websocket)
        if user_id in self.user_connections:
            del self.user_connections[user_id]

    async def send_personal_message(self, message: str, user_id: str):
        websocket = self.user_connections.get(user_id)
        if websocket:
            await websocket.send_text(message)

    async def broadcast(self, message: str, room: str):
        connections = self.active_connections.get(room, [])
        for connection in connections:
            await connection.send_text(message)


socket_manager = ConnectionManager()
