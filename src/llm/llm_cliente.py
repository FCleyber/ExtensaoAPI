"""
Explicação da API 2 — escopo do plano de 04/10 (Campo 3).

O LLM nunca calcula: a variação de preço e o IPCA acumulado já vêm
prontos do código (ver regra de cálculo no plano de ação). Esta camada
só decide COMO dizer isso em linguagem simples.

Funciona local (chaves no .env) e no Render (chaves nas variáveis de
ambiente do painel). Qualquer falha do LLM cai no template determinístico.
"""
import json
import os
from pathlib import Path

from pydantic import BaseModel, Field

RAIZ_PROJETO = Path(__file__).resolve().parents[2]

# .env só existe na máquina local; no Render as variáveis vêm do painel.
try:
    from dotenv import load_dotenv
    load_dotenv(RAIZ_PROJETO / ".env")
except ImportError:
    pass


LLM_ATIVADA = os.getenv(
    "USAR_LLM_EXPLICACAO", "0"
).strip().lower() in ("1", "true", "yes", "sim")

ANTHROPIC_API_KEY = (os.getenv("ANTHROPIC_API_KEY") or "").strip()
GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()

ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

TIMEOUT_SEGUNDOS = 15

# Linux (Render) diferencia maiúscula de minúscula; a busca abaixo ignora isso
# e procura tanto ao lado deste arquivo quanto em prompts/.
NOMES_PROMPT = ("reajuste.txt", "explicar_reajuste.txt")
PASTA_ATUAL = Path(__file__).resolve().parent
PASTAS_PROMPT = (PASTA_ATUAL, PASTA_ATUAL / "prompts")

PROMPT_PADRAO = (
    "Explique a comparação entre o reajuste e o IPCA "
    "em uma ou duas frases, usando linguagem simples. "
    "Não calcule nem altere os números recebidos."
)


class ExplicacaoReajuste(BaseModel):
    explicacao: str = Field(
        description=(
            "Uma ou duas frases, em linguagem simples, explicando "
            "se o reajuste ficou acima, abaixo ou próximo do IPCA. "
            "Use exatamente os números fornecidos, sem inventar "
            "dados ou alterar os valores."
        )
    )


def _achar_prompt():
    for pasta in PASTAS_PROMPT:
        if not pasta.is_dir():
            continue
        for arquivo in pasta.iterdir():
            if arquivo.name.lower() in NOMES_PROMPT:
                return arquivo
    return None


def _ler_prompt():
    arquivo = _achar_prompt()
    if arquivo is None:
        print("[LLM] Arquivo de prompt não encontrado; usando prompt padrão.")
        return PROMPT_PADRAO
    try:
        texto = arquivo.read_text(encoding="utf-8").strip()
    except OSError:
        print("[LLM] Não foi possível ler %s; usando prompt padrão." % arquivo)
        return PROMPT_PADRAO
    return texto or PROMPT_PADRAO


def _montar_mensagem(variacao, ipca, classificacao,
                     mes_inicial, mes_final):

    return f"""
{_ler_prompt()}

RESULTADOS JÁ CALCULADOS PELA API 2:

Variação do preço: {variacao:.2f}%
IPCA acumulado: {ipca:.2f}%
Classificação: {classificacao}
Mês inicial: {mes_inicial}
Mês final: {mes_final}

Produza somente a explicação textual.
Não faça novos cálculos.
Não altere os números.
"""


def _br(valor, casas=2):
    return f"{valor:.{casas}f}".replace(".", ",")


def template_deterministico(
    classificacao,
    diferenca_pp,
    variacao_preco_pct,
    ipca_acumulado_pct
):
    diferenca = _br(abs(diferenca_pp), 2)
    variacao = _br(variacao_preco_pct)
    ipca = _br(ipca_acumulado_pct)

    if classificacao == "acima":
        return (
            f"O reajuste de {variacao}% ficou acima da inflação "
            f"do período ({ipca}%), uma diferença de "
            f"{diferenca} pontos percentuais."
        )

    if classificacao == "abaixo":
        return (
            f"O reajuste de {variacao}% ficou abaixo da inflação "
            f"do período ({ipca}%), uma diferença de "
            f"{diferenca} pontos percentuais."
        )

    return (
        f"O reajuste de {variacao}% ficou próximo da inflação "
        f"do período ({ipca}%), com diferença de "
        f"{diferenca} ponto(s) percentual(is)."
    )


