NEW = "new"
WEAK = "weak"
LEARNING = "learning"
LEARNED = "learned"

REVIEW_SHARE = 0.6


def categorize(results):
    if not results:
        return NEW
    if not results[-1]:
        return WEAK
    if len(results) >= 2 and results[-2]:
        return LEARNED
    return LEARNING


def pick_questions(categories, count):
    by_category = {
        name: [question_id for question_id, value in categories.items() if value == name]
        for name in (WEAK, LEARNING, NEW, LEARNED)
    }
    review = by_category[WEAK] + by_category[LEARNING]
    fresh = by_category[NEW]

    chosen = review[: round(count * REVIEW_SHARE)]
    chosen += fresh[: count - len(chosen)]

    leftovers = [
        question_id
        for question_id in review + fresh + by_category[LEARNED]
        if question_id not in chosen
    ]
    chosen += leftovers[: count - len(chosen)]
    return chosen
