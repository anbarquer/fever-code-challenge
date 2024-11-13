# -*- coding: utf-8 -*-

import random
from datetime import datetime, timedelta

from locust import HttpUser, TaskSet, task, between, FastHttpUser


class UserBehavior(FastHttpUser):
    def generate_random_date(self, start_date, end_date):
        """Generate a random date between start_date and end_date."""
        time_between_dates = end_date - start_date
        days_between_dates = time_between_dates.days
        random_number_of_days = random.randrange(days_between_dates)
        random_date = start_date + timedelta(days=random_number_of_days)
        return random_date.strftime('%Y-%m-%dT%H:%M:%SZ')

    @task
    def fetch_data(self):
        start_date = datetime(2020, 6, 30)
        end_date = datetime.utcnow()

        # Generate random start date
        start_random_date = self.generate_random_date(start_date, end_date)

        # Today's date in the required format
        end_random_date = end_date.strftime('%Y-%m-%dT%H:%M:%SZ')

        # Construct the URL
        url = f'http://0.0.0.0:5000/search/?starts_at={start_random_date}&ends_at={end_random_date}'

        # Perform the GET request
        with self.client.get(url, catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f'Failed with status code {response.status_code}')


class WebsiteUser(HttpUser):
    tasks = [UserBehavior]
    wait_time = between(1, 5)  # wait time between tasks in seconds
