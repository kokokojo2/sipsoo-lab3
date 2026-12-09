import requests
from django.conf import settings

from api import request_id


class UpstreamError(Exception):
    pass


def _request(url, authorization, params=None):
    try:
        return requests.get(
            url,
            params=params,
            headers={"Authorization": authorization, "X-Request-ID": request_id.current.get()},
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
class RateLimited(UpstreamError):
    pass


def fetch_ai_explanation(question_id, authorization):
    try:
        response = requests.post(
            f"{settings.AI_URL}/explanations",
            json={"question_id": question_id},
            headers={"Authorization": authorization, "X-Request-ID": request_id.current.get()},
            timeout=settings.UPSTREAM_TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise UpstreamError(str(exc)) from exc
    if response.status_code == 429:
        raise RateLimited("ai assistant rate limit exceeded")
    if response.status_code != 200:
        raise UpstreamError(f"ai assistant responded with {response.status_code}")
    return response.json()["explanation"]


def fetch_static_explanations(question_ids, authorization):
    data = _get(
        f"{settings.QUESTION_BANK_URL}/questions/explanations",
        authorization,
        params={"ids": ",".join(str(i) for i in question_ids)},
    )
    return {item["question_id"]: item["explanation"] for item in data}
def fetch_statistics(user_id, authorization):
    return _get(f"{settings.STATISTICS_URL}/stats/{user_id}", authorization)


def fetch_topics(authorization):
    return _get(f"{settings.QUESTION_BANK_URL}/topics", authorization)
