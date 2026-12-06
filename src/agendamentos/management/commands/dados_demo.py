"""Monta a barbearia de demonstração da defesa (07/12): horário, barbeiros, serviços, contas e agenda.

Pode rodar quantas vezes quiser: o que já existe não é duplicado. Em produção roda pelo workflow
"Dados da demo" (Actions), que usa os secrets do banco; local, `python src/manage.py dados_demo`.

A senha das contas de demonstração vem da variável de ambiente DEMO_SENHA e nunca fica no código
nem no log. Sem ela, as contas são criadas sem senha utilizável (não entram).
"""

import os
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from agendamentos.models import Agendamento, BloqueioHorario, HorarioFuncionamento
from agendamentos.services import HorarioIndisponivel, agendar_pelo_barbeiro
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

# (dia da semana, abertura, fechamento); domingo fica fechado.
HORARIO = [(d, time(9), time(19)) for d in range(5)] + [(5, time(9), time(17))]

# Serviços do barbeiro principal (o que já existe, como "Corte", é mantido como está).
SERVICOS_PRINCIPAL = [
    ("Corte", "Corte na tesoura ou na máquina, com acabamento.", "40.00", 30),
    ("Barba", "Barba com toalha quente e navalha.", "30.00", 30),
    ("Corte + Barba", "O combo completo.", "60.00", 60),
    ("Sobrancelha", "Alinhamento na navalha.", "15.00", 15),
]

BARBEIROS_EXTRAS = [
    {
        "nome": "Rafael Souza",
        "email": "rafael@example.com",
        "telefone": "(61) 98888-1001",
        "especialidade": "Degradê e navalhado",
        "servicos": [
            ("Degradê", "Degradê na máquina com navalha.", "45.00", 45),
            ("Corte infantil", "Até 12 anos.", "35.00", 30),
        ],
    },
    {
        "nome": "Bruno Lima",
        "email": "bruno@example.com",
        "telefone": "(61) 98888-1002",
        "especialidade": "Barba e bigode",
        "servicos": [
            ("Barba completa", "Desenho, toalha quente e hidratação.", "35.00", 30),
            ("Barboterapia", "Barba com massagem e óleos.", "50.00", 45),
        ],
    },
]

# Dono da barbearia para o /admin/ (RF16, RF17); só é criado com DEMO_SENHA definida.
ADMIN = {"nome": "Dono da Barbearia", "email": "admin@example.com", "telefone": "(61) 95555-0001"}

CLIENTES = [
    {"nome": "Mariana Costa", "email": "cliente@example.com", "telefone": "(61) 97777-2001"},
    {"nome": "João Pereira", "email": "joao@example.com", "telefone": "(61) 97777-2002"},
]

# Agenda do dia da demo no barbeiro principal: (hora, serviço, cliente sem conta, telefone).
# Ficam livres o fim da manhã e boa parte da tarde, para o passo 3. O das 14:00 serve ao passo 7.
AGENDA_PRINCIPAL = [
    (time(9), "Corte", "Carlos Mendes", "(61) 96666-3001"),
    (time(10), "Corte + Barba", "André Silva", "(61) 96666-3002"),
    (time(14), "Barba", "Felipe Rocha", "(61) 96666-3003"),
    (time(17), "Corte", "Diego Alves", "(61) 96666-3004"),
]
AGENDA_EXTRAS = [
    (0, time(9, 30), "Degradê", "Lucas Martins"),
    (0, time(15), "Corte infantil", "Pedro Henrique Jr."),
    (1, time(11), "Barboterapia", "Ricardo Gomes"),
]
ALMOCO = (time(12), time(13))


def _aware(dia, hora):
    return timezone.make_aware(datetime.combine(dia, hora))


