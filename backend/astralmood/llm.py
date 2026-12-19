"""Provedores de linguagem: Gemini (com chamada de ferramentas) e um modo demonstração sem chave."""
from __future__ import annotations

import logging
import os
import re

from .prompts import SYSTEM_PROMPT, context_block

log = logging.getLogger("astralmood.llm")

MAX_TOOL_ROUNDS = 4
MAX_HISTORY = 12


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str):
        from google import genai  # pacote google-genai
        from google.genai import types

        self.types = types
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def _contents(self, message: str, history: list[dict], context: str):
        t = self.types
        contents = []
        for turn in history[-MAX_HISTORY:]:
            text = (turn.get("text") or "").strip()
            if not text:
                continue
            role = "model" if turn.get("role") in ("assistant", "model") else "user"
            contents.append(t.Content(role=role, parts=[t.Part(text=text)]))
        contents.append(t.Content(role="user", parts=[t.Part(text=f"{context}\n\nPERGUNTA:\n{message}")]))
        return contents

    def reply(self, message, history, profile_summary, docs_text, runner) -> str:
        t = self.types
        config = t.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[t.Tool(function_declarations=_declarations())],
            temperature=0.8,
        )
        contents = self._contents(message, history, context_block(profile_summary, docs_text))
        response = None
        for _ in range(MAX_TOOL_ROUNDS + 1):
            response = self.client.models.generate_content(model=self.model, contents=contents, config=config)
            calls = response.function_calls or []
            if not calls:
                break
            # devolve ao modelo o turno com as chamadas (preserva as assinaturas de raciocínio)
            contents.append(response.candidates[0].content)
            parts = []
            for call in calls:
                result = runner.run(call.name, dict(call.args or {}))
                parts.append(t.Part.from_function_response(name=call.name, response=result))
            contents.append(t.Content(role="user", parts=parts))
        text = (response.text or "").strip() if response else ""
        return text or "Hmm, as estrelas ficaram em silêncio desta vez. Pode perguntar de novo? ✨"


    def generate(self, prompt: str) -> str:
        t = self.types
        config = t.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, temperature=0.9)
        response = self.client.models.generate_content(model=self.model, contents=prompt, config=config)
        return (response.text or "").strip() or "As cartas ficaram em silêncio desta vez. Tente de novo. ✨"


def _declarations():
    from .service import TOOL_DECLARATIONS
    return TOOL_DECLARATIONS


class DemoProvider:
    """Responde sem modelo de linguagem, montando a resposta com a base de conhecimento.

    Serve para rodar o projeto sem chave de API e para os testes automatizados.
    """

    name = "demo"

    def reply(self, message, history, profile_summary, docs_text, runner) -> str:
        q = message.lower()
        parts = []
        if re.search(r"\b(tar[oô]t?|carta|cartas|tiragem)\b", q):
            n = "tres" if re.search(r"\b(tr[eê]s|3)\b", q) else "cruz" if "cruz" in q else "uma"
            res = runner.run("tirar_cartas", {"tiragem": n})
            return self.generate(res["resultado"])
        if re.search(r"\b(c[eé]u|hoje|agora|lua de hoje|tr[aâ]nsito)", q):
            sky = runner.run("ceu_de_hoje", {})
            parts.append("Aqui está o céu de agora, calculado pelas efemérides:\n\n" + _bullets(sky["resultado"], 6))
        elif profile_summary and re.search(r"\b(meu|minha|meus|minhas|eu)\b", q):
            runner.run("meu_mapa", {})
            keep = [ln for ln in profile_summary.splitlines() if ln.startswith(("- Sol", "- Lua", "- Ascendente"))]
            parts.append("No seu mapa:\n\n" + "\n".join(keep))
        if docs_text:
            blocks = docs_text.split("\n\n")[:2]
            for b in blocks:
                title, _, body = b.partition("\n")
                sentences = re.split(r"(?<=[.!?])\s+", body)
                parts.append(f"**{title.split(']')[0].strip('[')}**: " + " ".join(sentences[:3]))
        if not parts:
            parts.append("Ainda não sei responder isso no modo demonstração. Tente perguntar sobre um signo, "
                         "planeta, casa ou aspecto. ✨")
        parts.append("*Modo demonstração: configure a variável GEMINI_API_KEY para respostas do Gemini.*")
        return "\n\n".join(parts)


    def generate(self, prompt: str) -> str:
        """Leitura de tarô montada só com as palavras-chave das cartas."""
        lines = [ln[2:] for ln in prompt.splitlines() if ln.startswith("- ") and "Palavras-chave" in ln]
        out = ["Vamos olhar o que as cartas trazem. 🃏"]
        for ln in lines:
            pos, _, rest = ln.partition(": ")
            name = rest.split(" (")[0].replace(" na posição normal", "").replace(" invertida", " (invertida)")
            kw = rest.split("Palavras-chave: ")[-1].rstrip(".")
            out.append(f"**{pos} – {name}:** fala de {kw}.")
        out.append("Que ligação você enxerga entre essas cartas e o que está vivendo agora?")
        out.append("*Modo demonstração: configure a variável GEMINI_API_KEY para leituras completas do Gemini.*")
        return "\n\n".join(out)


def _bullets(text: str, n: int) -> str:
    lines = [ln for ln in text.splitlines() if ln.startswith("- ")]
    return "\n".join(lines[:n])


_provider = None


def get_provider():
    global _provider
    if _provider is None:
        key = os.getenv("GEMINI_API_KEY", "").strip()
        if key:
            try:
                from .service import model_name
                _provider = GeminiProvider(key, model_name())
                log.info("Usando Gemini (%s)", _provider.model)
            except ImportError:
                log.warning("Pacote google-genai não instalado; usando o modo demonstração.")
                _provider = DemoProvider()
        else:
            log.warning("GEMINI_API_KEY não definida; usando o modo demonstração.")
            _provider = DemoProvider()
    return _provider
