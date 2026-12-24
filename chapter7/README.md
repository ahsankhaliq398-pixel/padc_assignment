# Chapter 7: Cloud Computing

**Scenario:** A parcel price web service that can run in several places.

## Topics used
| Topic | Where it appears in `implementation.py` |
|---|---|
| Web application | Flask routes (the kind of app hosted on services such as PythonAnywhere) |
| Containers (Docker) | `Dockerfile` |
| Serverless | `lambda_handler()`, tried with a simulated event |

## How to run
```bash
pip install -r requirements.txt
python implementation.py            # demo
python implementation.py --serve    # web server on port 5000
docker build -t parcel .
docker run -p 5000:5000 parcel
```

## Notes
Nothing is deployed to a real cloud provider. The serverless part only imitates the AWS Lambda handler format.
