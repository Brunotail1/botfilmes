import discord
from discord.ext import commands
import logging
from typing import Any

from config import DISCORD_TOKEN, CHANNEL_ID
from tmdb import get_random_movie
from scheduler import start_scheduler
from aiohttp import web
import os

# Configuração básica de log
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MovieBot(commands.Bot):
    def __init__(self) -> None:
        # Configura os intents necessários (default é suficiente para slash commands e mensagens normais)
        super().__init__(command_prefix="!", intents=discord.Intents.default())

    async def setup_hook(self) -> None:
        """Chamado quando o bot está configurando, ideal para sincronizar comandos de barra."""
        logger.info("Sincronizando comandos de barra...")
        await self.tree.sync()
        logger.info("Comandos sincronizados com sucesso!")

bot = MovieBot()

class MovieView(discord.ui.View):
    def __init__(self, movie_id: int, imdb_id: str | None, youtube_key: str | None):
        super().__init__(timeout=None)
        self.add_item(discord.ui.Button(label="Letterboxd", url=f"https://letterboxd.com/tmdb/{movie_id}", emoji="🍿"))
        if imdb_id:
            self.add_item(discord.ui.Button(label="IMDB", url=f"https://www.imdb.com/title/{imdb_id}", emoji="🎬"))
        if youtube_key:
            self.add_item(discord.ui.Button(label="Trailer", url=f"https://www.youtube.com/watch?v={youtube_key}", emoji="▶️"))
        self.add_item(discord.ui.Button(label="TMDB", url=f"https://www.themoviedb.org/movie/{movie_id}"))

def create_movie_embed(movie: dict[str, Any]) -> discord.Embed:
    """Cria um embed do discord a partir dos dados do filme do TMDB"""
    title = movie.get('title', 'Título Desconhecido')
    overview = movie.get('overview', 'Sem sinopse disponível.')
    
    # Extrai o ano da data de lançamento
    release_date = movie.get('release_date', '')
    year = release_date.split('-')[0] if release_date else 'Ano Desconhecido'
    
    vote_average = movie.get('vote_average', 0.0)
    poster_path = movie.get('poster_path')
    movie_id = movie.get('id')
    genres = ", ".join(movie.get('genre_names', [])) or "Desconhecido"
    
    url = f"https://www.themoviedb.org/movie/{movie_id}" if movie_id else None
    
    embed = discord.Embed(
        title=f"{title} ({year})",
        description=overview,
        color=discord.Color.brand_red(),
        url=url
    )
    
    embed.add_field(name="⭐ Nota", value=f"{vote_average:.1f}/10", inline=True)
    embed.add_field(name="🎭 Gêneros", value=genres, inline=True)
    
    if poster_path:
        embed.set_image(url=f"https://image.tmdb.org/t/p/w500{poster_path}")
        
    embed.set_footer(text="Fonte: TMDB")
    
    return embed

async def add_reactions(message: discord.Message) -> None:
    """Adiciona as reações padrão à mensagem com o filme"""
    reactions = ["👍", "🔥", "⭐", "👎"]
    for reaction in reactions:
        try:
            await message.add_reaction(reaction)
        except discord.errors.DiscordException as e:
            logger.error(f"Erro ao adicionar reação {reaction}: {e}")

async def send_daily_movie() -> None:
    """Busca um filme e o envia no canal configurado."""
    if not CHANNEL_ID:
        logger.error("CHANNEL_ID não configurado. Não é possível enviar o filme diário.")
        return

    channel = bot.get_channel(CHANNEL_ID)
    if not channel:
        try:
            channel = await bot.fetch_channel(CHANNEL_ID)
        except Exception as e:
            logger.error(f"Não foi possível encontrar ou acessar o canal {CHANNEL_ID}: {e}")
            return

    movie = get_random_movie()
    if not movie:
        logger.error("Não foi possível buscar um filme para o envio diário.")
        return

    embed = create_movie_embed(movie)
    view = MovieView(movie.get('id'), movie.get('imdb_id'), movie.get('youtube_key'))
    try:
        # Envia a mensagem no canal especificado e adiciona as reações
        message = await channel.send("🎬 **Filme do Dia!**", embed=embed, view=view)
        await add_reactions(message)
        logger.info("Filme diário enviado com sucesso!")
    except Exception as e:
        logger.error(f"Erro ao enviar filme diário: {e}")

@bot.tree.command(name="filme", description="Busca um filme aleatório com base no TMDB")
async def slash_filme(interaction: discord.Interaction) -> None:
    """Comando de barra (slash command) para exibir um filme sob demanda"""
    # Defer indica ao Discord que o bot está processando (útil se a API demorar)
    await interaction.response.defer()
    
    movie = get_random_movie()
    
    if not movie:
        await interaction.followup.send("Desculpe, ocorreu um erro ao buscar o filme. A API do TMDB pode estar indisponível ou a chave não foi configurada.")
        return
        
    embed = create_movie_embed(movie)
    view = MovieView(movie.get('id'), movie.get('imdb_id'), movie.get('youtube_key'))
    
    # Envia a mensagem com o Embed e a View com os botões
    message = await interaction.followup.send(embed=embed, view=view, wait=True)
    
    # Adiciona as reações à mensagem que acabou de ser enviada
    await add_reactions(message)

async def handle_ping(request):
    """Rota simples para plataformas de hospedagem testarem se o bot está vivo"""
    return web.Response(text="Bot TodoDiaUmFilme está online e operante!")

async def start_web_server():
    """Inicia um servidor web falso na porta 10000 para o Render.com não desligar o bot"""
    app = web.Application()
    app.router.add_get('/', handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    
    # O Render usa a variável de ambiente PORT, ou a porta 10000 por padrão
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logger.info(f"Servidor web de suporte iniciado na porta {port}")

@bot.event
async def on_ready() -> None:
    """Evento disparado assim que o bot conecta com sucesso"""
    logger.info(f"Bot conectado como {bot.user}")
    # Inicia o agendador passando a função de envio e o event loop do bot
    start_scheduler(send_daily_movie, bot.loop)
    # Inicia o servidor web
    bot.loop.create_task(start_web_server())

if __name__ == "__main__":
    if not DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN não encontrado nas configurações ou variável de ambiente vazia!")
    else:
        try:
            bot.run(DISCORD_TOKEN)
        except discord.errors.LoginFailure:
            logger.error("Falha ao fazer login: O Token do Discord é inválido.")
        except Exception as e:
            logger.error(f"Erro inesperado ao iniciar o bot: {e}")
