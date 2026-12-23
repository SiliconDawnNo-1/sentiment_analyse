import asyncio
import json
import uuid
from datetime import datetime, timezone

import aio_pika

AMQP_URL = "amqp://agent:agent123@localhost:5672/"
EXCHANGE_NAME = "agent.events"

async def publish_task(
    exchange,
    routing_key: str,
    agent: str,
    task: str,
):
    message = {
        "message_id": str(uuid.uuid4()),
        "task_id": str(uuid.uuid4()),
        "sender": "coordinator",
        "receiver": agent,
        "type": "agent.task",
        "payload": {"task": task},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    await exchange.publish(
        aio_pika.Message(
            body=json.dumps(message).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            message_id=message["message_id"],
        ),
        routing_key=routing_key,
        mandatory=True,
    )

    print(f"[Coordinator] Published: {message}")

async def main():
    connection = await aio_pika.connect_robust(AMQP_URL)

    async with connection:
        channel = await connection.channel()

        exchange = await channel.declare_exchange(
            EXCHANGE_NAME,
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )

        await publish_task(
            exchange,
            "agent.sql.execute",
            "sql-agent",
            "查询最近 30 天的销售额",
        )

        await publish_task(
            exchange,
            "agent.review.validate",
            "review-agent",
            "审核 SQL 查询结果是否符合指标定义",
        )

if __name__ == "__main__":
    asyncio.run(main())
