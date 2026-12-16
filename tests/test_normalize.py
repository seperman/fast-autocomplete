import pytest

from fast_autocomplete import AutoComplete
from fast_autocomplete.normalize import Normalizer

normalizer = Normalizer()
normalizer_unicode = Normalizer(
    valid_chars_for_string='زرتپبا'
)


class TestNormalizer:

    @pytest.mark.parametrize("name, expected_result", [
        ('type-r', 'type-r'),
        ('HONDA and Toyota!', 'honda and toyota'),
        (r'bmw? \#1', 'bmw 1'),
        (r'bmw? \#', 'bmw'),
        (None, ''),
    ])
    def test_remove_any_special_character(self, name, expected_result):
        result = normalizer.remove_any_special_character(name)
        assert expected_result == result

    @pytest.mark.parametrize("name, extra_chars, expected_result", [
        ('type-r', None, 'type r'),
        ('HONDA and Toyota!', None, 'honda and toyota'),
        (r'bmw? \#1', None, 'bmw 1'),
        (r'bmw? \#', None, 'bmw'),
        (r'bmw? \#', {'#'}, 'bmw #'),
        (None, None, ''),
    ])
    def test_normalize_node_name(self, name, extra_chars, expected_result):
        result = normalizer.normalize_node_name(name, extra_chars=extra_chars)
        assert expected_result == result

    @pytest.mark.parametrize("name, extra_chars, expected_result", [
        ('درپب', None, 'رپب'),
    ])
    def test_normalize_unicode_node_name(self, name, extra_chars, expected_result):
        result = normalizer_unicode.normalize_node_name(name, extra_chars=extra_chars)
        assert expected_result == result

    def test_normalizer_cache_isolated_across_instances(self):
        default_norm = Normalizer()
        persian_norm = Normalizer(valid_chars_for_string='زرتپبا')
        assert default_norm.normalize_node_name('درپب') == ''
        assert persian_norm.normalize_node_name('درپب') == 'رپب'

    def test_normalizer_cache_key_does_not_collide_name_and_extra_chars(self):
        norm = Normalizer()
        assert norm.normalize_node_name('a', extra_chars='b') == 'a'
        assert norm.normalize_node_name('ab') == 'ab'
        assert norm.normalize_node_name('ab', extra_chars={'#'}) == 'ab'
        assert norm.normalize_node_name('a#b', extra_chars={'#'}) == 'a#b'
        assert norm.normalize_node_name('a#b', extra_chars='') == 'ab'
        assert norm.normalize_node_name('a#b', extra_chars='') == 'ab'

    def test_autocomplete_normalizer_caches_stay_isolated(self):
        ac_default = AutoComplete(words={'hello': {'count': 1}})
        ac_custom = AutoComplete(
            words={'درپب': {'count': 1}, 'رپب': {'count': 1}},
            valid_chars_for_string='زرتپبا',
        )
        assert ac_default.normalizer.normalize_node_name('درپب') == ''
        assert ac_custom.normalizer.normalize_node_name('درپب') == 'رپب'