def _validar_resposta(dados):
    resposta = ExplicacaoReajuste.model_validate(dados)

    texto = resposta.explicacao.strip()

    if not texto:
        raise ValueError("A explicação retornada está vazia.")

    return texto


def _call_anthropic(mensagem):

    import anthropic

    cliente = anthropic.Anthropic(
        api_key=ANTHROPIC_API_KEY,
        timeout=TIMEOUT_SEGUNDOS,
        max_retries=1
    )

    resposta = cliente.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=500,
        tools=[
            {
                "name": "responder",
                "description": (
                    "Retorna uma explicação curta e estruturada "
                    "sobre a comparação do reajuste com o IPCA."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "explicacao": {
                            "type": "string",
                            "description": (
                                "Explicação em uma ou duas frases."
                            )
                        }
                    },
                    "required": ["explicacao"],
                    "additionalProperties": False
                }
            }
        ],
        tool_choice={
            "type": "tool",
            "name": "responder"
        },
        messages=[
            {
                "role": "user",
                "content": mensagem
            }
        ]
    )

    for bloco in resposta.content:
        if bloco.type == "tool_use" and bloco.name == "responder":
            return _validar_resposta(bloco.input)

    raise ValueError("Claude não retornou a estrutura esperada.")


def _call_gemini(mensagem):

    from google import genai
    from google.genai import types

    cliente = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=TIMEOUT_SEGUNDOS * 1000)
    )

    resposta = cliente.models.generate_content(
        model=GEMINI_MODEL,
        contents=mensagem,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExplicacaoReajuste,
            max_output_tokens=500,
            thinking_config=types.ThinkingConfig(
                thinking_budget=0
            )
        )
    )

    if getattr(resposta, "parsed", None) is not None:
        dados = resposta.parsed

        if isinstance(dados, BaseModel):
            dados = dados.model_dump()

        return _validar_resposta(dados)

    if not resposta.text:
        raise ValueError("Gemini retornou uma resposta vazia.")

    dados = json.loads(resposta.text)

    return _validar_resposta(dados)


def explicar_reajuste(
    variacao_preco_pct,
    ipca_acumulado_pct,
    classificacao,
    mes_inicial,
    mes_final
):
    diferenca_pp = round(
        variacao_preco_pct - ipca_acumulado_pct, 2
    )

    def _template():
        return template_deterministico(
            classificacao,
            diferenca_pp,
            variacao_preco_pct,
            ipca_acumulado_pct
        )

    if not LLM_ATIVADA:
        print("[LLM] Desativado (USAR_LLM_EXPLICACAO não é 1). Usando template.")
        return _template()

    if not ANTHROPIC_API_KEY and not GEMINI_API_KEY:
        print("[LLM] Ativado, mas nenhuma chave de API configurada. Usando template.")
        return _template()

    mensagem = _montar_mensagem(
        variacao_preco_pct,
        ipca_acumulado_pct,
        classificacao,
        mes_inicial,
        mes_final
    )

    if ANTHROPIC_API_KEY:
        try:
            texto = _call_anthropic(mensagem)
            print("[LLM] Explicação gerada pelo Claude.")
            return texto
        except Exception as erro:
            print(
                f"[LLM] Claude falhou: {type(erro).__name__}: {erro}. "
                "Tentando Gemini."
            )

    if GEMINI_API_KEY:
        try:
            texto = _call_gemini(mensagem)
            print("[LLM] Explicação gerada pelo Gemini.")
            return texto
        except Exception as erro:
            print(
                f"[LLM] Gemini falhou: {type(erro).__name__}: {erro}. "
                "Usando template determinístico."
            )

    print("[LLM] Nenhum provedor respondeu. Usando template.")
    return _template()