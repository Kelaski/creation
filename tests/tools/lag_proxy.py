"""UDP relay that adds latency and packet loss between one ENet client and the host.

    python -I tests/tools/lag_proxy.py --listen 27206 --target 27205 --delay-ms 75 --loss 0.05

The client connects to --listen; packets are forwarded to 127.0.0.1:--target and back. Each
direction is delayed by --delay-ms (so the round trip adds twice that) and dropped with
probability --loss. A datagram holding a number N, sent to --control, drops everything from the host
for the next N ms. Test tooling only: one client, localhost only.
"""
import argparse
import asyncio
import random


class Relay(asyncio.DatagramProtocol):
    def __init__(self, target, delay, loss):
        self.target = target
        self.delay = delay
        self.loss = loss
        self.client = None
        self.to_host = None
        self.blackout_until = 0.0  # loop time; host to client only

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        self.client = addr
        if random.random() < self.loss:
            return
        loop = asyncio.get_running_loop()
        loop.call_later(self.delay, self.to_host.transport.sendto, data, self.target)


class HostSide(asyncio.DatagramProtocol):
    def __init__(self, relay):
        self.relay = relay

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        r = self.relay
        if r.client is None or random.random() < r.loss:
            return
        loop = asyncio.get_running_loop()
        if loop.time() < r.blackout_until:
            return
        loop.call_later(r.delay, r.transport.sendto, data, r.client)


class Control(asyncio.DatagramProtocol):
    def __init__(self, relay):
        self.relay = relay

    def datagram_received(self, data, addr):
        self.relay.blackout_until = asyncio.get_running_loop().time() + int(data) / 1000.0


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--listen", type=int, required=True)
    ap.add_argument("--target", type=int, required=True)
    ap.add_argument("--delay-ms", type=float, default=75.0)
    ap.add_argument("--loss", type=float, default=0.05)
    ap.add_argument("--control", type=int, default=0)
    ap.add_argument("--seconds", type=float, default=60.0)
    a = ap.parse_args()
    random.seed(1)
    loop = asyncio.get_running_loop()
    target = ("127.0.0.1", a.target)
    _, relay = await loop.create_datagram_endpoint(
        lambda: Relay(target, a.delay_ms / 1000.0, a.loss), local_addr=("127.0.0.1", a.listen))
    _, host_side = await loop.create_datagram_endpoint(
        lambda: HostSide(relay), local_addr=("127.0.0.1", 0))
    relay.to_host = host_side
    if a.control:
        await loop.create_datagram_endpoint(lambda: Control(relay), local_addr=("127.0.0.1", a.control))
    await asyncio.sleep(a.seconds)


if __name__ == "__main__":
    asyncio.run(main())
