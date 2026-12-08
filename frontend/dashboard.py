"""Orquestra uma renderização completa do dashboard."""

from __future__ import annotations

import streamlit as st

from backend.collector import SystemMetrics, get_collector
from frontend.charts import render_history_charts
from frontend.history import History
from frontend.measurements import render_measurements
from frontend.processes import render_processes
from modelo.classificador import classificar_medicao

REFRESH_SECONDS = 2.0
HISTORY_SIZE = 10
MONITORING_KEY = "monitorando"
_HISTORY_KEY = "system_metrics_history"


def get_history() -> History:
    history = st.session_state.get(_HISTORY_KEY)
    if history is None or history.max_samples != HISTORY_SIZE:
        history = History(max_samples=HISTORY_SIZE)
        st.session_state[_HISTORY_KEY] = history
    return history


def render_dashboard() -> None:
    history = get_history()
    metrics: SystemMetrics | None

    if st.session_state.get(MONITORING_KEY, True):
        metrics = get_collector().sample()
        history.append(metrics)
    else:
        # Pausado: reaproveita a última amostra sem coletar nada novo.
        metrics = history.last_metrics

    if metrics is None:
        st.info(
            "Clique em **Iniciar monitoramento** para ver os primeiros dados.",
            icon=":material/play_arrow:",
        )
        return

    _render_summary(metrics)
    _render_diagnostico(metrics)

    aba_graficos, aba_processos, aba_historico = st.tabs([
        "Gráficos em tempo real",
        "Processos",
        "Histórico de medições",
    ])
    with aba_graficos:
        render_history_charts(history)
    with aba_processos:
        render_processes(metrics)
    with aba_historico:
        render_measurements(history)


def _render_summary(metrics: SystemMetrics) -> None:
    with st.container(horizontal=True):
        st.metric("CPU", f"{metrics.cpu_percent:.1f}%", border=True)
        st.metric(
            "RAM",
            f"{metrics.ram_percent:.1f}%",
            help=f"{metrics.ram_used_gb:.1f} GB em uso de {metrics.ram_total_gb:.1f} GB",
            border=True,
        )
        st.metric(
            "Leitura de disco", f"{metrics.disk_read_mb_s:.2f} MB/s", border=True
        )
        st.metric(
            "Escrita de disco", f"{metrics.disk_write_mb_s:.2f} MB/s", border=True
        )


def _gerar_explicacao_e_recomendacao(
    metrics: SystemMetrics, resultado: int
) -> tuple[str, str]:
    """Gera explicação e recomendação com base nos indicadores reais."""
    fatores: list[str] = []
    if metrics.cpu_percent >= 70.0:
        fatores.append(f"CPU elevada ({metrics.cpu_percent:.1f}%)")
    if metrics.ram_percent >= 75.0:
        fatores.append(f"RAM alta ({metrics.ram_percent:.1f}%)")
    disco_total = metrics.disk_read_mb_s + metrics.disk_write_mb_s
    if disco_total >= 20.0:
        fatores.append(
            f"atividade intensa de disco ({disco_total:.2f} MB/s)"
        )
    if metrics.process_count >= 250:
        fatores.append(f"muitos processos ativos ({metrics.process_count})")

    resumo_indicadores = (
        f"CPU em {metrics.cpu_percent:.1f}%, RAM em {metrics.ram_percent:.1f}%, "
        f"disco em {metrics.disk_read_mb_s:.2f} MB/s (leitura) e "
        f"{metrics.disk_write_mb_s:.2f} MB/s (escrita), com "
        f"{metrics.process_count} processos."
    )

    if resultado == 0:
        explicacao = (
            f"Os indicadores atuais estão sob controle ({resumo_indicadores})."
        )
        recomendacao = (
            "O sistema opera com folga; não há necessidade de encerrar "
            "aplicativos no momento."
        )
        return explicacao, recomendacao

    detalhe = (
        f"Fatores em destaque: {', '.join(fatores)}."
        if fatores
        else f"Combinação de carga observada: {resumo_indicadores}"
    )
    explicacao = f"O modelo identificou padrão de carga elevada. {detalhe}"

    if metrics.cpu_percent >= 70.0 or metrics.ram_percent >= 75.0:
        recomendacao = (
            "Verifique a tabela de processos abaixo e considere fechar "
            "programas pesados ou abas desnecessárias para aliviar CPU/RAM."
        )
    else:
        recomendacao = (
            "Acompanhe os gráficos e a lista de processos para identificar "
            "picos de leitura/escrita ou tarefas em segundo plano."
        )
    return explicacao, recomendacao


def _render_diagnostico(metrics: SystemMetrics) -> None:
    """Classifica e apresenta o diagnóstico inteligente."""
    try:
        resultado = classificar_medicao(metrics)
        explicacao, recomendacao = _gerar_explicacao_e_recomendacao(
            metrics, resultado
        )
        with st.container(border=True):
            st.subheader("Diagnóstico inteligente")
            if resultado == 0:
                st.success(
                    "Previsão da IA: Uso leve",
                    icon=":material/check_circle:",
                )
            else:
                st.warning(
                    "Previsão da IA: Uso intenso",
                    icon=":material/warning:",
                )
            st.markdown(f"**Explicação:** {explicacao}")
            st.markdown(f"**Recomendação:** {recomendacao}")
            st.caption(
                "Resultado produzido pelo modelo Perceptron com base nas "
                "métricas atuais do computador. A classificação não representa "
                "diagnóstico definitivo de defeito."
            )

    except Exception as erro:
        st.error(
            f"Não foi possível realizar a classificação: {erro}",
            icon=":material/error:",
        )

