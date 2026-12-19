# ✦ AstralMood

Assistente de astrologia e tarô em português que **conversa com IA generativa (Google Gemini)** e **calcula o céu de verdade**. O modelo de linguagem interpreta e explica; as posições de planetas, casas e aspectos vêm de efemérides astronômicas implementadas do zero no backend, então a IA nunca inventa onde um planeta estava.

**Demo:** https://astralmood.onrender.com (plano gratuito: a primeira visita pode levar até 1 minuto para acordar o servidor)

## O que dá para fazer

- **Conversar** sobre signos, planetas, casas, aspectos, retrogradações, fases da Lua…
- **Calcular o mapa natal** (data, hora e cidade) e ver a roda do mapa desenhada em SVG, com posições, casas Placidus, aspectos e equilíbrio de elementos
- **Compatibilidade (sinastria):** aspectos cruzados entre dois mapas, elementos lado a lado e um índice simbólico de harmonia
- **Céu de agora:** posições atuais, fase da Lua, planetas retrógrados e trânsitos sobre o seu mapa
- **Tarô:** baralho completo de 78 cartas (arte própria em SVG), tiragens de uma, três ou cinco cartas, com ou sem pergunta, e interpretação pelo Gemini. Também dá para pedir uma tiragem direto no chat

## Como funciona

```mermaid
flowchart LR
    U[Usuária] --> F[React + Vite]
    F -->|/api/chat| A[FastAPI]
    A --> R[RAG: BM25 + entidades<br/>base de conhecimento própria]
    A --> G[Gemini<br/>function calling]
    G -->|meu_mapa · calcular_mapa · sinastria<br/>ceu_de_hoje · tirar_cartas<br/>buscar_conhecimento| T[Ferramentas]
    T --> E[Efemérides em Python puro<br/>Sol, Lua, planetas, casas]
    T --> R
    A -->|cidades e fusos| O[Open-Meteo Geocoding]
```

1. **Efemérides próprias (`ephemeris.py`)**, sem bibliotecas externas:
   - Planetas: elementos keplerianos de Standish (JPL), com correção de tempo-luz, precessão e nutação.
   - Lua: série principal do capítulo 47 de Meeus.
   - Ascendente, Meio do Céu e casas Placidus por iteração (Porfírio acima de 66° de latitude).
   - Validado nos testes contra exemplos do livro *Astronomical Algorithms* (Meeus) e contra ingressos conhecidos (grande conjunção de 2020, Plutão em Aquário, Netuno em Áries…), com erro abaixo de 0,1°.
2. **Hora local → UTC** com o banco de fusos da IANA, incluindo o horário de verão histórico do Brasil.
3. **RAG:** a pergunta passa por uma busca híbrida (detecção de entidades como "Lua", "Escorpião", "casa 7" + BM25 com normalização em português) numa base de conhecimento escrita para o projeto. Os trechos vão como contexto para o Gemini, que cita as fontes.
4. **Function calling:** o Gemini decide quando chamar as ferramentas para calcular o mapa de outra pessoa, comparar mapas ou olhar o céu de agora. A interface mostra quais ferramentas foram usadas em cada resposta.
5. **Guarda-corpos no prompt:** linguagem de tendência (nada de fatalismo), nenhuma previsão sobre saúde, dinheiro ou processos, e acolhimento com indicação do CVV (188) se a pessoa demonstrar sofrimento.
6. **Tarô:** as cartas são sorteadas no servidor com `secrets.SystemRandom` (o modelo nunca escolhe as cartas); na leitura, o servidor reconstrói a tiragem pelos ids, sem confiar em textos vindos do navegador. Cada arcano maior traz a sua correspondência astrológica moderna, o que liga o tarô ao mapa.
7. **Modo demonstração:** sem chave do Gemini, o app funciona com respostas montadas a partir da base de conhecimento.

## Rodar localmente

Requisitos: Python 3.11+ e Node.js 20.19+.

```bash
# backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp ../.env.example .env          # coloque sua GEMINI_API_KEY no .env
python -m pytest -q              # 33 testes
python -m astralmood             # API em http://localhost:8000

# frontend (outro terminal)
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

A chave do Gemini é gratuita em [Google AI Studio](https://aistudio.google.com/apikey). O modelo padrão é `gemini-3.5-flash-lite`; troque em `GEMINI_MODEL` se quiser.

## Publicar (Render, plano gratuito)

O `Dockerfile` compila o React e serve tudo pelo FastAPI, num único serviço.

1. Em [render.com](https://render.com), escolha **New → Blueprint** e selecione este repositório (o `render.yaml` já configura tudo).
2. Preencha a variável `GEMINI_API_KEY` quando o Render pedir.
3. No plano gratuito o serviço dorme após 15 minutos sem acesso; a primeira visita depois disso demora cerca de um minuto.

## Estrutura

```
backend/astralmood/
├── ephemeris.py   # efemérides, casas, fases da Lua
├── chart.py       # mapa natal, aspectos, sinastria, céu de agora
├── tarot.py       # 78 cartas, tiragens e contexto da leitura
├── geo.py         # busca de cidades e conversão de fuso
├── rag.py         # base de conhecimento e busca híbrida
├── knowledge/     # textos sobre signos, planetas, casas, aspectos, fundamentos e tarô
├── prompts.py     # instruções do sistema
├── llm.py         # Gemini com ferramentas + modo demonstração
├── service.py     # regras de negócio e ferramentas
└── api.py         # rotas FastAPI e arquivos do frontend
frontend/src/
├── App.jsx
└── components/    # Chat, ChartWheel (SVG), ChartView, SynastryView, SkyView, TarotView, TarotCard…
```

## Aviso

Astrologia e tarô são linguagens simbólicas e culturais, não ciências. O AstralMood usa a astronomia para calcular as posições com precisão e a astrologia como ferramenta de reflexão; nenhuma resposta substitui orientação médica, psicológica, jurídica ou financeira.

Dados de cidades: [Open-Meteo](https://open-meteo.com/) / [GeoNames](https://www.geonames.org/).

## Autora

Samara Paloma · Ciência da Computação, UFOP · [GitHub](https://github.com/samarapalomalr)
