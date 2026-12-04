import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message
from .models import User

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user.is_authenticated:
            sender = user.id
            receiver_username = self.scope["url_route"]["kwargs"]["receiver"]
            receiver = await self.get_receiver(receiver_username)
            
            if receiver is None:
                await self.close()
                return
            
            self.room_name = "_".join(map(str, sorted([sender, receiver.id])))
            self.room_group_name = f"chat_{self.room_name}" 
            

            # Unirse al grupo
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )

            print(f"✅ Connected to room: {self.room_name}")

            await self.accept()
        else: 
            await self.close()

    async def disconnect(self, close_code):
        print("Socket cerrado con código:", close_code)
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # 📩 recibir mensaje desde JS
    async def receive(self, text_data):
        # 1. Obtener datos del mensaje
        data = json.loads(text_data)
        msg_type = data.get("type", "text")
        message = data.get("message")
        audio_url = data.get("audio_url")

        # 2. Identificar remitente
        user = self.scope["user"]
        sender = user.username

        # 3. Obtener destinatario
        receiver = await self.get_receiver(data.get("to"))
        
        if receiver is None:
            return

        # 4. Enviar mensaje al grupo del chat
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "data": data,
                "sender": sender,
                "msg_type": msg_type,
            }
        )

        # 5. Enviar notificación al destinatario
        await self.channel_layer.group_send(
            f"user_{receiver.username}",
            {
                "type": "notify",
                "data": {
                    "type": "chat_message",
                    "from": sender,
                    "message": message,
                    "audio_url": audio_url,
                }
            }
        )

        # 6. Guardar mensaje en la base de datos
        await self.save_message(sender, receiver, message)

        # 7. Registrar operación
        print(
            f"📩 Mensaje enviado al grupo {self.room_group_name}: "
            f"{message} de {sender}"
        )
                
    @database_sync_to_async
    def save_message(self, sender, receiver, content):
        return Message.objects.create(
            sender=sender,
            receiver=receiver,
            content=content
    )
        
    @database_sync_to_async
    def get_receiver(self, username):
        try: 
            return User.objects.get(username=username)
        except User.DoesNotExist:
            return None
    
    # 📤 enviar mensaje al frontend
    async def chat_message(self, event):
        try:
            await self.send(text_data=json.dumps({
                'message': event['data'].get('message'),
                'sender': event['sender'],
                'msg_type': event['msg_type'],
                "audio_url": event['data'].get('audio_url', None)
            }))
        except Exception as e:
            print("❌ Error enviando mensaje:", e)

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user.is_authenticated:
            
            self.username = user.username
            self.room_group_name = f"user_{self.username}"
            print(f"✅ Connected to notifications for user: {self.username}")
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            
            await self.accept()
        else: 
            await self.close()
        
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
        )

    async def notify(self, event):
        print(f"Notificación recibida 🔵, {event}")
        await self.send(text_data=json.dumps(event["data"]))