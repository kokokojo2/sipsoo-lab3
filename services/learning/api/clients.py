import requests
from django.conf import settings


class UpstreamError(Exception):
    pass


def _request(url, authorization, params=None):
    try:
        return requests.get(
            url,
            params=params,
            headers={"Authorization": authorization},
            timeout=settings.UPSTREAM_TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise UpstreamError(str(exc)) from exc


def _get(url, authorization, params=None):
    response = _request(url, authorization, params)
    if response.status_code != 200:
        raise UpstreamError(f"{url} responded with {response.status_code}")
    return response.json()


def fetch_subscription(user_id, authorization):
    response = _request(f"{settings.BILLING_URL}/subscriptions/{user_id}", authorization)
    if response.status_code == 404:
        return None
    if response.status_code != 200:
        raise UpstreamError(f"billing responded with {response.status_code}")
    return response.json()


def fetch_topic_questions(topic_id, authorization):
    return _get(
        f"{settings.QUESTION_BANK_URL}/questions",
        authorization,
        params={"topic_id": topic_id},
    )
