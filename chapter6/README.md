# Chapter 6: Distributed Python

**Scenario:** An online order travels through a shop's distributed services.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| Sockets | price list request and reply |
| Pyro4 remote objects and name server | `Department` |
| Pyro4 chain topology | sales -> warehouse -> shipping -> sales |
| Celery tasks | `invoice` |

## How to run
```bash
pip install -r requirements.txt
python implementation.py
```

## Notes
Everything runs on one computer. Celery uses an in-memory broker so that no RabbitMQ server is needed; the book uses RabbitMQ.
