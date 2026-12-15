from django.db import IntegrityError, transaction
from django.test.testcases import TestCase

from parsifal.apps.reviews.models import Article, DataExtraction, DataExtractionField
from parsifal.apps.reviews.tests.factories import ReviewFactory


class TestDataExtractionUniqueness(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.review = ReviewFactory()
        cls.article = Article.objects.create(review=cls.review, bibtex_key="Study2020", title="Study")
        cls.field = DataExtractionField.objects.create(
            review=cls.review, description="Field", field_type=DataExtractionField.STRING_FIELD, order=1
        )

    def test_second_row_for_same_article_and_field_is_rejected(self):
        DataExtraction.objects.create(article=self.article, field=self.field, value="first")
        with self.assertRaises(IntegrityError), transaction.atomic():
            DataExtraction.objects.create(article=self.article, field=self.field, value="second")

    def test_get_or_create_returns_existing_row(self):
        first, created_first = DataExtraction.objects.get_or_create(article=self.article, field=self.field)
        second, created_second = DataExtraction.objects.get_or_create(article=self.article, field=self.field)
        with self.subTest(msg="Only the first call creates the row"):
            self.assertTrue(created_first)
            self.assertFalse(created_second)
        with self.subTest(msg="Both calls return the same row"):
            self.assertEqual(first.pk, second.pk)
        with self.subTest(msg="Exactly one row exists"):
            self.assertEqual(1, DataExtraction.objects.filter(article=self.article, field=self.field).count())
