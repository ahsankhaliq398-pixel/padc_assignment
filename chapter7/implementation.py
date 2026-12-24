"""
Chapter 7 - Cloud Computing
Scenario: a small "parcel price" web service, ready to run locally,
inside a Docker container, or as a serverless function.
"""
import json
import os
import sys

from flask import Flask, jsonify, request

RATES = {"lahore": 150, "karachi": 200, "islamabad": 180}
app = Flask(__name__)


def quote(city, weight_kg):
    """Business logic shared by the web app and the serverless handler."""
    if city not in RATES:
        raise ValueError(f"unknown city: {city}")
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    return {"city": city, "weight_kg": weight_kg, "price": round(RATES[city] * weight_kg, 2)}


@app.route("/")
def home():
    return jsonify(service="parcel-quote", cities=list(RATES))


@app.route("/quote")
def web_quote():
    try:
        return jsonify(quote(request.args.get("city", "").lower(),
                             float(request.args.get("weight", 0))))
    except ValueError as error:
        return jsonify(error=str(error)), 400


def lambda_handler(event, context):
    """Same logic in the AWS Lambda (API Gateway) style."""
    params = event.get("queryStringParameters") or {}
    try:
        body = quote(params.get("city", "").lower(), float(params.get("weight", 0)))
        return {"statusCode": 200, "body": json.dumps(body)}
    except ValueError as error:
        return {"statusCode": 400, "body": json.dumps({"error": str(error)})}


def demo():
    print("=== Web application (Flask test client) ===")
    client = app.test_client()
    for url in ("/", "/quote?city=lahore&weight=2.5", "/quote?city=quetta&weight=1"):
        response = client.get(url)
        print(response.status_code, url, "->", response.get_json())

    print("\n=== Serverless handler (simulated event) ===")
    event = {"queryStringParameters": {"city": "karachi", "weight": "3"}}
    print(lambda_handler(event, None))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        app.run(host=os.environ.get("HOST", "127.0.0.1"), port=5000)
    else:
        demo()
