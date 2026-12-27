# -*- coding: utf-8 -*-

import importlib

from .common import api

__search = importlib.import_module('a4kSubtitles.search')

__video = 'Alien.1986.1080p.BluRay.x264'

def __row(name, lang='English', rating=0):
    return {
        'service_name': 'svc',
        'service': 'svc',
        'lang': lang,
        'lang_code': lang[:2].lower(),
        'name': name,
        'rating': rating,
        'sync': 'false',
        'impaired': 'false',
        'action_args': {'url': '%s-%s' % (lang, name)},
    }

def __prepare(results, video=__video, limit='20'):
    a4ksubtitles_api = api.A4kSubtitlesApi({'kodi': True})
    restore = a4ksubtitles_api.mock_settings({'general.results_limit': limit})
    meta = lambda: None
    meta.languages = ['French', 'English']
    meta.preferredlanguage = 'French'
    meta.filename_without_ext = video
    meta.episode = ''
    meta.season = ''
    meta.is_tvshow = False
    try:
        return __search.__prepare_results(a4ksubtitles_api.core, meta, results)
    finally:
        restore()

def __names(results):
    return [r['name'] for r in results]

def test_superscript_digit_in_the_video_name_keeps_the_results_sorted():
    rows = [__row('Other.Movie'), __row(__video)]

    assert __names(__prepare(rows, video='Alien.\u00b2.1986.1080p.BluRay.x264')) == [__video, 'Other.Movie']

def test_circled_digit_in_one_result_name_does_not_move_it_last():
    marked = 'Alien.\u2460.1986.1080p.BluRay.x264'
    rows = [__row('Other.Movie'), __row(marked)]

    assert __names(__prepare(rows)) == [marked, 'Other.Movie']

def test_malformed_result_goes_last_and_the_others_keep_their_order():
    def good():
        return [
            __row('Other.Movie'),
            __row(__video),
            __row('Alien.1986.720p.WEB', lang='French'),
            __row('Other.Film', lang='French'),
        ]
    expected = __names(__prepare(good()))

    # a preferred-language row with no usable rating, first in the input
    broken = __row('Broken.' + __video, lang='French', rating=None)
    results = __prepare([broken] + good())

    assert __names(results) == expected + [broken['name']]

def test_malformed_results_survive_the_limit():
    broken = [__row('Broken.%d' % i, lang='French', rating=None) for i in range(4)]

    # the limit keeps one seat for English, and the second sort puts that row first
    results = __prepare(broken + [__row(__video)], limit='4')

    assert __names(results) == [__video, 'Broken.0', 'Broken.1', 'Broken.2']
