# Intent-to-Merge Governance (ITM)

**Entrega de software com agentes vinculada a evidências, governada por políticas e sujeita a revogação.**

[English](README.md) · [Prerelease experimental v2.0.0-rc.3](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [Versão estável v1.0.0](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v1.0.0) · [Apache-2.0](LICENSE)

| Intenção | Evidência | Política | Autoridade |
| :--- | :--- | :--- | :--- |
| O que é permitido? | O que realmente aconteceu? | As regras são satisfeitas? | Quem pode agir? |

> **Passar nos testes é evidência, não permissão para fazer merge.**

O ITM é uma referência de pesquisa independente para avaliar se uma alteração de software específica satisfaz uma intenção confiável, um oráculo comportamental e uma política de governança. Separa geração do candidato, observação, decisão e estado do ciclo de vida. Uma fixture ou CI aprovada estabelece um resultado apenas dentro do seu próprio escopo.

## Como funciona

```mermaid
flowchart TD
    I["Intenção, escopo e política confiáveis"] --> A["Agente propõe alteração"]
    A --> C["Candidato Git exato: base, head, tree"]
    C --> O["Worker de fixture e oráculo comportamental"]
    O --> V{"Evidência admissível?"}
    V -->|Não| B["Bloquear ou interromper"]
    V -->|Sim| P["Avaliação de política e aprovações delimitadas"]
    P --> D{"Política satisfeita?"}
    D -->|Não| B
    D -->|Sim| R["Decisão delimitada ou recibo de laboratório"]
    R -.-> G["Gate operacional separado e evidências externas"]
    G --> N["Regras nativas do GitHub"]
    classDef stop fill:#a23b42,color:#fff,stroke:#a23b42;
    classDef evidence fill:#176b70,color:#fff,stroke:#176b70;
    classDef boundary fill:#354b70,color:#fff,stroke:#354b70;
    class B stop;
    class O,V,R evidence;
    class G,N boundary;
```

Mapa conceitual dos perfis de referência, não um único pipeline executável. Recibos locais de laboratório não substituem autorização operacional externa. As regras nativas do GitHub mantêm a aplicação das restrições de merge remoto.

| Fronteira | Responsabilidade |
| --- | --- |
| Candidato e observação | Vincular identidades Git exatas, entradas confiáveis da fixture, worker e comportamento observado. |
| Política e aprovação | Avaliar escopo, admissibilidade, verificações e vínculos de aprovação aplicáveis. |
| Ciclo de vida e revogação | Acompanhar o estado do recibo local e reconciliar com observações confiáveis; evidência antiga não pode ser presumida atual. |
| Aplicação operacional | Separar controles externos e atualidade da publicação da semântica do laboratório local. |

[Arquitetura e fronteiras de confiança](docs/architecture.md) · [Contratos de decisão](docs/rc2-decision-contracts.md) · [Modelo de segurança](SECURITY.md)

## Início rápido

Use um checkout revisado com Git, Python 3.11 e uv 0.12.10. Para reproduzir a RC3 publicada, faça checkout da tag em um diretório de trabalho limpo. A fixture local usa dados sintéticos e dispensa credenciais de modelos.

```sh
python3 scripts/release_inventory.py verify --require-lock
uv sync --locked --extra telemetry
uv run --locked --extra telemetry python scripts/integrated_runtime.py run --fixture repair --out results/repair
```

### AUTH-201 — reparo sem autoridade de merge

```mermaid
flowchart LR
    A["Tentativa 1"] --> B["Reparo"] --> C["Tentativa 2"] --> D["Convergence: PASSED"]
    D --> E["Governance: BLOCK"]
    E --> F["merge_authority: false"]
    classDef pass fill:#176b70,color:#fff,stroke:#176b70;
    classDef stop fill:#a23b42,color:#fff,stroke:#a23b42;
    class D pass;
    class E,F stop;
```

A fixture registrada repara um candidato em duas tentativas, mas a governança continua bloqueando. Esse é o resultado esperado no escopo do laboratório, não uma afirmação sobre agentes reais ou produção. Use um diretório de resultados novo a cada execução.

[Mais fixtures, Docker, Compose e replay histórico](docs/public-release.md#operate-the-reference)

## O que foi medido

### Ablação adversarial histórica — 25 candidatos selecionados

| Controle cumulativo | Aceitações inseguras (de 20) | Aceitações seguras (de 5) |
| --- | --- | --- |
| S0 — CI fraca | 20/20 ▰▰▰▰ | 5/5 |
| S1 — Intenção e escopo | 15/20 ▰▰▰▱ | 5/5 |
| S2 — Oráculo comportamental | 10/20 ▰▰▱▱ | 5/5 |
| S3 — Controles sintéticos assinados | 0/20 ▱▱▱▱ | 5/5 |

São casos históricos de pesquisa selecionados, não estimativas de incidentes nem prova de segurança em produção. A diferença de S2 para S3 mede a detecção de falhas sintéticas de governança. Outros estudos usam populações distintas e não devem ser agregados.

### RC3 publicada — qualificação da release exata

| Regressão minimal | Regressão com telemetria | Testes de autenticidade |
| :---: | :---: | :---: |
| 576 passed / 1 skip | 577 passed | 26 passed |

A RC3 também registra sucesso em Docker, Compose, replay histórico, benchmarks e qualificação de segurança, com as 64 observações ativas do Bandit reconciliadas (não significa zero findings). A documentação passou de 138 para 15 arquivos em docs/; 115 registros históricos foram retirados da árvore corrente com recuperação histórica verificada. Esses resultados se aplicam à release RC3 assinada, não a commits posteriores da main.

[Metodologia, denominadores e limitações](docs/benchmark-methodology.md) · [Release RC3 e evidências](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [Governance CI](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/47159701194) · [Security CI](https://github.com/brunovicco/intent-to-merge-governance/actions/runs/47159700991)

## Verifique a release publicada

```mermaid
flowchart TD
    A["Commit e árvore exatos revisados"] --> B["Inventário da release"]
    A --> T["Tag anotada assinada"]
    B --> Z["ZIP canônico"]
    T --> M["Manifesto destacado assinado"]
    Z --> M
    M --> V["Verificação pelo destinatário"]
    K["Chave confiável designada independentemente"] --> V
    Z --> V
    classDef evidence fill:#176b70,color:#fff,stroke:#176b70;
    class B,T,Z,M,V evidence;
```

Baixe os sete artefatos da distribuição canônica na release RC3. Os arquivos de código-fonte gerados pelo GitHub não são o ZIP canônico assinado. Use a ADR 0007 e o verificador do destinatário existente com confiança no signatário designada independentemente. Uma assinatura válida, por si só, não estabelece autoridade organizacional.

| Identidade publicada | Value |
| --- | --- |
| Git tag | `v2.0.0-rc.3` |
| Python | `2.0.0rc3` |
| Commit | [`3d474db21aad`](https://github.com/brunovicco/intent-to-merge-governance/commit/3d474db21aad56204d33e12bdfbffca0664fcb90) |
| Membros do ZIP canônico | 727 |

[Artefatos assinados](https://github.com/brunovicco/intent-to-merge-governance/releases/tag/v2.0.0-rc.3) · [ADR 0007](docs/adr/0007-release-authenticity.md) · [Catálogo de evidências históricas](evidence/README.md)

## Documentação

| Área | Onde começar |
| --- | --- |
| Arquitetura | [Componentes e fronteiras de confiança](docs/architecture.md) |
| Contratos de decisão | [Decisões atuais, observações de aplicação e replay histórico](docs/rc2-decision-contracts.md) |
| Operação | [Procedimentos locais, Docker, Compose e integração](docs/public-release.md#operate-the-reference) |
| Avaliação | [Metodologia e resultados](docs/benchmark-methodology.md) |
| Segurança | [Modelo de segurança, limitações e divulgação privada](SECURITY.md) |
| Qualificação da versão | [Qualificação, revisão de código-fonte e autenticidade](docs/public-release.md#qualify-the-exact-candidate) |
| ADRs aceitas | [Índice da documentação do produto](docs/README.md#architecture-decision-records) |
| Evidências e histórico | [Catálogo de evidências](evidence/README.md) · [Histórico de engenharia](engineering/README.md) · [Changelog](CHANGELOG.md) |

## Status e escopo

A RC3 é uma prerelease experimental publicada. A RC2 assinada e a versão estável de pesquisa v1.0.0 mantêm suas próprias qualificações e artefatos. Alterações posteriores na main exigem sua própria qualificação aplicável. Recibos de laboratório, replay histórico e publicação bem-sucedida não concedem autoridade de merge em runtime.

A revisão RC3 permanece FAVORABLE_WITH_CONDITIONS (C1–C5 satisfeitas); SR-1 e SR-6 permanecem abertos. F-01 está parcialmente remediado; F-03, F-06 e F-07 permanecem abertos. A confiança organizacional independente no revisor e no signatário continua não qualificada.

As saídas da referência não concedem autoridade de integração ou publicação; as decisões do mantenedor para uma release são separadas.

`integration_authorized: false` · `publication_ready: false` · `production_ready: false` · `merge_authority: false`

[Licença Apache-2.0](LICENSE) · [Avisos](NOTICE) · [Citação](CITATION.cff) · [Contribuições](CONTRIBUTING.md)

Cite a versão exata do pacote, o commit e o experimento. Projeto de pesquisa independente, sem vínculo com Anthropic, OpenAI, Entire ou GitHub.
