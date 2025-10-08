# Projeto de aplicação de Design Patterns: Sistema de predição de <i>no-show</i>

**Integrantes do grupo:** 
  - `Guilherme Gonçalves Garcia        RA: 082210014`
  - `Lohan Batista Moreira             RA: 082210035`
  - `Paulo Henrique dos Santos Tristão RA: 082210017`
  - `Rodrigo Puertas Matioli           RA: 082210037`      

Este repositório documenta a aplicação prática de Padrões de Projeto (Design Patterns) no contexto de um sistema de arquitetura de microserviços, desenvolvido para o TCC com o objetivo de prever a taxa de *no-show* (ausência) em consultas médicas.

## 1. Pesquisa sobre Design Patterns

### O que são Design Patterns?

*Design Patterns* (Padrões de Projeto) são soluções reutilizáveis, testadas e comprovadas para problemas comuns que ocorrem no desenvolvimento de software. Eles não são um código ou algoritmo específico, mas sim um modelo ou uma descrição de como resolver um problema que pode ser usado em muitas situações diferentes. A utilização de padrões promove a criação de um código mais legível, manutenível, flexível e robusto, facilitando a comunicação entre desenvolvedores através de um vocabulário comum.

### Principais Categorias

Os padrões de projeto, popularizados pelo livro "Design Patterns: Elements of Reusable Object-Oriented Software" (do grupo conhecido como "Gang of Four" ou GoF), são geralmente divididos em três categorias principais:

1.  **Padrões Criacionais (Creational Patterns):** Focam nos mecanismos de criação de objetos, tentando criar objetos de uma maneira adequada a cada situação. Eles aumentam a flexibilidade e a reutilização do código existente.
    * *Exemplos:* Singleton, Factory Method, Abstract Factory, Builder.

2.  **Padrões Estruturais (Structural Patterns):** Lidam com a composição de classes e objetos para formar estruturas maiores e mais complexas. Eles simplificam a estrutura identificando relacionamentos simples entre as entidades.
    * *Exemplos:* Adapter, Decorator, Facade, Proxy.

3.  **Padrões Comportamentais (Behavioral Patterns):** Concentram-se na comunicação e na atribuição de responsabilidades entre os objetos. Eles descrevem como os objetos interagem e distribuem o trabalho.
    * *Exemplos:* Strategy, **Observer**, Command, Template Method.

## 2. Padrão escolhido e justificativa

Para a arquitetura do nosso projeto, baseada em microserviços, selecionamos o padrão **Observer** como pilar para a comunicação entre os serviços.

### Padrão observer (Comportamental)

#### O problema que o padrão resolve:

Em uma arquitetura de microserviços, é comum que uma ação em um serviço precise disparar reações em vários outros serviços. Por exemplo, quando uma nova consulta é agendada (`Medical scheduling systems`), o `No-Show Prediction Service` precisa executar seu modelo, e o `Notification Service` precisa enviar uma confirmação. A abordagem ingênua seria fazer o serviço de agendamento chamar diretamente a API de cada um dos outros serviços. Isso criaria um **forte acoplamento**, tornando o sistema frágil, difícil de escalar e de dar manutenção. Se um novo serviço precisar reagir a esse evento no futuro, o serviço de agendamento teria que ser alterado.

#### Como ele se encaixa na arquitetura:

O padrão Observer é a solução perfeita para este problema e está no cerne da nossa arquitetura através do **Message Broker (RabbitMQ)**, que implementa o modelo **Publish/Subscribe**.

* **Subject (Publicador):** O serviço que origina o evento (ex: Serviço de Agendamento) se torna o "Observado". Ele publica uma mensagem sobre o evento (ex: `consulta_agendada`) no RabbitMQ e não precisa saber quem está interessado nela.
* **Observers (Assinantes):** Os serviços consumidores (`No-Show Prediction Service`, `Notification Service`, etc.) são os "Observadores". Eles se inscrevem para receber as mensagens de seu interesse do RabbitMQ e reagem de forma independente.

![Arquitetura com Observer](https://github.com/Lohan1303/TCC-NoShow-Design-Patterns/blob/main/ArquiteturaMicroservicos_TCC.png)
*Arquiterura da solução*

Na imagem, a comunicação via RabbitMQ representa a implementação distribuída do padrão Observer, permitindo que os microserviços reajam a eventos de forma desacoplada.

#### Benefícios e Trade-offs:

* **Benefícios:**
    * **Desacoplamento:** O publicador e os assinantes não se conhecem, promovendo total independência entre os microserviços.
    * **Comunicação Assíncrona:** O serviço publicador não precisa esperar a resposta dos consumidores, melhorando a performance e a responsividade geral do sistema.
    * **Escalabilidade e Resiliência:** É fácil adicionar novos observadores (novos microserviços) sem alterar o código existente. Se um serviço observador falhar, os outros continuam funcionando e o RabbitMQ pode reter a mensagem para processamento posterior, evitando falhas em cascata.
* **Trade-offs:**
    * **Complexidade Adicional:** Introduz a necessidade de gerenciar um Message Broker (RabbitMQ), o que adiciona uma peça a mais na infraestrutura.
    * **Garantia de Entrega:** Requer configuração cuidadosa do broker para garantir que as mensagens não sejam perdidas em caso de falhas no sistema (ex: persistência de mensagens e filas).

## 3. Implementação e Documentação

### Estrutura de Classes (UML)

A seguir, uma representação de como o padrão Observer pode ser modelado em classes, antes de ser implementado de forma distribuída com o RabbitMQ.

```mermaid
classDiagram
    class Subject {
        <<interface>>
        +attach(observer)
        +detach(observer)
        +notify()
    }

    class Observer {
        <<interface>>
        +update(subject)
    }

    class SistemaDeAgendamento {
        -List<Observer> observers
        -Consulta ultimaConsulta
        +attach(observer)
        +detach(observer)
        +notify()
        +agendarNovaConsulta()
    }

    class ServicoPredicaoNoShow {
        +update(subject)
    }
    
    class ServicoNotificacao {
        +update(subject)
    }

    Subject <|-- SistemaDeAgendamento
    Observer <|-- ServicoPredicaoNoShow
    Observer <|-- ServicoNotificacao
    SistemaDeAgendamento o-- Observer : "notifica >"

```

Para demonstrar a implementação prática do padrão Observer, desenvolvemos um script em Python que simula a dinâmica de comunicação proposta em nossa arquitetura. Neste exemplo, a classe `SistemaDeAgendamento` atua como o **Subject** (o "Observado"), enquanto as classes `ServicoPredicaoNoShow` e `ServicoNotificacao` são os **Observers** (os "Observadores") que reagem aos eventos.

Segue o código para análise:


```python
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

```
