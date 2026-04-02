from app.services.normalizer import FilmNormalizer


def test_normalizer_basic_merge():
    tmdb = {
        'id': 1,
        'imdb_id': 'tt1234567',
        'title': 'Test Film',
        'original_title': 'Test Film Original',
        'overview': 'Overview',
        'release_date': '2020-01-01',
        'runtime': 120,
        'vote_average': 7.5,
        'genres': [{'id': 18, 'name': 'Drama'}],
        'production_countries': [{'iso_3166_1': 'US', 'name': 'United States'}],
        'credits': {
            'cast': [{'id': 10, 'name': 'Actor One', 'character': 'Hero', 'order': 0, 'known_for_department': 'Acting'}],
            'crew': [{'id': 20, 'name': 'Director One', 'job': 'Director', 'department': 'Directing'}],
        },
        'recommendations': {'results': [{'id': 2, 'title': 'Recommended'}]},
        'similar': {'results': [{'id': 3, 'title': 'Similar'}]},
    }
    omdb = {'imdbID': 'tt1234567', 'imdbRating': '8.1', 'Awards': '1 win', 'Ratings': [{'Source': 'Rotten Tomatoes', 'Value': '95%'}]}
    wikidata = {'results': {'bindings': [{'countryLabel': {'value': 'USA'}, 'genreLabel': {'value': 'Art film'}, 'film': {'value': 'http://www.wikidata.org/entity/Q1'}}]}}

    result = FilmNormalizer().normalize(tmdb, omdb, wikidata, None)
    assert result['film']['title'] == 'Test Film'
    assert result['film']['omdb_imdb_rating'] == 8.1
    assert 'Drama' in result['genres']
    assert len(result['people']) >= 2
    assert len(result['relations']) == 2
