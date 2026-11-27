import unittest

from gdo.dog_website.module_dog_website import module_dog_website


class DogWebsiteDependenciesTest(unittest.TestCase):
    def test_obsolete_chatgpt4o_is_not_required(self):
        self.assertNotIn('chatgpt4o', module_dog_website().gdo_dependencies())
