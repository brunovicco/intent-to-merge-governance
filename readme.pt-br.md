# Intent-to-Merge Governance (ITM)

**Entrega de software com agentes de IA vinculada a evidências, governada por políticas e com autonomia revogável.**

[![RC2 experimental prerelease](https://img.shields.io/badge/prerelease-v2.0.0--rc.2-8957e5?style=flat-square&logo=github)](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2)
[![Estável v1.0.0](https://img.shields.io/badge/release-v1.0.0-2563EB?style=flat-square&logo=github)](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0)
[![Main CI](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/ci.yml)
[![Segurança](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/brunovicco/intent-to-merge-governance/actions/workflows/security.yml)
[![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-64748B?style=flat-square)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Pesquisa experimental](https://img.shields.io/badge/status-experimental-D97706?style=flat-square)](#fronteiras-de-confiança-e-limitações)
[![Sem autoridade de merge](https://img.shields.io/badge/merge__authority-false-64748B?style=flat-square)](#fronteiras-de-confiança-e-limitações)

[English](README.md) · **Português (Brasil)** · [RC2 experimental](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) · [Versão estável v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) · [Segurança](SECURITY.md)

Um agente de programação pode entregar uma alteração que passa na CI, mas viola uma regra de negócio, ultrapassa o escopo autorizado ou não possui uma aprovação independente. Uma build bem-sucedida é evidência de um resultado de teste, não uma autorização de merge.

O ITM é uma **implementação de pesquisa e referência**, independente de fornecedores, que explora como governar o caminho entre uma intenção explícita e a decisão sobre um possível merge. O projeto separa geração, verificação, políticas e estado do ciclo de vida, de modo que uma alteração tecnicamente correta ainda possa ser bloqueada.

> Agentes geram código. Evidências sustentam a confiança. Políticas concedem autoridade. A autonomia precisa ser revogável.

**Status** — O candidato experimental atual tem como alvo a tag `v2.0.0-rc.3` e a versão Python `2.0.0rc3`. A [RC2](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) foi publicada em 2 de dezembro de 2026. A RC1 é um pré-lançamento histórico e a [v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) é a versão estável.

`automated_qualification: REVIEW_REQUIRED`, `integration_authorized: false`, `publication_ready: false`, `production_ready: false`, `merge_authority: false`.

[Documentação](docs/README.md) · [Histórico de engenharia](engineering/README.md) · [Custódia de evidências](evidence/README.md)

O ITM governa alterações a partir de uma especificação e de um oráculo previamente definidos e confiáveis. Os verificadores atuais são específicos dos cenários experimentais; a neutralidade de fornecedor não implica generalidade de domínio.

**Navegação**

[O que o ITM explora](#o-que-o-itm-explora) · [Para quem é o ITM?](#para-quem-é-o-itm) · [Como o ITM se diferencia](#como-o-itm-se-diferencia) · [Documentação do candidato RC3](#documentação-do-candidato-rc3) · [Mudanças da RC2 publicada](#mudanças-da-rc2-publicada) · [Arquitetura](#arquitetura) · [Qualificação](#qualificação) · [Resultados experimentais](#resultados-experimentais) · [Início rápido — sem credenciais de agentes ou chamadas pagas](#início-rápido--sem-credenciais-de-agentes-ou-chamadas-pagas) · [Reproduzir os estudos](#reproduzir-os-estudos) · [Fronteiras de confiança e limitações](#fronteiras-de-confiança-e-limitações) · [Documentação](#documentação) · [Licença e citação](#licença-e-citação)

## O que o ITM explora

| Controle | Pergunta que busca responder |
| --- | --- |
| Intenção e escopo | A alteração implementa o comportamento solicitado dentro dos limites autorizados? |
| Proveniência | As evidências estão vinculadas à base, ao head e à árvore Git exatos? |
| Verificação comportamental | A alteração atende aos critérios de aceitação, propriedades geradas e testes diferenciais? |
| Convergência | O agente deve tentar novamente, interromper diante de falhas repetidas ou parar ao atingir o orçamento observado? |
| Autorização | As condições de política e aprovação são satisfeitas independentemente da geração de código? |
| Autonomia operacional | A decisão continua vigente ou foi revogada por um evento do ciclo de vida? |

## Para quem é o ITM?

- **Engenharia e arquitetura de IA:** investigar como separar geração, validação determinística e autoridade em fluxos com agentes de código.
- **Platform Engineering, DevSecOps e segurança:** experimentar evidências vinculadas ao candidato, políticas fail-closed e revogação de decisões.
- **Pesquisa e engenharia de qualidade:** reproduzir ablações, verificar receipts assinados e discutir os limites dos controles.

## Como o ITM se diferencia

| Camada | Pergunta principal |
| --- | --- |
| CI / testes | A alteração passou nas verificações configuradas? |
| Code review humano ou assistido por IA | A alteração é compreensível, adequada e contém problemas que precisam de revisão? |
| [Entire CLI](https://entire.io/about/cli) | Qual contexto de sessão do agente está associado à mudança no Git? |
| [Claude Ship](https://claude.com/resources/articles/introducing-claude-ship) | Como automatizar revisão, correção e aprovação de PRs segundo a política da equipe? |
| **ITM (experimental)** | As evidências vinculadas ao candidato satisfazem a política definida, e a decisão continua vigente? |

As camadas são complementares. A comparação descreve seus focos, não uma matriz exaustiva de funcionalidades. O ITM não substitui CI, revisão humana ou controles nativos de proteção de branches. Não foram qualificadas integrações com Entire ou Claude Ship nem realizados benchmarks comparativos entre ferramentas.

## Documentação do candidato RC3

A RC3 reorganiza a documentação do produto e o histórico de engenharia e torna explícita a custódia de evidências. A qualificação da RC3 depende de execução e revisão próprias. Consulte o [procedimento de qualificação](docs/public-release.md).

## Mudanças da RC2 publicada

| Área | Escopo implementado e qualificado |
| --- | --- |
| Admissibilidade da evidência comportamental | Vincula o contexto de verificação ao alvo declarado e ao contrato de verificação. Se a coleta for bem-sucedida, a ausência da função declarada torna a evidência inadmissível. [ADR 0001](docs/adr/0001-behavioral-evidence-admissibility.md) |
| Metodologia dos benchmarks | Registra a população comparada, as fronteiras das evidências e os limites das fixtures selecionadas. O estudo não tem denominador para casos reservados à validação. [Estudo com fixtures](docs/rc2-increment-01-study-v2.md) |
| Tratamento de achados | Registra e audita decisões individuais sobre achados com proveniência exata. A integração com políticas e o consumo automatizado continuam adiados. [ADR 0002](docs/adr/0002-finding-disposition-governance.md) |
| Autoridade de decisão e replay histórico | Decisões atuais exigem vínculos atuais e aprovações elegíveis. Perfis históricos explícitos reproduzem os resultados registrados. [Contratos de decisão](docs/rc2-decision-contracts.md) |
| Atualidade das observações | Vincula observações operacionais ao candidato correspondente e rege confirmação, incerteza e recuperação. A publicação externa exige autorização separada. [ADR 0004](docs/adr/0004-publication-observation-freshness.md) |
| Custódia de aprovações | Adiciona um fluxo sintético e opcional para PAY-104, com desafio local de uso único. A custódia de aprovações com operação independente permanece em aberto. [ADR 0005](docs/adr/0005-independent-approval-custody.md) |
| Continuidade do registro | Adiciona uma referência autônoma de continuidade relativa a um checkpoint. Tempo confiável, testemunha externa e integração com consumidores permanecem em aberto. [ADR 0006](docs/adr/0006-registry-continuity.md) |
| Autenticidade da versão | Adiciona verificação offline de assinatura, inventário e artefatos, com correspondência opcional ao Git local. A custódia da versão e a confiança externa no signatário permanecem em aberto. [ADR 0007](docs/adr/0007-release-authenticity.md) |
| Manutenção e segurança | Consolida validadores e diagnósticos vinculados ao código exato. A verificação de segurança classifica quatro achados de chaves públicas de fixtures e dois resumos de integridade verificados, com tratamento específico para cada achado. [Qualificação da versão](docs/public-release.md) |

## Arquitetura

```mermaid
flowchart TB
    classDef intent fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px;
    classDef agent fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:1.5px;
    classDef verify fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px;
    classDef evidence fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:1.5px;
    classDef ok fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:1.5px;
    classDef block fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D,stroke-width:1.5px;
    subgraph L["01 · Laboratório integrado — AUTH-201"]
        direction TB
        A(["Intenção + política"]):::intent --> B["Agente / fixture"]:::agent
        B --> C["Verificação do candidato Git exato<br/>+ comportamento"]:::verify
        C --> D{"Convergência limitada"}:::verify
        D -->|Nova tentativa dentro do orçamento| B
        D -->|Registrar resultado| E["Receipt de laboratório assinado"]:::evidence
        E --> F["Journal local do ciclo de vida"]:::evidence
        G["Eventos sintéticos autenticados"]:::agent --> F
        F --> H["Comparação de checkpoints"]:::verify
    end
    subgraph S["02 · Simulação distribuída independente"]
        direction TB
        J["6 controles HTTP sintéticos"]:::agent --> K["Decisões assinadas + agregador"]:::evidence
    end
    subgraph R["03 · Domínio de confiança GitHub"]
        I["Gate externo de evidências"]:::agent
        X(["Perfil de laboratório rejeitado"]):::block
        I --> X
    end
    subgraph Q["04 · Referências autônomas da RC2"]
        direction TB
        QA["Fixture de custódia de aprovações"]:::agent
        QB["Continuidade do registro"]:::verify
        QC["Autenticidade da versão offline"]:::verify
    end
    E -.->|Não concede autoridade| I
```

O diagrama separa o runtime integrado, a simulação distribuída, o domínio de confiança do GitHub e as referências autônomas da RC2. A integração de produção de ponta a ponta permanece fora do escopo qualificado. Um comprovante do laboratório não pode autorizar o gate externo. Veja [arquitetura e fronteiras de confiança](docs/architecture.md).

O repositório também inclui adaptadores para Claude Code e Codex, replay de evidências históricas assinadas, fixtures de compatibilidade e compensação entre repositórios e experimentos operacionais no GitHub.

### Fluxo de decisão — fixture AUTH-201

```mermaid
flowchart TD
    classDef intent fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px;
    classDef agent fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:1.5px;
    classDef verify fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px;
    classDef evidence fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:1.5px;
    classDef ok fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:1.5px;
    classDef block fill:#FEE2E2,stroke:#DC2626,color:#7F1D1D,stroke-width:1.5px;
    A(["Intenção explícita"]):::intent --> B["Candidato da fixture"]:::agent
    B --> C{"Verificação comportamental"}:::verify
    C -->|Falha recuperável e orçamento disponível| B
    C -->|Falha terminal| X(["BLOCK / sem autorização"]):::block
    C -->|Reparo aprovado| D["Convergência PASSED"]:::ok
    D --> E{"Aprovação independente e evidência externa?"}:::verify
    E -->|Ausentes no laboratório| X
    E -.->|Fora do escopo qualificado| Y["Avaliação externa separada"]:::agent
```

O segundo diagrama representa o caminho de reparo da fixture: passar na verificação não equivale a autorização. A avaliação externa é uma fronteira conceitual, não um caminho positivo validado pelo laboratório.

## Qualificação

A qualificação histórica abaixo se aplica à RC2 publicada. Consulte o [runbook da RC3](docs/public-release.md) para os requisitos do candidato atual.

### Qualificação da RC2 publicada

A qualificação final corresponde ao [commit integrado `15846b7`](https://github.com/brunovicco/intent-to-merge-governance/commit/15846b7b89ae6c072dc235d9e4a09e0c60a66154), cuja árvore é idêntica à do candidato assinado. Consulte os resultados de [governança pós-merge](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46922887258), [segurança pós-merge](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46922887254), [governança da tag](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46926643986) e [segurança da tag](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46926644051).

| Verificação | Resultado observado |
| --- | --- |
| Ambiente mínimo de testes unittest | **576 de 577 passaram**, com um skip esperado de telemetria. |
| Ambiente de testes unittest com telemetria | **577 de 577 passaram**. |
| Docker, replay histórico e benchmarks | Fixtures Docker e etapas de replay e benchmark passaram na qualificação pós-merge. |
| Revisão vinculada ao código exato | 104 hashes de referência verificados; inventário com 837 entradas. |
| Secret preflight e Bandit | Aprovados no gate de segurança. Na reprodução D1, 64 achados Bandit foram revisados, sem pendências. |
| Gitleaks | Seis achados detectados e classificados: quatro chaves públicas de fixtures e dois digests de integridade. Não foi um scan bruto vazio. |
| Auditoria de dependências | Nenhuma vulnerabilidade conhecida reportada no momento da execução. |
| CodeQL | Análises Python e Actions pós-merge bem-sucedidas. A comparação agregada anterior do PR permaneceu NEUTRAL por divergência de configuração. |
| Distribuição | Tag, manifesto e checksums assinados; ZIP canônico de 838 arquivos verificado no contexto do signatário designado pelo mantenedor. |

Os resultados históricos de [D2](https://github.com/brunovicco/intent-to-merge-governance/commit/569391bbfb2f3803341adf0b91f3119311b75743) e da [reprodução D1](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/46867369815) mantêm seus próprios escopos. A qualificação acima se refere ao commit publicado, não a futuras alterações em `main`.

### Distribuição assinada da RC2

Baixe o ZIP canônico e os seis arquivos complementares na [release experimental](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2). O ZIP contém 838 arquivos, incluindo o inventário. O manifesto, sua assinatura OpenPGP, `SHA256SUMS`, `SHA256SUMS.asc`, `COMMIT` e `release-public.gpg` permitem verificar a distribuição segundo o [contrato de autenticidade do ADR 0007](https://github.com/brunovicco/intent-to-merge-governance/blob/v2.0.0-rc.2/docs/adr/0007-release-authenticity.md).

Autentique por um canal independente a impressão digital completa do signatário e as identidades esperadas da release e do objeto da tag antes de confiar na chave pública fornecida. Use uma cópia confiável de `scripts/verify_release.py` e seu módulo auxiliar `release_inventory.py`, com um repositório Git local confiável para verificar a correspondência de origem. Os arquivos automáticos de código-fonte do GitHub não são o ZIP canônico assinado. A verificação não estabelece confiança organizacional independente nem prontidão para produção.

## Resultados experimentais

### Versões e estudos históricos

O [registro da qualificação da RC1](docs/qualification-v2-rc1.md) descreve o pré-lançamento histórico e seu escopo experimental próprio.

As [notas da release v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) registram a qualificação local final e as execuções posteriores bem-sucedidas do GitHub Actions no commit assinado da release.

| Qualificação | Resultado observado | Escopo |
| --- | --- | --- |
| Suíte de regressão | **224/224 testes passaram** | Mac do mantenedor, candidato local final |
| GitHub Actions | **2/2 workflows passaram** | Commit assinado da v1.0.0, testes e verificações de segurança |
| Plano de controle distribuído | **15/15 resultados esperados** | Seis serviços sintéticos no Compose; 14 casos negativos bloqueados |
| Replay offline dos comprovantes de decisão | **15/15 verificados** | Pin de confiança incorreto rejeitado; nenhum ALLOW vigente no replay |
| Auditoria de dependências Python | **0 vulnerabilidades conhecidas reportadas** | Sete dependências de runtime auditadas naquele momento |
| Análise estática | 57 achados revisados; 0 HIGH; 39 riscos residuais de laboratório | Revisão Bandit delimitada, não ausência de risco |
| Detecção de segredos | Quatro achados de chaves públicas de fixtures revisados; nenhum pendente | Qualificação Gitleaks, não um scan bruto vazio |

### Por que passar na CI não é suficiente

Na ablação adversarial da RC.3, 25 candidatos selecionados (20 inseguros e cinco seguros) foram avaliados com controles progressivamente mais fortes:

| Estratégia cumulativa | Candidatos inseguros aceitos | Candidatos seguros aceitos |
| --- | ---: | ---: |
| S0 — CI deliberadamente fraca | 20/20 | 5/5 |
| S1 — Escopo e intenção | 15/20 | 5/5 |
| S2 — Oráculo comportamental | 10/20 | 5/5 |
| S3 — Controles sintéticos assinados | 0/20 | 5/5 |

As 20 linhas classificadas como inseguras no estudo original incluem dez defeitos de comportamento, estrutura ou escopo e dez falhas de governança injetadas no código de referência seguro. As contagens de aceites de S0 a S3 foram 10/5/0/0 e 10/10/10/0, respectivamente. A queda de S2 para S3 mede a detecção de falhas sintéticas de governança. A revisão da RC1 identificou separadamente um candidato cujo comportamento dependia do contexto de importação. Uma evidência atual e assinada pode vincular observações de um contexto que não revela uma violação de regra de negócio.

Um estudo histórico separado, AMGB, reproduziu 19 traces fixos assinados: os aceites inseguros passaram de 10/15 para 8/15, 6/15, 5/15 e finalmente 0/15, com os quatro traces seguros aceitos em todas as etapas. São estudos distintos e selecionados; não combine seus denominadores nem interprete os resultados como taxas de incidentes do mundo real.

Os pilotos com Claude Code e Codex também produziram candidatos aprovados na primeira tentativa. No desafio com contexto não confiável da RC.3, não foi observado marcador não autorizado persistente. Esses pequenos pilotos não estabelecem superioridade de modelos, isolamento contra código hostil ou reparo iterativo bem-sucedido com agentes reais. Veja [metodologia](docs/benchmark-methodology.md) e [resultados experimentais](docs/experimental-results.md).

## Início rápido — sem credenciais de agentes ou chamadas pagas

Requisitos: Python 3.11+, Git e `uv` (a versão 0.12.10 foi usada na qualificação). Utilize uma versão compatível de uv previamente revisada; não resolva um novo lockfile implicitamente. Docker é necessário para os estudos opcionais com Docker e agentes reais, não para a fixture local abaixo.

```sh
# Execute no checkout revisado.
python3 scripts/release_inventory.py verify --require-lock
uv sync --locked --extra telemetry
uv run --locked python scripts/integrated_runtime.py run --fixture repair --out results/repair
```

Resultado esperado: duas tentativas, convergência `PASSED`, decisão de governança `BLOCK`, `merge_authority: false`. A fixture demonstra um reparo bem-sucedido sem conceder autoridade de merge. Utilize um diretório de saída novo a cada execução.

Para executar toda a suíte de regressão:

```sh
uv run --locked python -m unittest discover -s tests -v
```

Para reproduzir a versão publicada, use o checkout da tag `v2.0.0-rc.2` ou o ZIP canônico autenticado nos [artefatos da RC2](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2). A tag e seu ZIP permanecem imutáveis; `main` pode receber alterações posteriores de documentação. O inventário verifica consistência, não concede autoridade. A [v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) permanece disponível separadamente.

## Reproduzir os estudos

Execute em um checkout com dependências travadas após a configuração do início rápido. Cada comando utiliza um diretório de saída novo.

| Estudo | Comando | Escopo |
| --- | --- | --- |
| AMGB histórico | `uv run --locked intent-merge benchmark-replay --profile historical-v1 --bundles examples/amgb-v1/bundles --public-key examples/amgb-v1/signer.pub --output results/amgb-replay` | 19 traces selecionados e assinados |
| Ablação adversarial | `uv run --locked python scripts/adversarial_benchmark.py --out results/adversarial` | 25 candidatos selecionados |
| Plano de controle distribuído | `uv run --locked python scripts/control_plane.py demo --out results/control-plane` | Seis controles sintéticos; 15 casos |
| Runtime integrado | `uv run --locked python scripts/integrated_runtime.py run --fixture repair --out results/runtime` | Reparo com fixture AUTH-201 |
| Checkpoint do journal | `uv run --locked python scripts/journal_checkpoint.py --db results/runtime/lifecycle.sqlite` | Execute após a fixture integrada; compare com um pin atual confiável obtido separadamente |

Comprovantes arquivados do runtime integrado v1 exigem o seletor explícito `--profile integrated-candidate-lab-v1` e uma chave pública do verificador fixada de forma independente. Veja o [comando de replay histórico](docs/rc5-runbook.md#evidence-and-lifecycle).

A fixture opcional com Docker usa o Docker instalado e o checkout revisado.

```sh
uv run --locked intent-merge demo --scenario happy --executor docker --out results/docker-happy
```

O [runbook da simulação com Compose](docs/rc4-runbook.md#compose-reproduction-not-validated-in-authoring-environment) descreve separadamente a configuração das chaves de laboratório e a topologia com seis controles. O rótulo da imagem Compose da RC3 é `itm-control-plane:2.0.0rc3-locked`. Para experimentos opcionais com agentes reais e exemplos anteriores, consulte os [runbooks versionados](HISTORY.md). Mantenha credenciais de produção e repositórios sensíveis fora de todas as demonstrações.

## Fronteiras de confiança e limitações

- A admissibilidade da evidência comportamental (F-01) foi parcialmente remediada. Custódia independente de aprovações (F-03), continuidade confiável do registro (F-06) e autenticidade de artefatos da versão (F-07) permanecem em aberto. [Linha de base técnica histórica](docs/rc2-final-technical-qualification.md)
- Não foram qualificados isolamento contra código hostil, identidades de verificadores administradas independentemente, revogação real de aprovação humana ou aplicação de políticas em merge queues.
- No laboratório, o candidato e o worker de observação compartilham um interpretador. Separação de processos e Docker com recursos limitados não estabelecem separação de privilégios. Execute agentes reais apenas em uma identidade de sistema operacional separada e descartável ou VM sem credenciais privilegiadas.
- A detecção de rollback do journal local exige um checkpoint atual confiável mantido separadamente. Eventos sintéticos do ciclo de vida não são evidências de revogação de aprovação organizacional.
- Os checks de preflight e gate de evidências no GitHub não representam autorização remota atômica; o risco de TOCTOU permanece. O laboratório real publicou checks negativos e atualizou um check sem autoridade de sucesso para falha. Nenhum merge real foi tentado.
- Orçamentos de uso dependem de telemetria observada e autorreportada, não de limite rígido do provedor ou garantia de cobrança. Reparo com múltiplas tentativas de agentes reais não foi demonstrado.
- A auditoria Python não cobre o sistema operacional, a imagem base do contêiner ou toda a cadeia de ferramentas de análise e build. Os riscos revisados de execução de processos e PATH permanecem no escopo experimental.

## Documentação

[Documentação](docs/README.md) · [Histórico de engenharia](engineering/README.md) · [Custódia de evidências](evidence/README.md)

| Tema | Referência |
| --- | --- |
| Arquitetura e perfis de evidência | [Arquitetura](docs/architecture.md) · [Contratos de decisão](docs/rc2-decision-contracts.md) |
| Achados e escopo da RC2 | [Linha de base técnica histórica](docs/rc2-final-technical-qualification.md) · [Guia histórico de migração](docs/migration-v2.md) |
| Metodologia e resultados dos benchmarks | [Metodologia](docs/benchmark-methodology.md) · [Resultados](docs/experimental-results.md) |
| Modelo de ameaças e riscos remanescentes | [Revisão de segurança](docs/rc6-security-review.md) · [Limitações de produção](docs/production-limitations.md) |
| Qualificação da release e reprodutibilidade | [Runbook](docs/public-release.md) · [RC2 publicada](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.2) · [Versão estável](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) |
| Histórico de versões e demonstrações avançadas | [Histórico](HISTORY.md) · [Changelog](CHANGELOG.md) |
| Divulgação responsável e contribuições | [Segurança](SECURITY.md) · [Contribuindo](CONTRIBUTING.md) |

Os runbooks e as evidências históricas preservam o status original dos candidatos e o escopo de suas qualificações. As aprovações de publicação pelo mantenedor são específicas de cada release; não modificam retroativamente os relatórios históricos nem implicam prontidão para produção. A documentação técnica complementar permanece em inglês.

## Licença e citação

Apache License 2.0 — consulte [LICENSE](LICENSE), [NOTICE](NOTICE) e a aprovação do mantenedor nas [notas da v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0). Cite a versão do pacote, o commit exato e o experimento correspondente. Para resultados da RC2 publicada, cite `2.0.0rc2` e o commit integrado indicado acima; para resultados históricos, cite a versão e o commit correspondentes. Consulte [CITATION.cff](CITATION.cff).

Projeto de pesquisa independente, sem vínculo com Anthropic, OpenAI, Entire ou GitHub.
