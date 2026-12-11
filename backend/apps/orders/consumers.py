import json
from channels.generic.websocket import AsyncWebsocketConsumer

class OrderTrackingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.order_id = self.scope['url_route']['kwargs']['order_id']
        self.room_group_name = f'order_{self.order_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        # Client messages can trigger ping-pong or query
        pass

    async def order_status_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'order_status_update',
            'status': event['status'],
            'order_id': event['order_id'],
            'payment_status': event.get('payment_status'),
            'delivery_otp': event.get('delivery_otp'),
            'partner_info': event.get('partner_info')
        }))

    async def assignment_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'assignment_update',
            'order_id': event['order_id'],
            'status': event.get('status'),
            'delivery_otp': event.get('delivery_otp'),
            'partner_info': event.get('partner_info')
        }))

    async def driver_location_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'driver_location_update',
            'latitude': event['latitude'],
            'longitude': event['longitude'],
            'order_id': event['order_id'],
            'recorded_at': event.get('recorded_at')
        }))

