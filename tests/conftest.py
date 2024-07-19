# -*- coding: utf-8 -*-

import pytest


@pytest.fixture(scope='session')
def celery_config() -> dict:
    return {
        'broker_url': 'memory://',
        'result_backend': 'cache+memory://'
    }
