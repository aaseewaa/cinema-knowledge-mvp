from __future__ import annotations

from collections import defaultdict

from app.utils.helpers import parse_date, parse_runtime_minutes, safe_float


class FilmNormalizer:
    def normalize(self, tmdb: dict, omdb: dict | None, wikidata: dict | None, letterboxd: dict | None) -> dict:
        genres = tmdb.get('genres', []) or []
        countries = tmdb.get('production_countries', []) or []
        credits = tmdb.get('credits', {}) or {}
        recommendations = (tmdb.get('recommendations', {}) or {}).get('results', [])
        similar = (tmdb.get('similar', {}) or {}).get('results', [])

        people = []
        for cast in credits.get('cast', [])[:15]:
            people.append(
                {
                    'tmdb_id': cast.get('id'),
                    'name': cast.get('name'),
                    'original_name': cast.get('original_name'),
                    'profile_url': self._tmdb_image(cast.get('profile_path')),
                    'role': cast.get('known_for_department') or 'Actor',
                    'department': 'Cast',
                    'character_name': cast.get('character'),
                    'order_index': cast.get('order'),
                    'is_cast': True,
                }
            )

        for crew in credits.get('crew', []):
            if crew.get('job') in {'Director', 'Writer', 'Screenplay', 'Producer', 'Director of Photography', 'Composer'}:
                people.append(
                    {
                        'tmdb_id': crew.get('id'),
                        'name': crew.get('name'),
                        'original_name': crew.get('original_name'),
                        'profile_url': self._tmdb_image(crew.get('profile_path')),
                        'role': crew.get('job') or crew.get('known_for_department') or 'Crew',
                        'department': crew.get('department'),
                        'character_name': None,
                        'order_index': None,
                        'is_cast': False,
                    }
                )

        relation_candidates = []
        for item in recommendations[:10]:
            relation_candidates.append({'tmdb_id': item.get('id'), 'title': item.get('title'), 'relation_type': 'recommendation'})
        for item in similar[:10]:
            relation_candidates.append({'tmdb_id': item.get('id'), 'title': item.get('title'), 'relation_type': 'similar'})

        curated_lists = []
        if letterboxd:
            curated_lists = letterboxd.get('list_links', [])

        wikidata_context = defaultdict(set)
        if wikidata:
            for binding in wikidata.get('results', {}).get('bindings', []):
                if 'countryLabel' in binding:
                    wikidata_context['countries'].add(binding['countryLabel']['value'])
                if 'genreLabel' in binding:
                    wikidata_context['genres'].add(binding['genreLabel']['value'])
                if 'directorLabel' in binding:
                    wikidata_context['directors'].add(binding['directorLabel']['value'])
                if 'film' in binding:
                    wikidata_context['wikidata_id'].add(binding['film']['value'].rsplit('/', 1)[-1])

        ratings = self._extract_ratings(omdb)

        return {
            'film': {
                'tmdb_id': tmdb.get('id'),
                'imdb_id': tmdb.get('imdb_id') or (omdb or {}).get('imdbID'),
                'wikidata_id': next(iter(wikidata_context['wikidata_id']), None),
                'title': tmdb.get('title'),
                'original_title': tmdb.get('original_title'),
                'overview': tmdb.get('overview') or (omdb or {}).get('Plot'),
                'tagline': tmdb.get('tagline'),
                'release_date': parse_date(tmdb.get('release_date')),
                'runtime_minutes': tmdb.get('runtime') or parse_runtime_minutes((omdb or {}).get('Runtime')),
                'status': tmdb.get('status'),
                'original_language': tmdb.get('original_language'),
                'poster_url': self._tmdb_image(tmdb.get('poster_path')) or (omdb or {}).get('Poster'),
                'backdrop_url': self._tmdb_image(tmdb.get('backdrop_path')),
                'tmdb_vote_average': safe_float(tmdb.get('vote_average')),
                'omdb_imdb_rating': safe_float((omdb or {}).get('imdbRating')),
                'omdb_votes': (omdb or {}).get('imdbVotes'),
                'awards': (omdb or {}).get('Awards'),
                'metascore': (omdb or {}).get('Metascore'),
                'rotten_tomatoes': ratings.get('Rotten Tomatoes'),
                'production_notes': f"Letterboxd curated links: {', '.join(curated_lists)}" if curated_lists else None,
            },
            'genres': list({g.get('name') for g in genres if g.get('name')} | set(wikidata_context['genres'])),
            'countries': list({c.get('name') for c in countries if c.get('name')} | set(wikidata_context['countries'])),
            'people': people,
            'relations': relation_candidates,
            'source_payloads': {
                'tmdb': tmdb,
                'omdb': omdb,
                'wikidata': wikidata,
                'letterboxd': letterboxd,
            },
        }

    @staticmethod
    def _tmdb_image(path: str | None) -> str | None:
        if not path:
            return None
        return f'https://image.tmdb.org/t/p/original{path}'

    @staticmethod
    def _extract_ratings(omdb: dict | None) -> dict[str, str]:
        if not omdb:
            return {}
        ratings = omdb.get('Ratings', []) or []
        return {item.get('Source'): item.get('Value') for item in ratings if item.get('Source') and item.get('Value')}
