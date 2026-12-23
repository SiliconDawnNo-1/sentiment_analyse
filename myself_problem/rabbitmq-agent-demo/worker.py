import asyncio
import json
import sys

import aio_pika

AMQP_URL = "amqp://agent:agent123@localhost:5672/"
EXCHANGE_NAME = "agent.events"

AGENTS = {
    "sql": {
        "queue": "sql.queue",
        "routing_key": "agent.sql.*",
    },
    "review": {
        "queue": "review.queue",
        "routing_key": "agent.review.*",
    },
}

async def handle_task(agent: str, message: dict):
    task = message["payload"]["task"]

    print(f"\n[{agent}] Received task: {task}")

    await asyncio.sleep(2)

    print(f"[{agent}] Task completed: {message['task_id']}")

async def main(agent: str):
    config = AGENTS[agent]

    connection = await aio_pika.connect_robust(AMQP_URL)

    async with connection:
        channel = await connection.channel()

        await channel.set_qos(prefetch_count=1)

        exchange = await channel.declare_exchange(
            EXCHANGE_NAME,
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )

        queue = await channel.declare_queue(
            config["queue"],
            durable=True,
        )

        await queue.bind(
            exchange,
            routing_key=config["routing_key"],
        )

        print(f"[{agent}] Waiting for tasks...")
        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process(requeue=False):
                    data = json.loads(message.body)
                    await handle_task(agent, data)

if __name__ == "__main__":
    agent_name = sys.argv[1]

    if agent_name not in AGENTS:
        raise ValueError("Use: python worker.py sql|review")

    asyncio.run(main(agent_name))
