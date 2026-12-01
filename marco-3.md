# Entrega de marco — Marco 3

## Identificação

- **Equipe:** Samuel Luiz [567412], Diego Lopes [556906], Fernando Cleyber [564872]
- **Marco e data:** Marco 3, 27/11/2026 (complemento até 06/12/2026, conforme orientação do professor)
- **Trilha:** (A) API pública de dados abertos
- **Endereço público do produto:** https://extensaoapi.onrender.com (no ar desde 01/11/2026)
- **Commit ou tag desta entrega:** tag `marco-3`, que aponta para o último commit desta entrega

O plano gratuito do Render "dorme" quando fica sem uso: a primeira abertura pode levar perto de um minuto.

## Campo 1 — O que funciona hoje

1. Abrir https://extensaoapi.onrender.com. A página avisa "Inflação (IPCA) divulgada até out/2026" e já sugere o período de janeiro a outubro de 2026. Preenchendo R$ 10,00 e R$ 10,80 e clicando em **Comparar**, aparece: "O reajuste de 8,0% ficou acima da inflação do período (3,8%), uma diferença de 4,2 pontos percentuais", com a variação do preço (8%), o IPCA do período (3,75%), a diferença (4,25 pontos) e a linha "Inflação somada de fev/2026 a out/2026 (9 meses)". O preço também pode ser digitado com espaço ("23, 63"), com "R$" ou com separador de milhar.
2. Abrir https://extensaoapi.onrender.com/comparar?preco_inicial=10&mes_inicial=2026-01&preco_final=10,80&mes_final=2026-11 e receber HTTP 400 com a mensagem "Ainda não há inflação (IPCA) divulgada para nov/2026. Escolha um mês final até out/2026." Trocando o mês final para `2026-10`, a mesma rota devolve o resultado do item 1 em JSON.
3. Abrir https://extensaoapi.onrender.com/info e receber em JSON o primeiro e o último mês com IPCA disponível (`1980-01` e `2026-10`) e a fonte dos dados.

Também funciona no computador, sem instalar nada: `git clone https://github.com/FCleyber/ExtensaoAPI`, `cd ExtensaoAPI` e `python src/api/api2.py`, abrindo `http://127.0.0.1:8000/`. Os testes rodam com `python -m unittest discover -s tests -v` (37 testes, sem internet).

## Campo 2 — O que mudou desde o marco anterior

- **Passou a existir:**
  - Base do IPCA atualizada até outubro de 2026 (26/11) e cópia de reserva atualizada até o mesmo mês (01/12).
  - Segunda rodada com os três comerciantes em 27/11, com visita da equipe toda ao Raimundo e ao Mercado da Praça e contato por WhatsApp com a loja Tudo Limpo: 20 comparações no app, 16 com resultado, contra 3 de 11 em 13/11.
  - Correção dos erros encontrados no teste de 13/11 (01/12): a página mostra até que mês há IPCA, não deixa escolher meses sem dado, sugere o período "do começo do ano até o último mês disponível", aceita preços com espaço, "R$" e separador de milhar, e explica os erros em linguagem simples. Testes: de 31 para 37.
  - Continuação da integração com o LLM (30/11) e um fluxograma no README explicando quando a API 2 usa o LLM.
- **Foi cortado, e por quê:** não houve cortes novos. O LLM continua opcional: no endereço público ele não está ativo, porque o serviço roda sem chave de API e sem as bibliotecas do LLM, e a explicação usa o texto padrão, calculado pelo código. Os números nunca dependem do LLM.

## Campo 3 — Alcance

| Indicador | Planejado | Obtido até hoje | Onde está a evidência |
| :-- | :-- | :-- | :-- |
| Chamadas externas à API 2, por link com `ref` | Pelo menos 10, de pelo menos 2 marcadores | 31 chamadas de 3 marcadores (13/11: 11; 27/11: 20), 19 com resultado. Meta atingida. | `evidencias/2026-11-13-acessos-render.txt`, `evidencias/2026-11-27-acessos-render.txt`, PDFs dos logs e `evidencias.csv` |
| Respostas sobre a compreensão do resultado | Pelo menos 2 afirmativas, ou 3 tentativas documentadas | 5 respostas de 3 comerciantes: 2 em 13/11 e 3 em 27/11, todas dizendo que entenderam o resultado. Meta atingida. | `evidencias.csv` e prints de 28/11 em `evidencias/` |

