# Corte Logo · Entrega final

**Sistema web de agendamento para barbearias**

| | |
|---|---|
| **Disciplina** | Engenharia de Software · Ciência da Computação · Projeto Integrador Ciclo 2 · CEUB · Turma B · 2026/2 |
| **Professor** | Uender Amaral |
| **Opção** | B · Projeto pessoal (problema real de barbearias pequenas) |
| **Equipe** | Lucas Agra (GP) · Matheus Mota (Analista) · Pedro Henrique Baliza Ramos (Dev) |
| **Apresentação** | 07/12/2026, ao vivo, com arguição individual |
| **Versão entregue** | [v1.1.0 · Identidade e experiência](https://github.com/PedroBaliz/corte-logo/releases/tag/v1.1.0) (02/12/2026) |
| **Sistema no ar** | <https://corte-logo.vercel.app> |
| **Repositório** | <https://github.com/PedroBaliz/corte-logo> |
| **Backlog (Kanban)** | <https://github.com/users/PedroBaliz/projects/3> |

---

## 1. Resumo

Barbearias pequenas marcam horário por WhatsApp ou caderno, o que gera conflito de agenda, falta sem registro e cliente perdido por demora na resposta. O **Corte Logo** mostra ao cliente só os horários realmente livres, deixa que ele agende sozinho e dá ao barbeiro a agenda do dia num painel.

O projeto foi conduzido em três iterações (IT1 · jornada e planejamento, IT2 · construção e qualidade, IT3 · entrega e sustentação) e terminou com:

| Indicador | Resultado |
|---|---|
| Requisitos *Must* entregues | **11 de 11**, cada um com teste automatizado |
| Requisitos *Should* entregues | **7** (RF08, RF10, RF15, RF16, RF17, RF19, RF20) |
| Testes automatizados | **318**, rodando no CI contra PostgreSQL |
| Cobertura de código | **99,04%** (o RNF04 pedia 60%) |
| Releases publicadas | **7** (v0.1.0 a v1.1.0) |
| Decisões de arquitetura registradas | **8 ADRs** |
| Mudanças de escopo controladas | **12** (M01 a M12) |
| Issues fechadas · PRs integrados | 46 · 69 |

## 2. Equipe e papéis

| Papel | Integrante | Critérios | Responde por |
|---|---|---|---|
| GP · Gestão e Jornada | Lucas Agra | C1, C6 | Plano de gestão (A01–A12), Kanban, aceite, lições |
| Analista · Processo, Requisitos e Projeto | Matheus Mota | C2, C3 | BPMN, requisitos, UML, protótipo, roteiro de retomada |
| Dev · Código e Qualidade | Pedro Henrique Baliza Ramos | C4, C5, C7 | Código, testes, pipeline, deploy, releases |

O ensaio cruzado de 06/12 preparou cada integrante para responder sobre a área dos outros (risco R2).

## 3. Jornada e evolução (C1)

### 3.1 Releases

| Release | Data | O que entregou |
|---|---|---|
| v0.1.0 | 25/11 | IT1: BPMN, requisitos com MoSCoW, modelo de dados, protótipo, stack |
| v0.2.0 | 25/11 | Ambiente Django, CI no GitHub Actions e primeiro deploy na Vercel |
| v0.3.0 | 25/11 | Cadastro e login de cliente e barbeiro (RF01–RF04) |
| v0.4.0 | 26/11 | Serviços, vitrine e horário de funcionamento (RF12, RF13, RF18) |
| v0.5.0 | 28/11 | Horários livres, agendamento com trava contra reserva dupla, cancelamento e agenda do barbeiro (RF05–RF07, RF09) |
| **v1.0.0 · MVP** | 30/11 | *Should*: histórico, bloqueios, avisos, admin, agendamento pelo barbeiro (RF08, RF10, RF15–RF17, RF19, RF20) |
| **v1.1.0** | 02/12 | Identidade visual Corte Logo, telas redesenhadas, tudo servido sem CDN |

### 3.2 Jornada do usuário (U1–U7)

| Etapa | Perfil | Antes (WhatsApp/caderno) | Com o Corte Logo | Requisitos |
|---|---|---|---|---|
| U1 | Cliente | Mensagem sem saber se o barbeiro atende | Cria conta e entra | RF01, RF02 |
| U2 | Admin/Barbeiro | Horários e preços soltos em conversas | Expediente e serviços cadastrados | RF03, RF04, RF12, RF18 |
| U3 | Cliente | Perguntava preço e tempo de cada serviço | Vitrine pública com preço e duração | RF13 |
| U4 | Cliente | Barbeiro folheava o caderno procurando brecha | Só os horários livres aparecem | RF05 |
| U5 | Cliente | Dois clientes no mesmo horário | Confirma e o horário já é dele, sem duplicidade | RF06 |
| U6 | Cliente | Desistência esquecida, horário ocioso | Vê e cancela os agendamentos | RF07, RF08 |
| U7 | Barbeiro | Sem visão do dia | Painel com linha do tempo, avisos, bloqueios e agendamento por ele | RF09, RF10, RF15, RF19, RF20 |

A matriz de rastreabilidade completa (problema → BPMN → requisito → modelo → código → teste → release) está em `docs/gestao/README.md` (Ficha 3).

## 4. Processo e requisitos (C2)

- **Processo de negócio:** BPMN 2.0 *to-be* com três raias (cliente, sistema e barbearia), em `docs/bpmn/`. A primeira versão foi revisada e a tabela do que mudou ficou no repositório.
- **Backlog:** cada requisito virou uma issue com 3 a 5 critérios *Dado/Quando/Então*, priorizada por MoSCoW no GitHub Projects.
- **Modelo de desenvolvimento:** iterativo e incremental, com práticas do Scrum e Kanban com WIP ≤ 2 por pessoa (`docs/modelo-de-desenvolvimento.md`).

| Prioridade | Requisitos | Situação |
|---|---|---|
| **Must** | RF01–RF07, RF09, RF12, RF13, RF18 | 11 entregues |
| **Should** | RF08, RF10, RF15, RF16, RF17, RF19, RF20 | 7 entregues |
| **Could** | RF14 (e-mail de confirmação) | Não implementado |
| **Retirado** | RF11 (barbeiro confirmar ou recusar) | Substituído pelo agendamento que nasce confirmado (ADR 0006) |

| Não funcional | Como foi atendido |
|---|---|
| RNF01 · carregar em menos de 3 s | Páginas renderizadas no servidor, sem CDN externa |
| RNF02 · senha com hash | bcrypt configurado em `PASSWORD_HASHERS` |
| RNF03 · responsivo | Layout pensado para celular desde o protótipo |
| RNF04 · cobertura ≥ 60% | 99,04%; o CI falha abaixo de 60% |
| RNF05 · link público | <https://corte-logo.vercel.app> |

## 5. Projeto do sistema (C3)

- **Stack:** Python 3.12, Django 5.2, PostgreSQL (Neon em produção, PostgreSQL também no desenvolvimento), pytest, GitHub Actions e Vercel.
- **Arquitetura:** monolito Django com as regras de horário concentradas em `src/agendamentos/services.py`. A função `horarios_livres()` cruza horário de funcionamento, bloqueios, agendamentos ativos e duração do serviço numa grade de 15 em 15 minutos.
- **Modelo de dados:** `usuario`, `barbeiro`, `servico`, `horario_funcionamento`, `bloqueio_horario` e `agendamento` (`docs/modelo-de-dados.md`).
- **UML e protótipo:** diagramas em `docs/arquitetura/`, e 9 telas no Figma, com as principais exportadas em `docs/prototipo/`.

| ADR | Decisão |
|---|---|
| 0001 | Stack Django: autenticação, ORM, migrations e admin prontos |
| 0002 | Hospedagem na Vercel, com PostgreSQL Neon |
| 0003 | PostgreSQL também no desenvolvimento local |
| 0004 | Trava de linha (`select_for_update`) contra reserva dupla |
| 0005 | Regras de negócio em `services.py` |
| 0006 | Agendamento nasce confirmado (RF11 retirado) |
| 0007 | Cliente sem conta no agendamento feito pelo barbeiro (RF19) |
| 0008 | Django Admin como painel do dono, cadastro de barbeiro fechado ao público |

As ADRs seguem o formato de Nygard (2011) e ficam em `docs/adr/`.

## 6. Ambiente, implementação e versionamento (C4)

- **Ambiente reproduzível por terceiros:** `requirements.txt` e `pyproject.toml` com versões fixas, `.env.example` com as variáveis, PostgreSQL local (ADR 0003) e o passo a passo em `README.md` e `docs/ambiente.md` (seção 9).
- **Versionamento:** repositório único no GitHub, com cada entrega feita numa branch e integrada por pull request com merge commit, o que preserva o histórico de cada branch. Os PRs citam a issue que resolvem (`Closes #N`), o que move o card no Kanban.
- **MVP funcionando:** os 11 *Must* e 7 *Should* em produção em <https://corte-logo.vercel.app>, demonstrados ao vivo na defesa.

| Perfil | O que faz | Telas |
|---|---|---|
| Visitante | Conhece a barbearia, vê serviços e preços, cria conta | `/`, `/servicos/`, `/contas/cadastro/` |
| Cliente | Agenda em etapas, revisa o resumo e confirma; acompanha e cancela | `/agendar/`, `/meus-agendamentos/` |
| Barbeiro | Vê o resumo e a linha do tempo do dia, recebe avisos, agenda para quem pediu por mensagem, bloqueia horários, cancela, gerencia serviços | `/barbeiro/` e subpáginas |
| Dono (admin) | Vê todos os agendamentos, cadastra barbeiros, define o horário de funcionamento | `/admin/`, `/painel/horario/` |

A regra mais crítica do sistema, a de que ninguém agenda o mesmo horário, é garantida por uma trava de linha no banco (ADR 0004). Ela vale para o agendamento do cliente, o do barbeiro e os bloqueios.

## 7. Qualidade (C5)

- **Integração contínua:** a cada pull request, o GitHub Actions roda lint (ruff), checagem de migrations, os testes contra PostgreSQL e o GitGuardian. Sem CI verde, nada entra na `main`.
- **Um teste por critério:** cada critério *Dado/Quando/Então* das issues virou pelo menos um teste.
- **Concorrência:** três testes disparam duas threads reais, cada uma com sua conexão: dois clientes no mesmo horário, barbeiro contra cliente e bloqueio contra agendamento. Sem a trava, o teste gravou dois agendamentos no mesmo horário; com a trava, um grava e o outro é recusado.
- **Defeitos registrados:** a issue #82 (tela inicial ainda dizia "Em construção") foi aberta com o rótulo `bug` e corrigida por PR.
- **Defeito encontrado pelos testes (PR #75):** um teste dos avisos falhava de forma intermitente porque o relógio do Windows tem resolução de cerca de 15 ms e dois eventos empatavam na ordenação. A correção passou a ordenar pelo horário do atendimento.
- **Telas com dados extremos:** nome longo, lista vazia e dia cheio, e um teste garante que nenhuma página carrega arquivo de fora, o que permite rodar a demo localmente.

| Métrica | Valor |
|---|---|
| Testes | 318 |
| Cobertura | 99,04% |
| Piso exigido pelo CI (RNF04) | 60% |

## 8. Gerenciamento do Projeto Integrador (C6)

O plano completo está no Kit de Artefatos (`docs/gestao/Kit_Artefatos_GP_CorteLogo.xlsx`), resumido em `docs/gestao/README.md`.

| Artefato | Situação |
|---|---|
| A01 TAP · A02 Partes interessadas · A03 EAP (7 pacotes, 27 itens) | Concluídos |
| A04 Cronograma (22 atividades, 4 marcos, caminho crítico) · A05 Estimativas PERT | Concluídos |
| A06 RACI · A07 Riscos (7, com dono) · A08 Comunicação | Concluídos |
| A09 Status e EVM | Valor planejado definido; horas reais não consolidadas |
| A10 Mudanças (M01 a M12) | 11 aprovadas e implementadas; M02 adiada |
| A11 Aceite · A12 Lições (L01 a L08) | Concluídos; aceite aguardando assinatura |

**Abordagem:** iterativa e incremental, com Kanban no GitHub Projects ligado ao repositório. O maior risco técnico, o cálculo de horários livres, só aparece com o código rodando; por isso os *Must* vieram primeiro, com teste, e o deploy saiu já na primeira semana (`docs/modelo-de-desenvolvimento.md`).

**Caminho crítico (A04):** stack e modelo de dados → ambiente Django → cadastros → agendamento → marco IT2 → *Should* e defeitos → deploy e release → marco IT3 → defesa. Sem folga, o que está registrado como o risco R1.

**Riscos principais:** R1 prazo curto com *Must* e *Should* (Alto), R2 código concentrado em um integrante (Alto), R3 regra de horários mais complexa que o previsto (Alto) e R5 deploy falhar na véspera (Alto, com demo local ensaiada como contingência).

**Mudanças mais relevantes:** retirada do RF11 (M05), criação do RF19 e do RF20 (M06, M07), RF16 e RF17 pelo Django Admin (M08), troca de nome para Corte Logo (M09) e identidade visual da v1.1.0 (M10).

## 9. Sustentação e encerramento (C7)

- **Deploy contínuo:** cada merge na `main` publica na Vercel, e o job `migrations-producao` aplica as migrations no banco de produção.
- **Versionamento semântico:** 7 releases com tag, notas e `CHANGELOG.md`.
- **Retomada por outra pessoa:** `README.md`, `docs/ambiente.md`, as 8 ADRs e `docs/retomada.md` explicam o que ler, como subir o sistema no primeiro dia, onde mexer em cada regra, o fluxo até a produção e os acessos a passar.

Para rodar localmente:

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python src/manage.py migrate
python src/manage.py runserver
pytest
```

## 10. Apresentação e defesa (C8)

A apresentação foi feita em 07/12/2026, ao vivo, em cerca de 17 minutos e meio, com os três integrantes: problema e jornada (Lucas), processo, requisitos e projeto (Matheus), demo da v1.1.0 e qualidade (Pedro), gestão (Lucas) e encerramento (Matheus), seguida da arguição individual.

Para que todos respondessem sobre qualquer parte, a equipe fez um ensaio cruzado com um banco de 46 perguntas, com cada resposta ligada à evidência e a autor e obra (`docs/entregas/ensaio-cruzado.md`). As decisões foram justificadas com as referências da seção 14: por exemplo, Sommerville para o modelo de processo e a equipe de 3, o Manifesto Ágil para a mudança do RF11, Nygard para as ADRs e Nielsen para o passo "Confirmar horário".

## 11. Checklist de entrega

| Item do enunciado | Evidência |
|---|---|
| Repositório único com código, `docs/` e README | <https://github.com/PedroBaliz/corte-logo> |
| Processo em BPMN | `docs/bpmn/` |
| Mapa de requisitos e backlog priorizado | Issues com MoSCoW e critérios; GitHub Projects |
| Arquitetura, modelo de dados, UML e protótipo | `docs/arquitetura/`, `docs/modelo-de-dados.md`, `docs/prototipo/` |
| Suíte de testes no pipeline e defeitos registrados | GitHub Actions; 318 testes, 99,04%; issue #82 e PR #75 |
| Plano Simplificado (A01 a A12) e Kanban atualizado | `docs/gestao/`; GitHub Projects |
| Release, roteiro de retomada e lições | Releases v0.1.0 a v1.1.0; `docs/retomada.md`; A12 |
| Fichas do Caderno de Dinâmicas (1 a 10) | Síntese das Fichas 1 a 3 em `docs/gestao/README.md`; o conteúdo das demais está nos artefatos correspondentes (release, retomada, ADRs, lições) |

## 12. Lições aprendidas

| ID | Lição |
|---|---|
| L01 | Marcos curtos e regra de corte dos *Should* desde o início |
| L02 | BPMN e critérios de aceitação antes de codar a regra central |
| L03 | Kanban ligado às issues e aos PRs, com WIP ≤ 2 |
| L04 | Protótipo completo antes de dividir as telas |
| L05 | Testes junto com cada requisito, CI e deploy desde a primeira semana |
| L06 | Revisão cruzada de PRs e ensaio entre os três integrantes |
| L07 | Assistente de IA (Claude) usado para rascunhar testes a partir dos critérios, com revisão da equipe e uso declarado nos commits |
| L08 | Fechar nome e identidade visual na primeira iteração |

## 13. Termo de aceite (A11)

Os 11 requisitos *Must*, a cobertura de testes, o sistema no ar, as releases e a documentação foram conferidos em 06/12/2026. A apresentação final ocorreu em 07/12/2026.

| | |
|---|---|
| **Validado por (GP)** | Lucas Agra · 06/12/2026 |
| **Aprovado por (Professor)** | ______________________________ · Data: ____/____/2026 |

## 14. Referências

- SOMMERVILLE, I. *Engenharia de Software*. 10. ed. São Paulo: Pearson, 2018.
- BECK, K. et al. *Manifesto para Desenvolvimento Ágil de Software*, 2001.
- SCHWABER, K.; SUTHERLAND, J. *The Scrum Guide*, 2020.
- ANDERSON, D. J. *Kanban*. Blue Hole Press, 2010.
- NYGARD, M. *Documenting Architecture Decisions*, 2011.
- WIGGINS, A. *The Twelve-Factor App*, 2011.
- BECK, K. *Extreme Programming Explained*, 1999.
- NIELSEN, J. *10 Usability Heuristics for User Interface Design*, 1994.
- KRUG, S. *Não me faça pensar*, 2000.
- DJANGO SOFTWARE FOUNDATION. *The Django admin site* (Django 5.2).