class Command(BaseCommand):
    help = "Monta a barbearia de demonstração: horário, barbeiros, serviços, contas e a agenda do dia."

    def add_arguments(self, parser):
        parser.add_argument("--data", help="Dia da demo (AAAA-MM-DD). Padrão: amanhã.")
        parser.add_argument("--barbeiro", help="E-mail do barbeiro principal. Padrão: o mais antigo ativo.")

    def handle(self, *args, **opcoes):
        dia = date.fromisoformat(opcoes["data"]) if opcoes["data"] else timezone.localdate() + timedelta(days=1)
        self.senha = os.environ.get("DEMO_SENHA", "")
        if not self.senha:
            self.stdout.write(self.style.WARNING("DEMO_SENHA não definida: contas novas ficam sem senha utilizável."))
        with transaction.atomic():
            self._horario()
            principal = self._principal(opcoes["barbeiro"])
            self._servicos(principal, SERVICOS_PRINCIPAL)
            extras = [self._barbeiro_extra(dados) for dados in BARBEIROS_EXTRAS]
            clientes = [self._conta(dados, Usuario.Papel.CLIENTE) for dados in CLIENTES]
            self._admin()
            self._historico(principal, clientes[0], dia)
        # A agenda do dia passa pelas regras do sistema (RF19), cada uma com a sua trava.
        self._agenda(principal, extras, dia)
        self.stdout.write(self.style.SUCCESS(f"Barbearia de demonstração pronta para {dia:%d/%m/%Y}."))

    def _horario(self):
        abertos = {d for d, _, _ in HORARIO}
        for d, abertura, fechamento in HORARIO:
            HorarioFuncionamento.objects.update_or_create(
                dia_semana=d, defaults={"aberto": True, "abertura": abertura, "fechamento": fechamento}
            )
        for d in set(range(7)) - abertos:
            HorarioFuncionamento.objects.update_or_create(
                dia_semana=d, defaults={"aberto": False, "abertura": None, "fechamento": None}
            )
        self.stdout.write("Horário: segunda a sexta 9h–19h, sábado 9h–17h, domingo fechado.")

    def _principal(self, email):
        barbeiros = Barbeiro.objects.disponiveis().select_related("usuario")
        principal = barbeiros.filter(usuario__email=email).first() if email else barbeiros.order_by("pk").first()
        if principal is None:
            raise CommandError("Nenhum barbeiro ativo encontrado. Crie o barbeiro principal em /admin/ antes.")
        self.stdout.write(f"Barbeiro principal: {principal.usuario.nome}.")
        return principal

    def _conta(self, dados, papel):
        usuario, criado = Usuario.objects.get_or_create(
            email=dados["email"], defaults={"nome": dados["nome"], "telefone": dados["telefone"], "papel": papel}
        )
        if self.senha:
            usuario.set_password(self.senha)
        elif criado:
            usuario.set_unusable_password()
        usuario.save()
        self.stdout.write(f"Conta {'criada' if criado else 'já existia'}: {usuario.email} ({papel}).")
        return usuario

    def _admin(self):
        if not self.senha:
            self.stdout.write(self.style.WARNING("Admin de demonstração não criado: falta DEMO_SENHA."))
            return
        usuario = self._conta(ADMIN, Usuario.Papel.ADMIN)
        usuario.is_staff = usuario.is_superuser = True
        usuario.save()

    def _barbeiro_extra(self, dados):
        usuario = self._conta(dados, Usuario.Papel.BARBEIRO)
        barbeiro, _ = Barbeiro.objects.get_or_create(
            usuario=usuario, defaults={"especialidade": dados["especialidade"]}
        )
        self._servicos(barbeiro, dados["servicos"])
        return barbeiro

    def _servicos(self, barbeiro, servicos):
        for nome, descricao, preco, duracao in servicos:
            Servico.objects.get_or_create(
                barbeiro=barbeiro,
                nome=nome,
                defaults={"descricao": descricao, "preco": Decimal(preco), "duracao_min": duracao},
            )

    def _historico(self, barbeiro, cliente, dia):
        """Atendimentos passados da cliente de demo, para "Meus agendamentos" e o admin terem histórico."""
        passados = [
            (7, time(10), "Corte", Agendamento.Status.CONCLUIDO, ""),
            (14, time(15), "Corte + Barba", Agendamento.Status.CONCLUIDO, ""),
            (21, time(11), "Barba", Agendamento.Status.CANCELADO, Agendamento.CanceladoPor.CLIENTE),
        ]
        for dias_antes, hora, nome, status, por in passados:
            servico = Servico.objects.get(barbeiro=barbeiro, nome=nome)
            inicio = _aware(dia - timedelta(days=dias_antes), hora)
            Agendamento.objects.get_or_create(
                barbeiro=barbeiro,
                cliente=cliente,
                inicio=inicio,
                defaults={
                    "servico": servico,
                    "fim": inicio + timedelta(minutes=servico.duracao_min),
                    "preco": servico.preco,
                    "status": status,
                    "cancelado_por": por,
                    "visto_pelo_barbeiro": True,
                },
            )

    def _agenda(self, principal, extras, dia):
        if not BloqueioHorario.objects.filter(barbeiro=principal, inicio=_aware(dia, ALMOCO[0])).exists():
            BloqueioHorario.objects.create(
                barbeiro=principal, inicio=_aware(dia, ALMOCO[0]), fim=_aware(dia, ALMOCO[1]), motivo="Almoço"
            )
        marcados = [(principal, hora, servico, nome, tel) for hora, servico, nome, tel in AGENDA_PRINCIPAL]
        marcados += [(extras[i], hora, servico, nome, "") for i, hora, servico, nome in AGENDA_EXTRAS]
        for barbeiro, hora, nome_servico, nome, telefone in marcados:
            inicio = _aware(dia, hora)
            if Agendamento.objects.filter(barbeiro=barbeiro, inicio=inicio, status__in=Agendamento.ATIVOS).exists():
                continue
            servico = Servico.objects.get(barbeiro=barbeiro, nome=nome_servico)
            try:
                agendar_pelo_barbeiro(barbeiro, servico.pk, inicio, nome=nome, telefone=telefone)
            except HorarioIndisponivel:
                self.stdout.write(self.style.WARNING(f"{hora:%H:%M} de {barbeiro.usuario.nome} indisponível; pulado."))
        self.stdout.write(f"Agenda de {dia:%d/%m}: almoço bloqueado e {len(marcados)} atendimentos.")
