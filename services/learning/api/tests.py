from django.test import SimpleTestCase

from api import domain


class CategorizeTests(SimpleTestCase):
    def test_no_history_is_new(self):
        self.assertEqual(domain.categorize([]), domain.NEW)

    def test_last_wrong_is_weak(self):
        self.assertEqual(domain.categorize([True, True, False]), domain.WEAK)

    def test_single_correct_is_learning(self):
        self.assertEqual(domain.categorize([True]), domain.LEARNING)

    def test_wrong_then_correct_is_learning(self):
        self.assertEqual(domain.categorize([False, True]), domain.LEARNING)

    def test_two_correct_in_a_row_is_learned(self):
        self.assertEqual(domain.categorize([False, True, True]), domain.LEARNED)


class PickQuestionsTests(SimpleTestCase):
    def test_prefers_review_questions_then_new(self):
        categories = {
            1: domain.WEAK,
            2: domain.LEARNING,
            3: domain.NEW,
            4: domain.NEW,
            5: domain.LEARNED,
        }
        self.assertEqual(domain.pick_questions(categories, 5), [1, 2, 3, 4, 5])

    def test_review_share_limits_review_questions(self):
        categories = {1: domain.WEAK, 2: domain.WEAK, 3: domain.WEAK, 4: domain.NEW, 5: domain.NEW}
        self.assertEqual(domain.pick_questions(categories, 5)[:5], [1, 2, 3, 4, 5])
        self.assertEqual(domain.pick_questions(categories, 2), [1, 4])

    def test_fills_with_learned_when_nothing_else_left(self):
        categories = {1: domain.LEARNED, 2: domain.LEARNED, 3: domain.NEW}
        self.assertEqual(domain.pick_questions(categories, 3), [3, 1, 2])

    def test_never_returns_more_than_available(self):
        categories = {1: domain.NEW, 2: domain.WEAK}
        self.assertEqual(len(domain.pick_questions(categories, 10)), 2)
