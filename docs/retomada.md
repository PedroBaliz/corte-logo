# Roteiro de retomada

Este roteiro é para quem vai **assumir o Corte Logo** sem ter participado do projeto: um novo integrante, outra equipe ou o próprio cliente. Ele diz em que ordem ler, como subir o sistema, onde mexer em cada coisa e o que fica pendente. Atende ao handover da issue #39 (EAP 6.2, critério C7).

> **Em uma frase:** é um monolito Django com PostgreSQL. As regras de agendamento ficam em `src/agendamentos/services.py`, tudo é testado (318 testes, 98,5% de cobertura), e cada merge na `main` com o CI verde já vai para produção na Vercel.

## 1. O que ler, em ordem (cerca de 1 hora)

| # | Leitura | Para entender | Tempo |
|---|---|---|---|
| 1 | [README](../README.md) | O que o sistema faz, telas por perfil, como rodar | 10 min |
| 2 | [Modelo de dados](modelo-de-dados.md) | As 6 tabelas e as regras de negócio | 10 min |
| 3 | [ADRs 0001 a 0008](adr/) | Por que cada decisão foi tomada (stack, Vercel, trava, escopo) | 20 min |
| 4 | [Configuração do ambiente](ambiente.md) | Local, CI e produção, variáveis e deploy | 10 min |
| 5 | [Arquitetura e UML](arquitetura/) | Camadas, casos de uso e sequência do agendamento | 5 min |
| 6 | [CHANGELOG](../CHANGELOG.md) | O que mudou em cada uma das 7 releases | 5 min |

## 2. Primeiro dia: subir o sistema