**O que o público externo disse.** A dona da loja Tudo Limpo, por WhatsApp, disse que achou o sistema simples de usar e útil, mas que seriam necessárias mais funcionalidades para atender comerciantes com necessidades diferentes. O Raimundo manteve a opinião de 13/11: considera a ferramenta útil e pretende usá-la nos próximos meses. O Mercado da Praça disse que entendeu melhor a proposta e o funcionamento, mas que a ferramenta não seria tão útil para o negócio dele, porque não usa índices de inflação para definir preços e já tem um processo mais automatizado de compra e revenda.

## Campo 4 — Obstáculo e replanejamento

- **Meses sem IPCA divulgado.** Foi o erro mais comum nos dois testes (5 casos em 13/11 e 4 em 27/11): os comerciantes queriam comparar até o mês atual. A base atualizada reduziu os erros de 8 em 11 para 4 em 20, e a correção de 01/12 impede a escolha desses meses e avisa até quando há dado.
- **O produto não serve a todo comerciante.** O Mercado da Praça, que já tem um processo automatizado de preços, não viu tanta utilidade. O público que mais aproveita é o comerciante que reajusta preços "de cabeça", como o Raimundo e a loja Tudo Limpo. Esse é o principal aprendizado com o público.
- **O diário parou em 09/11.** As semanas de 16/11 e 23/11 foram registradas com atraso, em 01/12, só com o que o repositório comprova e com as horas de cada integrante registradas por ele mesmo. A semana de 30/11 foi registrada na própria semana.
- **Trabalho desigual no período.** Na semana de 16/11 ninguém da equipe avançou no projeto. Entre 13/11 e 29/11 o Samuel não fez commits; participou da visita de 27/11 e retomou os commits em 01/12, com a correção dos erros de 13/11 e as evidências de 27/11. Essas mudanças são posteriores ao corte de 29/11.

## Campo 5 — Autopontuação

Pontuação conforme a rubrica do PDF `extensao/entrega-de-marco.pdf`. Nota = 10 × pontos obtidos / pontos aplicáveis.

| Dimensão | n.a.? | Pts (0–2) | Por quê, em uma linha |
| :-- | :-- | :-- | :-- |
| D1 Qualidade técnica | não | 2 | Funciona de ponta a ponta no endereço público, com base atualizada, cópia de reserva, entradas tolerantes e 37 testes passando. |
| D2 Alcance e adequação ao público | não | 2 | Três comerciantes usaram o produto em duas rodadas (31 chamadas), todos disseram que entenderam e um deles mostrou para quem o produto não serve. |
| D3 Documentação e reprodutibilidade | não | 2 | O README traz endereço público, comandos, regra de cálculo, comportamento da página e publicação, e foi seguido em um clone limpo. |
| D4 Registro do processo | não | 1 | O diário cobre todas as semanas, mas as de 16/11 e 23/11 foram registradas com atraso e linhas antigas foram editadas depois. |
| D5 Autoavaliação e reflexão | não | 1,5 | O Campo 4 registra o que funcionou, o que não funcionou e o que aprendemos com o público; a autoavaliação individual completa esta dimensão em 04/12. |

## Antes de entregar

- [x] O endereço do produto abre numa máquina que não é a nossa.
- [x] O que o Campo 1 promete foi testado hoje, não na semana passada.
- [x] O `README.md` corresponde ao que o produto faz agora.
- [x] O diário tem entrada de todas as semanas desde o último marco.
- [x] Toda evidência do Campo 3 tem data e está em `evidencias/`.
- [x] O commit informado está publicado (tag `marco-3`).
