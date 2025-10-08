from __future__ import annotations
from abc import ABC, abstractmethod
from random import choice, randint
from typing import List, Dict, Any

# --- Interfaces Abstratas (A Estrutura do Padrão) ---

class Subject(ABC):
    """
    A interface do Subject (o "Observado") declara os métodos para
    gerenciar e notificar os observadores.
    """

    @abstractmethod
    def attach(self, observer: Observer) -> None:
        """Adiciona um observador ao subject."""
        pass

    @abstractmethod
    def detach(self, observer: Observer) -> None:
        """Remove um observador do subject."""
        pass

    @abstractmethod
    def notify(self) -> None:
        """Notifica todos os observadores sobre um evento."""
        pass

class Observer(ABC):
    """
    A interface do Observer (o "Observador") declara o método de atualização,
    chamado pelo subject.
    """

    @abstractmethod
    def update(self, subject: Subject) -> None:
        """Recebe a atualização do subject."""
        pass

# --- Implementações Concretas (O Contexto do seu TCC) ---

class SistemaDeAgendamento(Subject):
    """
    O SistemaDeAgendamento é o Subject concreto. Ele detém o estado importante
    (a última consulta agendada) e notifica os observadores quando este estado muda.
    """

    _ultima_consulta: Dict[str, Any] = None
    """
    O estado do Subject. Neste caso, os detalhes da última consulta agendada.
    """

    _observers: List[Observer] = []
    """
    Lista de serviços (observadores) que precisam ser notificados.
    """

    def attach(self, observer: Observer) -> None:
        print("SISTEMA DE AGENDAMENTO: Adicionando um novo serviço observador.")
        self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        print("SISTEMA DE AGENDAMENTO: Removendo um serviço observador.")
        self._observers.remove(observer)

    def notify(self) -> None:
        """
        Dispara a atualização em cada serviço observador.
        """
        print("\nSISTEMA DE AGENDAMENTO: Notificando todos os serviços sobre a nova consulta...")
        for observer in self._observers:
            observer.update(self)

    def agendar_nova_consulta(self) -> None:
        """
        A lógica de negócio principal. Ao agendar uma nova consulta, o estado
        muda e os observadores são notificados.
        """
        print("\nSISTEMA DE AGENDAMENTO: Recebendo uma nova solicitação de consulta...")
        
        # Simula a criação de uma nova consulta com dados aleatórios
        self._ultima_consulta = {
            "id_consulta": randint(1000, 9999),
            "paciente_id": randint(100, 999),
            "especialidade": choice(["Cardiologia", "Clínico Geral", "Ortopedia"]),
            "primeira_consulta": choice([True, False])
        }

        print(f"SISTEMA DE AGENDAMENTO: Consulta {self._ultima_consulta['id_consulta']} criada com sucesso!")
        print(f" -> Detalhes: {self._ultima_consulta}")
        
        # O momento crucial: notificar os observadores sobre a mudança.
        self.notify()


class ServicoPredicaoNoShow(Observer):
    """
    Este serviço observador está interessado em novas consultas para rodar
    seu modelo de predição de ausência.
    """
    def update(self, subject: SistemaDeAgendamento) -> None:
        consulta = subject._ultima_consulta
        
        # Lógica específica: rodar a predição apenas para primeiras consultas, por exemplo.
        if consulta and consulta["primeira_consulta"] is True:
            print(f"  -> [SERVIÇO DE PREDIÇÃO]: "
                  f"Nova consulta detectada (ID: {consulta['id_consulta']}). "
                  f"Iniciando modelo de predição de no-show para o paciente {consulta['paciente_id']}.")

class ServicoNotificacao(Observer):
    """
    Este serviço observador envia uma confirmação para o paciente
    sempre que uma nova consulta é agendada.
    """
    def update(self, subject: SistemaDeAgendamento) -> None:
        consulta = subject._ultima_consulta
        if consulta:
            print(f"  -> [SERVIÇO DE NOTIFICAÇÃO]: "
                  f"Enviando SMS de confirmação para paciente {consulta['paciente_id']} "
                  f"sobre a consulta de {consulta['especialidade']} (ID: {consulta['id_consulta']}).")


# --- Código Cliente (Simulando a Execução) ---

if __name__ == "__main__":
    # 1. Cria o subject (o sistema central)
    sistema_agendamento = SistemaDeAgendamento()

    # 2. Cria os observadores (os microserviços)
    predicao_service = ServicoPredicaoNoShow()
    notificacao_service = ServicoNotificacao()

    # 3. Anexa os observadores ao subject
    sistema_agendamento.attach(predicao_service)
    sistema_agendamento.attach(notificacao_service)

    # 4. Simula a lógica de negócio (agendamento de consultas)
    # Ambas as notificações devem ser disparadas
    sistema_agendamento.agendar_nova_consulta()

    # Outra consulta. A lógica interna dos observadores decide se devem reagir ou não.
    sistema_agendamento.agendar_nova_consulta()

    # 5. Remove um dos observadores em tempo de execução
    sistema_agendamento.detach(predicao_service)

    # 6. Simula mais um agendamento
    # Agora, apenas o Serviço de Notificação deve reagir.
    sistema_agendamento.agendar_nova_consulta()