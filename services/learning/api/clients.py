import requests
from django.conf import settings


class UpstreamError(Exception):
    pass


def _get(url, authorization, params=None):
    try:
        response = requests.get(
            url,
            params=params,
            headers={"Authorization": authorization},
            timeout=settings.UPSTREAM_TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise UpstreamError(str(exc)) from exc
    if response.status_code != 200:
        raise UpstreamError(f"{url} responded with {response.status_code}")
    return response.json()


def has_premium_access(user_id, authorization):
    data = _get(f"{settings.BILLING_URL}/subscriptions/{user_id}", authorization)
    return bool(data["premium_access"])


def fetch_topic_questions(topic_id, authorization):
    return _get(
        f"{settings.QUESTION_BANK_URL}/questions",
        authorization,
        params={"topic_id": topic_id},
    )

