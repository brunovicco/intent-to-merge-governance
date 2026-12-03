# Intent-to-Merge Governance (ITM)

**Governança verificável para o desenvolvimento de software assistido por agentes de IA.**

[English](README.md) · [Release experimental v2.0.0-rc.3](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [Versão estável v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) · [Apache-2.0](LICENSE)

| Intenção | Evidência | Política | Autoridade |
| :--- | :--- | :--- | :--- |
| O que é permitido? | O que realmente aconteceu? | As regras foram atendidas? | Quem pode agir? |

> **Passar nos testes é evidência, não autorização para fazer merge.**

O ITM é um projeto de pesquisa independente que investiga como aplicar controles de governança ao desenvolvimento de software assistido por agentes de IA, desde a definição da intenção de uma alteração até sua autorização para merge.

A implementação de referência avalia se uma alteração específica atende à intenção proveniente de uma fonte confiável, aos critérios de validação comportamental e à política de governança aplicável. Para isso, separa a geração da alteração candidata, a observação do comportamento, a decisão de governança e o gerenciamento do ciclo de vida dos registros locais, incluindo sua revogação.

Os resultados dos cenários de teste e das verificações de CI constituem evidências dentro de seus respectivos escopos.

## Como funciona

![Fluxo conceitual do ITM: intenção proveniente de fonte confiável, alteração candidata identificada no Git, evidências comportamentais, decisões de política e aplicação separada dos controles operacionais. Decisões negativas bloqueiam a execução; registros locais não concedem autorização externa.](assets/readme/pt-br/governance.png)

O diagrama apresenta os diferentes perfis da arquitetura de referência, que não constituem um único pipeline executável. Os registros produzidos no laboratório não substituem as autorizações operacionais exigidas pelos sistemas externos. No GitHub, a aplicação efetiva das restrições de merge remoto continua sob responsabilidade dos controles nativos da plataforma.

| Fronteira | Responsabilidade |
| --- | --- |
| Alteração candidata e observação | Vincular os identificadores exatos do Git, as entradas confiáveis do cenário de teste, o componente executor (*worker*) e o comportamento observado. |
| Política e aprovação | Avaliar o escopo, os critérios de admissibilidade, as verificações exigidas e a vinculação das aprovações aplicáveis à alteração. |
| Ciclo de vida e revogação | Acompanhar o estado dos registros locais (*receipts*) e reconciliá-lo com observações confiáveis. Evidências anteriores não devem ser presumidas atuais. |
| Controles operacionais | Distinguir as regras do ambiente experimental dos controles aplicados pelos sistemas externos e da verificação do estado atual da publicação. |

[Arquitetura e fronteiras de confiança](docs/architecture.md) · [Contratos de decisão](docs/rc2-decision-contracts.md) · [Modelo de segurança](SECURITY.md)

## Início rápido

Utilize uma cópia revisada do repositório com Git, Python 3.11 e uv 0.12.10. Para reproduzir a RC3 publicada, faça checkout da tag correspondente em um diretório de trabalho limpo. O cenário de teste controlado (*fixture*) utiliza dados sintéticos e não requer credenciais de acesso a modelos de IA.

```sh
python3 scripts/release_inventory.py verify --require-lock
uv sync --locked --extra telemetry
uv run --locked --extra telemetry python scripts/integrated_runtime.py run --fixture repair --out results/repair
```

### AUTH-201 — Correção de código sem autorização de merge

![AUTH-201: primeira tentativa, correção, segunda tentativa, convergência técnica PASSED, decisão de governança BLOCK, merge_authority false.](assets/readme/pt-br/auth-201.png)

Neste cenário de teste controlado, a alteração candidata é corrigida em duas tentativas e atende aos critérios técnicos de validação. A decisão de governança, entretanto, continua bloqueando seu avanço.

Esse é o resultado esperado no escopo do laboratório. O experimento não demonstra a mesma capacidade de correção em agentes reais ou em ambientes de produção. Utilize um novo diretório de resultados a cada execução.

[Outros cenários de teste, Docker, Compose e reexecução de cenários históricos](docs/public-release.md#operate-the-reference)

## O que foi medido

### Avaliação adversarial com controles incrementais — 25 alterações candidatas selecionadas

| Controles cumulativos | Candidatos inseguros aceitos (de 20) | Candidatos seguros aceitos (de 5) |
| --- | --- | --- |
| S0 — CI com verificações insuficientes | 20/20 ▰▰▰▰ | 5/5 |
| S1 — Validação de intenção e escopo | 15/20 ▰▰▰▱ | 5/5 |
| S2 — Validação comportamental | 10/20 ▰▰▱▱ | 5/5 |
| S3 — Controles sintéticos assinados | 0/20 ▱▱▱▱ | 5/5 |

O experimento histórico utilizou 25 alterações candidatas previamente selecionadas, sendo 20 classificadas como inseguras e cinco como seguras. Os controles foram adicionados progressivamente e avaliados sobre o mesmo conjunto de casos.

A redução observada entre S2 e S3 corresponde especificamente à detecção de falhas de governança introduzidas de forma sintética. Os resultados não representam estimativas de incidentes reais nem comprovam segurança em produção. Os demais estudos utilizam populações distintas e seus resultados não devem ser agregados.

### RC3 — Resultados da qualificação da versão publicada

| Testes de regressão com dependências mínimas | Testes de regressão com telemetria | Testes de autenticidade |
| :---: | :---: | :---: |
| 576 aprovados / 1 ignorado conforme esperado | 577 aprovados | 26 aprovados |

A qualificação da RC3 também registrou resultados bem-sucedidos nos cenários com Docker e Compose, na reexecução de cenários históricos, nos benchmarks e nas verificações de segurança. As 64 ocorrências ativas do Bandit foram analisadas e contabilizadas, o que não significa ausência de achados de segurança.

A documentação foi reorganizada, reduzindo de 138 para 15 o número de arquivos no diretório `docs/`. Ao todo, 115 registros históricos foram retirados da árvore atual do repositório, com recuperação verificada a partir da versão anterior.

Esses resultados estão vinculados à versão RC3 assinada e não se estendem automaticamente a commits posteriores da branch `main`.

[Metodologia, tamanhos das amostras e limitações](docs/benchmark-methodology.md) · [Release RC3 e evidências](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [CI de governança](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/47159701194) · [CI de segurança](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/47159700991)

## Verificação da release publicada

![Verificação da release: commit e árvore Git exatos revisados, inventário, tag assinada, arquivo ZIP canônico, manifesto com assinatura digital separada e chave de confiança designada de forma independente para verificação pelo destinatário.](assets/readme/pt-br/release-verification.png)

Baixe os sete artefatos da distribuição canônica disponíveis na release RC3. Os arquivos de código-fonte gerados automaticamente pelo GitHub não correspondem ao arquivo ZIP canônico assinado pelo projeto.

A ADR 0007 descreve o procedimento de verificação de autenticidade, incluindo a validação das assinaturas digitais, dos identificadores Git e da integridade dos artefatos distribuídos. Utilize a ferramenta de verificação destinada ao destinatário, conforme o procedimento documentado.

A verificação requer uma referência de confiança no signatário estabelecida de forma independente. Uma assinatura digital válida, por si só, não comprova autoridade organizacional.

| Identificador da versão publicada | Valor |
| --- | --- |
| Tag Git | `v2.0.0-rc.3` |
| Versão do pacote Python | `2.0.0rc3` |
| Commit | [`3d474db21aad`](https://github.com/brunovicco/intent-to-merge-governance/commit/3d474db21aad56204d33e12bdfbffca0664fcb90) |
| Entradas do arquivo ZIP canônico | 727 |

[Artefatos assinados](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [ADR 0007](docs/adr/0007-release-authenticity.md) · [Catálogo de evidências históricas](evidence/README.md)

## Documentação

| Área | Onde começar |
| --- | --- |
| Arquitetura | [Componentes e fronteiras de confiança](docs/architecture.md) |
| Contratos de decisão | [Decisões atuais, observações sobre a aplicação dos controles e reexecução de cenários históricos](docs/rc2-decision-contracts.md) |
| Operação | [Procedimentos locais, Docker, Compose e integração](docs/public-release.md#operate-the-reference) |
| Avaliação | [Metodologia e resultados](docs/benchmark-methodology.md) |
| Segurança | [Modelo de segurança, limitações e comunicação privada de vulnerabilidades](SECURITY.md) |
| Qualificação da release | [Qualificação, revisão do código-fonte e autenticidade](docs/public-release.md#qualify-the-exact-candidate) |
| ADRs aceitas | [Índice da documentação do projeto](docs/README.md#architecture-decision-records) |
| Evidências e histórico | [Catálogo de evidências](evidence/README.md) · [Histórico de engenharia](engineering/README.md) · [Changelog](CHANGELOG.md) |

## Status e escopo

A RC3 é uma versão experimental de pré-lançamento. A RC2 assinada e a versão estável de pesquisa v1.0.0 mantêm seus próprios resultados de qualificação e artefatos. Alterações posteriores na branch `main` precisam passar pelos procedimentos de qualificação aplicáveis.

Os registros do laboratório, a reexecução de cenários históricos e a publicação bem-sucedida de uma release não concedem autoridade de merge em runtime.

A revisão técnica da RC3 mantém o parecer favorável com condições (`FAVORABLE_WITH_CONDITIONS`), com as condições C1–C5 satisfeitas. SR-1 e SR-6 permanecem abertos. F-01 foi parcialmente corrigido, enquanto F-03, F-06 e F-07 continuam em aberto. A confiança organizacional independente no revisor e no signatário ainda não foi validada.

Os resultados da implementação de referência não concedem autorização para integração ou publicação. As decisões do mantenedor relativas a uma release pertencem a um processo separado.

`integration_authorized: false` · `publication_ready: false` · `production_ready: false` · `merge_authority: false`

[Licença Apache-2.0](LICENSE) · [Avisos](NOTICE) · [Citação](CITATION.cff) · [Contribuições](CONTRIBUTING.md)

Ao citar o projeto, informe a versão exata do pacote, o commit e o experimento utilizado. O ITM é um projeto de pesquisa independente, sem vínculo com Anthropic, OpenAI, Entire ou GitHub.
