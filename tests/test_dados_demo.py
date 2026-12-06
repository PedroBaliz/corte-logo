"""Comando dados_demo: monta a barbearia da defesa sem duplicar nada ao rodar de novo."""

from datetime import timedelta

import pytest
from django.core.management import CommandError, call_command
from django.utils import timezone

from agendamentos.models import Agendamento, BloqueioHorario, HorarioFuncionamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

pytestmark = pytest.mark.django_db


@pytest.fixture
def principal():
    usuario = Usuario.objects.create_user("galego@example.com", "x", nome="Galego", papel=Usuario.Papel.BARBEIRO)
    barbeiro = Barbeiro.objects.create(usuario=usuario, especialidade="Corte")
    Servico.objects.create(barbeiro=barbeiro, nome="Corte", preco="40.00", duracao_min=30)
    return barbeiro


def _proxima_segunda():
    hoje = timezone.localdate()
    return hoje + timedelta(days=(7 - hoje.weekday()) or 7)


def test_monta_horario_barbeiros_servicos_contas_e_agenda(principal, monkeypatch):
    monkeypatch.setenv("DEMO_SENHA", "senha-de-teste-123")
    dia = _proxima_segunda()
    call_command("dados_demo", data=dia.isoformat())

    assert HorarioFuncionamento.intervalo_do_dia(dia) is not None
    assert not HorarioFuncionamento.objects.get(dia_semana=6).aberto
    assert principal.servicos.count() == 4
    assert principal.servicos.get(nome="Corte").preco == 40  # o que já existia fica como está
    assert Barbeiro.objects.disponiveis().count() == 3
    assert Servico.objects.disponiveis().count() == 8
    for email in ("rafael@example.com", "cliente@example.com"):
        assert Usuario.objects.get(email=email).check_password("senha-de-teste-123")
    assert BloqueioHorario.objects.filter(barbeiro=principal, motivo="Almoço").count() == 1
    do_dia = Agendamento.objects.filter(inicio__date=dia, status__in=Agendamento.ATIVOS)
    assert do_dia.filter(barbeiro=principal).count() == 4
    assert do_dia.count() == 7
    cliente = Usuario.objects.get(email="cliente@example.com")
    assert cliente.agendamentos.count() == 3
    assert not cliente.agendamentos.filter(inicio__gte=timezone.now()).exists()  # sem futuro, para o passo 3


def test_rodar_de_novo_nao_duplica(principal):
    dia = _proxima_segunda()
    call_command("dados_demo", data=dia.isoformat())
    call_command("dados_demo", data=dia.isoformat())
    assert Usuario.objects.count() == 5
    assert Servico.objects.count() == 8
    assert Agendamento.objects.count() == 10
    assert BloqueioHorario.objects.count() == 1


def test_sem_demo_senha_as_contas_nao_entram(principal, monkeypatch):
    monkeypatch.delenv("DEMO_SENHA", raising=False)
    call_command("dados_demo", data=_proxima_segunda().isoformat(), barbeiro="galego@example.com")
    assert not Usuario.objects.get(email="bruno@example.com").has_usable_password()


def test_horario_ocupado_e_pulado(principal):
    dia = _proxima_segunda()
    call_command("dados_demo", data=dia.isoformat())
    Agendamento.objects.filter(barbeiro=principal, inicio__date=dia).update(status=Agendamento.Status.CANCELADO)
    inicio = timezone.make_aware(timezone.datetime.combine(dia, timezone.datetime.min.time().replace(hour=9)))
    BloqueioHorario.objects.create(barbeiro=principal, inicio=inicio, fim=inicio + timedelta(hours=1))
    call_command("dados_demo", data=dia.isoformat())
    assert not Agendamento.objects.filter(barbeiro=principal, inicio=inicio, status="confirmado").exists()


def test_sem_barbeiro_ativo_da_erro():
    with pytest.raises(CommandError):
        call_command("dados_demo")