1. Instale **Python 3.12** e **PostgreSQL** (o passo a passo do banco está em [ambiente.md](ambiente.md#postgresql-local-recomendado)).
2. Siga o **"Como rodar"** do [README](../README.md#como-rodar): `.venv`, `pip install -r requirements-dev.txt`, `.env` a partir do `.env.example`, `migrate`, `createsuperuser` e `runserver`.
3. Rode `pytest` e `ruff check .`. **Os 318 testes precisam passar** antes de qualquer mudança: se não passarem, o problema é do ambiente, não do código.
4. Monte uma barbearia de teste, como na demo:
   - entre em `/painel/horario/` com o superusuário e defina o horário de funcionamento (RF18);
   - em `/admin/` → **Barbeiros** → *Adicionar*, crie um barbeiro (nome, e-mail, senha inicial, especialidade). Barbeiro não se cadastra sozinho ([ADR 0008](adr/0008-django-admin-como-painel-do-admin.md));
   - entre como o barbeiro e cadastre serviços em `/barbeiro/servicos/`;
   - crie um cliente em `/contas/cadastro/` e agende.

## 3. Mapa do código: onde mexer em cada coisa

| Quero mudar... | Onde | Testes |
|---|---|---|
| Regra de horários livres, agendar, cancelar, bloquear, avisos | `src/agendamentos/services.py` (nunca na view, [ADR 0005](adr/0005-regras-de-negocio-em-services.md)) | `test_listar_horarios.py`, `test_criar_agendamento.py`, `test_cancelar_agendamento.py`, `test_bloquear_horario.py`, `test_aviso_no_painel.py` |
| Telas do cliente e do barbeiro (agendar, meus agendamentos, bloqueios) | `src/agendamentos/views.py`, `forms.py` e `templates/` | `test_agendar_visual.py`, `test_painel_visual.py` |
| Login, cadastro, papéis (cliente, barbeiro, admin) | `src/contas/` (usuário customizado, login por e-mail) | `test_login_*.py`, `test_cadastro_*.py` |
| Serviços (nome, preço, duração) e vitrine | `src/servicos/` | `test_cadastro_servico.py`, `test_listar_servicos.py` |
| Tela inicial, painel do barbeiro, healthcheck | `src/core/` | `test_home.py`, `test_inicio_vitrine.py`, `test_agenda_barbeiro.py` |
| Admin (agendamentos, barbeiros) | `src/*/admin.py` | `test_admin_*.py` |
| Cores, fonte, layout | `src/core/static/` e `src/templates/base.html` ([marca](marca/README.md)) | `test_visual_base.py` |
| Configuração por ambiente | `src/config/settings.py` (tudo vem de variável de ambiente) | `test_ambiente.py`, `test_vercel.py` |

**Cuidados que não podem se perder:**
- **Reserva dupla:** agendar e bloquear travam a linha do barbeiro (`select_for_update`). Quem mexer em `_reservar` ou em `criar_bloqueio` precisa manter a trava e rodar os 3 testes de concorrência ([ADR 0004](adr/0004-trava-de-linha-contra-reserva-dupla.md)). Eles só rodam em PostgreSQL.
- **Preço gravado:** o agendamento guarda o preço do dia. Mudar o preço do serviço não altera o histórico.
- **Nada de CDN:** Bootstrap, fonte e CSS são servidos pelo próprio site, e um teste falha se alguma página apontar para endereço externo (plano B do risco R5).
- **Barbeiro não se apaga, se desativa:** apagar quebraria o histórico de agendamentos.

## 4. Como uma mudança chega em produção

1. Crie uma issue com critérios de aceitação (Dado / Quando / Então) e um branch a partir da `main`.
2. Escreva o teste junto com o código. A cobertura não pode cair abaixo de 60% (RNF04): o CI falha.
3. Abra o PR com `Closes #N`. O GitHub Actions roda lint, checagem de migrations, testes contra PostgreSQL e GitGuardian.
4. Com o CI verde e a revisão de outro integrante, faça o merge. A Vercel publica sozinha, e o job `migrations-producao` aplica as migrations no Neon.
5. Ao fechar um bloco de funcionalidades, publique uma release: tag `vX.Y.Z` (Versionamento Semântico), notas e CHANGELOG.

## 5. Acessos que precisam ser passados

Nenhuma senha está neste repositório, e nenhuma deve entrar. Quem assumir recebe os acessos diretamente do dono atual (Pedro):

| Acesso | Para quê | Como passar |
|---|---|---|
| Repositório no GitHub | Código, issues, Projects, releases | Convidar como colaborador (Settings → Collaborators) |
| Secrets do GitHub Actions (`DATABASE_URL_PRODUCAO`, `SECRET_KEY_PRODUCAO`) | Migrations automáticas em produção | Já configurados; trocar a `SECRET_KEY` se o dono mudar |
| Projeto na Vercel | Deploy, domínio, variáveis de produção | Convidar para o time da Vercel ou transferir o projeto |
| Banco Neon (Vercel Storage) | Dados de produção | Vem junto com o projeto da Vercel |
| Superusuário de produção | `/admin/` e `/painel/horario/` | Criar um superusuário novo para quem assume e desativar o antigo |

## 6. O que fica pendente (trabalho futuro)

| Item | Situação | Ponto de partida |
|---|---|---|
| RF14 · E-mail de confirmação | *Could*, não feito | Precisa de um serviço de e-mail; o aviso no painel (RF15) já cobre o barbeiro |
| Várias barbearias (multi-tenant) | Fora do escopo (A01) | Nova tabela `barbearia` ligada a barbeiros, serviços e horário ([modelo de dados](modelo-de-dados.md)) |
| Telas de conta e Django Admin com a marca | Fora do escopo do design da v1.1.0 | `src/contas/templates/` e templates do admin |
| Pagamento online, fila de espera, avaliações, app nativo | Fora do escopo (A01) | — |
| RF11 · Barbeiro confirmar ou recusar | Retirado de propósito | Ler a [ADR 0006](adr/0006-agendamento-nasce-confirmado.md) antes de pensar em trazer de volta |

## 7. Checklist de quem assume

- [ ] Li o README, o modelo de dados e as 8 ADRs
- [ ] Subi o sistema local com PostgreSQL e os 318 testes passaram
- [ ] Montei a barbearia de teste (horário, barbeiro, serviço) e fiz um agendamento
- [ ] Recebi os acessos ao GitHub, à Vercel e um superusuário próprio
- [ ] Abri um PR pequeno (por exemplo, um texto) e vi o CI e o deploy funcionarem

---

**Dono deste roteiro:** Matheus (Analista), issue #39 · Revisão técnica: Pedro (Dev) · Aprovação do handover: Lucas (GP), conforme a RACI (A06).
