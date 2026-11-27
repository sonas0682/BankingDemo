import asyncio, os, random

async def validate_login(username: str, incident: bool = False):
    # Deterministic optional incident marker lets the runner create a compact outage window.
    if incident or username.endswith('150'):
        await asyncio.sleep(0.08) # represents 3-6 seconds, compressed for a laptop demo
        raise TimeoutError('risk validation timed out')
    await asyncio.sleep(0.003 + random.random() * 0.01)
    return True
