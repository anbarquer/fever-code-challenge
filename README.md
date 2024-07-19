# Fever code challenge - Solution

See the challenge requirements in [this document](CHALLENGE.md)

## Contents

* [Prerequisites](#prerequisites)
* [Deployment](#deployment)
* [Local development](#local-development)
* [Challenge setup](#challenge-setup)
* [Challenge commentary](#challenge-commentary)
* [CLI commands](#cli-commands)
* [Caveats](#caveats)
* [Swagger UI](#swagger-ui)
* [Code style](#code-style)
* [License](#license)
* [Versioning](#versioning)
* [Acknowledgments](#acknowledgments)

## Prerequisites

### Python

You can use [pyenv](https://github.com/pyenv/pyenv) to manage multiple Python interpreters. This project uses Python **v3.11.X**

[Pyenv command examples](https://github.com/pyenv/pyenv/blob/master/COMMANDS.md)

### Poetry

Before installing any dependencies, it is recommended to create a Python virtual environment first.

#### Install

```bash
python3 -m pip install -U poetry
```

[More info](https://python-poetry.org/docs/#installation)

#### Usage

* Activate the virualenv run: ``poetry shell``
* Deactivate virtualenv: ``exit``
* Install all dependencies: ``poetry install``
* Install only production dependencies: ``poetry install --only main``

### Docker

#### Install

Install Docker using this [guide](https://docs.docker.com/engine/install/).

### Compose plugin

Install Compose plugin using this [guide](https://docs.docker.com/compose/install/linux/)

#### Post-installation steps (optional)

It is recommended to add Docker to the sudoers group to be able to execute Docker commands without sudo [more info](https://docs.docker.com/engine/install/linux-postinstall/).

### Kubectl

Learn how to install and configure ``kubectl`` with [this guide](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/)

## Deployment

### K8s files

```plaintext
kubernetes/
├── dev
│   ├── api
│   │   ├── autoscaler.yml
│   │   ├── deployment.yml
│   │   └── service.yml
│   ├── cron
│   │   ├── deployment.yml
│   ├── config.yml
│   ├── monitor
│   │   ├── deployment.yml
│   │   └── service.yml
│   ├── namespace.yml
│   ├── secret.yml
│   └── worker
│       ├── autoscaler.yml
│       └── deployment.yml
└── prod
    ├── api
    │   ├── autoscaler.yml
    │   ├── deployment.yml
    │   └── service.yml
    ├── cron
    │   ├── deployment.yml
    ├── config.yml
    ├── monitor
    │   ├── deployment.yml
    │   └── service.yml
    ├── namespace.yml
    ├── secret.yml
    └── worker
        ├── autoscaler.yml
        └── deployment.yml
```

To deploy the new service version, maintain multiple folders with all the needed K8s files:

- ``kubernetes/api``: K8s files for the Fever code challenge API
- ``kubernetes/worker``: K8s files for the Fever code challenge worker
- ``kubernetes/monitor``: K8s files for the Fever code challenge flower monitor
- ``kubernetes/cron``: K8s files for the Fever code challenge cron

The common files that must be used before deploying those are stored in the root folder for every environment ``dev/prod``

### Manual

First, make sure you're in the correct cluster with this command:

```bash
kubectl config current-context
```

**IMPORTANT**: Use this command before applying any manifest because you may be deploying in the wrong cluster

You can deploy this service following these steps one by one. The files are duplicated for each environment ``dev/prod``

- API:
  - Deployment: ``kubectl apply -f kubernetes/api/<env>/deployment.yml``
  - Service: ``kubectl apply -f kubernetes/api/<env>/service.yml``
  - HPA: ``kubectl apply -f kubernetes/api/<env>/autoscaler.yml``
- Worker:
  - Deployment: ``kubectl apply -f kubernetes/worker/<env>/deployment.yml``
  - HPA: ``kubectl apply -f kubernetes/api/<env>/autoscaler.yml``
- Monitor:
  - Deployment: ``kubectl apply -f kubernetes/worker/<env>/deployment.yml``
  - Service: ``kubectl apply -f kubernetes/api/<env>/service.yml``
- Cron:
  - Deployment: ``kubectl apply -f kubernetes/cron/<env>/deployment.yml``
- Common:
  - Secrets: ``kubectl apply -f kubernetes/<env>/secret.yml``
  - ConfigMap: ``kubectl apply -f kubernetes/<env>/config.yml``
  - Namespace: ``kubectl apply -f kubernetes/<env>/namespace.yml``

* ``env=<dev/prod>``

**IMPORTANT**: If this is the first time deploying this, you need to create the common K8s objects first. For the worker autoscaler, use a special scaled object so that you must install [KEDA](https://keda.sh/) in your cluster

You can apply all of them with this command, but it can be error-prone:

```bash
for file in `find kubernetes/<env> -type f -name "*.yml"`; do kubectl apply -f $file; done
```

* ``env=<dev/prod>``

Then, restart the deployments with this command:

```bash
kubectl rollout restart deployment `grep -rnw 'kubernetes/<env>' -e 'deployment$' | grep deployment.yml | cut -d ":" -f 4 | sort -u` -n <namespace>
```

* ``namespace=<dev/prod>``

## Local development

### Makefile

There is a ``Makefile`` with the following recipes that may help in your local development process:

```plaintext
* clean                          Remove all build, test, coverage and Python artifacts
* clean-build                    Remove build artifacts
* clean-pyc                      Remove Python file artifacts
* clean-test                     Remove test and coverage artifacts
* lint                           Analyze code with flake8
* coverage                       Code coverage
* test                           Run tests with pytest
* requirements                   Install requirements (main only)
* requirements-dev               Install all requirements
* docker-build                   Build Docker image for the API service
* docker-run                     Run Docker image for the API service
* run                            Run the complete service stack from docker-compose
* stop                           Stop the complete local stack from docker-compose
* load-challenge-data            Load sample challenge data
```

### Local environment setup

If you have installed ``pyenv``, you can install a new interpreter with this:

```bash
pyenv global 3.11
```

If everything goes well, then you can create a virtualenv in your root project folder:

```bash
python3 -m venv env
```

Activate it and install the required dependencies:

```bash
. env/bin/activate
python3 -m pip install --upgrade pip poetry
python3 -m poetry install --no-root
```

Then you can test your local environment setup with some ``make`` recipes like this:

```bash
make test
```

Or this:

```bash
make coverage
```

If there is no error then you're ready to go.

## Challenge setup

### Set up local environment

Once you have installed all the prerequisites, to set up the challenge, you can do the following:

* Deploy local stack:

```bash
make run
```

* Load challenge data:

```bash
make load-challenge-data
```
If everything goes as expected, you will see something like this:

```plaintext
/fever-code-challenge$ make load-challenge-data
INFO:    cli:2024-07-19 18:50:49:load.py:28:Loading some event test data in folder ./app/core/commands/data
INFO:    cli:2024-07-19 18:50:49:load.py:31:response_0.xml file found. Loading events...
2024-07-19 18:50:49,416 INFO sqlalchemy.engine.Engine select pg_catalog.version()
2024-07-19 18:50:49,416 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,418 INFO sqlalchemy.engine.Engine select current_schema()
2024-07-19 18:50:49,418 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,419 INFO sqlalchemy.engine.Engine show standard_conforming_strings
2024-07-19 18:50:49,419 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,420 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2024-07-19 18:50:49,420 INFO sqlalchemy.engine.Engine INSERT INTO events (event_id, title, start_date, start_time, end_date, end_time, min_price, max_price) VALUES (291, 'Camela en concierto', '2021-06-30', '21:00:00', '2021-06-30', '21:30:00', 15.0, 30.0), (1591, 'Los Morancos', '2021-07-31', '20:00:00', '2021-07-31', '21:00:00', 65.0, 75.0) ON CONFLICT (event_id, start_date, start_time) DO UPDATE SET title = EXCLUDED.title, start_date = EXCLUDED.start_date, start_time = EXCLUDED.start_time, end_date = EXCLUDED.end_date, end_time = EXCLUDED.end_time, min_price = EXCLUDED.min_price, max_price = EXCLUDED.max_price;
2024-07-19 18:50:49,420 INFO sqlalchemy.engine.Engine [generated in 0.00010s] ()
2024-07-19 18:50:49,424 INFO sqlalchemy.engine.Engine COMMIT
INFO:    cli:2024-07-19 18:50:49:load.py:31:response_1.xml file found. Loading events...
2024-07-19 18:50:49,462 INFO sqlalchemy.engine.Engine select pg_catalog.version()
2024-07-19 18:50:49,462 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,463 INFO sqlalchemy.engine.Engine select current_schema()
2024-07-19 18:50:49,463 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,464 INFO sqlalchemy.engine.Engine show standard_conforming_strings
2024-07-19 18:50:49,464 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,465 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2024-07-19 18:50:49,465 INFO sqlalchemy.engine.Engine INSERT INTO events (event_id, title, start_date, start_time, end_date, end_time, min_price, max_price) VALUES (291, 'Camela en concierto', '2021-06-30', '21:00:00', '2021-06-30', '22:00:00', 15.0, 30.0), (322, 'Pantomima Full', '2021-02-10', '20:00:00', '2021-02-10', '21:30:00', 55.0, 55.0), (1591, 'Los Morancos', '2021-07-31', '20:00:00', '2021-07-31', '21:00:00', 65.0, 75.0) ON CONFLICT (event_id, start_date, start_time) DO UPDATE SET title = EXCLUDED.title, start_date = EXCLUDED.start_date, start_time = EXCLUDED.start_time, end_date = EXCLUDED.end_date, end_time = EXCLUDED.end_time, min_price = EXCLUDED.min_price, max_price = EXCLUDED.max_price;
2024-07-19 18:50:49,465 INFO sqlalchemy.engine.Engine [generated in 0.00010s] ()
2024-07-19 18:50:49,470 INFO sqlalchemy.engine.Engine COMMIT
INFO:    cli:2024-07-19 18:50:49:load.py:31:response_2.xml file found. Loading events...
2024-07-19 18:50:49,507 INFO sqlalchemy.engine.Engine select pg_catalog.version()
2024-07-19 18:50:49,507 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,508 INFO sqlalchemy.engine.Engine select current_schema()
2024-07-19 18:50:49,508 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,509 INFO sqlalchemy.engine.Engine show standard_conforming_strings
2024-07-19 18:50:49,509 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,510 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2024-07-19 18:50:49,510 INFO sqlalchemy.engine.Engine INSERT INTO events (event_id, title, start_date, start_time, end_date, end_time, min_price, max_price) VALUES (291, 'Camela en concierto', '2021-06-30', '21:00:00', '2021-06-30', '22:00:00', 15.0, 30.0), (1591, 'Los Morancos', '2021-07-31', '20:00:00', '2021-07-31', '21:20:00', 65.0, 75.0) ON CONFLICT (event_id, start_date, start_time) DO UPDATE SET title = EXCLUDED.title, start_date = EXCLUDED.start_date, start_time = EXCLUDED.start_time, end_date = EXCLUDED.end_date, end_time = EXCLUDED.end_time, min_price = EXCLUDED.min_price, max_price = EXCLUDED.max_price;
2024-07-19 18:50:49,510 INFO sqlalchemy.engine.Engine [generated in 0.00009s] ()
2024-07-19 18:50:49,514 INFO sqlalchemy.engine.Engine COMMIT
INFO:    cli:2024-07-19 18:50:49:load.py:31:response_3.xml file found. Loading events...
2024-07-19 18:50:49,551 INFO sqlalchemy.engine.Engine select pg_catalog.version()
2024-07-19 18:50:49,551 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,553 INFO sqlalchemy.engine.Engine select current_schema()
2024-07-19 18:50:49,553 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,554 INFO sqlalchemy.engine.Engine show standard_conforming_strings
2024-07-19 18:50:49,554 INFO sqlalchemy.engine.Engine [raw sql] ()
2024-07-19 18:50:49,554 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2024-07-19 18:50:49,555 INFO sqlalchemy.engine.Engine INSERT INTO events (event_id, title, start_date, start_time, end_date, end_time, min_price, max_price) VALUES (291, 'Camela en concierto', '2021-06-30', '21:00:00', '2021-06-30', '21:30:00', 15.0, 30.0), (1591, 'Los Morancos', '2021-07-31', '20:00:00', '2021-07-31', '21:00:00', 65.0, 75.0) ON CONFLICT (event_id, start_date, start_time) DO UPDATE SET title = EXCLUDED.title, start_date = EXCLUDED.start_date, start_time = EXCLUDED.start_time, end_date = EXCLUDED.end_date, end_time = EXCLUDED.end_time, min_price = EXCLUDED.min_price, max_price = EXCLUDED.max_price;
2024-07-19 18:50:49,555 INFO sqlalchemy.engine.Engine [generated in 0.00009s] ()
2024-07-19 18:50:49,559 INFO sqlalchemy.engine.Engine COMMIT
INFO:    cli:2024-07-19 18:50:49:__init__.py:25:DONE. Elapsed: 0:00:00.318505

```

Then you can see the API docs at ``http://0.0.0.0:5000/docs`` and test the endpoints. For the update/creation of events, a celery worker is being used, but there is a flower monitor to see what is happening at ``http://0.0.0.0:5555``

**IMPORTANT**: For the sake of convenience, the worker is configured to fetch data from an external event source API in XML every 10 seconds using a cron job. You can modify this setting in the ``SCHEDULE_PERIOD`` config value (integer in seconds).

### E2E tests

* Get all the events for dates between ``2021-02-10T00:00:00Z`` and ``2022-07-31T20:00:00Z``

```bash
curl -X 'GET' \
  'http://0.0.0.0:5000/search/?starts_at=2021-02-10T00%3A00%3A00Z&ends_at=2022-07-31T20%3A00%3A00Z' \
  -H 'accept: application/json'
```

If everything worked as expected, you will receive a response with a payload like this:

```plaintext
{
  "data": {
    "events": [
      {
        "id": "3ed21816-c313-46dd-9c9c-9031bfd9ed5b",
        "title": "Concert 1",
        "start_date": "2021-03-30",
        "start_time": "20:00:00",
        "end_date": "2021-03-30",
        "end_time": "22:00:00",
        "min_price": 10.0,
        "max_price": 35.0
      },
    (...)
    ]
  },
  "error": null
}
```

* Get all the events for dates between ``2025-02-10T00:00:00Z`` and ``2026-07-31T20:00:00Z``

```bash
curl -X 'GET' \
  'http://0.0.0.0:5000/search/?starts_at=2025-02-10T00%3A00%3A00Z&ends_at=2026-07-31T20%3A00%3A00Z' \
  -H 'accept: application/json'
```

If everything worked as expected, you will receive a empty response with a payload like this:

```plaintext
{
  "data": {
    "events": []
  },
  "error": null
}
```

* Access to ``http://0.0.0.0:5555``. In the tasks tab you'll see something like this:

|                  Name                   |                 UUID                 |  State  | args | kwargs | Result |        Received         |         Started         | Runtime   |      Worker         |
|:---------------------------------------:|:------------------------------------:|:-------:|:----:|:------:|:------:|:-----------------------:|:-----------------------:|:---------:|:-------------------:|
| app.task.search.task_load_external_data | 5474cbaf-5dfc-4d02-8474-6a08c8c94a2a | Success |  ()  |   {}   |  None  | 2024-07-19 19:01:36.417 | 2024-07-19 19:01:36.420 |   0.46    | celery@6cf5047dea94 |
| app.task.search.task_load_external_data | 378d91c2-8794-4a53-9650-2a3344a655c6 | Success |  ()  |   {}   |  None  | 2024-07-19 19:01:26.414 | 2024-07-19 19:01:26.414 |   0.76    | celery@6cf5047dea94 |

This means that the worker is executing as expected using a Celery beat with a cronjob with a scheduled period of 10 seconds. You can modify this setting in the ``SCHEDULE_PERIOD`` config value (integer in seconds).

## Challenge commentary

### How this app should be configured/deployed in production

This app is intended to be deployed in a Kubernetes cluster, but in order to do so, we have to take into account the following items:

* Use a managed Redis instance: If you deploy your databases in your cluster, you have to configure all the volume-related Kubernetes objects like volumes, persistent volume claims, backup cron jobs... If you have any problems with your cluster, you can lose data and will use node resources. So, the best practice is to purchase a Redis cluster from your cloud provider, like ElastiCache in AWS.
  * Configure the related resources for this database like RDS in AWS.
* Services: Separate each part into different Dockerfiles. This project deploys all the services (REST API, worker, cron and monitor) with the same image, but that is not efficient. Once you have your Dockerfiles separated, you can:
  * Use different resources for the worker and the REST API with their own Kubernetes services and related objects.
  * Create rules at the load balancer level (or put them behind a proxy like Nginx) that forward the requests to the correct services. In this case, just use the worker service to index documents and the REST API one for the others.
  * If you have your worker/REST services separated, you can scale them using different approaches. I think scaling task-wise with KEDA for the workers and using plain resource autoscaler for the REST API is the best approach because every service will need different scaling solutions.
  * Configure ``BACKEND_CORS_ORIGINS`` to only allow request with controlled origins.
  * Do not expose service Swagger UI settings the ``OPENAPI_URL`` environment variable to an empty string.
* Deploy a dedicated flower monitor instance: Install a flower monitor in a separate deployment in your cluster and configure all your workers to use the same broker so that you can monitor all the tasks in one place.
* Load tests: Use [Locust](https://locust.io/) to conduct some kind of load testing on your services to estimate the best values for the resources/limits configurations and what kind of resource (CPU/RAM/jobs) you want to monitor to fire up the HPA/ScaledObject for the REST/worker services.
* Cache your Docker images in production with the `imagePullPolicy` property so that if you roll out your services, you avoid pulling the same image twice.
* In a real world example we can use and IDP like [AWS Cognito](https://aws.amazon.com/es/cognito/), [Keylcoak](https://www.keycloak.org/) or [Okta](https://www.okta.com/)
to store the username, password, roles, realms... In a centralized server that uses OIDC and decode the token in the client using one of the
well known endpoints.

### How do we know the app is healthy?

* There is a `health-check` endpoint that can be used for monitoring the service. Also, you can configure health checks in your LB like the [AWS LB controller](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v2.1/guide/ingress/annotations/#health-check). If you're hosted in AWS, you can use CloudWatch alarms to fire some kind of alerts if your service is not working as expected or offline.
* If you want a more fine-grained health check, you can add a "readiness" check for the external resources like a GET request to the DB instance (if using) or other external services.

### What kind of alerts might be useful in production?

* Use CloudWatch (or some service like that) to monitor using health checks. If there is some service that fails, you can make a phone call with [Twilio](https://www.twilio.com/docs/voice/tutorials/how-to-make-outbound-phone-calls/python) to someone, send an email, a Telegram message, or any other kind of means you may need.
* Set up Sentry for unexpected errors: Make sure you have your Sentry instance outside your cluster so that if there is any kind of issue, you can monitor what's happening. You can use a [self-hosted](https://github.com/getsentry/self-hosted) solution on an AWS EC2 instance and add it to the FastAPI services like this:

```bash
pip install --upgrade 'sentry-sdk[fastapi]'
```

```python
import os

SENTRY_DSN: str | None = os.environ.get('SENTRY_DSN', None)
SENTRY_ENVIRONMENT: str | None = os.environ.get('SENTRY_ENVIRONMENT', None)

if SENTRY_DSN is not None and SENTRY_ENVIRONMENT is not None:
    import sentry_sdk
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        environment=SENTRY_ENVIRONMENT,
        traces_sample_rate=1.0,  # You may change this to not log everything
    )
```

* Also, you can set up Sentry to create some kind of Slack/JIRA alerts to create automatic tickets to have one place to check the unexpected issues.
* Install the [Prometheus/Grafana](https://prometheus.io/docs/visualization/grafana/) stack with Helm in your cluster and add some kind of dashboards to see the resources usage.
* Use [Loki](https://github.com/grafana/loki) for distributed application logs.

### Any known bottlenecks to watch out for?

* Database: If you're using an AWS-backed PostgreSQL config, and you have a lot of I/O ops, maybe your instance won't scale the traffic. With Aurora RDS, you can hot swap instances and be able to process more operations.
* Nodes: If your deployment needs to allocate a lot of resources and your Kubernetes nodes configuration uses small instances, if you scale up, you may need more replicas. The daemon will attach a new node, and this can lead to refused requests. Make sure your nodes can hold enough service replicas to avoid this.
* Cache: Since we're using Redis for the Celery workers' backend, we can implement a cache in a separate database. We can include cache invalidation logic when we're updating the events to ensure that we're returning correct and updated event data.
* Connection pool: At scale, the database configuration may block new connections if too many are opened. Therefore, using a reusable connection pool for asynchronous database connections may be a good idea.

## CLI commands

### Add a new command

- Create a new file with the command name using underscores in ``app/core/commands`` folder.
- Write a ``Typer``command using ``@app.command()``, ``@measure`` and ``@run_async`` (this last one is only needed if your command uses async calls)
- Import the command group in ``manage.py``. e.g: ``from app.core.commands.users import app as user_commands``
- Add the new command in ``manage.py`` on a new line with ``app.add_typer(user_commands, name='users')``

### Commands

The commands will log all messages to the standard output (console) and to a file called ``command_logs.log``, which will be stored in the project root.

#### Load challenge data

This command uses the provided XML sources in the challenge to load that data into the events table in the database layer. You can check the files in ``./app/core/commands/data`` folder.

```bash
python3 manage.py data load-challenge-data
```

## Caveats

* This project uses ``SQLAlchemy`` to query the database with plain SQL, but we can adapt the code to use its ORM if needed. The ORM approach can provide a higher level of abstraction and may simplify database interactions by allowing us to work with Python objects instead of raw SQL queries. This change could improve code maintainability and leverage additional features provided by SQLAlchemy's ORM, such as automatic schema generation and complex query building.
* If we're going to use a relational solution for the data layer then include ``Alembic`` for migration handling and preserving the table column history.
* Create a load testing tool (or use [Locust](https://locust.io/)) to evaluate the service's scalability. You might consider tweaking the event loop settings to handle more requests without modifying the operational setup or the codebase. This can help ensure that the service performs well under high load and identify any bottlenecks or areas for improvement.
* Once you get the ORM up and running, get all the raw SQL queries and check the performance using ``EXPLAIN`` ([more details on SQL clause for PostgreSQL](https://www.postgresql.org/docs/current/sql-explain.html)) and see if we're using the ORM in the most performant manner.

## Swagger UI

If you have successfully built and run the project, you can check the API docs with [SwaggerUI](https://swagger.io/tools/swagger-ui/):

- ``/docs``
- ``/redoc``

## Code style

* This project follows the PEP8 coding style - [PEP8](https://www.python.org/dev/peps/pep-0008/)
* For the sake of convenience, there is an exception with the line length, extended to 120 characters. If this does not align with your code style standards, edit the ``setup.cfg`` file in the main project folder and remove the ``max-line-length`` line.

## License

This project is licensed under the MIT license - see the [LICENSE](LICENSE) file for details.

## Versioning

We use [SemVer](http://semver.org/) for versioning. The project is configured with [bump2version](https://pypi.org/project/bump2version/). When you bump a version for this project the tool changes the versioning for the ``pyproject.toml`` files and the Kubernetes for the prod environment. Also it's configured to push a new commit and tag with the version. Check the config in ``.bumpversion.cfg`` file.

## Acknowledgments

* Open source community
* [License chooser](https://choosealicense.com/)
* [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)
