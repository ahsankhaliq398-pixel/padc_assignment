"""
Chapter 6 - Distributed Python
Scenario: an online order travels through a shop's distributed services.
  1. socket  : the customer asks the shop server for the time and a price list
  2. Pyro4   : the order passes through a chain of remote objects
  3. Celery  : the invoice is calculated by a task worker
All services run on this computer so that one script shows the whole flow.
"""
import socket
import threading
import time

import Pyro4
import Pyro4.naming
from celery import Celery
from celery.contrib.testing.worker import start_worker

HOST = "127.0.0.1"
PRICE_LIST = "keyboard=2500\nmouse=900\nmonitor=30000\n"
DEPARTMENTS = ["sales", "warehouse", "shipping"]

# The in-memory broker needs no RabbitMQ/Redis server.
app = Celery("shop", broker="memory://", backend="cache+memory://")


@app.task(name="shop.invoice")
def invoice(prices):
    return sum(prices)


def shop_server(server):
    conn, _ = server.accept()
    with conn:
        request = conn.recv(1024).decode()
        print(f"server received: {request}")
        conn.sendall(f"TIME {time.ctime()}\n{PRICE_LIST}".encode())


def fetch_price_list():
    with socket.socket() as server:
        server.bind((HOST, 0))  # 0 = any free port
        server.listen()
        thread = threading.Thread(target=shop_server, args=(server,))
        thread.start()
        with socket.create_connection(server.getsockname()) as client:
            client.sendall(b"PRICES please")
            data = b""
            while chunk := client.recv(1024):
                data += chunk
        thread.join()
    first, *rows = data.decode().splitlines()
    print(f"client got {first}")
    return {name: int(price) for name, price in (row.split("=") for row in rows)}


@Pyro4.expose
class Department:
    """One link in a chain: adds its name and forwards to the next one."""

    def __init__(self, name, next_name, ns_port):
        self.name, self.next_name, self.ns_port = name, next_name, ns_port

    def process(self, trail):
        if self.name in trail:
            return trail + [f"closed at {self.name}"]
        print(f"{self.name} forwards the order to {self.next_name}")
        with Pyro4.locateNS(host=HOST, port=self.ns_port) as ns:
            uri = ns.lookup(f"shop.{self.next_name}")
        with Pyro4.Proxy(uri) as next_department:
            return next_department.process(trail + [self.name])


def send_through_chain():
    ns_uri, ns_daemon, _ = Pyro4.naming.startNS(host=HOST, port=0, enableBroadcast=False)
    daemon = Pyro4.Daemon(host=HOST)
    # the servers must be running before anyone asks them anything
    for d in (ns_daemon, daemon):
        threading.Thread(target=d.requestLoop, daemon=True).start()
    with Pyro4.locateNS(host=HOST, port=ns_uri.port) as ns:
        for i, name in enumerate(DEPARTMENTS):
            obj = Department(name, DEPARTMENTS[(i + 1) % len(DEPARTMENTS)], ns_uri.port)
            ns.register(f"shop.{name}", daemon.register(obj))
    try:
        with Pyro4.Proxy(f"PYRONAME:shop.{DEPARTMENTS[0]}@{HOST}:{ns_uri.port}") as first:
            return first.process([])
    finally:
        daemon.shutdown()
        ns_daemon.shutdown()


def main():
    print("=== 1. Sockets ===")
    prices = fetch_price_list()
    print(f"price list: {prices}")

    print("\n=== 2. Pyro4 chain ===")
    print(f"trail: {send_through_chain()}")

    print("\n=== 3. Celery task ===")
    with start_worker(app, pool="solo", perform_ping_check=False, loglevel="error"):
        result = invoice.delay([prices["keyboard"], prices["mouse"]])
        print(f"invoice total: Rs {result.get(timeout=30)}")


if __name__ == "__main__":
    main()
