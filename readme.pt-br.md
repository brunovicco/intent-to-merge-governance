# Intent-to-Merge Governance (ITM)

Entrega de software com agentes vinculada a evidências, governada por políticas e sujeita a revogação.

[English](README.md) · [RC2 publicada](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) · [Versão estável v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0)

O ITM é uma referência de pesquisa para avaliar se uma alteração de software específica satisfaz uma intenção confiável, um oráculo comportamental e uma política de governança. A implementação separa geração do candidato, observação, decisão e estado do ciclo de vida. Passar em uma fixture ou na CI estabelece um resultado dentro do escopo da verificação. A autoridade de merge permanece na fronteira de aplicação das regras configuradas.

O candidato experimental atual tem como alvo a tag Git `v2.0.0-rc.3` e a versão Python `2.0.0rc3`. A RC2 experimental e a versão estável de pesquisa v1.0.0 mantêm suas próprias qualificações e seus artefatos.

## Documentação

| Área | Onde começar |
| --- | --- |
| Arquitetura | [Componentes e fronteiras de confiança](docs/architecture.md) |
| Contratos de decisão | [Decisões atuais, observações de aplicação e replay histórico](docs/rc2-decision-contracts.md) |
| Operação | [Procedimentos locais, Docker, Compose e integração](docs/public-release.md#operate-the-reference) |
| Avaliação | [Metodologia dos estudos e resultados experimentais](docs/benchmark-methodology.md) |
| Segurança | [Modelo de segurança, limitações e divulgação privada](SECURITY.md) |
| Qualificação da versão | [Qualificação, revisão de código-fonte e autenticidade](docs/public-release.md#qualify-the-exact-candidate) |
| ADRs aceitas | [Índice da documentação do produto](docs/README.md#architecture-decision-records) |
| Evidências e histórico | [Catálogo de evidências](evidence/README.md) · [Histórico de engenharia](engineering/README.md) · [Changelog](CHANGELOG.md) |

## Início rápido

Use um checkout revisado com Git, Python 3.11 e uv 0.12.10. A fixture local usa dados sintéticos e dispensa credenciais de modelos.

```sh
python3 scripts/release_inventory.py verify --require-lock
uv sync --locked --extra telemetry
uv run --locked --extra telemetry python scripts/integrated_runtime.py run --fixture repair --out results/repair
```

A fixture AUTH-201 repara um candidato em duas tentativas. A convergência é `PASSED`, a governança é `BLOCK` e `merge_authority` é falso. Use um diretório de resultados novo para cada execução. O [guia de operação](docs/public-release.md) cobre replay histórico, entradas de verificação e outros modos de execução das fixtures.

## Status e escopo

A qualificação da RC3 utiliza sua própria árvore e suas próprias evidências. O [catálogo de evidências](evidence/README.md) aponta para o ZIP canônico assinado da RC2 e para os checkpoints originais. Os arquivos de código-fonte gerados pelo GitHub são artefatos separados da distribuição canônica assinada.

`integration_authorized: false` · `publication_ready: false` · `production_ready: false` · `merge_authority: false`

[Licença Apache-2.0](LICENSE) · [Avisos](NOTICE) · [Citação](CITATION.cff) · [Contribuições](CONTRIBUTING.md)

Cite a versão exata do pacote, o commit e o experimento. Projeto de pesquisa independente, sem vínculo com Anthropic, OpenAI, Entire ou GitHub.
