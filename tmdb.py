from typing import Optional, Dict, Any
import requests
import random
import logging

from config import TMDB_API_KEY

logger = logging.getLogger(__name__)

BASE_URL = "https://api.themoviedb.org/3"

def get_random_movie() -> Optional[Dict[str, Any]]:
    """
    Busca um filme aleatório no TMDB que possua pôster e sinopse.
    Retorna um dicionário com os dados do filme ou None se houver erro.
    """
    if not TMDB_API_KEY:
        logger.error("Chave da API do TMDB não configurada.")
        return None

    try:
        # Busca a lista de gêneros para mapear os IDs para nomes legíveis
        genres_url = f"{BASE_URL}/genre/movie/list?api_key={TMDB_API_KEY}&language=pt-BR"
        genres_response = requests.get(genres_url)
        genres_response.raise_for_status()
        genres_map = {g['id']: g['name'] for g in genres_response.json().get('genres', [])}

        # Sorteia uma página aleatória entre as mais populares (ex: top 100 páginas)
        random_page = random.randint(1, 100)
        url = f"{BASE_URL}/movie/popular?api_key={TMDB_API_KEY}&language=pt-BR&page={random_page}"
        
        response = requests.get(url)
        response.raise_for_status()
        
        movies = response.json().get('results', [])
        
        if not movies:
            return None
            
        # Filtra para priorizar filmes que tenham sinopse (pôster é um plus, mas sinopse é essencial)
        valid_movies = [m for m in movies if m.get('overview')]
        
        if not valid_movies:
            valid_movies = movies

        movie = random.choice(valid_movies)
        
        # Mapeia IDs de gêneros para os respectivos nomes
        genre_names = [genres_map.get(gid, "Desconhecido") for gid in movie.get('genre_ids', [])]
        movie['genre_names'] = genre_names
        
        # Busca detalhes extras (IMDB, Vídeos)
        details_url = f"{BASE_URL}/movie/{movie['id']}?api_key={TMDB_API_KEY}&language=pt-BR&append_to_response=videos,external_ids"
        details_response = requests.get(details_url)
        if details_response.status_code == 200:
            details = details_response.json()
            movie['imdb_id'] = details.get('external_ids', {}).get('imdb_id')
            
            # Tenta encontrar trailer em PT-BR
            videos = details.get('videos', {}).get('results', [])
            trailer = next((v for v in videos if v.get('site') == 'YouTube' and v.get('type') == 'Trailer'), None)
            
            if trailer:
                movie['youtube_key'] = trailer.get('key')
            else:
                # Tenta em inglês se não achar em português
                en_url = f"{BASE_URL}/movie/{movie['id']}?api_key={TMDB_API_KEY}&language=en-US&append_to_response=videos"
                en_resp = requests.get(en_url)
                if en_resp.status_code == 200:
                    en_videos = en_resp.json().get('videos', {}).get('results', [])
                    trailer = next((v for v in en_videos if v.get('site') == 'YouTube' and v.get('type') == 'Trailer'), None)
                    if trailer:
                        movie['youtube_key'] = trailer.get('key')
        
        return movie

    except requests.exceptions.RequestException as e:
        logger.error(f"Erro ao acessar API do TMDB: {e}")
        return None
    except Exception as e:
        logger.error(f"Erro inesperado no TMDB: {e}")
        return None
