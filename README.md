# TodoDiaUmFilme 🎬

Um bot para Discord desenvolvido em Python que envia um filme aleatório do The Movie Database (TMDB) todos os dias em um canal específico. Os usuários também podem buscar filmes aleatoriamente através do comando `/filme`.

## Funcionalidades
- **Agendamento Automático**: Envia um filme aleatório diariamente às 12:00.
- **Comando de Barra**: Utilize `/filme` para recomendações sob demanda.
- **Embeds Ricos**: Exibe o pôster, título, ano, nota, gêneros e sinopse do filme e link.
- **Interação com Reações**: Adiciona automaticamente reações ao filme (👍, 🔥, ⭐, 👎).

## Estrutura do Projeto
- `bot.py`: Ponto de entrada do bot, configurações do Discord e comandos slash.
- `tmdb.py`: Lógica para conectar à API do TMDB e extrair dados de filmes.
- `scheduler.py`: Gerenciador de tarefas agendadas via APScheduler.
- `config.py`: Carregamento e abstração de variáveis de ambiente do `.env`.

## Pré-requisitos
- Python 3.13 ou superior.
- Uma conta e aplicação com um Bot criado no [Discord Developer Portal](https://discord.com/developers/applications).
- Uma conta e chave de API de desenvolvedor no [TMDB](https://www.themoviedb.org/settings/api).

## Como Instalar

1. Clone ou faça o download deste código fonte.
2. Abra o terminal na pasta raiz do projeto (`TodoDiaUmFilme`).
3. Instale as dependências executando:
   ```bash
   pip install -r requirements.txt
   ```

## Como Configurar

1. Crie uma cópia do arquivo `.env.example` e renomeie-a para `.env`.
2. Preencha os valores obrigatórios dentro do `.env`:

```env
DISCORD_TOKEN=seu_token_do_discord_aqui
TMDB_API_KEY=sua_chave_do_tmdb_aqui
CHANNEL_ID=seu_id_do_canal_aqui
```

### Como conseguir a Chave TMDB
1. Crie uma conta gratuita no site [The Movie Database (TMDB)](https://www.themoviedb.org/).
2. Vá nas Configurações da sua conta > **API** (ou acesse [este link direto](https://www.themoviedb.org/settings/api)).
3. Solicite uma chave de API (`API Key`) selecionando a opção Desenvolvedor.
4. Copie a "API Key (v3 auth)" e coloque na variável `TMDB_API_KEY` do seu `.env`.

### Como conseguir o DISCORD_TOKEN
1. Acesse o [Discord Developer Portal](https://discord.com/developers/applications).
2. Clique em **New Application** e dê um nome ao seu bot.
3. No menu lateral, acesse **Bot** e clique em **Reset Token** para exibir o seu Token.
4. Copie o Token e cole na variável `DISCORD_TOKEN` do seu `.env`.

### Como conseguir o CHANNEL_ID
1. No seu aplicativo do Discord, vá em **Configurações de Usuário > Avançado** e ative o **Modo Desenvolvedor**.
2. Vá até o servidor desejado e clique com o botão direito no canal de texto onde o filme diário deve ser enviado.
3. Clique em **Copiar ID do canal** e cole o valor numérico na variável `CHANNEL_ID` do seu `.env`.

## Como Executar o Bot

Após instalar as dependências e configurar o seu `.env`, basta executar o arquivo principal do bot usando o Python:

```bash
python bot.py
```

Você deverá ver no console que o bot sincronizou os comandos e está online. A partir daí, basta ir no Discord e testar com `/filme`!
